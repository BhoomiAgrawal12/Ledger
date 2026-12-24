class TablePrinter:
    """Prints a list of dicts as a plain text table."""

    def __init__(self, columns, max_width=45):
        self.columns = columns
        self.max_width = max_width

    def _cell(self, value):
        text = "" if value is None else str(value)
        if len(text) > self.max_width:
            return text[: self.max_width - 3] + "..."
        return text

    def render(self, rows):
        cells = [[self._cell(row.get(c)) for c in self.columns] for row in rows]
        widths = [
            max([len(col)] + [len(r[i]) for r in cells])
            for i, col in enumerate(self.columns)
        ]
        header = "  ".join(c.upper().ljust(w) for c, w in zip(self.columns, widths))
        lines = [header, "-" * len(header)]
        lines += ["  ".join(v.ljust(w) for v, w in zip(r, widths)) for r in cells]
        return "\n".join(lines)

    def show(self, rows):
        print(self.render(rows) if rows else "(no rows)")
