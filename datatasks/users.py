import csv
import re
from dataclasses import dataclass, field

from .models import User
from .repository import Repository

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.IGNORECASE)


class UserRepository(Repository):
    table = "users"
    columns = ("name", "email")
    schema = """
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            email      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """


class CsvUserReader:
    """Reads users from a CSV and records the rows it had to skip."""

    required = {"name", "email"}

    def __init__(self, path):
        self.path = path
        self.skipped = []  # (line number, reason)

    def read(self):
        # utf-8-sig drops the BOM that Excel adds
        with open(self.path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            self._check_headers(reader.fieldnames)
            users = []
            for row in reader:
                user = self._parse(row, reader.line_num)
                if user:
                    users.append(user)
        return users

    def _check_headers(self, fieldnames):
        headers = {h.strip().lower() for h in fieldnames or []}
        missing = self.required - headers
        if missing:
            raise ValueError(f"CSV is missing columns: {', '.join(sorted(missing))}")

    def _parse(self, row, line_no):
        row = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
        name, email = row["name"], row["email"].lower()
        if not name:
            self.skipped.append((line_no, "empty name"))
            return None
        if not EMAIL_RE.match(email):
            self.skipped.append((line_no, f"invalid email '{email}'"))
            return None
        return User(name=name, email=email)


@dataclass
class ImportResult:
    inserted: int
    duplicates: int
    invalid: list = field(default_factory=list)


class UserImporter:
    def __init__(self, repo):
        self.repo = repo

    def run(self, path):
        reader = CsvUserReader(path)
        users = reader.read()
        inserted = self.repo.insert_many(users)
        return ImportResult(inserted, len(users) - inserted, reader.skipped)
