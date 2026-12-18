"""Step 4: the Monday list. A short list of people to contact this week, with draft emails.

    python outreach.py            # DRY RUN (default): pick people, write drafts, send nothing
    python outreach.py --send     # send the drafts, after you type "yes" to confirm
                                  # (same as: python outreach.py send)
    python outreach.py sync       # read opens back from the email tool -> state/opens.csv

Rules (all numbers in config [outreach] and [metrics]):
  * usage only: people are picked from their usage, nothing else;
  * only people with at least at_risk_quiet_weeks quiet CLOSED weeks in a row
    (1-2 quiet weeks = holiday, leave them alone);
  * at most max_per_account people per account, max_outreach_per_week in total
    (emails already sent this week count too);
  * never anyone in data/exclusions.csv (columns: email, user_id or account);
  * never anyone contacted in the last cooldown_weeks (read from state/sent_log.jsonl),
    and never the same draft twice, even if you run --send again.

Drafts are written to output/drafts/<week>/ (one .txt per person, plus list.csv).
Each person always gets the same template variant (A or B), so you can compare
reply rates later. Templates live in templates/: edit them freely.
"""

from __future__ import annotations

import argparse
import json
import zlib
from datetime import date, datetime, timedelta
from pathlib import Path
from string import Template

from adapters import get_adapter
from adapters.base import Draft
from common import connect, get_logger, load_config, parse_date, path_of, read_csv, resolve, week_start, write_csv

LIST_FIELDS = ["draft_id", "variant", "name", "email", "account", "category", "quiet_weeks", "reason", "subject"]


# --------------------------------------------------------------------------- memory: who was already contacted

def sent_log_path(cfg: dict) -> Path:
    return path_of(cfg, "state_dir") / "sent_log.jsonl"


def read_sent_log(path: Path) -> list[dict]:
    """One JSON object per line. A damaged line is skipped, never fatal."""
    if not path.exists():
        return []
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            entries.append(json.loads(line))
        except ValueError:
            continue
    return entries


def append_sent_log(path: Path, entry: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


def load_exclusions(cfg: dict) -> dict[str, set[str]]:
    path = path_of(cfg, "data_dir") / cfg["outreach"]["exclusions_file"]
    found = {"email": set(), "user_id": set(), "account": set()}
    if path.exists():
        for row in read_csv(path):
            for key in found:
                if row.get(key):
                    found[key].add(row[key].lower())
    return found


# --------------------------------------------------------------------------- the pick

def pick(users: list[dict], cfg: dict, sent_log: list[dict], exclusions: dict[str, set[str]], today: date) -> list[dict]:
    """Choose who to contact this week. `users` are rows from health.py."""
    o, m = cfg["outreach"], cfg["metrics"]
    priority = {name: rank for rank, name in enumerate(o["categories"])}
    cooldown_start = (today - timedelta(weeks=o["cooldown_weeks"])).isoformat()
    recently = {e.get("user_id", "").lower() for e in sent_log if e.get("sent_at", "")[:10] >= cooldown_start}
    recently |= {e.get("email", "").lower() for e in sent_log if e.get("sent_at", "")[:10] >= cooldown_start}
    recently.discard("")

    candidates = [
        u for u in users
        if u["category"] in priority
        and int(u["quiet_weeks"]) >= m["at_risk_quiet_weeks"]       # usage only: real silence
        and u.get("email")                                           # cannot write without an address
        and u["email"].lower() not in exclusions["email"]
        and u["user_id"].lower() not in exclusions["user_id"]
        and u["account"].lower() not in exclusions["account"]
        and u["user_id"].lower() not in recently
        and u["email"].lower() not in recently
    ]
    candidates.sort(key=lambda u: (priority[u["category"]], -int(u["risk_score"]), u["user_id"]))

    # Emails already sent THIS week count against this week's limits,
    # so running --send twice in one week never goes over them.
    this_week = week_start(today).isoformat()
    per_account: dict[str, int] = {}
    sent_this_week = [e for e in sent_log if e.get("sent_at", "")[:10] >= this_week]
    for e in sent_this_week:
        per_account[e.get("account", "")] = per_account.get(e.get("account", ""), 0) + 1
    room = o["max_outreach_per_week"] - len(sent_this_week)

    picked = []
    for u in candidates:
        if len(picked) >= room:
            break
        if per_account.get(u["account"], 0) >= o["max_per_account"]:
            continue
        picked.append(u)
        per_account[u["account"]] = per_account.get(u["account"], 0) + 1
    return picked


# --------------------------------------------------------------------------- drafts

def variant_for(user_id: str, n_variants: int) -> int:
    """Same person -> same variant, every week (a stable hash, not random)."""
    return zlib.crc32(user_id.encode("utf-8")) % max(n_variants, 1)


def load_template(path: Path) -> tuple[str, str]:
    """A template file: first line 'Subject: ...', then a blank line, then the body."""
    text = path.read_text(encoding="utf-8")
    first, _, body = text.partition("\n")
    if not first.lower().startswith("subject:"):
        raise ValueError(f"{path.name}: the first line must start with 'Subject:'")
    return first.split(":", 1)[1].strip(), body.lstrip("\n")


def make_draft(user: dict, cfg: dict, week: str) -> Draft:
    templates = [resolve(t) for t in cfg["outreach"]["templates"]]
    index = variant_for(user["user_id"], len(templates))
    subject, body = load_template(templates[index])
    first_name = (user.get("name") or "").split(" ")[0] or "there"
    values = {
        "first_name": first_name, "name": user.get("name", ""), "account": user.get("account_name", user["account"]),
        "product": cfg["company"]["product_name"], "company": cfg["company"]["name"],
        "core_action": cfg["company"]["core_action"], "quiet_weeks": user["quiet_weeks"],
        "used_to": str(round(float(user["baseline_avg"]))), "sender_name": cfg["company"]["sender_name"],
    }
    return Draft(
        draft_id=f"{week}_{user['user_id']}", user_id=user["user_id"], account=user["account"],
        to_email=user["email"], to_name=user.get("name", ""),
        subject=Template(subject).safe_substitute(values), body=Template(body).safe_substitute(values),
        variant="ABCDEFGH"[index],
    )


def write_drafts(drafts: list[Draft], picked: list[dict], cfg: dict, week: str) -> Path:
    folder = path_of(cfg, "output_dir") / "drafts" / week
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.txt"):
        old.unlink()  # the list is rebuilt each run: no stale drafts
    rows = []
    for draft, user in zip(drafts, picked):
        (folder / f"{draft.draft_id}.txt").write_text(
            f"To: {draft.to_name} <{draft.to_email}>\nSubject: {draft.subject}\nVariant: {draft.variant}\n\n{draft.body}",
            encoding="utf-8")
        rows.append({"draft_id": draft.draft_id, "variant": draft.variant, "name": draft.to_name, "email": draft.to_email,
                     "account": user.get("account_name", draft.account), "category": user["category"],
                     "quiet_weeks": user["quiet_weeks"], "reason": user["reason"], "subject": draft.subject})
    write_csv(folder / "list.csv", rows, LIST_FIELDS)
    write_csv(path_of(cfg, "output_dir") / "outreach_list.csv", rows, LIST_FIELDS)
    return folder


# --------------------------------------------------------------------------- sending (only on purpose)

def send_drafts(drafts: list[Draft], cfg: dict, sender, log, confirm=input) -> dict:
    """Send after an interactive "yes". Every success is written to sent_log.jsonl
    right away, so a crash in the middle never leads to a double send."""
    path = sent_log_path(cfg)
    already = {e.get("draft_id") for e in read_sent_log(path)}
    to_send = [d for d in drafts if d.draft_id not in already]
    skipped = len(drafts) - len(to_send)
    if skipped:
        log.info("Outreach: %d draft(s) already in sent_log.jsonl, never sent twice.", skipped)
    if not to_send:
        log.info("Outreach: nothing new to send.")
        return {"sent": 0, "failed": 0, "skipped": skipped}
    for d in to_send:
        print(f"  - {d.to_name} <{d.to_email}>  [{d.variant}]  {d.subject}")
    answer = confirm(f"Send these {len(to_send)} email(s) now? Type yes to send, anything else to stop: ")
    if answer.strip().lower() != "yes":
        log.info("Outreach: not confirmed, nothing sent.")
        return {"sent": 0, "failed": 0, "skipped": skipped}
    sent = failed = 0
    for d in to_send:
        result = sender.send(d)
        if result.ok and not sender.dry_run:
            append_sent_log(path, {"draft_id": d.draft_id, "user_id": d.user_id, "email": d.to_email,
                                   "account": d.account, "variant": d.variant, "subject": d.subject,
                                   "message_id": result.message_id, "sent_at": result.sent_at,
                                   "via": cfg["adapters"]["email"]})
            sent += 1
        elif result.ok:
            log.info("Outreach: %s built but NOT sent (the email adapter is in dry run).", d.draft_id)
        else:
            failed += 1
            log.warning("Outreach: %s failed: %s", d.draft_id, result.error)
    log.info("Outreach: %d sent, %d failed, %d skipped.", sent, failed, skipped)
    return {"sent": sent, "failed": failed, "skipped": skipped}


def sync_opens(cfg: dict, log=None, scanner_seconds: int = 10) -> list[dict]:
    """Ask the email tool who opened what, keep only emails we sent, and drop
    "opens" a few seconds after sending: those are mail scanners, not people."""
    log = log or get_logger()
    sent = {e.get("message_id"): e for e in read_sent_log(sent_log_path(cfg)) if e.get("message_id")}
    rows = []
    for o in get_adapter("email", cfg).get_opens():
        entry = sent.get(o.message_id)
        if not entry or (o.email and o.email.lower() != entry.get("email", "").lower()):
            continue  # not ours, or our own BCC copy
        try:
            delay = (datetime.fromisoformat(o.opened_at) - datetime.fromisoformat(entry["sent_at"])).total_seconds()
        except (ValueError, KeyError):
            delay = None
        rows.append({"draft_id": entry.get("draft_id"), "email": entry.get("email"), "variant": entry.get("variant"),
                     "sent_at": entry.get("sent_at"), "opened_at": o.opened_at,
                     "scanner": "yes" if delay is not None and delay < scanner_seconds else "no"})
    write_csv(path_of(cfg, "state_dir") / "opens.csv", rows,
              ["draft_id", "email", "variant", "sent_at", "opened_at", "scanner"])
    real = sum(1 for r in rows if r["scanner"] == "no")
    log.info("Outreach sync: %d open(s) of %d sent email(s) (%d look like mail scanners, not counted).",
             real, len(sent), len(rows) - real)
    return rows


def run(cfg: dict, send: bool = False, log=None, confirm=input) -> dict:
    log = log or get_logger()
    con = connect(cfg)
    try:
        meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
        names = {r["id"]: r["name"] for r in con.execute("SELECT id, name FROM accounts")}
        users = [dict(r) | {"account_name": names.get(r["account"], r["account"])}
                 for r in con.execute("SELECT * FROM health_users")]
        today = parse_date(meta["as_of"])
        week = meta["latest_closed_week"]
        picked = pick(users, cfg, read_sent_log(sent_log_path(cfg)), load_exclusions(cfg), today)
        drafts = [make_draft(u, cfg, week) for u in picked]
        folder = write_drafts(drafts, picked, cfg, week)
        con.execute("DROP TABLE IF EXISTS outreach")
        con.execute("CREATE TABLE outreach (draft_id TEXT, variant TEXT, name TEXT, email TEXT, account TEXT, "
                    "category TEXT, quiet_weeks TEXT, reason TEXT, subject TEXT)")
        con.executemany("INSERT INTO outreach VALUES (?,?,?,?,?,?,?,?,?)", [
            (d.draft_id, d.variant, d.to_name, d.to_email, u["account_name"], u["category"],
             u["quiet_weeks"], u["reason"], d.subject) for d, u in zip(drafts, picked)])
        con.commit()
    finally:
        con.close()
    log.info("Outreach: %d people picked for the week of %s. Drafts in %s", len(drafts), week, folder)
    result = {"picked": picked, "drafts": drafts, "folder": str(folder)}
    if send:
        result |= send_drafts(drafts, cfg, get_adapter("email", cfg, dry_run=False), log, confirm)
    else:
        log.info("Outreach: DRY RUN, nothing sent. Read the drafts, then run: python outreach.py --send")
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Pick this week's outreach list and write draft emails.")
    parser.add_argument("action", nargs="?", default="pick", choices=["pick", "send", "sync"],
                        help="pick (default, dry run), send (asks you to type yes first), sync (read opens)")
    parser.add_argument("--config")
    parser.add_argument("--send", action="store_true", help="same as the 'send' action")
    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    if args.action == "sync":
        sync_opens(cfg)
    else:
        run(cfg, send=args.send or args.action == "send")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
