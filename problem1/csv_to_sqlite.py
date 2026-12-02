"""
Task 3 - CSV Data Import to a Database

Read user records (name, email) from a CSV file and insert them into SQLite.

Behaviour / assumptions:
  * CSV must have a header row containing at least "name" and "email" (case-insensitive).
  * Emails are trimmed and lower-cased; email is UNIQUE in the table.
  * Rows with a missing name or invalid email are skipped and reported.
  * Re-running the import does not create duplicates (INSERT OR IGNORE).

Usage:
    python csv_to_sqlite.py                      # imports data/users.csv
    python csv_to_sqlite.py path/to/users.csv --db mydb.db
"""

import argparse
import csv
import re
import sys
from pathlib import Path

from db import DEFAULT_DB, get_connection

DEFAULT_CSV = Path(__file__).parent / "data" / "users.csv"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    email      TEXT NOT NULL UNIQUE,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def read_users(csv_path):
    valid, errors = [], []
    seen = set()

    with open(csv_path, newline="", encoding="utf-8-sig") as f:  # utf-8-sig strips Excel BOM
        reader = csv.DictReader(f)
        headers = {h.strip().lower(): h for h in (reader.fieldnames or [])}
        if "name" not in headers or "email" not in headers:
            raise ValueError(f"CSV must have 'name' and 'email' columns, found: {reader.fieldnames}")

        for line_no, row in enumerate(reader, start=2):  # line 1 is the header
            name = (row.get(headers["name"]) or "").strip()
            email = (row.get(headers["email"]) or "").strip().lower()

            if not name:
                errors.append((line_no, "missing name"))
            elif not EMAIL_RE.match(email):
                errors.append((line_no, f"invalid email '{email}'"))
            elif email in seen:
                errors.append((line_no, f"duplicate email in file '{email}'"))
            else:
                seen.add(email)
                valid.append({"name": name, "email": email})
    return valid, errors


def insert_users(conn, users):
    conn.executescript(SCHEMA)
    before = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    with conn:
        conn.executemany("INSERT OR IGNORE INTO users (name, email) VALUES (:name, :email)", users)
    after = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    return after - before


def main():
    parser = argparse.ArgumentParser(description="Import users from CSV into SQLite")
    parser.add_argument("csv_file", nargs="?", default=DEFAULT_CSV)
    parser.add_argument("--db", default=DEFAULT_DB)
    args = parser.parse_args()

    try:
        users, errors = read_users(args.csv_file)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    conn = get_connection(args.db)
    try:
        inserted = insert_users(conn, users)
        total = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        rows = conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall()
    finally:
        conn.close()

    print(f"Valid rows read: {len(users)}")
    print(f"New users inserted: {inserted}  (already existing: {len(users) - inserted})")
    if errors:
        print(f"Skipped {len(errors)} invalid rows:")
        for line_no, reason in errors:
            print(f"  line {line_no}: {reason}")

    print(f"\nUsers table ({total} rows):")
    for r in rows:
        print(f"  {r['id']:>3}  {r['name']:<25} {r['email']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
