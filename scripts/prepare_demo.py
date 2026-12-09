"""Apply additive demo schema upgrades; never reset existing records."""
from backend.database import Database


def prepare(db):
    columns = {row[0] for row in db.fetch_all('SHOW COLUMNS FROM Event')}
    if 'ticketPrice' not in columns:
        db.execute_query('ALTER TABLE Event ADD COLUMN ticketPrice DECIMAL(10,2) NOT NULL DEFAULT 0')
        db.execute_query('UPDATE Event e JOIN Events source ON source.eventID=e.eventID SET e.ticketPrice=source.ticketPrice')
    if 'reservationLimit' not in columns:
        db.execute_query('ALTER TABLE Event ADD COLUMN reservationLimit INT NOT NULL DEFAULT 100')
        db.execute_query('UPDATE Event e JOIN Events source ON source.eventID=e.eventID SET e.reservationLimit=source.reservationLimit')


if __name__ == '__main__':
    db = Database()
    try:
        prepare(db)
        print('Demo schema ready. Existing accounts, events and tickets preserved.')
    finally:
        db.close()
