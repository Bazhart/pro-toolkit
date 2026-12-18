"""Step 1: gather everything into ONE SQLite file (output/warehouse.sqlite).

    python warehouse.py                 # uses config.toml (or config.example.toml)
    python warehouse.py --as-of 2026-12-14

It asks each adapter for its data (CSV by default) and writes tidy tables:

    meta               as_of date, last closed week, company name
    accounts           one row per customer account (+ any extra CRM column)
    users              one row per user (directory + anyone seen in the usage)
    events             every usage row, with its week and whether that week is closed
    weekly_user_stats  core actions per user per CLOSED week (only weeks with actions)
    feedback           ratings and comments (no transcript)
    feedback_text      transcripts and outputs, kept apart because they may be sensitive

Also three read-only views with the names the skills and playbooks use:
    usage_user_week (user, account, week, count, active)  = weekly_user_stats
    dim_user  = users        dim_account = accounts

The file is rebuilt from scratch on every run, so running it twice is harmless.
You can open it with any SQLite viewer (e.g. "DB Browser for SQLite") to check numbers.
"""

from __future__ import annotations

import argparse
import os
import re
import sqlite3
from collections import defaultdict
from datetime import date, datetime

from adapters import get_adapter
from common import as_of_date, get_logger, last_closed_week, load_config, warehouse_path, week_start


def _column(name: str) -> str:
    """A safe SQL column name from any CRM column name ('Contract Value' -> contract_value)."""
    clean = re.sub(r"[^a-z0-9_]", "_", name.strip().lower()).strip("_") or "col"
    return clean if not clean[0].isdigit() else f"c_{clean}"


def build(cfg: dict, as_of: date | None = None, log=None) -> dict:
    """Read every adapter and write the warehouse. Returns a few counts for the log."""
    log = log or get_logger()
    today = as_of or date.today()
    latest = last_closed_week(today)
    excluded = {name.lower() for name in cfg["accounts"]["exclude"]}

    all_accounts = list(get_adapter("crm", cfg).get_accounts())
    # Excluding an account by its name also excludes its id (and the other way round).
    excluded |= {a.id.lower() for a in all_accounts if a.name.lower() in excluded}
    accounts = [a for a in all_accounts if a.id.lower() not in excluded]
    directory = [u for u in get_adapter("directory", cfg).get_users() if u.account.lower() not in excluded]
    events = [e for e in get_adapter("usage", cfg).get_events() if e.account.lower() not in excluded]
    feedback = [f for f in get_adapter("feedback", cfg).get_feedback() if f.account.lower() not in excluded]

    target = warehouse_path(cfg)
    temporary = target.with_suffix(".tmp")
    temporary.unlink(missing_ok=True)
    con = sqlite3.connect(temporary)
    try:
        _write(con, cfg, today, latest, accounts, directory, events, feedback)
        con.commit()
    finally:
        con.close()
    os.replace(temporary, target)

    closed = sum(1 for e in events if week_start(e.date) <= latest)
    log.info("Warehouse: %d accounts, %d directory users, %d usage rows (%d in closed weeks), %d feedback -> %s",
             len(accounts), len(directory), len(events), closed, len(feedback), target)
    return {"accounts": len(accounts), "users": len(directory), "events": len(events), "feedback": len(feedback),
            "latest_closed_week": latest.isoformat(), "path": str(target)}


def _write(con, cfg, today, latest, accounts, directory, events, feedback) -> None:
    threshold = cfg["metrics"]["active_week_threshold"]
    con.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
    con.executemany("INSERT INTO meta VALUES (?, ?)", [
        ("as_of", today.isoformat()),
        ("latest_closed_week", latest.isoformat()),
        ("built_at", datetime.now().isoformat(timespec="seconds")),
        ("company", cfg["company"]["name"]),
        ("core_action", cfg["company"]["core_action"]),
    ])

    # accounts: fixed columns + one column per extra CRM field
    extra_cols = sorted({_column(k) for a in accounts for k in a.extra})
    extra_cols = [c for c in extra_cols if c not in {"id", "name", "owner", "status", "paying"}]
    cols_sql = "".join(f", {c} TEXT" for c in extra_cols)
    con.execute(f"CREATE TABLE accounts (id TEXT PRIMARY KEY, name TEXT, owner TEXT, status TEXT, paying INTEGER{cols_sql})")
    for a in accounts:
        extras = {_column(k): v for k, v in a.extra.items()}
        values = [a.id, a.name, a.owner, a.status, int(a.paying)] + [extras.get(c, "") for c in extra_cols]
        con.execute(f"INSERT OR REPLACE INTO accounts VALUES ({','.join('?' * len(values))})", values)
    known_accounts = {a.id for a in accounts}

    # events (all of them, flagged closed or not) and weekly stats (closed weeks only)
    con.execute("CREATE TABLE events (date TEXT, week TEXT, closed INTEGER, account TEXT, user_id TEXT, "
                "user_name TEXT, email TEXT, count INTEGER, version TEXT)")
    weekly: dict[tuple[str, str], int] = defaultdict(int)
    seen: dict[str, dict] = {}
    for e in sorted(events, key=lambda e: e.date):
        week = week_start(e.date)
        closed = week <= latest
        con.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?)",
                    (e.date.isoformat(), week.isoformat(), int(closed), e.account, e.user_id,
                     e.user_name, e.email, e.count, e.version))
        info = seen.setdefault(e.user_id, {"first": e.date, "last": e.date})
        info.update(last=e.date, account=e.account, name=e.user_name or info.get("name", ""),
                    email=e.email or info.get("email", ""), version=e.version or info.get("version", ""))
        if closed:
            weekly[(e.user_id, week.isoformat())] += e.count

    # users: the directory first, then anyone who only shows up in the usage
    con.execute("CREATE TABLE users (id TEXT PRIMARY KEY, email TEXT, name TEXT, account TEXT, role TEXT, "
                "version TEXT, active INTEGER, created TEXT, first_seen TEXT, last_seen TEXT, in_directory INTEGER)")
    account_of: dict[str, str] = {}
    for u in directory:
        s = seen.get(u.id, {})
        account = u.account or s.get("account", "")
        account_of[u.id] = account
        con.execute("INSERT OR REPLACE INTO users VALUES (?,?,?,?,?,?,?,?,?,?,1)", (
            u.id, u.email or s.get("email", ""), u.name or s.get("name", ""), account, u.role,
            u.version or s.get("version", ""), int(u.active), u.created.isoformat() if u.created else "",
            s["first"].isoformat() if s else "", s["last"].isoformat() if s else ""))
    for user_id, s in seen.items():
        if user_id in account_of:
            continue
        account_of[user_id] = s["account"]
        con.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?,?,?,?,0)", (
            user_id, s.get("email", ""), s.get("name", ""), s["account"], "", s.get("version", ""), 1, "",
            s["first"].isoformat(), s["last"].isoformat()))

    # accounts seen in the usage but missing from the CRM still get a row
    for account in sorted(set(account_of.values()) - known_accounts - {""}):
        con.execute("INSERT INTO accounts (id, name, owner, status, paying) VALUES (?,?,?,?,0)",
                    (account, account, "", "not in CRM"))

    con.execute("CREATE TABLE weekly_user_stats (week TEXT, user_id TEXT, account TEXT, actions INTEGER, "
                "active INTEGER, PRIMARY KEY (week, user_id))")
    con.executemany("INSERT INTO weekly_user_stats VALUES (?,?,?,?,?)", [
        (week, user_id, account_of.get(user_id, ""), n, int(n >= threshold))
        for (user_id, week), n in sorted(weekly.items(), key=lambda kv: (kv[0][1], kv[0][0]))])

    con.execute("CREATE TABLE feedback (id TEXT PRIMARY KEY, date TEXT, week TEXT, user_id TEXT, account TEXT, "
                "rating INTEGER, comment TEXT)")
    con.execute("CREATE TABLE feedback_text (id TEXT PRIMARY KEY, transcript TEXT, output TEXT)")
    for f in feedback:
        account = f.account or account_of.get(f.user_id, "")
        con.execute("INSERT OR REPLACE INTO feedback VALUES (?,?,?,?,?,?,?)", (
            f.id, f.date.isoformat(), week_start(f.date).isoformat(), f.user_id, account, f.rating, f.comment))
        if f.transcript or f.output:
            con.execute("INSERT OR REPLACE INTO feedback_text VALUES (?,?,?)", (f.id, f.transcript, f.output))

    # Friendly names used in the skills and playbooks.
    con.execute("CREATE VIEW usage_user_week AS SELECT user_id AS user, account, week, actions AS count, active "
                "FROM weekly_user_stats")
    con.execute("CREATE VIEW dim_user AS SELECT * FROM users")
    con.execute("CREATE VIEW dim_account AS SELECT * FROM accounts")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build output/warehouse.sqlite from your data sources.")
    parser.add_argument("--config", help="config file (default: config.toml, else config.example.toml)")
    parser.add_argument("--as-of", help="pretend today is this date (YYYY-MM-DD)")
    parser.add_argument("--pull", action="store_true",
                        help="accepted for the skills; every run already pulls from the adapters in [adapters]")
    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    build(cfg, as_of_date(args.as_of))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
