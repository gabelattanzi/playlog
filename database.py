"""SQLite helpers for PlayLog.

`flask --app app init-db` rebuilds playlog.db from schema.sql and seed.sql.
"""
import sqlite3
from contextlib import closing
from pathlib import Path

import click
from flask import g

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "playlog.db"


def connect():
    """Open a connection with foreign keys enforced and rows usable like dicts."""
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    # Enable foreign keys
    db.execute("PRAGMA foreign_keys = ON")
    return db


def get_db():
    """Return the current request's connection, opening one if needed.

    If playlog.db doesn't exist yet, it is created with the sample data first.
    """
    if "db" not in g:
        if not DB_PATH.exists():
            init_db()
        g.db = connect()
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create empty tables (deleting any old data), then add the sample data."""
    with closing(connect()) as db:
        db.executescript((BASE_DIR / "schema.sql").read_text())
        db.executescript((BASE_DIR / "seed.sql").read_text())
        db.commit()


@click.command("init-db")
def init_db_command():
    """Rebuild playlog.db with only the sample data."""
    if DB_PATH.exists():
        click.confirm("This deletes everything in playlog.db. Continue?", abort=True)
    init_db()
    click.echo("Created playlog.db with the sample data.")


def init_app(app):
    """Register the database helpers with the Flask app."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
