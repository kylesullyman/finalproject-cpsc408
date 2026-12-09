"""Run explicitly against the local demo DB: python -m unittest discover -s tests -v.
Creates uniquely named fixtures and removes only those fixtures afterward.
"""
import tempfile
import unittest
import uuid
from datetime import datetime, timedelta
from decimal import Decimal
from backend.services import MusicService


class DemoFlowTest(unittest.TestCase):
    def test_reservation_edit_export_and_unavailable_events(self):
        s = MusicService()
        token = 'demo_test_' + uuid.uuid4().hex[:12]
        attendee = venue = event = artist = None
        try:
            s.register('Attendee', token, 'testpass123', 'Demo Test', token+'@example.com')
            attendee = s.login('Attendee', token, 'testpass123')[0]
            self.assertIsNone(s.login('Attendee', token, 'wrong'))
            with self.assertRaises(ValueError):
                s.register('Attendee', token, 'testpass123', 'Demo Test', token+'@example.com')
            with self.assertRaises(ValueError):
                s.register('Attendee', token+'bad', 'testpass123', 'Demo Test', 'invalid-email')
            s.db.execute_query('INSERT INTO Venue(name,address,city,state,capacity) VALUES (%s,%s,%s,%s,2)', (token,'Test address','Orange','CA'))
            venue = s.db.cursor.lastrowid
            s.db.execute_query('INSERT INTO Event(name,date,venueID,ticketPrice,reservationLimit) VALUES (%s,%s,%s,12.50,1)', (token,datetime.now()+timedelta(days=30),venue))
            event = s.db.cursor.lastrowid
            s.db.execute_query('INSERT INTO Artist(name,genre) VALUES (%s,%s)', (token,'Jazz'))
            artist = s.db.cursor.lastrowid
            s.db.execute_query('INSERT INTO ArtistEvent(artistID,eventID) VALUES (%s,%s)', (artist,event))
            self.assertEqual(s.events_by_artist(artist)[0][1],token)
            self.assertEqual(s.events_by_venue(venue)[0][1],token)
            ticket = s.purchase_ticket(event,attendee)
            self.assertGreater(ticket,0)
            self.assertEqual(s.list_my_tickets(attendee)[0][3],Decimal('12.50'))
            with self.assertRaisesRegex(ValueError,'sold out'):
                s.purchase_ticket(event,attendee)
            s.update_event(token+' edited', datetime.now()+timedelta(days=31), event)
            s.update_artist(token+' artist','Indie',artist)
            s.update_venue('Updated address','Orange','CA',3,venue)
            self.assertEqual(s.list_my_tickets(attendee)[0][0],token+' edited')
            self.assertEqual(s.venue_details(venue)[0],'Updated address')
            with tempfile.TemporaryDirectory() as directory:
                exported = s.export_tickets(attendee,directory)
                self.assertIn(token+' edited',exported.read_text())
            s.update_event(token,datetime.now()-timedelta(days=1),event)
            with self.assertRaisesRegex(ValueError,'no longer available'):
                s.purchase_ticket(event,attendee)
            self.assertNotIn(event,[r[0] for r in s.list_available_events()])
            s.delete_event(event)
            self.assertEqual(s.list_my_tickets(attendee),[])
            with self.assertRaises(ValueError):
                s.purchase_ticket(event,attendee)
            self.assertEqual(s.db.fetch_one('SELECT COUNT(*) FROM Ticket WHERE eventID=%s',(event,))[0],1)
        finally:
            if event is not None:
                s.db.execute_query('DELETE FROM Ticket WHERE eventID=%s',(event,))
                s.db.execute_query('DELETE FROM ArtistEvent WHERE eventID=%s',(event,))
                s.db.execute_query('DELETE FROM Event WHERE eventID=%s',(event,))
            if artist is not None:
                s.db.execute_query('DELETE FROM Artist WHERE artistID=%s',(artist,))
            if venue is not None:
                s.db.execute_query('DELETE FROM Venue WHERE venueID=%s',(venue,))
            if attendee is not None:
                s.db.execute_query('DELETE FROM Attendees WHERE attendeeID=%s',(attendee,))
            s.close()
