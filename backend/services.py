from .database import Database
from .reports import write_csv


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
        query = """
        SELECT eventID, Event.name, Event.date, Venue.name
        FROM Event
        INNER JOIN Venue ON Event.venueID = Venue.venueID
        WHERE Event.is_deleted = FALSE
        ORDER BY Event.date ASC;
        """
        return self.db.fetch_all(query, ())

    def purchase_ticket(self, event_id, attendee_id, price, tier):
        query = """
        INSERT INTO Ticket (eventID, attendeeID, price, tier, purchaseDate)
        VALUES (%s, %s, %s, %s, NOW())
        """
        return self.db.execute_query(query, (event_id, attendee_id, price, tier))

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
