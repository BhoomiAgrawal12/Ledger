from .models import Book
from .repository import Repository

OPEN_LIBRARY_URL = "https://openlibrary.org/search.json"


class BookRepository(Repository):
    table = "books"
    columns = ("title", "author", "year")
    schema = """
        CREATE TABLE IF NOT EXISTS books (
            id     INTEGER PRIMARY KEY AUTOINCREMENT,
            title  TEXT NOT NULL,
            author TEXT NOT NULL,
            year   INTEGER,
            UNIQUE (title, author)
        )
    """


class BookFetcher:
    """Calls the Open Library search API and maps results to Book objects."""

    fields = "title,author_name,first_publish_year"

    def __init__(self, client, source=OPEN_LIBRARY_URL):
        self.client = client
        self.source = source

    def fetch(self, query, limit=20):
        params = {"q": query, "limit": limit, "fields": self.fields}
        data = self.client.get_json(self.source, params=params)
        docs = data.get("docs", [])[:limit]
        return [self.to_book(doc) for doc in docs if doc.get("title")]

    @staticmethod
    def to_book(doc):
        # API sometimes repeats the same author, so dedupe
        authors = list(dict.fromkeys(doc.get("author_name") or ["Unknown"]))
        return Book(
            title=doc["title"].strip(),
            author=", ".join(authors[:2]),
            year=doc.get("first_publish_year"),
        )
