# Adoption and account health

Know every week who uses the product, how much, on which account and version, and who is drifting away, with a reason you can repeat to a colleague.

## When you need this

- You own a book of accounts and need to know, every Monday, who to worry about.
- Your manager asks "how is adoption going?" and you want a number plus a short list, not a feeling.
- A new version or feature is rolling out and you must track who moved and who did not.
- The user directory is messy: test accounts, people in the wrong group, accounts with no email.
- You want to find your champions (power users) for case studies, beta tests or a user group.

Words used below:
- **Core action**: the one thing that means "they used it" (a report created, an invoice sent). Defined in `company-profile.md` → Metric definitions.
- **Active week**: a closed week with at least N core actions. Same section.
- **Category**: a plain label per user (Champion, Core regular, Light, Short gap, At risk, Dormant, Never activated, Trial only, New). Each comes with a one-line reason.
- **Delta list**: the people who have not done something yet (for example, not yet on the new version).

## Tools by job (tool-agnostic)

| Job | What I used at the last company | Works with | Minimum version (only CSV + Claude) |
|---|---|---|---|
| Count usage per user per week | An analytics API, pulled by Python scripts | Mixpanel, Amplitude, PostHog, Pendo, a SQL warehouse | One CSV `date, account, user, count` |
| Know who each user is (name, account, role, version) | An identity directory export + a hand-kept mapping file | Okta, Auth0, Keycloak, Azure AD / Entra, the product admin page, the CRM contact list | The admin user list as CSV |
| Know who owns each account inside the company | A CSV built from the CRM | HubSpot, Salesforce, Pipedrive, Attio | A two-column CSV `account, owner` |
| Score and categorise users | A Python scoring script with one config block | Gainsight, ChurnZero, Vitally, Planhat health scores | `code\health.py` on the CSV, or Claude with the rules in the profile |
| Compare with last week | A history CSV of each week's categories | The same CS platforms (trend view) | Keep each week's output file; ask Claude to compare |
| Track a version or feature rollout | A list of user ids on the new version + dashboard % | Feature flags (LaunchDarkly, Statsig), product analytics properties | A text file, one user id per line |
| Audit the directory | Claude crossing the directory export with usage | Any identity tool export + any usage export | Skill `account-audit` |
| Share results | Team dashboard + a short chat message | Slack, Teams, Google Chat | A message drafted by Claude, sent by you |

## Workflows

### 1. The Monday health review

1. Skill `weekly-health-review`.
2. Pull last week's usage (closed week only) as `company-profile.md` → Stack map → "Product usage data" says.
3. Refresh the user list if it is older than a month (Stack map → "User directory / identity").
4. `code\health.py` gives each user a category, a reason, a risk level and a suggested action, using Metric definitions.
5. Compare with last week's snapshot: who is **riskier**, who **improved**, who is new.
6. Roll up per account: share of active users, trend, number at risk.
7. Refresh the dashboard (skill `usage-dashboard`).
8. Draft the team chat update (3 to 6 lines, link to the team page). You read it and send it yourself.
9. Hand the at-risk list to the `churn-outreach` skill. It picks 5 to 8 people. Nothing is sent without your explicit yes.

### 2. Change a rule (for example, the active bar)

1. Agree the new value with your manager. Update `company-profile.md` → Metric definitions with the date.
2. Change it in one place only (the config block read by `code\health.py`). The dashboard and email flows read the same value.
3. Run the recompute in "dry run" mode first: how many users change category?
4. Back up old outputs, then recompute all past weeks so history stays comparable.
5. Rebuild and republish. Tell the team in one line what changed and why.

### 3. Track a rollout (new version, new feature)

1. Get the list of users who have it (directory export, feature-flag export, or a list from the product team).
2. Save it as one id per line. Lines starting with `#` are ignored.
3. Rebuild. The dashboard shows: % of **recent** users on the new version, a per-account bar (moved / not yet), and the delta list.
4. Define "recent user" clearly (for example: at least one core action in the last 4 closed weeks). It is not the same as "active".
5. Also list ids that are on the new version but never seen in usage. They are a separate problem (account created, never used).
6. Hand the delta list to outreach, with a short "how to switch" guide.

### 4. Audit the user directory

1. Skill `account-audit`.
2. Cross the directory export with usage. Typical findings: users stuck in a test or beta group, users not on the new version, users with no email, internal or test accounts, accounts never used, users in usage but not in the directory.
3. Output: one Excel/CSV with one tab per finding, and a short plain-language note for your manager with a suggested next step per finding.
4. Exclude internal and test accounts from every customer number from now on. Keep the exclusion list in one file.

### 5. One account deep dive

1. Skill `data-question`: "usage history of account X".
2. Answer with: actions per week, active users per week, top users and their share, accounts never used, version split.
3. If something explains the numbers (a holiday, a known integration problem, a pilot that started late), write it in the account notes so next week's reader knows.

### 6. Find champions

1. Agree the rule first (for example: average of at least 2 × the active bar over active weeks, active in most recent weeks).
2. `code\health.py` already labels them "Champion". Sort by account.
3. Write one sentence per person for colleagues: "Uses it every week, about 2× the bar, at account X."
4. Use them for: case studies, beta tests, a user group, peer training at their own account.

## What works well together

- **Scoring script + user directory + owner list.** Names come from the directory, gaps get flagged, and each row says who inside the company follows that account.
- **This week's scores + last week's scores.** "Riskier" and "improved" are the two lists people actually read.
- **Scoring + outreach.** The categories decide who gets contacted, not a gut feeling.
- **Rollout list + dashboard + outreach.** A list of ids becomes a %, a chart per account, and a to-do list.
- **One config value + recompute.** When the active bar changes, history is replayed, so trends stay honest.
- **Account notes + numbers.** A one-line note ("pilot started late") stops the team from panicking about a low number.

## Rules learned the hard way

1. **One definition of "active", written once, read everywhere.** At the last company there were four different bars in four places (1, 10, 20, 25 actions). Pick one, write it in the profile, and name any other number for what it is ("one-off analysis, bar 10").
2. **Only closed weeks.** Monday morning data for the current week makes everyone look quiet.
3. **1 or 2 quiet weeks is a holiday, not churn.** Watch them. Act at 3 quiet weeks in a row. Very long silence (6+ weeks) is dormant: a different message, maybe a different owner.
4. **"Never activated" and "trial only" are onboarding problems, not churn.** Treat them with onboarding help, not a win-back email.
5. **Weight risk by past usage.** Losing a heavy user hurts more than losing someone who tried it once. Rank inside each category.
6. **Remove internal and test accounts before any count.** They inflate users and hide real drops. Keep the list in one file.
7. **Check the mapping before trusting per-account numbers.** Users in usage but not in the directory ("unmapped") silently fall out of account totals. Show the unmapped count on the dashboard.
8. **Directory exports go stale.** Accounts created after the last export have no email and no account. Refresh the export monthly and show its date.
9. **"Recent user" is not "active user".** For rollout %, say which one you used.
10. **A low number can have a known reason.** Write it down next to the account, or someone will escalate it again next week.
11. **Back up before you recompute.** A second recompute once overwrote the only backup of the old results. Keep a dated copy of every recompute.
12. **Explainable rules beat a black-box score.** A CSM calling a customer needs "they stopped three weeks ago after months at 20 a week", not "the model says 0.73".
13. **A few users often do most of the work.** It is common that 5 people make most of an account's usage. That account is fragile: if one leaves, usage drops. Flag concentration, not only totals.

## Set up at a new company

### Day 1
- [ ] Find the core action. Ask: "What does a user do that proves they got value?"
- [ ] Get one usage export and one user-list export.
- [ ] Note how the company groups people: account, site, team, workspace (profile Section 2).

### Week 1
- [ ] Agree Metric definitions with your manager: active week, power user, at risk, dormant, trial only. Fill profile Section 4.
- [ ] Run the first scoring (`code\health.py`) and read 10 users by hand: does each category make sense? Tune before you share.
- [ ] Build the internal/test account exclusion list.
- [ ] Run a first `account-audit` and share the short note with your manager.

### Month 1
- [ ] Run the Monday review 4 weeks in a row. Post the update in the team channel each time (profile Section 9).
- [ ] Add "riskier vs last week" once you have two snapshots.
- [ ] Connect it to outreach (`churn-outreach` skill) with a contact cap per account and a "recently contacted" skip list.
- [ ] Ask the team to validate the categories and any health score before anyone uses them in a QBR or a forecast.

## Prompts to paste

1. **Monday review**
   > Run the `weekly-health-review` skill for last closed week. Use the definitions in `company-profile.md`. Show me: totals vs last week, riskier list, improved list, accounts to watch, and a draft team message. Do not send anything.

2. **Score from a raw export**
   > Here is a usage CSV. Score every user with the rules in `company-profile.md` → Metric definitions, closed weeks only. Give each user a category and a one-line reason I could say on the phone. Flag internal or test accounts and leave them out of totals.

3. **Rollout tracking**
   > Here is the list of user ids on the new version. Tell me: % of recent users on it (recent = at least one core action in the last 4 closed weeks), the split per account, the list of recent users not yet on it, and ids on it that never appear in usage.

4. **Directory audit**
   > Use the `account-audit` skill on this directory export and the warehouse. Find users stuck in test or beta groups, users with no email, internal accounts, never-used accounts and unmapped users. Give me an Excel file and a 5-line note for my manager.

5. **Account story**
   > Tell me the usage story of account [X]: actions and active users per week since the start, top users and their share, never-used seats, version split. State source, window and definition. End with one sentence I can say in a call.

## Example (from a past role)

At a radiology AI SaaS with ~300 customer users across ~50 sites, a weekly script sorted every user into a category with a reason, and a history file showed who became riskier since last week. Three findings changed how the team worked. First, there were several definitions of "active" in different documents; we settled on one bar and recomputed all past weeks. Second, a directory audit found a group of users stuck in a beta group, where three accounts made almost all the usage and many had never logged in. Third, during a new-version rollout, the dashboard turned a plain list of user ids into a % per site and a "not yet moved" list, which fed the outreach. A typical deep dive showed an account where a handful of users made most of the activity and most seats were never used: a clear signal for targeted onboarding, not a churn alarm.
