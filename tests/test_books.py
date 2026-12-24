import unittest

from datatasks.books import BookFetcher, BookRepository
from datatasks.database import Database


class FakeClient:
    def __init__(self, payload):
        self.payload = payload

    def get_json(self, source, params=None):
        return self.payload


class BookTests(unittest.TestCase):
    def setUp(self):
        self.db = Database(":memory:")
        self.repo = BookRepository(self.db)

    def tearDown(self):
        self.db.close()

    def test_maps_api_docs_to_books(self):
        payload = {"docs": [
            {"title": " Dune ", "author_name": ["Frank Herbert", "Frank Herbert"],
             "first_publish_year": 1965},
            {"title": "No Author"},
            {"author_name": ["Missing Title"]},
        ]}
        books = BookFetcher(FakeClient(payload)).fetch("dune")
        self.assertEqual(len(books), 2)
        self.assertEqual(books[0].title, "Dune")
        self.assertEqual(books[0].author, "Frank Herbert")
        self.assertEqual(books[1].author, "Unknown")
        self.assertIsNone(books[1].year)

    def test_duplicate_books_are_skipped(self):
        books = BookFetcher(FakeClient({"docs": [{"title": "Dune"}]})).fetch("x")
        self.assertEqual(self.repo.insert_many(books), 1)
        self.assertEqual(self.repo.insert_many(books), 0)
        self.assertEqual(self.repo.count(), 1)


if __name__ == "__main__":
    unittest.main()
