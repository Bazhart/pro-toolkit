"""Shared bits for the CSV adapters: find the file, check the columns, explain problems clearly."""

from __future__ import annotations

from pathlib import Path

from common import path_of, read_csv


def load(cfg: dict, filename: str, required: set[str], optional_file: bool = False) -> list[dict[str, str]]:
    path: Path = path_of(cfg, "data_dir") / filename
    if not path.exists():
        if optional_file:
            return []
        raise FileNotFoundError(f"Missing {path}. Export it from your tool, or run the demo: python run_weekly.py --demo")
    rows = read_csv(path)
    if rows:
        missing = required - set(rows[0])
        if missing:
            raise ValueError(f"{filename} is missing column(s): {', '.join(sorted(missing))}")
    return rows


def to_int(text: str, default: int | None = None) -> int | None:
    text = (text or "").strip()
    if not text:
        return default
    return int(float(text))
