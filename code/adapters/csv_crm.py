"""Accounts from a CSV export: data/accounts.csv

Columns: id   (required)
         name, owner, status, paying (yes/no)   (optional)
Any other column (plan, region, mrr...) is kept as an extra. Money columns are
removed from the team dashboard by name: see [team_build] sensitive_columns.
"""

from __future__ import annotations

from common import truthy

from ._csv import load
from .base import Account, CrmSource

KNOWN = {"id", "name", "owner", "status", "paying"}


class CsvCrmSource(CrmSource):
    FILE = "accounts.csv"

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def get_accounts(self):
        for row in load(self.cfg, self.FILE, {"id"}, optional_file=True):
            if not row["id"]:
                continue
            extra = {k: v for k, v in row.items() if k not in KNOWN}
            yield Account(row["id"], row.get("name") or row["id"], row.get("owner", ""),
                          row.get("status", ""), truthy(row.get("paying", "")), extra)
