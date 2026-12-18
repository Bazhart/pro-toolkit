# Customer feedback loop

Turn the ratings and comments users leave inside the product into fixed bugs, better training and clear numbers, without losing a single one.

## When you need this

- The product has a "rate this" button, a thumbs up/down, a comment box or a "send to support" link, and nobody owns what comes in.
- Feedback lives in five places (a weekly Excel, a support inbox, a chat channel, a dev board) and the team asks "did anyone look at this?".
- Devs or data science say "we can't reproduce it" about customer complaints.
- Your manager asks "are things getting better or worse?" and you have no number to show.
- You visit customers on site and your notes end up nowhere.

## Tools by job (tool-agnostic)

Read the profile first: **Stack map → In-product feedback, Support / ticketing, Dev issue tracker, Team chat, Data warehouse / BI** and **Routing**.

| Job | What I used at the last company (generic words) | Works with (2–4 common alternatives) | Minimum version (only CSV + Claude + manual send) |
|---|---|---|---|
| Pull feedback out of the product | Python script calling the product's internal API, with a login token created at each run | Pendo / Hotjar export, Intercom or Zendesk export, Typeform / Google Forms, a database query | Export the feedback table to CSV once a week |
| Keep one history with no duplicates | Excel history keyed on feedback id, plus a "warehouse" folder of CSV tables (`warehouse.py`) | Google Sheets, Airtable, BigQuery / Snowflake table, Notion database | One `feedback_history.csv`; Claude merges each new export on the `id` column |
| See the latest feedback fast | Local "live" HTML page rebuilt every hour, auto-reloads every 5 minutes | Looker Studio / Metabase / Power BI tile, a Slack/Teams channel fed by the tool, Zendesk view | Ask Claude "show me feedback from the last 7 days, lowest ratings first" |
| Triage and track | Shared dashboard page with an inbox, a "create ticket" button and a 4-column board (Inbox → Investigation → In development → Done) | Linear, Jira, GitHub Issues, Trello, Zendesk, Notion board | A `tickets.csv` with columns id, feedback_ids, title, route, status, owner, opened, closed |
| Hand off to devs / data science | "Copy ticket" button that builds a paste-ready bug report | Jira / Linear / GitHub issue templates, Shortcut, Azure DevOps | `feedback-triage` skill writes the report; you paste it |
| Measure quality over time | Excel with low-rating rates per week and per site | BI tool, Google Sheets pivot, Amplitude / Mixpanel chart | Claude computes the rates from two CSVs (feedback + usage) |
| Field visit notes | Notes pasted into Claude, turned into a per-site report and an email | Notion, Confluence, CRM notes, Google Docs | One markdown file per account in a shared folder |

## Workflows

### 1. Weekly feedback review (every week, 30–45 min)
1. Export last week's feedback (closed week, Monday → Sunday) from the tool in **Stack map → In-product feedback**. If there is an API, a scheduled script can do it; protect it with `run_lock.py` so two runs never overlap.
2. Run `warehouse.py` (or ask Claude) to merge it into the history on the feedback id. Give rows with no id a stable made-up id (e.g. `legacy-<date>-<n>`) so they are never lost or doubled.
3. Run the `feedback-triage` skill on the new rows. It puts each one in a bucket: user error / product bug / data-model quality / feature request / unclear.
4. For each bucket, follow **Routing** in the profile: ticket to dev, ticket to data science, support request, or "contact the user" (CSM).
5. Move each item through the 4 statuses: Inbox → Investigation → In development → Done. One owner per ticket.
6. Group duplicates: one ticket can hold many feedback ids. Ten people hitting the same bug is one ticket with ten examples, not ten tickets.
7. Post a 3-line summary in the team channel with the `stakeholder-message` skill ("12 new, 3 bugs opened, 1 fixed, low-rating rate down").

### 2. Daily "what just came in" check (2 min)
1. Open the live "latest feedback" page (`dashboard.py` can build it, or a BI tile). It shows: today, last 7 days, lowest ratings, a "last updated" time.
2. Check the "last updated" time first. If it is old, the job stopped: look at the run log before trusting anything.
3. Anything 1-star from a key account: open it now, don't wait for the weekly review.

### 3. From one feedback to a fix
1. Open the feedback with everything around it: rating, comment, what the user put in (e.g. their dictation, their input file) and what the product gave back (the output). Compare the two side by side.
2. Ask: is it the user, the product, or the data/model? `feedback-triage` gives a first guess with a reason.
3. Look at the same user's other feedback and at their usage. One angry comment from a heavy user is different from one from a first-day user.
4. If bug or model issue: `feedback-triage` writes the report (repro steps, one real example, expected vs actual, how often, which accounts). Paste it into the tool in **Stack map → Dev issue tracker**.
5. If user error: answer with a tip, a short video or a training slot. Use `client-email-reply` for the email. Add the topic to your training content list.
6. When the fix ships, tell the users who reported it. This is the single best retention email you will ever send.

### 4. Low-rating rate (monthly, or when asked "is quality improving?")
1. Take two closed-week tables: feedback (date, account, rating) and usage (date, account, count of core actions).
2. For each week and each account, compute three rates: 1-star / total usage, 1–2 stars / total usage, 1–3 stars / total usage.
3. Divide by usage, never by number of feedbacks. Raw complaint counts go up when usage goes up; the rate tells the truth.
4. Remove internal and test accounts before sharing.
5. Show it as a weekly line per account, not one average. Use `usage-dashboard` or a spreadsheet chart.
6. Write the 3-line takeaway with `stakeholder-message`.

### 5. Field visit notes → report → email
1. Paste your raw notes into Claude right after the visit.
2. Ask for: one section per account, one line per user (what works, what blocks, what they asked for), and an overall feeling.
3. Turn requests into tickets (workflow 3) and training gaps into content.
4. Send a short recap to the sales/clinical/product team with `stakeholder-message`.

## What works well together

- **Feedback + usage in the same place**: you can compute rates and see if an unhappy user is also drifting (then `weekly-health-review` and `churn-outreach` pick it up, on usage alone).
- **Input vs output side by side**: most "the product is wrong" reports become clear in 30 seconds when you see what the user gave and what came back.
- **One ticket, many feedback ids**: shows devs the real size of a problem.
- **Paste-ready bug report + any tracker**: you don't need an integration; a good copy button (or a good prompt) is enough.
- **Scheduled pull + run lock + "last updated" chip**: fresh data without babysitting, and you notice when it stops.
- **Feedback themes → training content**: repeated "how do I…?" comments tell you what tutorial to make next.

## Rules learned the hard way

1. **Feedback does not choose who you contact for retention.** Retention lists are built on usage only. Feedback has its own channel and its own answer. Mixing them made a heavy user on holiday look like a churn risk.
2. **Know your scale before you read it.** Write down whether 5 or 1 is best. Most in-product feedback is negative (people rate when annoyed), so an average rating is misleading. Use low-rating rates and a weekly "temperature" chart.
3. **Keep every category the user picked.** An early export bug kept only the last category of each feedback. Check that multi-select fields survive your export.
4. **Every row needs a stable id.** Rows without one were lost once. Generate one if the source does not give it, and dedupe on it.
5. **Some evidence disappears.** Uploaded files and logs may be deleted by the product after a few days. Save what you need (file name, error message) into your own cache at fetch time.
6. **If the error never reaches the server, you can't find it later.** Ask devs to put the file name and the error message inside the feedback itself.
7. **Write to a temp file, then replace.** An interrupted run once cut the history file in half. Keep yesterday's copy.
8. **One run at a time.** Two scheduled runs at once corrupted state. Use `run_lock.py`; if locked, skip this run.
9. **Show "last updated" everywhere.** A silent failure (expired password, changed token) looks exactly like "no new feedback".
10. **One place for triage.** Two dashboards with two databases meant tickets made in one were invisible to the team. Pick one shared place.
11. **Simplify the triage until people use it.** Five buttons became four, then one "Create ticket" + a 4-column board. Use plain status names ("Investigation", "In development"), not jargon.
12. **Test every route once for real.** Dev, data science and CSM routes should each be walked end to end before you rely on them.
13. **Don't let the week picker stop at the last usage week.** Feedback can be newer than usage data; it was hidden once.
14. **Health or personal data in comments**: check **Compliance & approvals** before sending text to any AI tool or putting it on a shared page.

## Set up at a new company

**Day 1**
- [ ] Fill **Stack map → In-product feedback, Support / ticketing, Dev issue tracker** and **Routing** in the profile.
- [ ] Find out where feedback lands today and who reads it (often: nobody).
- [ ] Get one export (even a CSV by hand) of the last 3 months.
- [ ] Write down the rating scale (which end is best) and the list of categories.

**Week 1**
- [ ] Run `feedback-triage` on the 3-month export. Share the 5 biggest themes with your manager.
- [ ] Agree the 4 statuses and who owns each route (dev, data science, support, CSM).
- [ ] Agree one bug-report format with the dev lead (use the template in `feedback-triage`).
- [ ] Check **Compliance & approvals**: can feedback text go to Claude? Can it go on a shared page?

**Month 1**
- [ ] Weekly review running every week, same day (**Rhythm**).
- [ ] History file with stable ids and dedupe; usage table next to it.
- [ ] First low-rating-rate chart per account, shared with the team.
- [ ] A "latest feedback" view with a "last updated" time.
- [ ] Close the loop: at least one "we fixed what you reported" email sent.

## Prompts to paste

1. **Triage a batch**
   > Read `company-profile.md`, then use the feedback-triage skill on `feedback_export.csv`. Only rows from the last closed week. Put each in a bucket with a one-line reason, group duplicates into tickets, and tell me which route each ticket takes per the Routing section. Don't create anything in any tool, give me the list.

2. **One bug report for devs**
   > Here is a user comment, what they put in, and what the product returned: [paste]. Write a bug report for the dev team: title, steps to reproduce, one real example, expected vs actual, how often (from the history file), accounts affected. Plain words, no blame, under 200 words.

3. **Low-rating rates**
   > Using `feedback.csv` (date, account, rating) and `usage.csv` (date, account, count), compute per closed week and per account: 1-star / usage, 1–2 stars / usage, 1–3 stars / usage. Remove test and internal accounts. Give me a table and a 3-line summary I can post to my manager.

4. **Visit notes**
   > Here are my raw notes from today's customer visits: [paste]. Make a short report: one section per account, one line per user (what works, what blocks, what they want), then the top 3 requests overall. Then draft a 5-line recap for the team using the stakeholder-message skill.

5. **Close the loop**
   > These feedback ids were fixed in the last release: [list]. For each user who reported them, draft a 3-line email telling them it's fixed, using client-email-reply rules and the Voice & tone section. Drafts only.

## Example (from a past role)

At a B2B SaaS used by doctors, users could rate each generated document from 1 to 5 stars and add a comment. Feedback went into a weekly Excel that few people opened. I built a pull that ran every hour, a history with stable ids, and a shared page where the team could open a feedback, see what the doctor dictated next to the final document, and press one "Create ticket" button. Tickets moved Inbox → Investigation → In development → Done, and a "copy ticket" button gave devs a paste-ready report. Showing low ratings divided by usage (not raw counts) made the trend clear: the rate fell several times over a few months while usage grew about four times. One lesson: a whole batch of failed file uploads never reached our servers, so the file names were lost for good; we asked the devs to put the file name and error inside the feedback itself.
