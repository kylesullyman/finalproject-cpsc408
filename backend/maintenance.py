def create_views(db_ops):
    # CREATE OR REPLACE so this is safe to run every time the app starts

    # Performer info
    performer_query = '''
    CREATE OR REPLACE VIEW vPerformerInfo AS
    SELECT name, genre
    FROM Performers;
    '''
    db_ops.execute_query(performer_query)

    # Venue info
    venue_query = '''
    CREATE OR REPLACE VIEW vVenueInfo AS
    SELECT name, location, capacity
    FROM Venues;
    '''
    db_ops.execute_query(venue_query)

    # Scheduled events with their venue
    event_query = '''
    CREATE OR REPLACE VIEW vEventInfo AS
    SELECT Events.name AS event_name, Events.eventDate, Events.eventTime,
           Venues.name AS venue_name, Venues.location, Events.ticketPrice
    FROM Events
    INNER JOIN Venues ON Events.venueID = Venues.venueID
    WHERE Events.status = 'Scheduled';
    '''
    db_ops.execute_query(event_query)


def restore_event(db_ops, event_id):
    # Restore a cancelled event by setting its status back to Scheduled.
    # Tickets cancelled along with the event stay cancelled.
    restore_query = '''
    UPDATE Events
    SET status = 'Scheduled'
    WHERE eventID = %s'''
    db_ops.execute_query(restore_query, (event_id,))
    print('Event restored successfully')
