# Running CampusStage locally

## First-time setup

Install Python 3 with Tkinter support and Docker Desktop (or Docker Engine with Compose on Linux). Start Docker, then run these commands from the repository directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and replace both password placeholders with different local passwords before starting the database. Keep `DB_PORT=3307` for the supplied Compose setup. Never commit `.env`.

## Launch

On macOS, double-click `Run CampusStage.command` in Finder. It starts Docker if necessary, waits for the project database, and opens the Python desktop app.

Alternatively, from this directory:

```sh
docker compose up -d --wait
.venv/bin/python musicApp.py
```

Sample attendee: `raj_c` / `pass123`.
Sample organizer: `org_goldenvoice` / `orgpass1`.

Python dependencies live in `.venv`. Local database credentials are in the ignored `.env` file. MySQL is bound only to 127.0.0.1:3307; the existing MySQL server is separate. Data persists in a Docker volume. Stop the database with `docker compose stop`.

The repository mixes two database schemas: login uses the supplied plural tables, while other screens query older singular tables and views. `backend/sql/localAppSchema.sql` initializes those older tables with copies of the sample data on first database startup. The desktop app operates on those compatibility tables; subsequent edits do not synchronize back to the original plural event/ticket/venue/performer tables. Unknown city and state fields are left blank. A full schema migration is outside this local setup.
