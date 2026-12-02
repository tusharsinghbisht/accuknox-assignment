"""Shared SQLite helpers used by all three Problem 1 scripts."""

import sqlite3
from pathlib import Path

DEFAULT_DB = Path(__file__).parent / "data" / "assignment.db"


def get_connection(db_path=DEFAULT_DB):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
