"""Usage from a CSV export: data/events.csv

Columns: date, account, user_id   (required)
         user_name, email, count, version   (optional; count defaults to 1)
One row per action, or one row per user per day with a count. Both work.
"""

from __future__ import annotations

from common import parse_date

from ._csv import load, to_int
from .base import Event, UsageSource


class CsvUsageSource(UsageSource):
    FILE = "events.csv"

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def get_events(self):
        for line, row in enumerate(load(self.cfg, self.FILE, {"date", "account", "user_id"}), start=2):
            if not row["user_id"]:
                continue
            try:
                day = parse_date(row["date"])
                count = to_int(row.get("count", ""), 1)
            except ValueError as exc:
                raise ValueError(f"{self.FILE} line {line}: {exc}") from exc
            yield Event(day, row["account"], row["user_id"], row.get("user_name", ""),
                        row.get("email", ""), count or 0, row.get("version", ""))
