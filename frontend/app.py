"""Browser interface. The launcher supplies the music service factory."""

import csv
import io
import os
import secrets
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import (
    Flask, Response, abort, flash, g, redirect, render_template,
    request, session, url_for,
)

EVENT_COLUMNS = ("Event", "Date", "Venue", "City", "State")
PAGES = {
    "Attendee": {
        "events": "Events", "artists": "Artists", "venues": "Venues",
        "tickets": "My tickets", "popular": "Popular artists",
        "purchase": "Buy a ticket",
    },
    "Organizer": {
        "events": "Events", "counts": "Events by venue", "edit-event": "Edit event",
        "edit-artist": "Edit artist", "edit-venue": "Edit venue", "delete": "Delete event",
    },
}
REPORTS = {
    "events": ("list_events", EVENT_COLUMNS),
    "artists": ("list_artists", ("Artist", "Genre")),
    "venues": ("list_venues", ("Venue", "Address", "City", "State", "Capacity")),
    "popular": ("popular_artists", ("Artist · 2+ events", "Genre")),
    "counts": ("event_count_by_venue", ("Venue", "Events")),
    "tickets": ("list_my_tickets", ("Event", "Date", "Venue", "Price ($)", "Tier")),
}
# Each choice row starts with its database ID, followed by its display details.
FORMS = {
    "purchase": ("list_available_events", "Event", ("Price", "Tier")),
    "edit-event": ("list_editable_events", "Event", ("Name", "Date")),
    "edit-artist": ("list_editable_artists", "Artist", ("Name", "Genre")),
    "edit-venue": ("list_editable_venues", "Venue", ("Address", "City", "State", "Capacity")),
    "delete": ("list_editable_events", "Event", ()),
}


def create_app(service_factory):
    app = Flask(__name__)
    app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_bytes(32)
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    def service():
        if "music" not in g:
            g.music = service_factory()
        return g.music

    @app.teardown_appcontext
    def close_service(error):
        if "music" in g:
            g.music.close()

    @app.before_request
    def check_form():
        if request.method == "POST" and not secrets.compare_digest(
            session.get("token", ""), request.form.get("token", "missing")
        ):
            abort(400)

    @app.context_processor
    def layout():
        session.setdefault("token", secrets.token_hex(24))
        return {"navigation": PAGES.get(session.get("role"), {})}

    @app.route("/", methods=["GET", "POST"])
    @app.route("/register", methods=["GET", "POST"])
    def account():
        if "uid" in session:
            return redirect(url_for("workspace", page="events"))
        register = request.path == "/register"
        if request.method == "POST":
            form = request.form
            role = form.get("role")
            if role not in PAGES:
                abort(400)
            if register:
                try:
                    service().register(role, form["username"], form["password"], form["name"], form["email"])
                except ValueError as error:
                    flash(str(error))
                else:
                    flash("Account created. Sign in to continue.")
                    return redirect("/")
            else:
                result = service().login(role, form["username"], form["password"])
                if result:
                    session.clear()
                    session.update(uid=result[0], role=role)
                    return redirect(url_for("workspace", page="events"))
                flash("Check your account type, username, and password.")
        return render_template("account.html", register=register)

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect("/")

    @app.route("/stage/<page>", methods=["GET", "POST"])
    def workspace(page):
        role = session.get("role")
        if not role:
            return redirect("/")
        if page not in PAGES[role]:
            abort(404)
        music = service()
        uid = session["uid"]
        title = PAGES[role][page]
        if page in REPORTS:
            if request.method == "POST":
                abort(405)
            method, columns = REPORTS[page]
            filters = []
            kind = request.args.get("by")
            if page == "events" and role == "Attendee":
                filters = [("artist", music.list_artist_choices()), ("venue", music.list_venue_choices())]
            if filters and kind in ("artist", "venue"):
                key = request.args.get("id", type=int)
                if key is None:
                    abort(400)
                if kind == "artist":
                    rows = music.events_by_artist(key)
                    columns = ("Artist", "Event", "Date", "Venue")
                else:
                    rows = music.events_by_venue(key)
                    columns = ("Venue", "Event", "Date")
            else:
                rows = getattr(music, method)(uid) if page == "tickets" else getattr(music, method)()
            return render_template("report.html", title=title, page=page, rows=rows,
                                   columns=columns, filters=filters)
        method, label, fields = FORMS[page]
        choices = getattr(music, method)()
        if request.method == "POST":
            key = request.form.get("id", type=int)
            values = [request.form.get(field, "").strip() for field in fields]
            try:
                if key not in {row[0] for row in choices} or not all(values):
                    raise ValueError("Choose a current record and complete every field.")
                if page == "purchase":
                    price = Decimal(values[0])
                    if not price.is_finite() or price < 0:
                        raise ValueError("Enter a valid ticket price.")
                    music.purchase_ticket(key, uid, price, values[1])
                elif page == "edit-event":
                    music.update_event(values[0], date.fromisoformat(values[1]), key)
                elif page == "edit-artist":
                    music.update_artist(*values, key)
                elif page == "edit-venue":
                    capacity = int(values[3])
                    if capacity < 0:
                        raise ValueError("Capacity must be zero or greater.")
                    music.update_venue(*values[:3], capacity, key)
                elif request.form.get("confirm") == "yes":
                    music.delete_event(key)
                else:
                    raise ValueError("Confirm the deletion to continue.")
            except (ValueError, InvalidOperation) as error:
                flash(str(error) if isinstance(error, ValueError) else "Enter a valid price.")
            else:
                flash("Ticket purchased." if page == "purchase" else "Changes saved.")
                return redirect(url_for("workspace", page="tickets" if page == "purchase" else page))
        return render_template("edit.html", title=title, page=page, choices=choices,
                               label=label, fields=fields)

    @app.get("/download")
    def download():
        if "uid" not in session:
            return redirect("/")
        if session["role"] == "Organizer":
            rows = service().events_for_export()
            headers, filename, page = EVENT_COLUMNS, "events_export.csv", "events"
        else:
            uid = session["uid"]
            rows = service().tickets_for_export(uid)
            headers = ("Event Name", "Date", "Venue", "Ticket Price")
            filename, page = f"attendee_{uid}_tickets_export.csv", "tickets"
        if not rows:
            flash("No records to export.")
            return redirect(url_for("workspace", page=page))
        stream = io.StringIO()
        writer = csv.writer(stream)
        writer.writerow(headers)
        writer.writerows(rows)
        return Response(stream.getvalue(), mimetype="text/csv", headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        })

    @app.errorhandler(500)
    def server_error(error):
        return render_template("error.html"), 500

    return app
