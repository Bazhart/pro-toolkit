# Cross workflows

The big jobs that use several playbooks at once. Start here, then open the playbook for each step.

## The playbooks

| # | Playbook | In one line |
|---|---|---|
| 01 | `01-data-and-dashboards.md` | Pull usage, keep one warehouse, build a team dashboard and a private one |
| 02 | `02-customer-feedback-loop.md` | Turn in-product ratings and comments into tickets, fixes and numbers |
| 03 | `03-adoption-and-account-health.md` | Who is active, power user, at risk, dormant; version migrations |
| 04 | `04-retention-and-outreach.md` | Pick who to contact each week, write and send, track replies |
| 05 | `05-enablement-and-training-content.md` | Starter kits, tutorials, prompt libraries, videos |
| 06 | `06-market-intel-and-pricing.md` | Competitor comparisons, battlecards, pricing models |
| 07 | `07-marketing-events-and-compliance.md` | Events, newsletters, visuals, approval before public claims |
| 08 | `08-ai-operating-system.md` | Memory, graph, scheduled tasks, connectors, skills, secrets |

Everything reads `~/.claude/toolkit/company-profile.md` first. The metric words below (active week, power user, at risk, dormant) are defined there, in **Metric definitions**.

## How the playbooks chain

One data chain feeds almost everything:

1. **Adoption (03)** pulls usage each week and labels every user.
2. **Data (01)** stores it in one warehouse and builds the dashboards.
3. **Feedback (02)** adds ratings and comments on top, every day.
4. **Retention (04)** reads the labels to pick who to contact.
5. **Enablement (05)** gives what you send (kits, tutorials, prompts).
6. **Market intel (06)** explains odd numbers (low usage because a site is testing a competitor, not leaving).
7. **AI OS (08)** runs the whole thing: schedule, memory, graph, publishing.

---

## 1. The weekly cycle

**Playbooks:** 03 → 01 → 02 → 04 → 08
**Skills:** `weekly-health-review`, `usage-dashboard`, `feedback-triage`, `churn-outreach`, `stakeholder-message`
**When:** every week, on the day in **Rhythm → Weekly review**. 60–90 minutes the first time, 20 minutes once automated.

1. **Usage** (03): export last week's usage. Closed week only (Monday → Sunday). Never score the week in progress.
2. **Warehouse** (01): merge the export into the warehouse on stable ids. No duplicates, nothing lost.
3. **Dashboards** (01): rebuild the team page (no amounts) and the private page. Run the team safety check. Publish each to its own fixed address.
4. **Feedback** (02): triage new feedback, open or update tickets, check the low-rating rate.
5. **Outreach** (04): pick 5–8 people to contact, from usage only. 1–2 quiet weeks = leave them alone; 3+ = contact. Draft, you review, you send.
6. **Publish** (08 + `stakeholder-message`): post a 3-line update in the team channel with the dashboard link.

Automate steps 1–3 with a scheduled task (template: `weekly-review.md`). Keep steps 4–6 human.

## 2. Migrating users to a new product version

**Playbooks:** 03 → 01 → 04 → 05
**Skills:** `data-question`, `usage-dashboard`, `churn-outreach`, `training-content-builder`, `onboarding-email-flow`

1. **Who is on which version** (03): get the list from the user directory (export of accounts and versions).
2. **Measure** (01): add "% migrated" to the dashboard. Count only users active in the last 4 weeks, or the number looks worse than it is. Add a "not migrated yet" list.
3. **Nudge** (04): short email to the not-migrated active users, with a booking link. One clear action.
4. **Help** (05): send the new-interface guide, the starter kit and a 2-minute video. Same screenshots and words in all three.
5. Re-check the % every week until the target is reached. Then remove the old-version tile.

## 3. From feedback to improvement

**Playbooks:** 02 → 01 → 05 (→ 06)
**Skills:** `feedback-triage`, `data-question`, `training-content-builder`, `competitor-battlecard`

1. **Receive** (02): feedback comes in (live page, weekly review).
2. **Triage** (02): user error / product bug / data-model quality / feature request / unclear. One owner. Route as in **Routing**.
3. **Track** (02 + 01): ticket moves Inbox → Investigation → In development → Done. Low-rating rate on the dashboard shows if it worked.
4. **If it is a usage problem** (05): fix it with a tutorial, a prompt in the prompt library, or a line in the starter kit. Then tell the user.
5. **If a competitor is named** (06): add it to the battlecard.
6. Close the loop: tell the person who complained what changed.

## 4. Launching a new customer account

**Playbooks:** 05 → 03 → 01 → 04
**Skills:** `onboarding-email-flow`, `training-content-builder`, `usage-dashboard`, `impact-report`, `churn-outreach`, `account-audit`

1. **Go-live readiness** (05): checklist before day one (accounts created, access works, hardware/settings, who is the champion, training date).
2. **Kit** (05): starter kit, tutorials, settings guide. Onboarding email flow switched on.
3. **Tracked** (03 + 01): check the account appears in the user list and the adoption tracker in week 1. If it doesn't, the data is wrong, not the customer.
4. **Customer page + impact report** (01): a page for that customer only (their numbers, no one else's) and, after the pilot, a one-page impact report. Check with **Compliance** before sharing numbers outside.
5. **Outreach if usage drops** (04): the account goes into the weekly selection like everyone else. Same rule: 3+ quiet weeks.
6. Run `account-audit` at 30, 60 and 90 days.

## 5. Countering a competitor

**Playbooks:** 06 → 05 → 07
**Skills:** `competitor-battlecard`, `training-content-builder`, `brand-kit`, `regulated-translation`

1. **Compare** (06): `competitor-battlecard` builds the comparison (page + PDF). Watch the competitor's demo video with the `watch` skill to get facts, not guesses.
2. **Account sheet** (05): a one-page "why us, for you" for the account that is testing them, using their own usage.
3. **Visuals** (07): in company colours with `brand-kit`.
4. **Approval** (07): any public number or claim goes to the approver in **Compliance & approvals** first. In a regulated industry, use `regulated-translation` for translated claims.
5. On the dashboard, tag the account "testing competitor". Low usage there is not churn. Don't send it a generic "we miss you" email.

## 6. Keeping memory of everything

**Playbooks:** 08 → all
**Skills:** `bundle-map`, `field-notes`, `handover-kit`

1. **End of session**: the export hook saves the chat as markdown (work and personal folders apart, secrets masked).
2. **Graph**: `graphify update` adds it to the knowledge graph.
3. **Rules**: lasting rules and decisions go to memory notes the moment you say them.
4. **Bundle sheets**: when a tool is built, add one line to the right sheet. `bundle-map` once a month redraws the map and lists "fix first / unused / missing".
5. **Field notes**: after a customer visit or call, `field-notes` turns your notes into a per-account file.
6. **Leaving**: `handover-kit` turns all of the above into a handover guide.

---

## First 30 days at a new company

The goal: by day 30, the weekly cycle runs, your manager agreed the metrics, and you have shipped one useful thing.

### Days 1–3: set up (playbook 08)
- Install the toolkit. Run `/new-company-setup` to fill the company profile. Leave `?` where you don't know.
- Install the export hook. Create sidebar groups that match the playbooks.
- Connect what you can, read-only: CRM, docs, browser. Note the rest as "CSV export" in the stack map.
- First memory notes: voice and tone, routing, working hours.

### Days 4–10: understand the data (playbooks 01 and 03)
- Find the core action (the one thing that means "they used it"). Ask: "where is it logged and how do I get it?"
- Get one usage export, even by hand. Run `data-question` on it.
- Draft the metric definitions (active week, power user, at risk, dormant, paying). **Agree them with your manager in writing.** Save as a memory note.
- Build a first private dashboard with `usage-dashboard`. Don't share it yet.

### Days 11–17: listen to customers (playbooks 02 and 04)
- Find where feedback lives. Run `feedback-triage` on the last month.
- Run `account-audit` on the 5 biggest or most at-risk accounts.
- Collect 2–3 emails you are proud of into **Voice & tone**. Try `client-email-reply` on real threads (it drafts; you send).
- First weekly selection with `churn-outreach`, sent by hand.

### Days 18–24: content and market (playbooks 05, 06, 07)
- List the training content that exists and the gaps. Build one missing piece with `training-content-builder`.
- `competitor-battlecard` for the 1–2 competitors customers name most.
- `brand-kit` from the company's colours, fonts and slide master.
- Find out who approves public numbers. Write it in **Compliance & approvals**.

### Days 25–30: automate and share (playbooks 01 and 08)
- Publish the team dashboard (team version only, safety check on).
- Switch on the weekly scheduled task with a lock and an instruction file.
- First `/graphify` and first `bundle-map`.
- Send your manager a one-page "first 30 days" with `stakeholder-message`: what you found, the 3 biggest risks, what runs now, what you will do next month.

## Skills in this toolkit

| Skill | Used in |
|---|---|
| `weekly-health-review` | Weekly cycle |
| `usage-dashboard` | Weekly cycle, migration, new account |
| `data-question` | Migration, feedback, first 30 days |
| `account-audit` | New account, first 30 days |
| `client-email-reply` | Any customer email |
| `churn-outreach` | Weekly cycle, migration, new account |
| `feedback-triage` | Weekly cycle, feedback to improvement |
| `onboarding-email-flow` | New account, migration |
| `stakeholder-message` | Weekly cycle, first 30 days |
| `training-content-builder` | Migration, feedback, competitor, new account |
| `competitor-battlecard` | Competitor, feedback |
| `impact-report` | New account |
| `brand-kit` | Competitor, any visual |
| `field-notes` | Memory, customer visits |
| `regulated-translation` | Competitor, any translated claim |
| `new-company-setup` | Day 1 |
| `handover-kit` | Leaving a role |
| `bundle-map` | Memory, monthly |
