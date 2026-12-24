# Ledger

AccuKnox assignment - problem statement 1

Bhoomi Agrawal

Three small Python tasks that share one SQLite layer and one API client:

1. **Books**: fetch books from a REST API, store them in SQLite, print them.
2. **Scores**: fetch student scores from an API, compute the average, draw a bar chart.
3. **Users**: read users from a CSV file and insert them into SQLite.

Answers to assignments 2 and 3 are in [docs/answers.md](docs/answers.md).

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Python 3.10+ is needed (uses `int | None` type hints).

## Run

```bash
# 1. books (live Open Library API)
python main.py books --query "machine learning" --limit 15
python main.py books --source data/books.json        # offline

# 2. scores (start the mock api in another terminal first)
python main.py serve
python main.py scores                                 # chart -> output/scores.png
python main.py scores --source data/scores.json       # offline

# 3. users
python main.py import-users data/users.csv
```

Everything is written to `data.db` by default. Use `--db other.db` before the command to change it.

Tests:

```bash
python -m unittest -v
```

## Layout

```
datatasks/
  database.py     Database        sqlite connection, commit/rollback
  repository.py   Repository      base class: create table, bulk insert, list, count
  api_client.py   ApiClient       GET json with timeout + retries (url or local file)
  models.py       Book, Student, User dataclasses
  books.py        BookFetcher, BookRepository
  scores.py       ScoreFetcher, ScoreAnalyzer, ScoreChart
  users.py        CsvUserReader, UserImporter, UserRepository
  table.py        TablePrinter    plain text table output
  mock_api.py     MockApi         serves data/ over http
main.py           CLI (argparse sub commands)
```

`Database`, `ApiClient`, `Repository` and `TablePrinter` are written once and reused by all three tasks. A new table only needs a small `Repository` subclass with its name, columns and schema.

## Assumptions

- **Books API**: no API was given, so I used the public [Open Library search API](https://openlibrary.org/dev/docs/api/search). `author_name` is a list, so I keep the first two authors. `first_publish_year` is used as the publication year and can be empty.
- **Duplicate books**: the same (title, author) pair is stored only once, so running the command again does not duplicate rows.
- **Scores API**: there is no public API for student scores, so `data/scores.json` is served by a small local server (`python main.py serve`). The client does not care if the source is a real API or this one. Expected format is `{"students": [{"name": ..., "score": ...}]}` or a plain list.
- **Bad scores**: scores that are missing, non-numeric (e.g. `"absent"`) or outside 0-100 are skipped with a warning and left out of the average.
- **CSV**: the file must have `name` and `email` columns (case and spaces in headers do not matter). Extra columns are ignored.
- **Emails** are stored in lower case and must be unique. Rows with an empty name or an invalid email are skipped and reported with their line number.
- **Re-running** the import is safe. Existing emails are counted as duplicates.
- SQLite is enough here since it is a single local file. For more than one writer I would move to PostgreSQL. Only the `Database` class would change.
