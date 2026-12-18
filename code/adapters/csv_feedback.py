"""Feedback from a CSV export: data/feedback.csv

Columns: id, date   (required)
         user_id, account, rating, comment, transcript, output   (optional)
"""

from __future__ import annotations

from common import parse_date

from ._csv import load, to_int
from .base import Feedback, FeedbackSource


class CsvFeedbackSource(FeedbackSource):
    FILE = "feedback.csv"

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def get_feedback(self):
        for line, row in enumerate(load(self.cfg, self.FILE, {"id", "date"}, optional_file=True), start=2):
            if not row["id"]:
                continue
            try:
                rating = to_int(row.get("rating", ""))
                day = parse_date(row["date"])
            except ValueError as exc:
                raise ValueError(f"{self.FILE} line {line}: {exc}") from exc
            yield Feedback(row["id"], day, row.get("user_id", ""), row.get("account", ""), rating,
                           row.get("comment", ""), row.get("transcript", ""), row.get("output", ""))
