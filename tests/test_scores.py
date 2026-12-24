import tempfile
import unittest
from pathlib import Path

from datatasks.models import Student
from datatasks.scores import ScoreAnalyzer, ScoreChart, ScoreFetcher


class FakeClient:
    def __init__(self, payload):
        self.payload = payload

    def get_json(self, source, params=None):
        return self.payload


class ScoreTests(unittest.TestCase):
    def test_invalid_scores_are_skipped(self):
        payload = {"students": [
            {"name": "A", "score": 80},
            {"name": "B", "score": "absent"},
            {"name": "C", "score": 140},
            {"name": "D"},
            {"name": "E", "score": "60"},
        ]}
        with self.assertLogs("datatasks.scores", level="WARNING"):
            students = ScoreFetcher(FakeClient(payload), "x").fetch()
        self.assertEqual([s.name for s in students], ["A", "E"])

    def test_summary(self):
        analyzer = ScoreAnalyzer([Student("A", 90), Student("B", 70), Student("C", 50)])
        summary = analyzer.summary()
        self.assertEqual(summary["average"], 70)
        self.assertEqual(summary["highest"], 90)
        self.assertEqual(summary["above_average"], 2)

    def test_empty_scores_raise(self):
        with self.assertRaises(ValueError):
            ScoreAnalyzer([])

    def test_chart_is_written(self):
        analyzer = ScoreAnalyzer([Student("A", 90), Student("B", 40)])
        with tempfile.TemporaryDirectory() as tmp:
            path = ScoreChart(analyzer).save(Path(tmp) / "chart.png")
            self.assertGreater(path.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
