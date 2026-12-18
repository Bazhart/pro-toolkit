---
name: data-question
description: Answer quick ad-hoc questions about product usage from the local warehouse - "what is X's usage history", "how many active users today / last week", "consumption of account Y", "who are the top users at Z", "when did this user last use it", "how many seats never used". Use whenever the user asks a factual usage or adoption question about a user, account, site or the whole base. Always states the source, the time window and the definition used. Read-only.
---

# Data question

Fast, honest answers from the warehouse. Every answer carries its own label: source, window, definition.

## 1. Read the profile

From `company-profile.md` (installed copy `~/.claude/toolkit/company-profile.md`):
- **Metric definitions**: core action, active week, power user, at risk, dormant.
- **Customers → Accounts vs sites vs users**: what "account" or "site" means here.
- **Stack map → Product usage data / Data warehouse**: where the warehouse is, or which connector to use.

## 2. Find the data

In this order:
1. The local warehouse built by `code/warehouse.py` (`usage_user_week`, `dim_user`, `dim_account`, latest health snapshot). Note the date of the last refresh.
2. If the question is about **today** or **this week so far** and the warehouse only has closed weeks: use a live source if the Stack map lists one (read-only connector or API), and label it "this week so far, not a closed week". Otherwise say the data stops at the last closed week.
3. If neither exists: ask for a CSV export and say exactly which columns.

Never write to any source. Never guess a number.

## 3. Match names carefully

- Account and user names are often spelled differently across tools. Search case-insensitive and partial; if several match, list them and ask which one.
- Exclude internal and test accounts unless the user asks for them.
- If the user or account is "unmapped" (in usage but not in the directory), say so.

## 4. Answer

Lead with the answer in one sentence. Then the few numbers that support it. Then the label.

Typical shapes:
- **Usage history of an account**: actions per week (short table or sparkline), active users per week, first and last week with usage, top users and their share of actions, seats never used, version split.
- **How many active users (today / last week)**: the number, the change vs the week before, and the definition ("active = at least N core actions in a closed week"). For "today", give users with at least one core action today and say it is not the weekly "active" definition.
- **One user**: account, first use, last use, active weeks out of the last 8, current category and reason.
- **Consumption of an account**: total core actions over the window, per week, per user, trend.

Always end with a label like:

> Source: warehouse (usage export), refreshed Mon 15 Dec. Window: 6 Oct – 14 Dec (closed weeks). Definition: active week = 20+ core actions. Internal accounts excluded.

## 5. Be honest about limits

- Say when data is missing, partial, or older than a week.
- Do not mix definitions: "used it in the last 4 weeks" (at least 1 action) is not "active".
- If a number looks odd, give a likely reason to check (export cut, timezone, internal accounts, unmapped users), do not explain it away.
- No money in the answer unless the user asks and the profile allows it.

## 6. Offer the next step (one line)

For example: "Want this as a one-page note for the account owner?" or "Add a note to the account so next week's review knows?". Do not do it unless asked.
