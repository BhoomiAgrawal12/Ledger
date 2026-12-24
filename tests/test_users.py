import tempfile
import unittest
from pathlib import Path

from datatasks.database import Database
from datatasks.users import UserImporter, UserRepository


class UserImportTests(unittest.TestCase):
    def setUp(self):
        self.db = Database(":memory:")
        self.importer = UserImporter(UserRepository(self.db))
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def write_csv(self, text):
        path = Path(self.tmp.name) / "users.csv"
        path.write_text(text, encoding="utf-8")
        return path

    def test_valid_invalid_and_duplicate_rows(self):
        path = self.write_csv(
            "Name , Email\n"
            "Asha,asha@example.com\n"
            "Asha Again,ASHA@example.com\n"
            "Bad,bad-email\n"
            ",blank@example.com\n"
        )
        result = self.importer.run(path)
        self.assertEqual(result.inserted, 1)
        self.assertEqual(result.duplicates, 1)
        self.assertEqual([line for line, _ in result.invalid], [4, 5])

    def test_rerun_inserts_nothing(self):
        path = self.write_csv("name,email\nAsha,asha@example.com\n")
        self.importer.run(path)
        self.assertEqual(self.importer.run(path).inserted, 0)

    def test_missing_column_raises(self):
        path = self.write_csv("name,phone\nAsha,123\n")
        with self.assertRaises(ValueError):
            self.importer.run(path)


if __name__ == "__main__":
    unittest.main()
