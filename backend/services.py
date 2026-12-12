from .database import Database
from .maintenance import create_views
from .reports import write_csv


class CampusStageService:
    def __init__(self, database=None):
        self.db = database if database is not None else Database()
        create_views(self.db)

    def close(self):
        self.db.close()

    # ---------- Accounts ----------

    @staticmethod
    def _account_table(account_type):
        if account_type not in ("Attendee", "Organizer"):
            raise ValueError("Invalid account type.")
        return {"Attendee": "Attendees", "Organizer": "Organizers"}[account_type]

    def login(self, account_type, username, password):
        table = self._account_table(account_type)
        identifier = "attendeeID" if account_type == "Attendee" else "organizerID"
        return self.db.fetch_one(
            f"SELECT {identifier} FROM {table} WHERE username = %s AND password = %s",
            (username, password),
        )

    def register(self, account_type, username, password, name, email):
        if not all((account_type, username, password, name, email)):
            raise ValueError("Please enter a value for all items.")
        table = self._account_table(account_type)
        result = self.db.fetch_one(
            f"SELECT COUNT(*) FROM {table} WHERE username = %s", (username,)
        )
        if result[0] > 0:
            raise ValueError("Username already exists! Please choose a new one.")
        self.db.execute_query(
            f"INSERT INTO {table} (username, password, name, email) VALUES (%s, %s, %s, %s)",
            (username, password, name, email),
        )

    # ---------- Browsing (views) ----------

    def list_events(self):
        query = """
        SELECT event_name, eventDate, eventTime, venue_name, location, ticketPrice
        FROM vEventInfo
        ORDER BY eventDate, eventTime;
        """
        return self.db.fetch_all(query)

    def list_performers(self):
        query = """
        SELECT name, genre
        FROM vPerformerInfo
        ORDER BY name;
        """
        return self.db.fetch_all(query)

    def list_venues(self):
        query = """
        SELECT name, location, capacity
        FROM vVenueInfo
        ORDER BY name;
        """
        return self.db.fetch_all(query)

    # ---------- Tickets (Has / Reserves) ----------

    def list_available_events(self):
        # Scheduled events with seats left.
        # Seats = the smaller of the event's reservationLimit and the venue's capacity.
        query = """
        SELECT Events.eventID, Events.name, Events.eventDate, Venues.name, Events.ticketPrice,
               LEAST(Events.reservationLimit, Venues.capacity) - COUNT(Tickets.ticketID) AS seats_left
        FROM Events
        INNER JOIN Venues ON Events.venueID = Venues.venueID
        LEFT JOIN Tickets ON Tickets.eventID = Events.eventID AND Tickets.status = 'Reserved'
        WHERE Events.status = 'Scheduled'
        GROUP BY Events.eventID
        HAVING seats_left > 0
        ORDER BY Events.eventDate;
        """
        return self.db.fetch_all(query)

    def reserve_ticket(self, event_id, attendee_id):
        # Transaction: lock the event row, check it is still open and has room, then insert.
        # The lock stops two attendees from taking the last seat at the same time.
        with self.db.transaction() as cursor:
            cursor.execute(
                """
                SELECT Events.status, LEAST(Events.reservationLimit, Venues.capacity)
                FROM Events
                INNER JOIN Venues ON Events.venueID = Venues.venueID
                WHERE Events.eventID = %s
                FOR UPDATE;
                """,
                (event_id,),
            )
            row = cursor.fetchone()
            if row is None:
                raise ValueError("Event not found.")
            status, seat_limit = row
            if status != "Scheduled":
                raise ValueError("This event has been cancelled.")

            cursor.execute(
                "SELECT COUNT(*) FROM Tickets WHERE eventID = %s AND status = 'Reserved';",
                (event_id,),
            )
            if cursor.fetchone()[0] >= seat_limit:
                raise ValueError("This event is full.")

            cursor.execute(
                "INSERT INTO Tickets (eventID, attendeeID) VALUES (%s, %s);",
                (event_id, attendee_id),
            )

    def list_my_tickets(self, attendee_id):
        query = """
        SELECT Tickets.ticketID, Events.name, Events.eventDate, Events.eventTime,
               Venues.name, Events.ticketPrice, Tickets.status
        FROM Tickets
        INNER JOIN Events ON Tickets.eventID = Events.eventID
        INNER JOIN Venues ON Events.venueID = Venues.venueID
        WHERE Tickets.attendeeID = %s
        ORDER BY Events.eventDate;
        """
        return self.db.fetch_all(query, (attendee_id,))

    def cancel_ticket(self, ticket_id, attendee_id):
        # attendeeID in the WHERE so an attendee can only cancel their own ticket
        query = """
        UPDATE Tickets
        SET status = 'Cancelled'
        WHERE ticketID = %s AND attendeeID = %s AND status = 'Reserved';
        """
        if self.db.execute_query(query, (ticket_id, attendee_id)) == 0:
            raise ValueError("Ticket not found or already cancelled.")

    # ---------- Features (Event M:N Performer) ----------

    def list_performer_choices(self):
        query = """
        SELECT performerID, name
        FROM Performers
        ORDER BY name;
        """
        return self.db.fetch_all(query)

    def events_by_performer(self, performer_id):
        query = """
        SELECT Performers.name, Events.name, Events.eventDate, Venues.name
        FROM Events
        INNER JOIN EventPerformers ON Events.eventID = EventPerformers.eventID
        INNER JOIN Performers ON EventPerformers.performerID = Performers.performerID
        INNER JOIN Venues ON Events.venueID = Venues.venueID
        WHERE EventPerformers.performerID = %s
        AND Events.status = 'Scheduled'
        ORDER BY Events.eventDate;
        """
        return self.db.fetch_all(query, (performer_id,))

    def popular_performers(self):
        # Subquery: performers featured at 2+ scheduled events
        query = """
        SELECT name, genre
        FROM Performers
        WHERE performerID IN (
            SELECT EventPerformers.performerID
            FROM EventPerformers
            INNER JOIN Events ON EventPerformers.eventID = Events.eventID
            WHERE Events.status = 'Scheduled'
            GROUP BY EventPerformers.performerID
            HAVING COUNT(EventPerformers.eventID) >= 2
        )
        ORDER BY name;
        """
        return self.db.fetch_all(query)

    # ---------- Hosts (Venue 1:M Event) ----------

    def list_venue_choices(self):
        query = """
        SELECT venueID, name
        FROM Venues
        ORDER BY name;
        """
        return self.db.fetch_all(query)

    def events_by_venue(self, venue_id):
        query = """
        SELECT Venues.name, Events.name, Events.eventDate
        FROM Events
        INNER JOIN Venues ON Events.venueID = Venues.venueID
        WHERE Venues.venueID = %s
        AND Events.status = 'Scheduled'
        ORDER BY Events.eventDate;
        """
        return self.db.fetch_all(query, (venue_id,))

    def event_count_by_venue(self):
        # Aggregation / GROUP BY
        query = """
        SELECT Venues.name, COUNT(Events.eventID) AS num_events
        FROM Venues
        LEFT JOIN Events ON Events.venueID = Venues.venueID AND Events.status = 'Scheduled'
        GROUP BY Venues.venueID, Venues.name
        ORDER BY num_events DESC;
        """
        return self.db.fetch_all(query)

    # ---------- Organizer edits (Manages: Organizer M:N Event) ----------

    def list_managed_events(self, organizer_id):
        # Only events this organizer manages, through EventOrganizers
        query = """
        SELECT Events.eventID, Events.name, Events.eventDate
        FROM Events
        INNER JOIN EventOrganizers ON Events.eventID = EventOrganizers.eventID
        WHERE EventOrganizers.organizerID = %s
        AND Events.status = 'Scheduled'
        ORDER BY Events.name;
        """
        return self.db.fetch_all(query, (organizer_id,))

    def update_event(self, organizer_id, event_id, new_name, new_date, new_time):
        query = """
        UPDATE Events
        INNER JOIN EventOrganizers ON Events.eventID = EventOrganizers.eventID
        SET Events.name = %s, Events.eventDate = %s, Events.eventTime = %s
        WHERE Events.eventID = %s AND EventOrganizers.organizerID = %s;
        """
        self.db.execute_query(query, (new_name, new_date, new_time, event_id, organizer_id))

    def cancel_event(self, organizer_id, event_id):
        # Transaction: cancel the event and every reserved ticket for it together
        with self.db.transaction() as cursor:
            cursor.execute(
                """
                UPDATE Events
                INNER JOIN EventOrganizers ON Events.eventID = EventOrganizers.eventID
                SET Events.status = 'Cancelled'
                WHERE Events.eventID = %s AND EventOrganizers.organizerID = %s
                AND Events.status = 'Scheduled';
                """,
                (event_id, organizer_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("You don't manage this event, or it is already cancelled.")
            cursor.execute(
                "UPDATE Tickets SET status = 'Cancelled' WHERE eventID = %s AND status = 'Reserved';",
                (event_id,),
            )

    def list_editable_performers(self):
        query = """
        SELECT performerID, name, genre
        FROM Performers
        ORDER BY name;
        """
        return self.db.fetch_all(query)

    def update_performer(self, new_name, new_genre, performer_id):
        query = """
        UPDATE Performers
        SET name = %s, genre = %s
        WHERE performerID = %s;
        """
        self.db.execute_query(query, (new_name, new_genre, performer_id))

    def list_editable_venues(self):
        return self.list_venue_choices()

    def update_venue(self, location, capacity, venue_id):
        if capacity <= 0:
            raise ValueError("Capacity must be greater than 0.")
        query = """
        UPDATE Venues
        SET location = %s, capacity = %s
        WHERE venueID = %s;
        """
        self.db.execute_query(query, (location, capacity, venue_id))

    # ---------- CSV export ----------

    def export_events(self, directory="."):
        return write_csv(
            directory, "events_export.csv",
            ["Event Name", "Date", "Time", "Venue", "Location", "Ticket Price"],
            self.list_events(),
        )

    def export_tickets(self, attendee_id, directory="."):
        rows = [row[1:] for row in self.list_my_tickets(attendee_id)]
        return write_csv(
            directory, f"attendee_{attendee_id}_tickets_export.csv",
            ["Event Name", "Date", "Time", "Venue", "Ticket Price", "Status"],
            rows,
        )
