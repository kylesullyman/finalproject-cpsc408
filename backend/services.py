from .database import Database
from .reports import write_csv
import re


class MusicService:
    def __init__(self, database=None):
        self.db = database if database is not None else Database()

    def close(self):
        self.db.close()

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
        if len(username) > 50 or len(name) > 100 or len(email) > 100:
            raise ValueError("Username, name or email is too long.")
        if len(password) < 6:
            raise ValueError("Use a password with at least 6 characters.")
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise ValueError("Enter a valid email address.")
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

    def list_events(self):
        query = """
        SELECT *
        FROM vEventInfo
        ORDER BY date ASC;
        """
        return self.db.fetch_all(query, ())

    def list_artists(self):
        query = """
        SELECT *
        FROM vArtistInfo
        ORDER BY name;
        """
        return self.db.fetch_all(query, ())

    def list_venues(self):
        query = """
        SELECT *
        FROM vVenueInfo
        ORDER BY city;
        """
        return self.db.fetch_all(query, ())

    def list_available_events(self):
        return self.db.fetch_all("""
            SELECT e.eventID, e.name, e.date, v.name, e.ticketPrice,
                   GREATEST(LEAST(e.reservationLimit,v.capacity)-
                     (SELECT COUNT(*) FROM Ticket t WHERE t.eventID=e.eventID),0),
                   COALESCE((SELECT GROUP_CONCAT(a.name ORDER BY a.name SEPARATOR ', ')
                     FROM ArtistEvent ae JOIN Artist a ON a.artistID=ae.artistID
                     WHERE ae.eventID=e.eventID),'Lineup to be announced')
            FROM Event e JOIN Venue v ON e.venueID=v.venueID
            WHERE e.is_deleted=FALSE AND e.date>NOW()
            ORDER BY e.date
        """)

    def purchase_ticket(self, event_id, attendee_id):
        """Serialize reservations on the event row and use its authoritative price."""
        self.db.conn.commit()  # End the previous read snapshot before locking.
        try:
            self.db.conn.start_transaction()
            self.db.cursor.execute("""
                SELECT e.ticketPrice, LEAST(e.reservationLimit,v.capacity),
                       e.is_deleted, e.date>NOW()
                FROM Event e JOIN Venue v ON e.venueID=v.venueID
                WHERE e.eventID=%s FOR UPDATE
            """, (event_id,))
            event = self.db.cursor.fetchone()
            if not event or event[2] or not event[3]:
                raise ValueError('This event is no longer available for booking.')
            self.db.cursor.execute('SELECT COUNT(*) FROM Ticket WHERE eventID=%s', (event_id,))
            if self.db.cursor.fetchone()[0] >= event[1]:
                raise ValueError('This event is sold out. Please choose another event.')
            self.db.cursor.execute("""
                INSERT INTO Ticket (eventID, attendeeID, price, tier, purchaseDate)
                VALUES (%s,%s,%s,'General',CURRENT_DATE)
            """, (event_id, attendee_id, event[0]))
            ticket_id = self.db.cursor.lastrowid
            self.db.conn.commit()
            return ticket_id
        except Exception:
            self.db.conn.rollback()
            raise

    def venue_details(self, venue_id):
        return self.db.fetch_one('SELECT address, city, state, capacity FROM Venue WHERE venueID=%s', (venue_id,))

    def list_my_tickets(self, attendee_id):
        query = """
        SELECT Event.name, Event.date, Venue.name, Ticket.price, Ticket.tier
        FROM Ticket
        INNER JOIN Event ON Ticket.eventID = Event.eventID
        INNER JOIN Venue ON Event.venueID = Venue.venueID
        WHERE Ticket.attendeeID = %s
        AND Event.is_deleted = FALSE
        ORDER BY Event.date ASC;
        """
        return self.db.fetch_all(query, (attendee_id,))

    def list_artist_choices(self):
        query = """
        SELECT artistID, name
        FROM Artist
        ORDER BY name;
        """
        return self.db.fetch_all(query, ())

    def events_by_artist(self, artist_id):
        query = """
        SELECT Artist.name, Event.name, Event.date, Venue.name
        FROM Event
        INNER JOIN ArtistEvent ON Event.eventID = ArtistEvent.eventID
        INNER JOIN Venue ON Event.venueID = Venue.venueID
        INNER JOIN Artist ON ArtistEvent.artistID = Artist.artistID
        WHERE ArtistEvent.artistID = %s
        AND Event.is_deleted = FALSE
        ORDER BY Event.date;
        """
        return self.db.fetch_all(query, (artist_id,))

    def list_venue_choices(self):
        query = """
        SELECT venueID, name
        FROM Venue
        ORDER BY city;
        """
        return self.db.fetch_all(query, ())

    def events_by_venue(self, venue_id):
        query = """
        SELECT Venue.name, Event.name, Event.date
        FROM Event
        INNER JOIN Venue ON Event.venueID = Venue.venueID
        WHERE Venue.venueID = %s
        AND Event.is_deleted = FALSE
        ORDER BY Event.date;
        """
        return self.db.fetch_all(query, (venue_id,))

    def list_editable_events(self):
        query = """
        SELECT eventID, name, date
        FROM Event
        WHERE is_deleted = FALSE
        ORDER BY name;
        """
        return self.db.fetch_all(query, ())

    def update_event(self, new_name, new_date, event_id):
        query = """
        UPDATE Event
        SET name = %s, date = %s
        WHERE eventID = %s;
        """
        return self.db.execute_query(query, (new_name, new_date, event_id))

    def list_editable_artists(self):
        query = """
        SELECT artistID, name, genre
        FROM Artist
        ORDER BY name;
        """
        return self.db.fetch_all(query, ())

    def update_artist(self, new_name, new_genre, artist_id):
        query = """
        UPDATE Artist
        SET name = %s, genre = %s
        WHERE artistID = %s;
        """
        return self.db.execute_query(query, (new_name, new_genre, artist_id))

    def list_editable_venues(self):
        query = """
        SELECT venueID, name
        FROM Venue
        ORDER BY name;
        """
        return self.db.fetch_all(query, ())

    def update_venue(self, address, city, state, capacity, venue_id):
        query = """
        UPDATE Venue
        SET address = %s, city = %s, state = %s, capacity = %s
        WHERE venueID = %s;
        """
        return self.db.execute_query(query, (address, city, state, capacity, venue_id))

    def find_event(self, event_name):
        query = """
        SELECT eventID
        FROM Event
        WHERE name = %s;
        """
        return self.db.fetch_one(query, (event_name,))

    def delete_event(self, event_id):
        query = """
        UPDATE Event
        SET is_deleted = TRUE
        WHERE eventID = %s;
        """
        return self.db.execute_query(query, (event_id,))

    def event_count_by_venue(self):
        query = """
        SELECT Venue.name, COUNT(Event.eventID) as num_events
        FROM Event
        JOIN Venue ON Event.venueID = Venue.venueID
        WHERE is_deleted = FALSE
        GROUP BY Venue.name
        ORDER BY num_events DESC;
        """
        return self.db.fetch_all(query, ())

    def popular_artists(self):
        query = """
        SELECT name, genre
        FROM Artist
        WHERE artistID IN (
            SELECT artistID
            FROM ArtistEvent
            GROUP BY artistID
            HAVING COUNT(eventID) >= 2
        );
        """
        return self.db.fetch_all(query, ())

    def events_for_export(self):
        query = """
        SELECT *
        FROM vEventInfo
        ORDER BY date ASC;
        """
        return self.db.fetch_all(query, ())

    def tickets_for_export(self, attendee_id):
        query = """
        SELECT Event.name, Event.date, Venue.name, Ticket.price
        FROM Ticket
        INNER JOIN Event ON Ticket.eventID = Event.eventID
        INNER JOIN Venue ON Event.venueID = Venue.venueID
        WHERE Ticket.attendeeID = %s
        AND Event.is_deleted = FALSE
        ORDER BY Event.date ASC;
        """
        return self.db.fetch_all(query, (attendee_id,))

    def export_events(self, directory="."):
        return write_csv(
            directory, "events_export.csv",
            ["Event Name", "Date", "Venue", "City", "State"],
            self.events_for_export(),
        )

    def export_tickets(self, attendee_id, directory="."):
        return write_csv(
            directory, f"attendee_{attendee_id}_tickets_export.csv",
            ["Event Name", "Date", "Venue", "Ticket Price"],
            self.tickets_for_export(attendee_id),
        )
