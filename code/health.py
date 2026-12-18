"""Step 2: give every user and every account a health category, with a reason in plain words.

    python health.py

Reads output/warehouse.sqlite, writes:
    output/health_users.csv      one row per user: category, reason, risk, change vs last week
    output/health_accounts.csv   one row per account: status, healthy users, trend
and the same two tables (health_users, health_accounts) inside the warehouse,
for the dashboard and the outreach step.

Why simple rules and not a machine-learning score: you must be able to explain
to a colleague why someone is on the list. Every category comes with a one-line
reason, and every number lives in the config ([metrics]).

Only CLOSED weeks are used (see common.last_closed_week): running this on a
Monday never counts the week that just started as a "quiet week".
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date

from common import connect, get_logger, load_config, parse_date, path_of, week_range, week_start, write_csv

# Categories, from healthiest to most worrying. Same names as the churn-radar project.
CHAMPION, GROWING, CORE = "Champion", "Growing", "Core Regular"
NEW, LIGHT, SHORT_GAP = "New / Onboarding", "Light User", "Short Gap"
DECLINING, NEVER, TRIAL = "Declining", "Never Activated", "Trial Only"
AT_RISK, DORMANT = "At Risk", "Dormant"

# 0 = healthy ... 5 = critical. Used to sort, and to say "Improved" or "Riskier".
RISK_LEVEL = {CHAMPION: 0, GROWING: 0, CORE: 0, NEW: 1, LIGHT: 2, SHORT_GAP: 2,
              DECLINING: 3, NEVER: 4, TRIAL: 4, AT_RISK: 4, DORMANT: 5}
HEALTHY = {CHAMPION, GROWING, CORE}

NEXT_STEP = {
    CHAMPION: "Ask for a testimonial, a referral or a beta test.",
    GROWING: "Send a tip to help them go further. Low touch.",
    CORE: "Healthy. A check-in once a quarter is enough.",
    NEW: "Check the first steps went well. Offer a short training.",
    LIGHT: "Ask whether the product covers their real workflow.",
    SHORT_GAP: "Nothing yet: probably a holiday. Becomes At Risk after more quiet weeks.",
    DECLINING: "Reach out before the drop gets bigger. Ask what changed.",
    NEVER: "Re-onboard: check access, training and fit.",
    TRIAL: "Treat as an onboarding gap, not a lost habit. Offer a fresh start.",
    AT_RISK: "Reach out this week to understand the stop.",
    DORMANT: "Win-back message, or tell the account owner. Free the seat if unused.",
}


@dataclass
class Verdict:
    category: str
    reason: str
    risk_level: int
    risk_score: int
    quiet_weeks: int
    recent_avg: float
    baseline_avg: float
    total_actions: int


def _n(value: float) -> str:
    """22.5 stays 22.5, 30.0 becomes 30."""
    return f"{round(value, 1):g}"


def assess(counts: list[int], cfg: dict) -> Verdict:
    """Judge ONE user from their weekly counts (closed weeks, oldest first, zeros included).

    The list starts at the user's first week (first action, or access date) and ends
    at the last closed week. Two ideas drive the rules:
      VOLUME  - a week is "active" only at or above the threshold, so a few stray
                clicks never count as healthy usage;
      SILENCE - weeks with zero actions in a row. Someone who still uses the product
                a little is "Light", not gone. Only real silence escalates.
    """
    m = cfg["metrics"]
    noun = cfg["company"]["core_action"]
    bar = m["active_week_threshold"]
    counts = counts or [0]

    quiet = 0
    for value in reversed(counts):
        if value:
            break
        quiet += 1
    trailing, prior = m["trailing_weeks"], m["prior_weeks"]
    recent = counts[-trailing:]
    before = counts[-(trailing + prior):-trailing] if len(counts) > trailing else []
    recent_avg = sum(recent) / len(recent)
    prior_avg = sum(before) / len(before) if before else 0.0
    full_prior = len(before) == prior
    # Long-run level measured BEFORE the current silence: "used to do 30/week"
    # must not be dragged down by the very weeks we worry about.
    history = counts[: len(counts) - quiet] or counts
    baseline_avg = sum(history[-m["baseline_weeks"]:]) / len(history[-m["baseline_weeks"]:])
    active_flags = [c >= bar for c in counts]
    active_recent = sum(1 for c in recent if c >= bar)
    total = sum(counts)
    tenure = len(counts)
    pace = f"{_n(recent_avg)} {noun}/week over the last {len(recent)} weeks"

    def verdict(category: str, reason: str) -> Verdict:
        level = RISK_LEVEL[category]
        score = level * 15 + min(quiet, 10) * 0.8
        if level >= 3:  # losing a heavy user hurts more than losing a light one
            score += min(baseline_avg, 2 * bar) / (2 * bar) * 17
        return Verdict(category, reason, level, int(min(round(score), 100)), quiet,
                       round(recent_avg, 1), round(baseline_avg, 1), total)

    # 1. Too early to judge.
    if tenure <= m["new_user_weeks"]:
        return verdict(NEW, f"First seen {tenure} week(s) ago, still onboarding.")
    # 2. Has access, never used it.
    if total == 0:
        return verdict(NEVER, f"Has had access for {tenure} weeks, no {noun} yet.")
    # 3. Used it last closed week: judge volume and trend.
    if quiet == 0:
        if recent_avg >= m["power_multiplier"] * bar and active_recent / len(recent) >= m["power_consistency"]:
            return verdict(CHAMPION, f"{pace}, active {active_recent} of {len(recent)} weeks.")
        if full_prior and prior_avg > 0 and recent_avg >= bar and recent_avg / prior_avg >= m["growth_ratio"]:
            return verdict(GROWING, f"{pace}, up {100 * (recent_avg / prior_avg - 1):.0f}% from {_n(prior_avg)} before.")
        if full_prior and prior_avg >= bar and recent_avg / prior_avg <= m["decline_ratio"]:
            return verdict(DECLINING, f"{pace}, down {100 * (1 - recent_avg / prior_avg):.0f}% from {_n(prior_avg)} before.")
        if active_recent >= min(2, len(recent)):
            return verdict(CORE, f"{pace}, steady.")
        return verdict(LIGHT, f"Still uses it, but below {bar} {noun} most weeks ({pace}).")
    # 4. Silent right now.
    used_to = f"used to do {_n(baseline_avg)}/week"
    if quiet < m["at_risk_quiet_weeks"]:
        return verdict(SHORT_GAP, f"{quiet} quiet week(s) ({used_to}). Probably a holiday: no action yet.")
    # Every active week happened during the first weeks (trial), then nothing.
    active_weeks = [i for i, flag in enumerate(active_flags) if flag]
    if not active_weeks or max(active_weeks) < m["trial_weeks"]:
        return verdict(TRIAL, f"Only {total} {noun} ever, all in the first weeks, then {quiet} quiet weeks.")
    if quiet >= m["dormant_weeks"]:
        return verdict(DORMANT, f"No activity for {quiet} weeks ({used_to}).")
    return verdict(AT_RISK, f"No activity for {quiet} weeks in a row ({used_to}).")


def change(before: Verdict | None, now: Verdict) -> str:
    """Week-over-week change: New (not there last week), Improved, Riskier or Same."""
    if before is None:
        return "New"
    if now.risk_level < before.risk_level:
        return "Improved"
    if now.risk_level > before.risk_level:
        return "Riskier"
    return "Same"


# --------------------------------------------------------------------------- reading the warehouse

def load_timelines(con, cfg: dict) -> dict[str, dict]:
    """Per active user: their info + weekly counts (closed weeks, zeros filled in)."""
    meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
    latest = parse_date(meta["latest_closed_week"])
    weekly: dict[str, dict[date, int]] = defaultdict(dict)
    for row in con.execute("SELECT user_id, week, actions FROM weekly_user_stats"):
        weekly[row["user_id"]][parse_date(row["week"])] = row["actions"]
    users = {}
    for row in con.execute("SELECT * FROM users WHERE active = 1"):
        weeks = weekly.get(row["id"], {})
        starts = list(weeks)
        if row["created"]:
            starts.append(week_start(parse_date(row["created"])))
        if not starts:
            continue  # only seen in the week in progress: judged next week
        first = min(starts)
        if first > latest:
            continue
        span = week_range(first, latest)
        users[row["id"]] = dict(row) | {"counts": [weeks.get(w, 0) for w in span]}
    return users


def score_users(con, cfg: dict) -> list[dict]:
    users = load_timelines(con, cfg)
    names = {r["id"]: r["name"] for r in con.execute("SELECT id, name FROM accounts")}
    rows = []
    for user_id, info in users.items():
        counts = info["counts"]
        now = assess(counts, cfg)
        # Same rules on the timeline as it was one week ago, for "Improved / Riskier".
        before = assess(counts[:-1], cfg) if len(counts) > 1 else None
        rows.append({
            "user_id": user_id, "name": info["name"], "email": info["email"], "account": info["account"],
            "account_name": names.get(info["account"]) or info["account"], "role": info["role"], "version": info["version"],
            "category": now.category, "reason": now.reason, "next_step": NEXT_STEP[now.category],
            "risk_level": now.risk_level, "risk_score": now.risk_score, "quiet_weeks": now.quiet_weeks,
            "recent_avg": now.recent_avg, "baseline_avg": now.baseline_avg, "total_actions": now.total_actions,
            "last_week_category": before.category if before else "", "change": change(before, now),
            "weeks": ";".join(str(c) for c in counts[-16:]),
        })
    rows.sort(key=lambda r: (-r["risk_score"], r["account"], r["name"] or r["user_id"]))
    return rows


def _account_status(users: list[dict], trend: float | None, cfg: dict, key: str = "category") -> str:
    rules = cfg["accounts"]
    n = len(users)
    if not n:
        return "watch"
    at_risk = sum(1 for u in users if RISK_LEVEL[u[key]] >= 4)
    healthy = sum(1 for u in users if u[key] in HEALTHY)
    if at_risk / n >= rules["critical_share"]:
        return "critical"
    if healthy / n >= rules["healthy_min_share"] and not (trend is not None and trend < -100 * rules["healthy_max_drop"]):
        return "healthy"
    return "watch"


def score_accounts(con, cfg: dict, user_rows: list[dict]) -> list[dict]:
    m = cfg["metrics"]
    meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
    latest = parse_date(meta["latest_closed_week"])
    first = con.execute("SELECT MIN(week) FROM weekly_user_stats").fetchone()[0]
    weeks = week_range(parse_date(first), latest) if first else [latest]
    index = {w.isoformat(): i for i, w in enumerate(weeks)}
    totals: dict[str, list[int]] = defaultdict(lambda: [0] * len(weeks))
    for row in con.execute("SELECT account, week, SUM(actions) AS n FROM weekly_user_stats GROUP BY account, week"):
        if row["week"] in index:
            totals[row["account"]][index[row["week"]]] = row["n"]

    by_account: dict[str, list[dict]] = defaultdict(list)
    for u in user_rows:
        by_account[u["account"]].append(u)
    order = {"critical": 0, "watch": 1, "healthy": 2}

    def trend_of(series: list[int]) -> float | None:
        r, p = m["trailing_weeks"], m["prior_weeks"]
        if len(series) < r + p:
            return None
        recent, before = sum(series[-r:]) / r, sum(series[-(r + p):-r]) / p
        return round(100 * (recent - before) / before, 1) if before else None

    rows = []
    for account in con.execute("SELECT * FROM accounts").fetchall():
        account = dict(account)
        members = by_account.get(account["id"], [])
        series = totals[account["id"]]
        trend = trend_of(series)
        status = _account_status(members, trend, cfg)
        known_before = [u for u in members if u["last_week_category"]]
        status_before = _account_status(known_before, trend_of(series[:-1]), cfg, "last_week_category")
        if not known_before:
            account_change = "New"
        elif order[status] < order[status_before]:
            account_change = "Riskier"
        elif order[status] > order[status_before]:
            account_change = "Improved"
        else:
            account_change = "Same"
        cats = Counter(u["category"] for u in members)
        extras = {k: v for k, v in account.items() if k not in {"id", "name", "owner", "status", "paying"}}
        rows.append({
            "account_id": account["id"], "account": account["name"] or account["id"], "owner": account["owner"],
            "crm_status": account["status"], "paying": "yes" if account["paying"] else "no",
            "status": status, "change": account_change, "users": len(members),
            "healthy_users": sum(cats[c] for c in HEALTHY),
            "at_risk_users": sum(n for c, n in cats.items() if RISK_LEVEL[c] >= 4),
            "health_pct": round(100 * sum(cats[c] for c in HEALTHY) / len(members)) if members else 0,
            "trend_pct": "" if trend is None else trend,
            "actions_last_week": series[-1] if series else 0,
            "categories": "; ".join(f"{c}: {n}" for c, n in cats.most_common()),
            "weekly_actions": ";".join(str(x) for x in series[-16:]),
            **extras,
        })
    rows.sort(key=lambda r: (order[r["status"]], r["health_pct"], r["account"]))
    return rows


def _save_table(con, name: str, rows: list[dict]) -> None:
    con.execute(f"DROP TABLE IF EXISTS {name}")
    if not rows:
        con.execute(f"CREATE TABLE {name} (empty TEXT)")
        return
    cols = list(rows[0])
    con.execute(f"CREATE TABLE {name} ({', '.join(c + ' TEXT' for c in cols)})")
    con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(cols))})",
                    [[r.get(c, "") for c in cols] for r in rows])


def run(cfg: dict, log=None) -> dict:
    log = log or get_logger()
    con = connect(cfg)
    try:
        users = score_users(con, cfg)
        accounts = score_accounts(con, cfg, users)
        _save_table(con, "health_users", users)
        _save_table(con, "health_accounts", accounts)
        con.commit()
    finally:
        con.close()
    out = path_of(cfg, "output_dir")
    write_csv(out / "health_users.csv", users)
    write_csv(out / "health_accounts.csv", accounts)
    counts = Counter(u["category"] for u in users)
    log.info("Health: %d users (%s), %d accounts -> %s", len(users),
             ", ".join(f"{c} {n}" for c, n in counts.most_common()), len(accounts), out / "health_users.csv")
    return {"users": users, "accounts": accounts}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Score users and accounts (closed weeks only).")
    parser.add_argument("--config")
    args = parser.parse_args(argv)
    run(load_config(args.config))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
