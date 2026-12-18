"""Small helpers shared by every script: settings, weeks, files, logging.

Nothing clever lives here. If you want to know how a rule works, read
health.py or outreach.py instead.
"""

from __future__ import annotations

import csv
import logging
import os
import sqlite3
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Iterable

try:  # Python 3.11+ has a TOML reader built in; 3.10 needs the small "tomli" package.
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore

# The folder that holds this file. Every relative path in the config starts here.
ROOT = Path(__file__).resolve().parent
EXAMPLE_CONFIG = ROOT / "config.example.toml"
DEFAULT_CONFIG = ROOT / "config.toml"

# Print accents and symbols safely on old Windows consoles.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except (AttributeError, ValueError):
        pass


# --------------------------------------------------------------------------- settings

def _merge(base: dict, override: dict, where: str = "") -> dict:
    """Put the user's values on top of the defaults. A typo in a key is an error,
    so a misspelled setting never silently falls back to the default."""
    merged = dict(base)
    for key, value in override.items():
        here = f"{where}.{key}" if where else key
        free_form = where.startswith("adapters")  # adapter sections may hold any keys
        if key not in base and not free_form:
            raise ValueError(f"Unknown setting '{here}' in your config file (check the spelling)")
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merged[key] = _merge(base[key], value, here)
        else:
            merged[key] = value
    return merged


def load_config(path: str | Path | None = None, overrides: dict | None = None) -> dict:
    """Read config.example.toml as the defaults, then your config.toml on top,
    then `overrides` (used by --demo and by the tests)."""
    with open(EXAMPLE_CONFIG, "rb") as handle:
        cfg = tomllib.load(handle)
    chosen = Path(path) if path else (DEFAULT_CONFIG if DEFAULT_CONFIG.exists() else None)
    if chosen is not None:
        with open(chosen, "rb") as handle:
            cfg = _merge(cfg, tomllib.load(handle))
    if overrides:
        cfg = _merge(cfg, overrides)
    _validate(cfg)
    return cfg


def _validate(cfg: dict) -> None:
    m = cfg["metrics"]
    for key in ("active_week_threshold", "at_risk_quiet_weeks", "dormant_weeks", "trailing_weeks", "prior_weeks"):
        if m[key] < 1:
            raise ValueError(f"[metrics] {key} must be 1 or more")
    if m["dormant_weeks"] < m["at_risk_quiet_weeks"]:
        raise ValueError("[metrics] dormant_weeks must be >= at_risk_quiet_weeks")
    o = cfg["outreach"]
    if o["max_outreach_per_week"] < 1 or o["max_per_account"] < 1:
        raise ValueError("[outreach] max_outreach_per_week and max_per_account must be 1 or more")


def path_of(cfg: dict, key: str) -> Path:
    """A folder from [paths], made absolute and created if missing."""
    folder = Path(cfg["paths"][key])
    if not folder.is_absolute():
        folder = ROOT / folder
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def resolve(relative: str | Path) -> Path:
    path = Path(relative)
    return path if path.is_absolute() else ROOT / path


def warehouse_path(cfg: dict) -> Path:
    return path_of(cfg, "output_dir") / "warehouse.sqlite"


def connect(cfg: dict) -> sqlite3.Connection:
    path = warehouse_path(cfg)
    if not path.exists():
        raise FileNotFoundError(f"{path} does not exist yet. Run: python warehouse.py")
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    return con


# --------------------------------------------------------------------------- weeks
# Weeks run Monday -> Sunday. Only CLOSED weeks count: a week is closed once its
# Sunday is over. On a Monday morning, the week that just started is NOT closed,
# otherwise everyone would look "quiet" for that week.

def week_start(day: date) -> date:
    """Monday of the week that contains `day`."""
    return day - timedelta(days=day.weekday())


def last_closed_week(today: date) -> date:
    """Monday of the most recent week that is completely over on `today`."""
    return week_start(today) - timedelta(weeks=1)


def week_range(first: date, last: date) -> list[date]:
    weeks, current = [], week_start(first)
    while current <= last:
        weeks.append(current)
        current += timedelta(weeks=1)
    return weeks


def parse_date(text: str) -> date:
    """Accept 2026-12-01, or a timestamp that starts with it (2026-12-01T09:30:00)."""
    text = (text or "").strip()
    if not text:
        raise ValueError("empty date")
    return date.fromisoformat(text[:10])


def as_of_date(text: str | None) -> date:
    return parse_date(text) if text else date.today()


# --------------------------------------------------------------------------- files

def read_csv(path: Path) -> list[dict[str, str]]:
    """Read a CSV into a list of dicts. Column names are lower-cased and trimmed,
    so 'User ID ' and 'user_id' are not the same, but 'Email' and 'email' are."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for row in reader:
            rows.append({(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if k})
        return rows


def write_csv(path: Path, rows: Iterable[dict[str, Any]], fields: list[str] | None = None) -> Path:
    """Write rows to a CSV. Written to a temporary file first, so a crash never
    leaves half a file behind."""
    rows = list(rows)
    if fields is None:
        fields = list(rows[0].keys()) if rows else []
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with open(temporary, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)
    return path


def truthy(value: Any) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y", "oui", "x", "active", "paying"}


# --------------------------------------------------------------------------- logging

def get_logger(cfg: dict | None = None, name: str = "toolkit") -> logging.Logger:
    """Log to the console, and to logs/run_<date>.log when a config is given."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S")
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    logger.addHandler(console)
    if cfg is not None:
        log_file = path_of(cfg, "logs_dir") / f"run_{datetime.now():%Y-%m-%d_%H%M%S}.log"
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(fmt)
        logger.addHandler(file_handler)
    return logger


def close_logger(name: str = "toolkit") -> None:
    """Release the log file (needed on Windows before the folder can be deleted)."""
    logger = logging.getLogger(name)
    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)
