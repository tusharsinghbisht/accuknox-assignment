"""
Task 1 - API Data Retrieval and Storage

Fetch a list of books (title, author, publication year) from a public REST API,
store them in SQLite, and display what was stored.

API used: Open Library Search API (free, no API key)
    https://openlibrary.org/search.json?q=<query>&fields=key,title,author_name,first_publish_year

Usage:
    python books_api_to_sqlite.py                 # default query "python programming"
    python books_api_to_sqlite.py --query "dune" --limit 20
"""

import argparse
import sys

import requests

from db import DEFAULT_DB, get_connection

API_URL = "https://openlibrary.org/search.json"
TIMEOUT_SECONDS = 15

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    source_key       TEXT UNIQUE NOT NULL,   -- Open Library work id, used to avoid duplicates
    title            TEXT NOT NULL,
    author           TEXT,
    publication_year INTEGER,
    fetched_at       TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def fetch_books(query, limit):
    """Call the API and return a list of normalised book dicts."""
    params = {
        "q": query,
        "limit": limit,
        "fields": "key,title,author_name,first_publish_year",
    }
    response = requests.get(API_URL, params=params, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    docs = response.json().get("docs", [])

    books = []
    for doc in docs:
        if not doc.get("key") or not doc.get("title"):
            continue  # skip incomplete records
        authors = doc.get("author_name") or []
        books.append(
            {
                "source_key": doc["key"],
                "title": doc["title"].strip(),
                # A book can have several authors; store them as one comma-separated string.
                "author": ", ".join(authors) if authors else None,
                "publication_year": doc.get("first_publish_year"),
            }
        )
    return books


def save_books(conn, books):
    """Insert books, updating rows that already exist. Returns number of rows written."""
    conn.executescript(SCHEMA)
    with conn:  # one transaction
        conn.executemany(
            """
            INSERT INTO books (source_key, title, author, publication_year)
            VALUES (:source_key, :title, :author, :publication_year)
            ON CONFLICT(source_key) DO UPDATE SET
                title = excluded.title,
                author = excluded.author,
                publication_year = excluded.publication_year,
                fetched_at = CURRENT_TIMESTAMP
            """,
            books,
        )
    return len(books)


def display_books(conn):
    """Print every stored book as a simple table."""
    rows = conn.execute(
        "SELECT title, author, publication_year FROM books ORDER BY publication_year IS NULL, publication_year"
    ).fetchall()
    if not rows:
        print("No books stored.")
        return

    print(f"\n{'Year':<6} {'Title':<50} Author")
    print("-" * 100)
    for row in rows:
        year = row["publication_year"] or "-"
        title = row["title"][:48]
        author = (row["author"] or "Unknown")[:40]
        print(f"{year!s:<6} {title:<50} {author}")
    print(f"\nTotal books in database: {len(rows)}")


def main():
    parser = argparse.ArgumentParser(description="Fetch books from Open Library into SQLite")
    parser.add_argument("--query", default="python programming", help="search term")
    parser.add_argument("--limit", type=int, default=15, help="max books to fetch")
    parser.add_argument("--db", default=DEFAULT_DB, help="path to SQLite file")
    args = parser.parse_args()

    try:
        books = fetch_books(args.query, args.limit)
    except requests.RequestException as exc:
        print(f"Failed to fetch books from API: {exc}", file=sys.stderr)
        return 1

    conn = get_connection(args.db)
    try:
        written = save_books(conn, books)
        print(f"Fetched and saved {written} books for query '{args.query}'.")
        display_books(conn)
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
