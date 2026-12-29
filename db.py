"""Everything about the database (a single file, planner.db)."""
import sqlite3

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL COLLATE NOCASE,
    password_hash TEXT NOT NULL          -- never the real password
);
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    title TEXT NOT NULL,
    subject TEXT NOT NULL,
    due TEXT NOT NULL,                   -- YYYY-MM-DD
    done INTEGER NOT NULL DEFAULT 0
);
"""


def get():
    """Return one database connection per page request."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row   # read columns by name
    return g.db


def close(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init(app):
    """Create the tables the first time the app runs."""
    app.teardown_appcontext(close)
    with app.app_context():
        get().executescript(SCHEMA)
