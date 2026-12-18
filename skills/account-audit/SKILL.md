---
name: account-audit
description: Audit the user directory against product usage - find users stuck in a test/beta group, users not yet on the new version, users with no email, internal or test accounts to exclude, seats never used, and users seen in usage but missing from the directory. Outputs an Excel/CSV with one tab per finding plus a short plain-language note for the manager. Use when the user says "audit the users", "clean the user list", "who is not on the new version", "who never logged in", "check the directory", "find test accounts", or shares an identity/admin export.
---

# Account audit

Cross the user directory with usage, list what is wrong or worth acting on, and explain it in plain words.

## 1. Read the profile

From `company-profile.md` (installed copy `~/.claude/toolkit/company-profile.md`):
- **Stack map → User directory / identity**: which tool, and how to get the export (connector, API, admin CSV).
- **Stack map → Product usage data**: or use the warehouse.
- **Customers → Accounts vs sites vs users**: what a group/org/workspace means.
- **Metric definitions**: active, recent, dormant.
- **Compliance → Data that must never leave the company**: the output file stays local unless the user says where to share it.

## 2. Get the inputs

1. **Directory export**: user id, name, email, group/org/account, roles, enabled/disabled, created date, version (if the directory holds it). Ask for the export if there is no connector; note its date.
2. **Usage**: from the warehouse (`usage_user_week`) or a usage CSV. Note the window.
3. **Optional**: a list of user ids on the new version, a list of known internal domains or test groups, an owner-per-account list.

Read only. Never change anything in the directory.

## 3. Join

Match on user id first, then on email (lower-case, trimmed). Report how many matched each way and how many did not match at all.

## 4. Findings (one tab each, skip empty ones)

| Tab | Rule |
|---|---|
| Stuck in test/beta group | users in a group whose name looks like test/beta/demo/sandbox (confirm the list with the user), with their usage and the real account they probably belong to (from email domain or usage) |
| Not on new version | recent users (at least one core action in the last 4 closed weeks) who are not on the new version list |
| On new version, never seen | ids on the new version with no usage at all |
| No email | enabled users with an empty or invalid email |
| Internal / test accounts | company email domain, test names, admin-only roles: to exclude from customer numbers |
| Never used | enabled seats with zero core actions ever, with created date (older than 30 days = real gap) |
| Dormant seats | enabled users with no core action for the dormant threshold |
| Unmapped in usage | user ids in usage but not in the directory |
| Disabled but active | disabled in the directory but with recent usage (data or access problem) |
| Duplicates | same email or same name twice in one account |

Each row: id (as text, so Excel keeps it), name, email, account, group, version, first use, last use, actions in last 4 weeks, suggested action.

Add a **Summary** tab first: one line per finding with the count and the suggested owner (from profile → Routing).

## 5. Write the files

- `account_audit_<YYYY-MM-DD>.xlsx` (or one CSV per finding if Excel is not available), in the user's working folder.
- Protect cells against spreadsheet formulas (prefix values starting with `=`, `+`, `-`, `@` with `'`).
- Save the internal/test list separately as `exclusions.csv` so `code/warehouse.py` and `code/health.py` can reuse it, after the user confirms it.

## 6. The note for the manager

Five to eight short lines, plain words, no jargon, no blame. Template:

```
User audit – <date> (directory export of <date>, usage up to week of <date>)
• <n> users sit in the <test/beta> group; <n> of them use the product every week. Suggest: move them to their real account.
• <n> recent users are not on the new version yet, mostly at <2–3 accounts>. Suggest: targeted switch help.
• <n> enabled seats were never used (<n> older than 30 days). Suggest: onboarding nudge or free the seats.
• <n> accounts have no email: they cannot receive updates.
• <n> internal/test accounts will be excluded from customer numbers from now on.
File: account_audit_<date>.xlsx
```

Show the note. Do not send it. The user sends it or says an explicit yes.

## Hard rules

- Read-only on every source. Suggest fixes; never apply them in the directory or CRM.
- Keep user ids as text. Never round or reformat them.
- Say the date of the directory export: old exports miss recent accounts.
- No personal data in URLs or outside the local folder unless the user says where.
- Confirm the test/beta group names and internal domains with the user before excluding anyone.
