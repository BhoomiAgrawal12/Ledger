import sqlite3


class Database:
    """Thin wrapper over a SQLite connection, shared by all tasks."""

    def __init__(self, path="data.db"):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def execute(self, sql, params=()):
        # `with conn` commits on success and rolls back on error
        with self.conn:
            return self.conn.execute(sql, params)

    def executemany(self, sql, rows):
        with self.conn:
            return self.conn.executemany(sql, rows).rowcount

    def fetch_all(self, sql, params=()):
        return [dict(row) for row in self.conn.execute(sql, params)]

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
