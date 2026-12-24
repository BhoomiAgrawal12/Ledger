import logging
from statistics import mean

import matplotlib

matplotlib.use("Agg")  # render to file, no display needed
import matplotlib.pyplot as plt

from .models import Student

log = logging.getLogger(__name__)


class ScoreFetcher:
    """Loads student scores from the API. Skips entries without a valid score."""

    def __init__(self, client, source, max_score=100):
        self.client = client
        self.source = source
        self.max_score = max_score

    def fetch(self):
        data = self.client.get_json(self.source)
        items = data.get("students", []) if isinstance(data, dict) else data
        students = [s for s in map(self._parse, items) if s]
        log.info("loaded %d of %d students", len(students), len(items))
        return students

    def _parse(self, item):
        try:
            score = float(item["score"])
        except (KeyError, TypeError, ValueError):
            log.warning("skipping %s: score is %r", item.get("name"), item.get("score"))
            return None
        if not 0 <= score <= self.max_score:
            log.warning("skipping %s: score %s out of range", item.get("name"), score)
            return None
        return Student(name=item.get("name", "?"), score=score)


class ScoreAnalyzer:
    def __init__(self, students):
        if not students:
            raise ValueError("no valid scores to analyse")
        self.students = students

    @property
    def average(self):
        return round(mean(s.score for s in self.students), 2)

    def summary(self):
        scores = [s.score for s in self.students]
        return {
            "students": len(scores),
            "average": self.average,
            "highest": max(scores),
            "lowest": min(scores),
            "above_average": sum(s >= self.average for s in scores),
        }


class ScoreChart:
    """Bar chart of each student's score with the class average marked."""

    above, below, line = "#2a9d8f", "#e76f51", "#264653"

    def __init__(self, analyzer, title="Student test scores"):
        self.analyzer = analyzer
        self.title = title

    def save(self, path):
        students = sorted(self.analyzer.students, key=lambda s: s.score, reverse=True)
        avg = self.analyzer.average
        colors = [self.above if s.score >= avg else self.below for s in students]

        fig, ax = plt.subplots(figsize=(10, 5))
        bars = ax.bar([s.name for s in students], [s.score for s in students], color=colors)
        ax.bar_label(bars, fmt="%.0f", padding=2)
        ax.axhline(avg, color=self.line, linestyle="--", label=f"Average = {avg}")

        ax.set_title(self.title)
        ax.set_ylabel("Score")
        ax.set_ylim(0, 105)
        ax.legend(loc="upper right")
        ax.spines[["top", "right"]].set_visible(False)
        plt.xticks(rotation=30, ha="right")

        fig.tight_layout()
        fig.savefig(path, dpi=120)
        plt.close(fig)
        return path
