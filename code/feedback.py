"""Step 3: how often are users unhappy, per account and per week, and what needs a look.

    python feedback.py

Writes:
    output/feedback_rates.csv   per account per closed week: usage, number of ratings,
                                how many 1 star, 2 stars or less, 3 stars or less,
                                and the same counts per 100 core actions (see [feedback] per_actions)
    state/feedback_triage.csv   every low rating (<= triage_max_rating) with a status column.
                                Edit status / owner / note by hand (Excel is fine): your edits are
                                kept on the next run, new feedback is added as "new".

Why "per usage": 3 bad ratings from an account doing 5,000 actions a week is not the
same signal as 3 bad ratings from an account doing 50.
"""

from __future__ import annotations

import argparse
from collections import defaultdict

from common import connect, get_logger, load_config, path_of, read_csv, write_csv

TRIAGE_FIELDS = ["id", "date", "account", "user_id", "rating", "comment", "status", "owner", "note"]
STATUSES = "new / looking / fixed / wont_fix / replied"


def rates(con, cfg: dict) -> list[dict]:
    per = cfg["feedback"]["per_actions"]
    latest = dict(con.execute("SELECT key, value FROM meta").fetchall())["latest_closed_week"]
    names = {r["id"]: r["name"] for r in con.execute("SELECT id, name FROM accounts")}
    usage = {(r["account"], r["week"]): r["n"] for r in con.execute(
        "SELECT account, week, SUM(actions) AS n FROM weekly_user_stats GROUP BY account, week")}
    buckets: dict[tuple[str, str], dict] = defaultdict(lambda: {"n": 0, "r1": 0, "le2": 0, "le3": 0, "sum": 0})
    for row in con.execute("SELECT account, week, rating FROM feedback WHERE rating IS NOT NULL AND week <= ?", (latest,)):
        b = buckets[(row["account"], row["week"])]
        b["n"] += 1
        b["sum"] += row["rating"]
        b["r1"] += row["rating"] <= 1
        b["le2"] += row["rating"] <= 2
        b["le3"] += row["rating"] <= 3
    rows = []
    for (account, week), b in sorted(buckets.items(), key=lambda kv: (kv[0][1], kv[0][0]), reverse=True):
        actions = usage.get((account, week), 0)

        def rate(k: str):
            return round(per * b[k] / actions, 2) if actions else ""

        rows.append({
            "week": week, "account_id": account, "account": names.get(account, account), "actions": actions,
            "ratings": b["n"], "avg_rating": round(b["sum"] / b["n"], 2),
            "stars_1": b["r1"], "stars_le2": b["le2"], "stars_le3": b["le3"],
            f"stars_1_per_{per}": rate("r1"), f"stars_le2_per_{per}": rate("le2"), f"stars_le3_per_{per}": rate("le3"),
        })
    return rows


def triage(con, cfg: dict) -> tuple[list[dict], int]:
    """Merge new low ratings into the triage file, keeping your manual edits."""
    path = path_of(cfg, "state_dir") / "feedback_triage.csv"
    existing = {r["id"]: r for r in read_csv(path)} if path.exists() else {}
    names = {r["id"]: r["name"] for r in con.execute("SELECT id, name FROM accounts")}
    added = 0
    for row in con.execute("SELECT * FROM feedback WHERE rating IS NOT NULL AND rating <= ? ORDER BY date",
                           (cfg["feedback"]["triage_max_rating"],)):
        if row["id"] in existing:
            continue
        existing[row["id"]] = {"id": row["id"], "date": row["date"], "account": names.get(row["account"], row["account"]),
                               "user_id": row["user_id"], "rating": row["rating"], "comment": row["comment"],
                               "status": "new", "owner": "", "note": ""}
        added += 1
    # Newest first, then the still-"new" ones on top (Python's sort keeps the date order).
    rows = sorted(existing.values(), key=lambda r: r["date"], reverse=True)
    rows.sort(key=lambda r: r["status"] != "new")
    write_csv(path, rows, TRIAGE_FIELDS)
    return rows, added


def run(cfg: dict, log=None) -> dict:
    log = log or get_logger()
    con = connect(cfg)
    try:
        rate_rows = rates(con, cfg)
        triage_rows, added = triage(con, cfg)
        for name, rows in (("feedback_rates", rate_rows), ("feedback_triage", triage_rows)):
            con.execute(f"DROP TABLE IF EXISTS {name}")
            cols = list(rows[0]) if rows else ["empty"]
            con.execute(f"CREATE TABLE {name} ({', '.join(c + ' TEXT' for c in cols)})")
            con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(cols))})",
                            [[r.get(c, "") for c in cols] for r in rows])
        con.commit()
    finally:
        con.close()
    write_csv(path_of(cfg, "output_dir") / "feedback_rates.csv", rate_rows)
    open_items = sum(1 for r in triage_rows if r["status"] == "new")
    log.info("Feedback: %d account-weeks with ratings, triage %d rows (%d new this run, %d still 'new'). Statuses: %s",
             len(rate_rows), len(triage_rows), added, open_items, STATUSES)
    return {"rates": rate_rows, "triage": triage_rows}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Low-rating rates per account per week, and the triage list.")
    parser.add_argument("--config")
    args = parser.parse_args(argv)
    run(load_config(args.config))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
