---
name: impact-report
description: Measure the value of a pilot, POC or new customer with KPIs that come from usage data (adoption, volume, active weeks, feature uptake, before/after) instead of asking customers to time themselves, then build a one-page impact report and a customer-facing dashboard page. Use when the user says "pilot results", "POC review", "impact report", "show the value to the customer", "QBR numbers", "customer dashboard page", or "how do we prove ROI".
---

# Impact report

Prove value with numbers the product already records. Customers rarely time themselves, and when they do, the data is thin and disputed.

## Before you start

1. Read `~/.claude/toolkit/company-profile.md`:
   - **Metric definitions** (core action, active week, power user, at risk, dormant). Use them exactly. Never invent a new definition silently.
   - **Stack map** (where usage data and the user directory live, how Claude reaches them).
   - **Customers** (account vs site vs user).
   - **Compliance & approvals** (what can be shown to a customer, what can be public).
   - **Brand** (then load `brand-kit`).
2. Ask: which account, pilot start and end dates, goals agreed at the start (if any), and who will read the report.

## Step 1: Choose KPIs (usage-derived first)

Pick 4 to 6. Prefer the top of this list.

| KPI | How to compute | Why it works |
|---|---|---|
| Adoption | Users with at least 1 core action / users invited | Shows reach |
| Active users per week | Users meeting the active-week threshold, per closed week | Shows habit, not curiosity |
| Volume | Core actions per closed week (total and per active user) | Shows real use |
| Active weeks | Number of closed weeks each user was active | Shows stickiness |
| Feature uptake | Share of active users using each key feature | Shows depth |
| Power users | Users above the power-user threshold | Names your champions |
| Before / after | Same metric before and after a change (training, new version, new feature) | Shows cause, carefully |
| Time-to-first-value | Days from account open to first core action | Shows onboarding quality |
| Customer quotes | Verbatims from feedback or visits, with permission | Shows the human side |

Only add self-reported KPIs (time saved, satisfaction) if the customer already collects them, or as a short optional survey. Label them "self-reported".

Rules:
- Only **closed** weeks count. Never score the week in progress.
- 1 to 2 quiet weeks are often holidays. Say so, don't flag them.
- Before/after needs the same length windows and a note on what else changed.

## Step 2: Pull and check the data

1. Pull usage for the account and period from the source in the Stack map.
2. Match users to the directory (who is invited, who is real, test accounts removed).
3. Check data quality: missing weeks, test users, duplicate accounts. List anything odd.
4. Show the user the raw table before building anything.

## Step 3: One-page impact report

Structure (one page, branded with `brand-kit`):
1. Title: "<Pilot / account code> · Impact <period>".
2. Goal recap (what we agreed to measure, in one line).
3. 3 to 4 big numbers (KPI tiles) with a short plain-language label each.
4. One trend chart: active users or volume per closed week. Use the `dataviz` skill if available.
5. Feature uptake bar (optional).
6. What worked · what's blocking · next steps (3 bullets each max).
7. A one-line method note: data source, period, definitions used, "closed weeks only".
8. Footer: confidentiality level, date, author.

Format: page or PDF for sharing, Word if the company standard is Word.

## Step 4: Customer-facing dashboard page

1. A single page the customer can open: same KPIs, refreshed on a schedule if the data allows.
2. Show only this customer's data. Never another customer's name or numbers.
3. Use user names only if the customer admin is allowed to see them; otherwise show counts.
4. No revenue, contract or pricing figures on any customer or shared page.
5. Add the method note and the "last updated" date.

## Step 5: Review before sending

- [ ] Definitions match the profile exactly
- [ ] Closed weeks only; holiday weeks explained
- [ ] Test accounts removed
- [ ] No other customer's data; no money figures
- [ ] Every claim that will be public (case study, post, slide) approved by the person in **Compliance & approvals**
- [ ] The customer contact has seen the numbers before any public use

## Rules

- Usage data first. Don't make customers time themselves.
- Never change a metric definition inside a report. If it must change, agree it with the manager and update the profile.
- Before/after is "associated with", not "caused by", unless the design allows it.
- An internal impact number is not a public claim. Public use needs approval.
