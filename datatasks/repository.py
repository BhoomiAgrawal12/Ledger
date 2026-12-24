class Repository:
    """Base class for one table. Subclasses set table, columns and schema."""

    table = ""
    columns = ()
    schema = ""

    def __init__(self, db):
        self.db = db
        self.db.execute(self.schema)

    def insert_many(self, records):
        """Insert dataclass records, skip duplicates. Returns rows inserted."""
        cols = ", ".join(self.columns)
        marks = ", ".join("?" for _ in self.columns)
        sql = f"INSERT OR IGNORE INTO {self.table} ({cols}) VALUES ({marks})"
        rows = [tuple(getattr(r, c) for c in self.columns) for r in records]
        return self.db.executemany(sql, rows) if rows else 0

    def all(self, order_by="id"):
        return self.db.fetch_all(f"SELECT * FROM {self.table} ORDER BY {order_by}")

    def count(self):
        return self.db.fetch_all(f"SELECT COUNT(*) AS n FROM {self.table}")[0]["n"]
