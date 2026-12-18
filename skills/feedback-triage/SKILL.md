---
name: feedback-triage
description: Triage in-product customer feedback (star ratings, thumbs, comments, "send to support", plus what the user put in vs what the product returned). Use when the user says "triage feedback", "review this week's feedback", "what are users complaining about", "write a bug report for devs / data science", "low-rating rate", "feedback by account", "latest feedback page", or pastes feedback rows. Sorts each item (user error / product bug / data-model quality / feature request / unclear), routes it per the profile's Routing, tracks statuses Inbox → Investigation → In development → Done, computes low-rating rates over usage, and can build a live "latest feedback" page.
---

# Feedback triage

Read `company-profile.md` first (installed copy: `~/.claude/toolkit/company-profile.md`):
- **Routing** → who gets product bugs, data/model issues, support questions.
- **Stack map → In-product feedback, Support / ticketing, Dev issue tracker, Team chat, Data warehouse / BI**.
- **Metric definitions** → core action (the denominator for rates), closed weeks.
- **Compliance & approvals** → can feedback text (may contain personal or health data) go to an AI tool or a shared page? If unclear, ask before reading free text.

Also ask once and note it: **which end of the rating scale is best** (5 or 1).

## Inputs

- Feedback rows: `id, date, account, user, rating, categories, comment` + if available `input` (what the user gave: dictation, file, query) and `output` (what the product returned), product version, file/template name, error message.
- History file (to dedupe and to find repeats): `feedback_history.csv`.
- Tickets file (if no tracker access): `tickets.csv` — `ticket_id, title, route, status, owner, feedback_ids, opened, updated, closed, note`.
- Usage (for rates): `date, account, user, count` of the core action.

## Step 1: Inbox

1. Merge new rows into the history on `id`. Rows with no id get a stable one (`legacy-<date>-<n>`). Never drop a row.
2. Keep every category the user picked (check multi-select fields survived the export).
3. Inbox = rows not yet linked to a ticket and not marked "no action".
4. Sort: lowest rating first, then key accounts, then newest.

## Step 2: Triage each item

For each item, read the comment AND compare input vs output when present (word-level diff is ideal). Pick one bucket and give a one-line reason:

| Bucket | Signs | Default route (override with profile Routing) |
|---|---|---|
| **User error / training** | Feature exists, used the wrong way; mic/setup issue; "how do I…" | CSM: contact the user with a tip/video; add to training topics |
| **Product bug** | Crash, wrong behaviour, same input gives broken output, failed upload, UI error | Dev ticket |
| **Data / model quality** | Output is wrong or incomplete though the product worked (wrong section, omission, mistranscription, hallucination) | Data science / ML ticket |
| **Feature request** | "It would be great if…", integration asks | Product backlog (log with count of requesters) |
| **Unclear** | Empty comment, can't tell | Look at the user's other feedback + usage; if still unclear, ask the user (CSM) |

Also flag: positive feedback worth quoting (with permission), and anything urgent (data risk, safety, key account at 1-star).

Group duplicates: same problem → one ticket with many feedback ids. Look at the history for older reports of the same thing.

## Step 3: Route and track

Statuses (one owner per ticket):
1. **Inbox** — new, not looked at.
2. **Investigation** — someone is checking; decide the route here (dev / data science / CSM / support).
3. **In development** — handed to the owning team, with the ticket link or id.
4. **Done** — fixed, answered, or closed with a reason. Log date + who. Can be reopened.

If a tracker is listed in **Stack map → Dev issue tracker** (Jira, Linear, GitHub Issues, Zendesk, a dashboard board…), produce paste-ready text; only create items through a connector if the user says yes to that exact ticket. Otherwise update `tickets.csv`.

## Step 4: Write the report for devs / data science

Use `bug-report-template.md`. Rules:
- Title says what breaks, where: "Failed upload: files with no section headings are rejected".
- Steps to reproduce, one real example (feedback id + date + product version), expected vs actual (quote the output), how often (count in history, accounts affected), what you already checked.
- No customer names in tickets unless the profile allows; use feedback/user ids.
- No blame, no guesses stated as facts. Mark guesses "My guess:".
- Under 200 words. For data science, add 2–3 more examples of the same pattern.

For CSM route: a short message to the user with `client-email-reply` rules. For a manager summary: `stakeholder-message`.

## Step 5: Metrics (low-rating rates)

Per closed week and per account:
- 1-star rate = 1-star feedbacks / core actions
- 1–2 rate = (1+2-star) / core actions
- 1–3 rate = (1+2+3-star) / core actions
(Flip if the scale is reversed.)

Rules: divide by usage, never by number of feedbacks. Exclude internal/test accounts and "unknown" account rows (report their count). Show a weekly line per account, not one global average (most in-product feedback is negative, so averages mislead). Also report counts per bucket and median time Inbox → Done.

Output: a table + a chart spec (or `usage-dashboard` / `dashboard.py`) + 3-line takeaway.

## Step 6: Live "latest feedback" page (optional)

If the user wants it: `dashboard.py` (or a small HTML file) showing today, last 7 days, lowest ratings first, a detail view with input vs output, and a **"Last updated" time** at the top. Rebuild on a schedule only inside **Rhythm → working hours**, with `run_lock.py` so runs never overlap, writing to a temp file then replacing. A run log says OK / FAILED. Don't put feedback text on a shared page unless **Compliance** allows.

## Output (each run)

1. Inbox count, new since last run.
2. Triage table: id, account, rating, bucket, reason, proposed route, ticket (new / existing).
3. Paste-ready reports for new dev/data-science tickets.
4. User messages to send (drafts only, nothing sent).
5. Metric update if asked.
6. Open questions for the user.
