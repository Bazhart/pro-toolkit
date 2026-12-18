"""The rules that must never break. Run: python -m pytest"""

import csv
import json
import os
import time
from datetime import date, timedelta

import pytest

import check_team_build
import dashboard
import health
import outreach
import warehouse
from adapters.base import Draft
from common import last_closed_week, path_of
from run_lock import LockBusy, RunLock

MONDAY = date(2026, 12, 14)          # a Monday
LAST_CLOSED = date(2026, 12, 7)      # the week that is over on that Monday


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def events_for(user, account, weekly_counts, last_week=LAST_CLOSED):
    """One event row per week (on the Wednesday), oldest week first."""
    rows = []
    for i, count in enumerate(weekly_counts):
        monday = last_week - timedelta(weeks=len(weekly_counts) - 1 - i)
        if count:
            rows.append({"date": (monday + timedelta(days=2)).isoformat(), "account": account, "user_id": user,
                         "user_name": user.title(), "email": f"{user}@demo.example", "count": count})
    return rows


# --------------------------------------------------------------------------- closed weeks

def test_last_closed_week_on_a_monday_is_last_week():
    assert last_closed_week(MONDAY) == LAST_CLOSED
    assert last_closed_week(MONDAY + timedelta(days=6)) == LAST_CLOSED  # Sunday: this week not over yet
    assert last_closed_week(MONDAY + timedelta(days=7)) == MONDAY


def test_running_on_monday_does_not_count_the_current_week(cfg):
    data = path_of(cfg, "data_dir")
    rows = events_for("steady", "acc", [30] * 8)
    rows.append({"date": MONDAY.isoformat(), "account": "acc", "user_id": "steady", "user_name": "", "email": "",
                 "count": 500})  # Monday morning, week in progress
    rows.append({"date": MONDAY.isoformat(), "account": "acc", "user_id": "brand_new", "user_name": "", "email": "",
                 "count": 5})
    write(data / "events.csv", rows)
    warehouse.build(cfg, as_of=MONDAY)
    users = {u["user_id"]: u for u in health.run(cfg)["users"]}
    # The open week is neither a "quiet week" nor counted as usage.
    assert users["steady"]["quiet_weeks"] == 0
    assert users["steady"]["category"] == "Core Regular"
    assert "500" not in users["steady"]["weeks"]
    # Someone only seen in the open week is judged next week, not now.
    assert "brand_new" not in users


# --------------------------------------------------------------------------- categories

@pytest.mark.parametrize("counts, expected", [
    ([60] * 10, "Champion"),
    ([30] * 10, "Core Regular"),
    ([12] * 6 + [35] * 4, "Growing"),
    ([40] * 6 + [10] * 4, "Declining"),
    ([5] * 10, "Light User"),
    ([30] * 8 + [0, 0], "Short Gap"),
    ([30] * 6 + [0, 0, 0, 0], "At Risk"),
    ([30] * 6 + [0] * 7, "Dormant"),
    ([30] * 4 + [0] * 7, "Trial Only"),  # all usage inside the first trial_weeks
    ([25, 25] + [0] * 8, "Trial Only"),
    ([0] * 6, "Never Activated"),
    ([40], "New / Onboarding"),
])
def test_category_assignment(cfg, counts, expected):
    assert health.assess(counts, cfg).category == expected


def test_reason_is_plain_language(cfg):
    verdict = health.assess([30] * 6 + [0, 0, 0, 0], cfg)
    assert verdict.reason == "No activity for 4 weeks in a row (used to do 30/week)."


def test_week_over_week_change(cfg):
    now = health.assess([30] * 6 + [0, 0, 0], cfg)          # At Risk now
    before = health.assess([30] * 6 + [0, 0], cfg)          # Short Gap a week ago
    assert health.change(before, now) == "Riskier"
    assert health.change(now, before) == "Improved"
    assert health.change(None, now) == "New"


# --------------------------------------------------------------------------- outreach

def risky_user(i, account, quiet=4, score=70):
    return {"user_id": f"u{i}", "name": f"User {i}", "email": f"u{i}@demo.example", "account": account,
            "category": "At Risk", "quiet_weeks": quiet, "risk_score": score - i, "reason": "", "baseline_avg": 30}


NO_EXCLUSIONS = {"email": set(), "user_id": set(), "account": set()}


def test_max_per_account_and_max_per_week(cfg):
    users = [risky_user(i, "big") for i in range(6)] + [risky_user(10 + i, f"acc{i}") for i in range(10)]
    picked = outreach.pick(users, cfg, [], NO_EXCLUSIONS, MONDAY)
    assert sum(1 for u in picked if u["account"] == "big") == cfg["outreach"]["max_per_account"] == 2
    assert len(picked) == cfg["outreach"]["max_outreach_per_week"] == 8


def test_only_three_quiet_weeks_or_more_and_exclusions(cfg):
    users = [risky_user(1, "a", quiet=2), risky_user(2, "b"), risky_user(3, "c")]
    picked = outreach.pick(users, cfg, [], {"email": {"u3@demo.example"}, "user_id": set(), "account": set()}, MONDAY)
    assert [u["user_id"] for u in picked] == ["u2"]


def test_sent_log_never_contacts_twice(cfg):
    users = [risky_user(1, "a"), risky_user(2, "b")]
    log = [{"draft_id": "x", "user_id": "u1", "email": "u1@demo.example", "sent_at": "2026-12-01T10:00:00"}]
    assert [u["user_id"] for u in outreach.pick(users, cfg, log, NO_EXCLUSIONS, MONDAY)] == ["u2"]
    # Long after the cooldown, they can be picked again.
    later = MONDAY + timedelta(weeks=cfg["outreach"]["cooldown_weeks"] + 1)
    assert len(outreach.pick(users, cfg, log, NO_EXCLUSIONS, later)) == 2


def test_weekly_limit_counts_emails_already_sent_this_week(cfg):
    users = [risky_user(i, f"acc{i}") for i in range(12)]
    log = [{"draft_id": f"d{i}", "user_id": f"old{i}", "account": f"x{i}", "sent_at": MONDAY.isoformat() + "T09:00:00"}
           for i in range(6)]
    assert len(outreach.pick(users, cfg, log, NO_EXCLUSIONS, MONDAY + timedelta(days=2))) == 2


def test_send_twice_sends_once(cfg):
    class FakeSender:
        dry_run = False
        sent = []

        def send(self, draft):
            from adapters.base import SendResult
            self.sent.append(draft.draft_id)
            return SendResult(ok=True, message_id="m1")

    class Quiet:
        def info(self, *a): pass
        def warning(self, *a): pass

    draft = Draft("2026-12-07_u1", "u1", "a", "u1@demo.example", "User 1", "Hi", "Body")
    sender = FakeSender()
    first = outreach.send_drafts([draft], cfg, sender, Quiet(), confirm=lambda _: "yes")
    second = outreach.send_drafts([draft], cfg, sender, Quiet(), confirm=lambda _: "yes")
    assert first["sent"] == 1 and second["sent"] == 0 and second["skipped"] == 1
    assert sender.sent == ["2026-12-07_u1"]
    lines = outreach.sent_log_path(cfg).read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1 and json.loads(lines[0])["user_id"] == "u1"


def test_nothing_sent_without_yes(cfg):
    class Sender:
        dry_run = False

        def send(self, draft):
            raise AssertionError("must not send")

    class Quiet:
        def info(self, *a): pass

    draft = Draft("d1", "u1", "a", "u1@demo.example", "", "Hi", "Body")
    assert outreach.send_drafts([draft], cfg, Sender(), Quiet(), confirm=lambda _: "y")["sent"] == 0


# --------------------------------------------------------------------------- team build safety

def build_small_warehouse(cfg):
    data = path_of(cfg, "data_dir")
    write(data / "accounts.csv", [{"id": "acc", "name": "Acme Demo", "owner": "Sam", "status": "customer",
                                   "paying": "yes", "MRR": "1200", "Contract Value": "14400", "plan": "Pro"}])
    write(data / "events.csv", events_for("someone", "acc", [30] * 6))
    warehouse.build(cfg, as_of=MONDAY)
    health.run(cfg)


def test_team_build_is_clean_and_private_build_is_not(cfg):
    build_small_warehouse(cfg)
    team = dashboard.build(cfg, team=True)
    private = dashboard.build(cfg, team=False)
    assert check_team_build.check(team, cfg) == 0
    assert check_team_build.check(private, cfg) == 1
    assert "plan" in team.read_text(encoding="utf-8")  # non-sensitive extras stay


@pytest.mark.parametrize("leak", ["Renewal at €14,400", "worth $ 1200", "1 200 EUR", "MRR up", '"mrr": "5"',
                                  "<th>contract value</th>"])
def test_check_catches_money(cfg, leak):
    page = '<script>const D = {"team": true, "accounts": []};</script><p>' + leak + "</p>"
    assert check_team_build.find_leaks(page, cfg)


def test_check_passes_plain_page(cfg):
    page = '<script>const D = {"team": true, "users": [{"name": "A", "x": `${1}`}]};</script>'
    assert check_team_build.find_leaks(page, cfg) == []


# --------------------------------------------------------------------------- lock

def test_run_lock_blocks_a_second_run_and_takes_over_stale(tmp_path):
    path = tmp_path / "run.lock"
    with RunLock(path):
        with pytest.raises(LockBusy):
            RunLock(path).acquire()
    assert not path.exists()  # released at the end of the block
    path.write_text("{}", encoding="utf-8")  # left behind by a crash...
    three_hours_ago = time.time() - 3 * 3600
    os.utime(path, (three_hours_ago, three_hours_ago))  # ...three hours ago
    stale = RunLock(path, stale_minutes=120)
    stale.acquire()
    assert stale.held
    stale.release()


# --------------------------------------------------------------------------- end to end

def test_demo_end_to_end(cfg):
    import run_weekly
    from common import close_logger
    cfg["paths"]["data_dir"] = str(path_of(cfg, "data_dir"))
    assert run_weekly.run(cfg, as_of=MONDAY, demo=True) == 0
    close_logger()
    out = path_of(cfg, "output_dir")
    for name in ("warehouse.sqlite", "health_users.csv", "health_accounts.csv", "feedback_rates.csv",
                 "outreach_list.csv", "dashboard-team.html", "dashboard-private.html"):
        assert (out / name).exists(), name
    assert not outreach.sent_log_path(cfg).exists()  # dry run: nothing sent, nothing logged
