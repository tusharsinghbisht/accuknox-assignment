# Problem Statement 1

---

## 1. API Data Retrieval and Storage

> Fetch data from an external REST API, store it in a local SQLite database, and display the retrieved data. The API provides a list of books in JSON format with attributes like title, author, and publication year.

**Answer:** [`books_api_to_sqlite.py`](books_api_to_sqlite.py)

- Fetches books from the [Open Library Search API](https://openlibrary.org/dev/docs/api/search) (free, no API key).
- Stores `title`, `author` and `publication_year` in a `books` table.
- Uses the Open Library work key as a unique ID, so running it again updates existing rows instead of adding duplicates.
- Prints all stored books as a table, sorted by year.

```bash
python books_api_to_sqlite.py --query "python programming" --limit 15
```

Sample output:
```
Year   Title                                              Author
----------------------------------------------------------------------------------------------------
1999   Learning Python                                    Mark Lutz, David Ascher
2003   Python programming                                 John M. Zelle
2006   Core Python programming                            Wesley Chun
2014   Black Hat Python                                   Justin Seitz, Tim Arnold
...
```

---

## 2. Data Processing and Visualization

> Given a dataset containing information about students' test scores, fetch the data from an API, calculate the average score, and create a bar chart to visualize the data.

**Answer:** [`student_scores_chart.py`](student_scores_chart.py)

- Fetches scores over HTTP and validates each record (score must be a number from 0 to 100).
- Calculates the average, highest and lowest scores.
- Saves a bar chart to `output/student_scores.png`. A dashed line marks the class average, and students below it are highlighted in orange.

```bash
python student_scores_chart.py                # uses the built-in local mock API
python student_scores_chart.py --url <URL>    # any API returning [{"name": ..., "score": ...}]
```

Sample output:
```
Students: 10
Average score: 77.50
Highest: {'name': 'Ananya', 'score': 95.0}
Lowest:  {'name': 'Vikram', 'score': 54.0}
```

![Student scores chart](output/student_scores.png)

---

## 3. CSV Data Import to a Database

> Write a Python script that reads data from a CSV file containing user information (e.g., name, email) and inserts it into a SQLite database.

**Answer:** [`csv_to_sqlite.py`](csv_to_sqlite.py)

- Reads [`data/users.csv`](data/users.csv), or any CSV path passed as an argument.
- Trims names and lower-cases emails, then inserts them into a `users` table where `email` is unique.
- Skips and reports rows with a missing name, an invalid email, or a duplicate email.
- Safe to run more than once (`INSERT OR IGNORE`).

```bash
python csv_to_sqlite.py                       # or: python csv_to_sqlite.py my_users.csv
```

Sample output:
```
Valid rows read: 6
New users inserted: 6  (already existing: 0)
Skipped 3 invalid rows:
  line 6: missing name
  line 7: invalid email 'not-an-email'
  line 9: duplicate email in file 'priya.verma@example.com'
```

---

## 4. Most complex Python code I have written

**Answer:** [pastify](https://github.com/tusharsinghbisht/pastify)

## 5. Most complex database code I have written

**Answer:** [dockerpulse](https://github.com/tusharsinghbisht/dockerpulse)

---


## Assumptions

- **Books API:** Open Library was chosen because it is free and needs no API key. A book with several authors has them stored as one comma-separated string.
- **Student scores API:** no specific API was given and no stable public one exists. The script therefore starts a small local HTTP server that serves [`data/students.json`](data/students.json) and fetches from it over real HTTP. Any real endpoint with the same JSON format can be used with `--url`.
- **CSV import:** the CSV has a header row with `name` and `email` columns (case-insensitive). Email is treated as the unique identifier for a user.
- All three tasks share one SQLite file for simplicity. It is not committed to git.
- All sample data (names, emails, scores) is fictional.

