import argparse
import logging
import sys
from pathlib import Path

from datatasks.api_client import ApiClient, ApiError
from datatasks.books import OPEN_LIBRARY_URL, BookFetcher, BookRepository
from datatasks.database import Database
from datatasks.mock_api import MockApi
from datatasks.scores import ScoreAnalyzer, ScoreChart, ScoreFetcher
from datatasks.table import TablePrinter
from datatasks.users import UserImporter, UserRepository


def run_books(args, db):
    books = BookFetcher(ApiClient(), args.source).fetch(args.query, args.limit)
    repo = BookRepository(db)
    added = repo.insert_many(books)
    print(f"fetched {len(books)} books, {added} new, {repo.count()} in db\n")
    TablePrinter(["id", "title", "author", "year"]).show(repo.all())


def run_scores(args, db):
    students = ScoreFetcher(ApiClient(), args.source).fetch()
    analyzer = ScoreAnalyzer(students)
    for key, value in analyzer.summary().items():
        print(f"{key:>14}: {value}")

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    print(f"\nchart saved to {ScoreChart(analyzer).save(args.out)}")


def run_import(args, db):
    repo = UserRepository(db)
    result = UserImporter(repo).run(args.csv)
    print(f"inserted {result.inserted}, duplicates {result.duplicates}, "
          f"invalid {len(result.invalid)}")
    for line_no, reason in result.invalid:
        print(f"  line {line_no}: {reason}")
    print()
    TablePrinter(["id", "name", "email", "created_at"]).show(repo.all())


def run_serve(args, db):
    MockApi(port=args.port).serve()


def build_parser():
    parser = argparse.ArgumentParser(description="AccuKnox assignment - problem statement 1")
    parser.add_argument("--db", default="data.db", help="sqlite file (default: data.db)")
    sub = parser.add_subparsers(dest="command", required=True)

    books = sub.add_parser("books", help="fetch books from an API and store them")
    books.add_argument("--query", default="machine learning")
    books.add_argument("--limit", type=int, default=15)
    books.add_argument("--source", default=OPEN_LIBRARY_URL, help="API url or local json")
    books.set_defaults(func=run_books)

    scores = sub.add_parser("scores", help="average student scores and plot them")
    scores.add_argument("--source", default="http://127.0.0.1:8000/scores.json")
    scores.add_argument("--out", default="output/scores.png")
    scores.set_defaults(func=run_scores)

    users = sub.add_parser("import-users", help="load users from a csv file")
    users.add_argument("csv", nargs="?", default="data/users.csv")
    users.set_defaults(func=run_import)

    serve = sub.add_parser("serve", help="run the local mock api")
    serve.add_argument("--port", type=int, default=8000)
    serve.set_defaults(func=run_serve)
    return parser


def main():
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    args = build_parser().parse_args()
    try:
        with Database(args.db) as db:
            args.func(args, db)
    except (ApiError, ValueError, FileNotFoundError) as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
