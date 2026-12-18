# CSM toolkit: the code part

A small, tool-agnostic data pipeline for customer success. Every Monday it answers:

- **Who is healthy, who is slipping, who is gone?** Every user and every account gets a category
  (Champion, Growing, Core Regular, New / Onboarding, Light User, Short Gap, Declining,
  Never Activated, Trial Only, At Risk, Dormant), with a reason in plain words, like
  *"No activity for 4 weeks in a row (used to do 30/week)"*, and what changed since last week
  (Improved / Riskier / New).
- **Who should I contact this week?** A short list (8 people max, 2 per account max), with draft
  emails in two variants. Nothing is sent unless you ask for it and type `yes`.
- **Are users unhappy?** Low ratings per account and per week, compared with usage, plus a triage list.
- **One dashboard** (a single HTML file) in two builds: a **team** build with no money in it
  (checked automatically) and a **private** build with everything.

It works with CSV exports out of the box. To use a CRM, an email tool or an analytics tool
directly, you write one small "adapter" file (see [Plug a new tool](#plug-a-new-tool)).

The categories and the "closed weeks only" rule are the same as in the churn-radar project.

---

## 5-minute quickstart

You need Python 3.10 or newer ([python.org](https://www.python.org/downloads/); on Windows tick
"Add python.exe to PATH" during the install).

**Windows (PowerShell)**, inside this `code` folder:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run_weekly.py --demo
start demo\output\dashboard-team.html
```

**macOS (Terminal)**, inside this `code` folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_weekly.py --demo
open demo/output/dashboard-team.html
```

`--demo` creates fictional data (8 accounts, about 50 users, 16 weeks) in `demo/data/` and runs
everything on it. A ready-made example of the result is in `demo/sample-output/dashboard-team.html`.

If `python -m venv` fails on a locked-down work PC, skip the first two lines and run
`pip install --user -r requirements.txt` instead.

### With your real data

1. Copy `config.example.toml` to `config.toml` and fill in `[company]` and `[metrics]`
   (they must match section 4 "Metric definitions" of your `company-profile.md`).
2. Put your exports in `data/` (column names below). Only `events.csv` is required.
3. Run `python run_weekly.py`, then open `output/dashboard-team.html`.

| File in `data/` | Required columns | Optional columns |
|---|---|---|
| `events.csv` | `date, account, user_id` | `user_name, email, count, version` (one row per action, or per user per day with `count`) |
| `users.csv` | `id` | `email, name, account, role, version, active` (yes/no), `created` (date) |
| `accounts.csv` | `id` | `name, owner, status, paying` (yes/no), plus any other column (plan, mrr...) |
| `feedback.csv` | `id, date` | `user_id, account, rating, comment, transcript, output` |
| `exclusions.csv` | one of `email, user_id, account` | `note` (people never to contact) |

---

## What each script does

Run any of them on its own; each one reads `config.toml` (or `--config another.toml`).

| Script | What it does | Writes |
|---|---|---|
| `run_weekly.py` | Everything below, in order, with a lock and a log | `logs/run_<date>.log` |
| `warehouse.py` | Asks each adapter for its data, builds one SQLite file | `output/warehouse.sqlite` |
| `health.py` | Scores users and accounts on **closed weeks only** | `output/health_users.csv`, `output/health_accounts.csv` |
| `feedback.py` | Low-rating rates (1, 2 or less, 3 or less stars) per account per week, per 100 actions; triage list | `output/feedback_rates.csv`, `state/feedback_triage.csv` |
| `outreach.py` | The Monday pick + drafts (dry run). `send` / `--send` sends after a typed `yes`. `sync` reads opens back | `output/drafts/<week>/`, `state/sent_log.jsonl` |
| `dashboard.py` | The HTML dashboard: `--team`, `--private`, or both | `output/dashboard-team.html`, `output/dashboard-private.html` |
| `check_team_build.py` | Exit code 1 if a money column or a currency appears in the team page | (nothing) |
| `run_lock.py` | Stops two runs from overlapping (`acquire --mode WEEKLY`, `release`, `status`) | `state/run.lock` |
| `secrets_store.py` | Passwords and API keys in Windows Credential Manager / macOS Keychain (`set`, `get`, `delete`, `--check`) | (your keychain) |
| `demo/make_demo_data.py` | Fictional data for trying things | `demo/data/` |

**Folders:** `output/` can be deleted at any time (it is rebuilt). `state/` is the toolkit's memory
(who was already emailed, your triage statuses): **keep it and back it up**.

### The rules, in one place

- Weeks run Monday to Sunday. A week counts only once it is **closed** (its Sunday is over). On a
  Monday morning the week that just started is ignored, otherwise everyone would look "quiet".
- Active week = at least `active_week_threshold` core actions (default 20).
- Champion = average of at least `power_multiplier` x threshold, active in most recent weeks.
- At Risk = `at_risk_quiet_weeks` (3) closed quiet weeks in a row after real use. 1-2 quiet weeks = Short Gap (a holiday): left alone.
- Dormant = no core action for `dormant_weeks` (6) weeks. Trial Only = all real use happened in the first `trial_weeks`, then silence.
- Outreach: usage only, 3+ quiet closed weeks, max 2 per account, max 8 per week (emails already sent
  this week count), nobody in `exclusions.csv`, nobody emailed in the last `cooldown_weeks`, and a
  draft that is in `sent_log.jsonl` is never sent twice.

---

## Plug a new tool

The toolkit only talks to five small "plugs", defined in `adapters/base.py`:

| Plug | Gives the toolkit | CSV version (default) | Ready-made stubs |
|---|---|---|---|
| `UsageSource` | date, account, user, count | `csv_usage.py` | `mixpanel_posthog.py` |
| `DirectorySource` | the list of users | `csv_directory.py` | `hubspot.py` |
| `CrmSource` | accounts: owner, status, paying | `csv_crm.py` | `hubspot.py`, `salesforce.py` |
| `FeedbackSource` | ratings and comments | `csv_feedback.py` | |
| `EmailSender` | send one email (dry run by default), read opens | `csv_email.py` (writes `.eml` files, never sends) | `smtp.py` (**works**), `brevo.py`, `mailchimp.py` |

The stubs raise a clear "not written yet" error and contain a TODO list with links to the tool's
API docs. To plug a new tool:

1. Copy the closest `csv_*.py` file to `adapters/mytool.py`.
2. Keep the class shape; replace the part that reads the CSV with a call to your tool's API
   (use `urllib.request`, built into Python). Return the same records (`Event`, `User`, `Account`...).
3. Store the API key with `python secrets_store.py set MYTOOL_API_KEY` and read it with
   `get_secret("MYTOOL_API_KEY")`. Never put it in a file.
4. Add one line to `REGISTRY` in `adapters/__init__.py`, e.g. `"mytool": ("adapters.mytool", "MyToolCrmSource")`.
5. In `config.toml`: `[adapters] crm = "mytool"`. Run `python warehouse.py` and check the counts it prints.

Nothing else changes: health, outreach, feedback and the dashboard only see the records.

**Sending real email with SMTP:** set `[adapters] email = "smtp"`, fill `[adapters.smtp]`, store the
password (`python secrets_store.py set SMTP_PASSWORD`; Gmail and Microsoft 365 usually need an
"app password"), then set `dry_run = false` in `[adapters.smtp]` once you trust it. Even then,
`outreach.py send` shows the list and waits for you to type `yes`.

---

## Schedule it

The weekly run takes its own lock, so an overlap is skipped (exit code 3), never doubled.
It never sends email: sending stays a human step.

**Windows (Task Scheduler)**, every Monday at 08:30 (one line in PowerShell, adapt the path):

```powershell
schtasks /Create /TN "CSM weekly run" /SC WEEKLY /D MON /ST 08:30 /TR "\"C:\path\to\code\.venv\Scripts\python.exe\" \"C:\path\to\code\run_weekly.py\""
```

Check it in Task Scheduler > Task Scheduler Library. Tick "Run whether user is logged on or not"
only if your IT allows it; the keychain needs your session for real email sending anyway.

**macOS (launchd)**: save as `~/Library/LaunchAgents/com.example.csm-weekly.plist`, adapt the paths,
then run `launchctl load ~/Library/LaunchAgents/com.example.csm-weekly.plist`.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.example.csm-weekly</string>
  <key>ProgramArguments</key><array>
    <string>/Users/you/path/to/code/.venv/bin/python</string>
    <string>/Users/you/path/to/code/run_weekly.py</string>
  </array>
  <key>StartCalendarInterval</key><dict>
    <key>Weekday</key><integer>1</integer><key>Hour</key><integer>8</integer><key>Minute</key><integer>30</integer>
  </dict>
  <key>StandardOutPath</key><string>/Users/you/path/to/code/logs/launchd.log</string>
  <key>StandardErrorPath</key><string>/Users/you/path/to/code/logs/launchd.log</string>
</dict></plist>
```

**Claude scheduled task**: create a weekly task (Monday morning) with a prompt like:
*"Run the weekly-health-review skill: `python code/run_lock.py acquire --mode WEEKLY`, then
`python code/run_weekly.py --no-lock`, summarise the log and the riskier accounts, hand the outreach
list to churn-outreach as drafts, and always finish with `python code/run_lock.py release`. Never send."*

---

## Which toolkit skill uses which script

| Skill | Scripts it runs or reads |
|---|---|
| `weekly-health-review` | `run_lock.py` -> `run_weekly.py` (warehouse, health, feedback, outreach dry run, dashboards, check) |
| `churn-outreach` | `outreach.py` (pick, `send` after a yes, `sync` for opens), `templates/`, `state/sent_log.jsonl`, `secrets_store.py` |
| `usage-dashboard` | `dashboard.py --team / --private`, then `check_team_build.py` before publishing |
| `feedback-triage` | `feedback.py` (rates per usage), `state/feedback_triage.csv`, `run_lock.py` for scheduled rebuilds |
| `data-question` | reads `output/warehouse.sqlite` (views `usage_user_week`, `dim_user`, `dim_account`, table `health_users`) |
| `account-audit` | `warehouse.py` (directory vs usage); test accounts go to `[accounts] exclude` in the config, people not to contact to `data/exclusions.csv` |
| `impact-report` | `warehouse.py` tables (weekly usage per account, before/after) |
| `handover-kit` | `secrets_store.py --check`, `run_lock.py status`, the scheduling section above |
| `new-company-setup` | `config.example.toml` -> `config.toml`, picks the adapters, runs `run_weekly.py --demo` first |

---

## Tests

```bash
python -m pytest
```

They cover: the closed-weeks rule (a Monday run never counts the week in progress), every category,
week-over-week change, max per account and per week, exclusions, the sent log (never twice, cooldown),
"no yes, no send", the team-build money check, the run lock, and a full demo run.
