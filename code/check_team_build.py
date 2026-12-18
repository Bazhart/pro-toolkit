"""Safety net: refuse to share a team dashboard that still carries money or private columns.

    python check_team_build.py                         # checks output/dashboard-team.html
    python check_team_build.py path/to/some-page.html

Exit code 0 = clean, safe to share.  Exit code 1 = a leak was found: DO NOT share.

Checks:
  1. the page says it is the team build;
  2. no sensitive column name (config [team_build] sensitive_columns) appears as a
     data field or a table header;
  3. no money pattern (config [team_build] currency_patterns: euro sign, "$ 12",
     "1,200 EUR", MRR...) appears anywhere in the page.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from common import load_config, path_of


def find_leaks(html: str, cfg: dict) -> list[str]:
    problems = []
    if not re.search(r'"team"\s*:\s*true', html):
        problems.append('the page is not marked as the team build ("team": true missing)')
    for column in cfg["team_build"]["sensitive_columns"]:
        name = re.escape(column)
        variants = {name, name.replace("_", "[ _]")}
        for v in variants:
            hit = re.search(rf'"{v}"\s*:|<th[^>]*>\s*{v}\s*<', html, re.IGNORECASE)
            if hit:
                problems.append(f"sensitive column '{column}' found: {html[max(0, hit.start() - 30):hit.end() + 30]!r}")
                break
    for pattern in cfg["team_build"]["currency_patterns"]:
        hit = re.search(pattern, html)
        if hit:
            problems.append(f"money pattern {pattern!r} found: {html[max(0, hit.start() - 30):hit.end() + 30]!r}")
    return problems


def check(path: Path, cfg: dict) -> int:
    if not path.exists():
        print(f"NOT FOUND: {path}. Build it first: python dashboard.py --team")
        return 1
    problems = find_leaks(path.read_text(encoding="utf-8"), cfg)
    if problems:
        print(f"LEAK FOUND in {path.name} - do not share it:")
        for p in problems:
            print("  -", p)
        return 1
    print(f"CLEAN: {path.name} has no sensitive column and no money pattern. Safe to share.")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Fail (exit 1) if the team dashboard leaks money or private columns.")
    parser.add_argument("path", nargs="?", help="HTML file (default: output/dashboard-team.html)")
    parser.add_argument("--config")
    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    path = Path(args.path) if args.path else path_of(cfg, "output_dir") / "dashboard-team.html"
    return check(path, cfg)


if __name__ == "__main__":
    raise SystemExit(main())
