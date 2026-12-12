import os
from contextlib import contextmanager

import mysql.connector


def load_env(path=None):
    """Load KEY=VALUE pairs from the project-root .env into os.environ."""
    path = path or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    if not os.path.exists(path):
        return
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


# Thin wrapper around a MySQL connection.
# The tables themselves are created by backend/sql/campusStageSchema.sql,
# which is the single source of truth for the schema.
class Database:
    def __init__(self):
        load_env()
        self.conn = mysql.connector.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            user=os.environ.get("DB_USER", "root"),
            password=os.environ["DB_PASSWORD"],
            auth_plugin='mysql_native_password',
            database=os.environ.get("DB_NAME", "CampusStage"))
        # Autocommit so plain SELECTs always see the latest data.
        # Multi-statement work goes through transaction() instead.
        self.conn.autocommit = True
        # Buffered so a fetch_one() never leaves unread rows behind
        self.cursor = self.conn.cursor(buffered=True)
        print("Connection made")

    def execute_query(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.rowcount

    def fetch_one(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.fetchone()

    def fetch_all(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    # Run several statements as one transaction:
    #     with db.transaction() as cursor:
    #         cursor.execute(...)
    # Commits if the block finishes, rolls back if it raises.
    @contextmanager
    def transaction(self):
        self.conn.start_transaction()
        try:
            yield self.cursor
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def close(self):
        try:
            self.cursor.close()
        finally:
            self.conn.close()
