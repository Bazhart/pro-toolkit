"""Users from a CSV export: data/users.csv

Columns: id   (required)
         email, name, account, role, version, active (yes/no), created (date)   (optional)
"""

from __future__ import annotations

from common import parse_date, truthy

from ._csv import load
from .base import DirectorySource, User


class CsvDirectorySource(DirectorySource):
    FILE = "users.csv"

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def get_users(self):
        # The directory is optional: without it, users come from the usage events only.
        for row in load(self.cfg, self.FILE, {"id"}, optional_file=True):
            if not row["id"]:
                continue
            active = truthy(row["active"]) if row.get("active", "") else True
            created = parse_date(row["created"]) if row.get("created") else None
            yield User(row["id"], row.get("email", ""), row.get("name", ""), row.get("account", ""),
                       row.get("role", ""), row.get("version", ""), active, created)
