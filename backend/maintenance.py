def create_views(db_ops):

    # Create view for artist info
    artist_query = '''
    CREATE VIEW vArtistInfo AS
    SELECT name, genre
    FROM Artist
    ORDER BY name;
    '''
    db_ops.execute_query(artist_query)

    # Create view for venue info
    venue_query = '''
    CREATE VIEW vVenueInfo AS
    SELECT name, address, city, state, capacity
    FROM Venue
    ORDER BY city;
    '''
    db_ops.execute_query(venue_query)

    # Create view for event info
    event_query = '''
    CREATE VIEW vEventInfo AS
    SELECT Event.name AS "event_name", Event.date, Venue.name AS "venue_name", Venue.city, Venue.state
    FROM Event
    INNER JOIN Venue ON Event.venueID = Venue.venueID
    WHERE is_deleted = FALSE;
    '''
    db_ops.execute_query(event_query)


def alter_event_table(db_ops):
    # Add is_delted column to Events
    # Default to false
    query = '''
    ALTER TABLE Event
    ADD COLUMN is_deleted BOOLEAN DEFAULT FALSE;
    '''
    db_ops.execute_query(query)


def restore_event(db_ops, event_id):
    # Query to restore an event that was deleted
    # Sets is_deleted back to FALSE
    restore_query = '''
    UPDATE Event
    SET is_deleted = FALSE
    WHERE eventID = %s'''

    db_ops.cursor.execute(restore_query, (event_id,))
    db_ops.conn.commit()
    print('Event restored successfully')


def create_index(db_ops):
    # Create Index for Event name
    event_query = '''
    CREATE INDEX event_name_index ON Event(name)
    '''
    # Execute and commit
    db_ops.cursor.execute(event_query)
    db_ops.conn.commit()
    print('Event name index created.')

    # Create index for Artist name
    artist_query = '''
    CREATE INDEX artist_name_index ON Artist(name)
    '''
    # Execute and commit
    db_ops.cursor.execute(artist_query)
    db_ops.conn.commit()
    print('Artist name index created.')

    # Create index for Venue name
    venue_query = '''
    CREATE INDEX venue_name_index ON Venue(name);
    '''
    # Execute and commit
    db_ops.cursor.execute(venue_query)
    db_ops.conn.commit()
    print('Venue name index created.')

