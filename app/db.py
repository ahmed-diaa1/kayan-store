"""SQLite access layer.

Every statement in the app goes through a parameterised query; nothing is
formatted into SQL. Connections are per-request and closed by the app context.
"""

import sqlite3
from pathlib import Path

from flask import current_app, g

SCHEMA = Path(__file__).with_name("schema.sql")


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path, detect_types=sqlite3.PARSE_DECLTYPES, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    conn.commit()


def query(sql: str, params=(), one: bool = False):
    cur = get_db().execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows


def execute(sql: str, params=()) -> int:
    """Run a write and commit. Returns lastrowid."""
    conn = get_db()
    cur = conn.execute(sql, params)
    conn.commit()
    rowid = cur.lastrowid
    cur.close()
    return rowid


def executescript(script: str) -> None:
    conn = get_db()
    conn.executescript(script)
    conn.commit()
