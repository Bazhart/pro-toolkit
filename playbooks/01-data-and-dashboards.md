# Data and dashboards

Turn scattered exports into one clean data store, then into dashboards the team trusts and refreshes without you.

## When you need this

- You join a company and nobody can answer "how many people used the product last week?" in under a minute.
- Usage numbers live in three tools, and each tool gives a different answer.
- Your manager asks for a weekly update and you rebuild the same spreadsheet by hand every Monday.
- You want one page the whole team can open, and a second, private page with the sensitive numbers (money, contracts).
- People keep asking you quick questions ("how much does account X use it?") and you want to answer from data, not memory.

Words used below:
- **Warehouse**: one folder (or one small database file) that holds clean tables built from your exports. Not a big IT system. A few CSV files are enough.
- **Build**: a script run that reads the warehouse and writes the dashboard page.
- **Team build / private build**: two versions of the same page. Team = safe to share inside the company. Private = only you (and maybe your manager), with money and contract fields.
- **Closed week**: a Monday-to-Sunday week that is over. See `company-profile.md` → Metric definitions.

## Tools by job (tool-agnostic)

| Job | What I used at the last company | Works with | Minimum version (only CSV + Claude) |
|---|---|---|---|
| Get product usage (who did what, when) | An analytics API, pulled by Python scripts | Mixpanel, Amplitude, PostHog, a SQL warehouse (BigQuery, Snowflake, Postgres), a CSV export | Export one CSV `date, account, user, count` each Monday and drop it in a folder |
| Get the user list (names, roles, version, account) | An identity directory export (JSON) | Okta, Auth0, Keycloak, Azure AD / Entra, the product's own admin page | Download the user list as CSV from the admin screen |
| Know who pays and what is signed | A CRM, read-only, plus invoice evidence | HubSpot, Salesforce, Pipedrive, Attio; Stripe or Chargebee for billing | One CSV `account, status, plan` kept by hand, with the date you last checked |
| Store clean history | CSV tables in a project folder, appended each week | SQLite, DuckDB, Parquet files, Google Sheets, a BI warehouse | One `usage_user_week.csv` that only grows, plus a `users.csv` |
| Build the dashboard | Python script + HTML template, published as a claude.ai artifact | Looker Studio, Metabase, Power BI, Tableau, a static HTML file | Ask Claude to build one HTML file from the CSV (skill `usage-dashboard`) |
| Keep the team page clean | An automated "no money in the team page" check script | Row-level security in a BI tool, separate workspaces | `check_team_build.py` from this toolkit, or a manual search for currency words |
| Refresh on a schedule | Claude Code scheduled tasks on the work PC | Cron, Windows Task Scheduler, GitHub Actions, the BI tool's own refresh | A Monday calendar reminder that says "run the weekly review" |
| Keep secrets safe | OS keychain (Windows Credential Manager) via a small helper | macOS Keychain, 1Password CLI, a cloud secret manager | Never paste keys in chat; keep them in a `.env` file that is never shared |
| Answer quick questions | Claude reading the warehouse tables | The BI tool's "ask a question" box, SQL | Skill `data-question` on the CSV folder |

## Workflows

### 1. Set up the warehouse (once, then each new source)

1. Fill `company-profile.md` → Stack map → "Product usage data", "User directory / identity", "CRM", "Billing / invoices". Write how Claude reaches each one (connector, API, CSV export).
2. Get one export of each source. Even a manual download is fine for the first time.
3. Run `code\warehouse.py` (or ask Claude: "build the warehouse from these exports"). It writes a small set of tidy tables:
   - `usage_user_week` (one row per user per closed week: user, account, week, count)
   - `dim_user` (user id, name, email, account, role, version, created date, internal yes/no)
   - `dim_account` (account, owner, plan, paying status, source and date of that status)
   - `snapshot_<date>` of each week's scores (written later by `code\health.py`)
4. Check the "unmapped" list: users that appear in usage but not in the user directory. Fix the mapping before you trust any per-account number.
5. Write down in the warehouse folder a short `README` line per table: where it comes from, and the date of the last refresh. (This is part of the warehouse, not a separate report.)

### 2. Monday refresh (weekly)

1. Skill `weekly-health-review` runs the whole cycle. Under the hood:
2. `code\run_lock.py acquire` so two refreshes never run at the same time.
3. Pull last week's usage (closed week only) as the Stack map says. If the source is "export only", Claude asks you for the CSV.
4. `code\warehouse.py` appends the new week. It never deletes history.
5. `code\health.py` scores every user and account with the profile's Metric definitions.
6. `code\dashboard.py --private` then `code\dashboard.py --team`.
7. `code\check_team_build.py` on the team file. If it finds money or contract words: stop, publish nothing.
8. Publish (skill `usage-dashboard`): team file to the team link, private file to the private link. Never the other way round.
9. `code\run_lock.py release`, even if a step failed.

### 3. Daily quick refresh (optional)

1. Only once the weekly cycle works for a month.
2. Same steps as above, but skip the scoring. Only add "recent" data on top (today's usage, new feedback).
3. Keep "recent" data clearly labelled as "this week so far, not scored".

### 4. Build or change the dashboard

1. Skill `usage-dashboard`. Always edit the template, never the generated HTML.
2. Rebuild both versions.
3. Test in a browser: light and dark, phone width, filters, the copy-ID buttons.
4. Run `code\check_team_build.py` again after any change (new fields are the usual way money leaks in).
5. Compare with the live page before you republish: only the data should change, unless you meant to change the design.

### 5. Answer a quick question

1. Skill `data-question`.
2. Claude reads the warehouse, answers, and always states: source, time window, definition used, date of the last refresh.

### 6. A page for one customer

1. Filter the warehouse to one account. Never share the master page with a customer.
2. Remove feedback text, money, and other accounts. Hide user names if the customer did not ask for them.
3. Publish as a separate page or file. Note that it does not refresh itself unless you add it to the weekly cycle.

### 7. A pilot impact report

1. List the pilot users (a CSV of user ids).
2. Build a one-page summary from the warehouse: users active from week 1, actions per week, compared with other customers at the same stage.
3. Only show "time saved" if you have a real "before" baseline. Otherwise say so and show adoption instead.
4. Get any public number approved first (see `company-profile.md` → Compliance & approvals).

## What works well together

- **One warehouse + every builder.** The dashboard, the customer page, the impact report and quick answers all read the same tables. One number, everywhere.
- **Team build + automated check.** The check runs on every build. Nobody has to remember.
- **Scheduled task + a written run book.** Keep the task itself tiny ("read the run book and follow it"). All the real steps live in one file in the project. You change the file, not five tasks.
- **Lock + scheduled tasks.** A late run and the next run never collide.
- **Keychain + scripts that log in by themselves.** No one pastes a token on Monday morning.
- **Scoring history + this week's scores.** "Riskier than last week" and "improved" come for free once you keep each week's snapshot.
- **Claude memory note + publishing.** One short note says where each page lives and who it is shared with, so Claude never publishes to the wrong place.

## Rules learned the hard way

1. **One definition of "active", used everywhere.** Write it in `company-profile.md` → Metric definitions. The scoring script, the dashboard and the email flows all read that one value. When it changes, recompute old weeks so history stays comparable.
2. **Only closed weeks count.** Scoring the week in progress makes everyone look quiet on Monday morning.
3. **One source of truth per fact.** One source for usage, one for "who pays", one for the user list. Write it down. "Paying" must come from one place you can point to, with a date.
4. **The team page must be checked for money before it is published.** By a script, every time, not by eye. A failed check means nothing is published.
5. **Two pages, two addresses, never swapped.** The private file never goes to the shared link. Put both addresses in the run book.
6. **Overlapping scheduled refreshes need a lock.** A late morning run and the midday run will collide one day. Take a lock first; if it is busy, skip and say so. Treat a lock older than two hours as left over from a crash.
7. **Scheduled tasks only run if the computer is on and logged in.** If it matters, put it on a server or a cloud schedule, or accept that a holiday week means no refresh. Plan the hand-over before you leave.
8. **Tokens that expire in minutes break automation.** Let the script log in by itself with a saved login, and keep that login in the operating system keychain (`code\secrets_store.py`), not in a chat or a shared file. Never print a secret in a log.
9. **A key pasted in a chat is a leaked key.** Change it at the provider.
10. **Big dashboards get slow.** Do not draw hundreds of charts on page load. Draw charts when a tab or card is opened. Inline SVG or small JS, no PNG images. (One page went from about 50 seconds to about 3 seconds this way.)
11. **Name cards honestly.** If a number is "an average of medians", do not call it "median". Add an info bubble with the definition.
12. **Keep data in one shared place.** If the private page has its own notes or tickets, the team never sees them. Put shared work (tickets, follow-ups) in the team page's storage.
13. **Hand-typed reference files go stale quietly.** Show their age on the dashboard ("contract status checked 15 days ago") and warn after two weeks.
14. **Archive, never delete.** Keep old exports and old scores. You will need them when a definition changes.
15. **External tools block you for boring reasons** (an IP not on the allow-list, a rate limit). Make that step skippable, retry next run, and say it was skipped.
16. **A "health score" with made-up weights is an opinion.** Show it, but label it, and get the team to agree before anyone acts on it.

## Set up at a new company

### Day 1
- [ ] Copy this toolkit, open `company-profile.md`, fill Section 3 (Stack map) as far as you can. `?` is fine.
- [ ] Find out where product usage lives and get one export, any format.
- [ ] Find the user list (admin page or identity tool) and get one export.
- [ ] Ask: "Is there already a dashboard people trust?" If yes, start from it, do not compete with it.

### Week 1
- [ ] Agree the Metric definitions (Section 4) with your manager: core action, active week, at risk, paying source. Write them down.
- [ ] Ask what can go on a team page and what cannot (Section 7). Put those words in the team-check list.
- [ ] Build the first warehouse from manual exports (`code\warehouse.py`).
- [ ] Build a first team page and a private page (skill `usage-dashboard`). Show it to your manager. Ask: "What would you look at every Monday?"
- [ ] Store any API key in the keychain (`code\secrets_store.py`).

### Month 1
- [ ] Run the Monday cycle four times by hand (skill `weekly-health-review`) before you automate it.
- [ ] Replace manual exports with a connector or API where it is easy.
- [ ] Add the scheduled task, the lock, and a one-page run book. Check that it runs inside your working hours (Section 9).
- [ ] Write a hand-over note: what runs, on which computer, with whose accounts, how to restart it.
- [ ] Remove or archive old dashboards that now disagree with the new one, after telling people.

## Prompts to paste

1. **First warehouse**
   > Read `company-profile.md`. Here are my exports: [files]. Build the warehouse with `code\warehouse.py`: one row per user per closed week, plus a user table and an account table. Then list (a) users in usage but not in the directory, (b) accounts with no owner, (c) the date range covered. Do not guess any definition: ask me if the profile says `?`.

2. **Two dashboards**
   > Use the `usage-dashboard` skill. Build the team page and the private page from the warehouse. Team page: no money, no contract, no notes listed in profile Section 7. Run `code\check_team_build.py` and show me its result before anything is published.

3. **Weekly automation**
   > Set up the Monday refresh as a scheduled task that only says "read docs/RUN_BOOK.md and follow it". In the run book: take the lock with `code\run_lock.py`, refresh, build both pages, check the team page, publish each page to its own address, release the lock even after an error, report in 3 lines. Never send any message.

4. **Why is this number different?**
   > The dashboard says [X] but [other tool] says [Y]. Find out why: compare source, time window, definition of active, internal/test accounts, timezone. Tell me which one matches the profile definitions, in plain words.

5. **Customer page**
   > Make a copy of the dashboard for account [name] only: no feedback text, no money, no other accounts. Hide user names unless I say otherwise. Save it as a separate file and tell me it will not update by itself.

## Example (from a past role)

At a radiology AI SaaS with ~300 active customer users across ~50 sites, usage came from an analytics API, users from an identity directory, and contract status from a CRM. Every Monday started with copying a token, running scripts by hand, and pasting numbers into a chat message. Over a few months this became: one warehouse of CSV tables that only grows; one scoring script with a single "active week" bar; a team dashboard and a private one built from the same template; a script that refuses to publish the team page if it finds money words; and scheduled tasks that refresh both pages three times a day. Two incidents shaped the rules: two refreshes started at the same minute and crashed each other (fixed with a lock), and a token that expired in minutes broke the Monday run (fixed with a saved login in the OS keychain). The biggest win was not a chart: it was the team trusting one number for "active users".
