"""Make a fake but realistic data set, to try the toolkit without any real data.

    python demo/make_demo_data.py                 # writes demo/data/*.csv, "today" = today
    python demo/make_demo_data.py --as-of 2026-12-14

Everything here is invented: 8 fictional accounts, about 50 fictional users,
16 closed weeks of usage plus the week in progress, a few feedback rows.
Emails use the reserved ".example" domain, so nothing can ever be sent to them.

Each user follows a "persona" (champion, at risk, dormant...) so that every
category of health.py shows up in the dashboard.
"""

from __future__ import annotations

import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEEKS = 16  # closed weeks of history

ACCOUNTS = [
    # id, name, owner, status, paying, plan, mrr, contract_value, personas
    ("acc-01", "Bluefield Partners", "Sam Rivera", "customer", "yes", "Pro", 2400, 28800,
     ["champion", "champion", "core", "core", "growing", "new", "light"]),
    ("acc-02", "Cedar Labs", "Sam Rivera", "customer", "yes", "Starter", 900, 10800,
     ["core", "core", "at_risk", "short_gap", "light", "never"]),
    ("acc-03", "Harbor & Pine", "Jo Kim", "customer", "yes", "Pro", 1800, 21600,
     ["at_risk", "at_risk", "at_risk", "dormant", "trial", "declining"]),
    ("acc-04", "Juniper Health Group", "Jo Kim", "customer", "yes", "Enterprise", 5200, 62400,
     ["champion", "core", "core", "declining", "at_risk", "light", "new"]),
    ("acc-05", "Maple Street Studio", "Sam Rivera", "trial", "no", "Trial", 0, 0,
     ["dormant", "dormant", "trial", "never", "light"]),
    ("acc-06", "Orchid Logistics", "Jo Kim", "customer", "yes", "Pro", 2100, 25200,
     ["growing", "core", "core", "champion", "short_gap", "at_risk"]),
    ("acc-07", "Quartz Analytics", "Sam Rivera", "customer", "yes", "Starter", 750, 9000,
     ["core", "light", "trial", "at_risk", "declining", "never"]),
    ("acc-08", "Silverline Co", "Jo Kim", "customer", "yes", "Pro", 2600, 31200,
     ["champion", "core", "growing", "core", "dormant", "at_risk", "light"]),
    # Your own team: listed in [accounts] exclude, so it never shows up anywhere.
    ("internal", "Internal team", "", "internal", "no", "", 0, 0, ["champion", "core"]),
]

FIRST = ["Avery", "Blake", "Casey", "Dana", "Eli", "Frankie", "Gray", "Harper", "Indy", "Jules", "Kai", "Lane",
         "Morgan", "Noor", "Oakley", "Parker", "Quinn", "Reese", "Sky", "Tatum", "Uma", "Vic", "Wren", "Yael", "Zion"]
LAST = ["Stone", "Rowe", "Vale", "Holt", "Lark", "Moss", "Pike", "Reed", "Shaw", "Tate", "Wells", "Young", "Frost",
        "Brook", "Cole", "Drake", "Ellis", "Ford", "Gale", "Hale"]
ROLES = ["Manager", "Analyst", "Specialist", "Lead", "Coordinator"]

COMMENTS = {
    1: ["The export keeps failing on large files.", "Could not log in twice this week, lost an hour."],
    2: ["The new layout is confusing, I cannot find the history.", "Too many clicks to finish one task."],
    3: ["Works, but slower than the old version.", "Fine overall, the search could be better."],
    4: ["Good, saves me time every morning.", "Nice update, the summary view helps."],
    5: ["Great tool, the whole team uses it now.", "Exactly what we needed, thanks!"],
}


def weekly_count(persona: str, week: int, rng: random.Random, quiet: int) -> int:
    """How many core actions a persona does in week `week` (0 = oldest, WEEKS = week in progress)."""
    r = lambda a, b: rng.randint(a, b)  # noqa: E731
    last = WEEKS - 1
    if persona == "champion":
        return r(48, 70)
    if persona == "core":
        return r(22, 36)
    if persona == "light":
        return r(2, 12) if rng.random() < 0.8 else 0 if week < last else r(2, 8)
    if persona == "growing":
        return r(10, 16) if week < WEEKS - 4 else r(30, 42)
    if persona == "declining":
        return r(36, 46) if week < WEEKS - 4 else r(8, 14)
    if persona == "at_risk":   # stopped `quiet` weeks ago (3 to 5)
        return r(24, 38) if week < WEEKS - quiet else 0
    if persona == "short_gap":  # 2 quiet weeks: a holiday
        return r(22, 30) if week < WEEKS - 2 or week == WEEKS else 0
    if persona == "dormant":   # stopped long ago
        return r(20, 34) if week < 7 else 0
    if persona == "trial":     # tried it in weeks 3-4, then nothing
        return r(20, 28) if week in (3, 4) else 0
    return 0                   # "never" and "new" are handled by their start week


def write_demo_data(folder: Path | None = None, as_of: date | None = None, seed: int = 7) -> dict[str, Path]:
    folder = Path(folder or HERE / "data")
    folder.mkdir(parents=True, exist_ok=True)
    today = as_of or date.today()
    this_monday = today - timedelta(days=today.weekday())
    first_monday = this_monday - timedelta(weeks=WEEKS)
    rng = random.Random(seed)

    accounts, users, events = [], [], []
    names = iter(f"{f} {l}" for l in LAST for f in FIRST)
    n = 0
    for acc_id, acc_name, owner, status, paying, plan, mrr, contract, personas in ACCOUNTS:
        accounts.append({"id": acc_id, "name": acc_name, "owner": owner, "status": status, "paying": paying,
                         "plan": plan, "mrr": mrr, "contract_value": contract})
        domain = acc_name.lower().replace(" & ", "-").replace(" ", "-") + ".example"
        for persona in personas:
            n += 1
            name = next(names)
            user_id = f"u{n:03d}"
            email = name.lower().replace(" ", ".") + "@" + domain
            start = WEEKS - 1 if persona == "new" else (3 if persona == "trial" else (6 if persona == "never" else 0))
            created = first_monday + timedelta(weeks=start)
            version = rng.choice(["3.2", "3.3", "3.3"])
            users.append({"id": user_id, "email": email, "name": name, "account": acc_id, "role": rng.choice(ROLES),
                          "version": version, "active": "yes", "created": created.isoformat()})
            quiet = rng.choice([3, 4, 5])
            for week in range(start, WEEKS + 1):  # WEEKS = the week in progress (NOT closed)
                count = rng.randint(25, 40) if persona == "new" else weekly_count(persona, week, rng, quiet)
                monday = first_monday + timedelta(weeks=week)
                days = [monday + timedelta(days=d) for d in range(5) if monday + timedelta(days=d) < today]
                for i, day in enumerate(days):
                    share = count // len(days) + (1 if i < count % len(days) else 0)
                    if share:
                        events.append({"date": day.isoformat(), "account": acc_id, "user_id": user_id,
                                       "user_name": name, "email": email, "count": share, "version": version})

    # One person whose seat was removed: their old usage must not be scored.
    users[1]["active"] = "no"
    # An at-risk person who came back only THIS week (not closed yet): still At Risk until Monday.
    comeback = next(u for u in users if u["account"] == "acc-03")
    for d in range(min(today.weekday(), 5)):
        day = this_monday + timedelta(days=d)
        events.append({"date": day.isoformat(), "account": "acc-03", "user_id": comeback["id"],
                       "user_name": comeback["name"], "email": comeback["email"], "count": 9, "version": "3.3"})

    feedback = []
    raters = [u for u in users if u["account"] != "internal"]
    for i in range(16):
        u = rng.choice(raters)
        rating = rng.choice([1, 2, 2, 3, 3, 4, 4, 5, 5, 5])
        day = this_monday - timedelta(days=rng.randint(1, 7 * 6))
        feedback.append({"id": f"fb-{i + 1:03d}", "date": day.isoformat(), "user_id": u["id"], "account": u["account"],
                         "rating": rating, "comment": rng.choice(COMMENTS[rating]),
                         "transcript": "Fictional call notes." if rating <= 2 else "", "output": ""})

    excluded = next(u for u in users if u["account"] == "acc-03" and u["id"] != comeback["id"])
    exclusions = [{"email": excluded["email"], "user_id": "", "account": "", "note": "asked not to be contacted (demo)"}]

    files = {}
    for name, rows in (("accounts", accounts), ("users", users), ("events", events), ("feedback", feedback),
                       ("exclusions", exclusions)):
        path = folder / f"{name}.csv"
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        files[name] = path
    return files


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Write fictional demo CSVs.")
    parser.add_argument("--out", help="folder (default: demo/data)")
    parser.add_argument("--as-of", help="pretend today is this date (YYYY-MM-DD)")
    args = parser.parse_args(argv)
    files = write_demo_data(Path(args.out) if args.out else None,
                            date.fromisoformat(args.as_of) if args.as_of else None)
    print("Demo data written:", ", ".join(str(p) for p in files.values()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
