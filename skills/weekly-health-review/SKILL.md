---
name: weekly-health-review
description: Run the Monday customer health cycle - pull last closed week's product usage, score every user and account with the company's metric definitions, compare with last week (riskier / improved), refresh the dashboard, draft the team chat update, and hand the at-risk list to churn-outreach. Use when the user says "Monday review", "weekly review", "health review", "who is at risk this week", "run the weekly", "update adoption", or a scheduled Monday task starts. Never sends anything without an explicit yes.
---

# Weekly health review (the Monday cycle)

Goal: in 15 minutes on Monday, know who uses the product, who is drifting, and what the team should hear. You prepare; the user decides and sends.

## 0. Read the profile first

Open `company-profile.md` (installed copy: `~/.claude/toolkit/company-profile.md`). You need:
- **Stack map → Product usage data**: where usage lives and how to reach it.
- **Stack map → User directory / identity** and **CRM**: names, accounts, owners.
- **Stack map → Team chat**: where the update goes.
- **Metric definitions**: core action, active week (N), power user, at risk, dormant, trial only.
- **Compliance & approvals → What can go on a shared/team page**.
- **Rhythm**: review day, channel.

If a value you need is `?`, ask the user once, with a sensible default to accept (for example "At risk = 3 quiet weeks in a row after being active?"). Never invent a definition silently.

## 1. Take the lock (if scripts are installed)

`python code/run_lock.py acquire --mode WEEKLY`
- Exit 3 = another refresh is running. Stop. Do not release the lock. Tell the user in one line.
- Always run `python code/run_lock.py release` at the very end, even after an error.

## 2. Work out the window

- Weeks run Monday → Sunday. Score only **closed** weeks.
- Default window: the last closed week, plus enough history to judge streaks (at least 8 closed weeks).
- Say the window in plain words: "Week of 8 to 14 December (closed)".

## 3. Pull usage

Follow Stack map → Product usage data:
- **Connector** (for example an analytics or warehouse MCP connector): run a read-only query for the window, grouped by user, account and week.
- **API**: run `python code/warehouse.py --pull` (credentials come from the OS keychain through `code/secrets_store.py`; never ask the user to paste a token in chat).
- **CSV export / export only**: ask the user for the file. Tell them exactly what to export: `date, account, user, count` for the window, with a `count = 0` row for seats that exist but did nothing, if possible.

Then `python code/warehouse.py` appends the week to the warehouse. It never deletes history. If no scripts are installed, build the same tidy table yourself in a local folder.

Check before going on:
- Rows for the new week exist and the total is in the usual range. If it is 0 or half of last week, stop and say so: it is usually a data problem, not a churn wave.
- Users in usage but not in the directory ("unmapped"): count them and list them.
- Internal and test accounts are excluded (list kept in the warehouse).

## 4. Score

`python code/health.py` (or apply the same rules yourself):

| Category | Rule (use the profile's numbers) |
|---|---|
| New | first 2 weeks, not judged yet |
| Never activated | has access, zero core actions ever |
| Trial only | a few actions once, never active after |
| Champion / power user | average of at least the power-user bar over active weeks, active most recent weeks |
| Growing / Declining | last 4 closed weeks vs the 4 before, clearly up / down |
| Core regular | active in 2+ of the last 4 closed weeks |
| Light | still uses it, mostly below the active bar |
| Short gap | 1–2 quiet weeks after being active: watch, no action |
| At risk | 3+ quiet weeks in a row after being active |
| Dormant | quiet for the dormant threshold or longer |

Every user gets: category, one-line reason a CSM can say on the phone, risk level, suggested action. Rank inside a category by past usage (losing a heavy user hurts more).

Roll up per account: users, active users, % active, trend, number at risk, concentration (share of the top 3 users).

## 5. Compare with last week

Load last week's snapshot. Produce:
- **Riskier**: users whose category got worse.
- **Improved**: users who came back or moved up.
- **New** users and **new** accounts.
- **Accounts to watch**: % active dropped, or several users turned at risk at once.

Save this week's snapshot (dated) so next week can compare.

## 6. Refresh the dashboard

Use the `usage-dashboard` skill: private build, team build, `python code/check_team_build.py` on the team file. If the check fails, publish nothing and tell the user what leaked. Publish each file to its own address only.

## 7. Draft the team update

Short, plain, for the channel in Rhythm. Template:

```
Weekly usage – week of <dates> (closed)
• Active users: <n> (<+/- vs last week>) · Active accounts: <n>
• Riskier this week: <n> users (<top 2–3 accounts, no money>)
• Back / improved: <n> users
• To watch: <1 account and why, one line>
• Rollout: <x>% of recent users on <new version/feature> (if relevant)
Dashboard: <team link>
```

No money, no contract status, no customer health opinions that are not agreed with the team. Show the draft. **Do not post it.** The user sends it, or says an explicit "yes, post it" if a chat connector is available.

## 8. Hand off to outreach

Pass the at-risk, short-gap-turning-risky and never-activated lists to the `churn-outreach` skill, with category, reason, account, owner and last contact date. That skill picks 5–8 people and drafts messages. Nothing goes out without an explicit yes per message batch.

## 9. Report back

Three to six lines: window, totals vs last week, riskier count, pages refreshed (or not, and why), what is waiting for the user's yes. Then release the lock.

## Hard rules

- Never send an email, chat message or CRM update without the user's explicit yes in this conversation.
- Never write to the CRM or the identity directory. Read only.
- Never print, log or ask for secrets in chat.
- Never score the week in progress.
- If the data looks wrong (empty week, big unexplained drop, many unmapped), stop and say so before scoring.
- State source, window and definitions in the report.
