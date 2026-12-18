---
name: usage-dashboard
description: Build or refresh an HTML usage dashboard (overview KPIs, funnel, cohort retention, per-account bars, version migration %, user lists) from the local warehouse, in two builds - a team build with no money or sensitive fields (verified by an automated check before publishing) and a private build. Use when the user says "build the dashboard", "update the dashboards", "refresh the team page", "republish", "add a card/chart/tab", or "make a dashboard from this export". Publishes as a claude.ai artifact or a static HTML file.
---

# Usage dashboard

One template, two builds, one safety check, two addresses.

## 0. Read the profile first

From `company-profile.md` (installed copy `~/.claude/toolkit/company-profile.md`):
- **Customers → Accounts vs sites vs users**: what to group by (account, site, team).
- **Metric definitions**: active week, power user, at risk, dormant, closed weeks only.
- **Compliance & approvals → What can go on a shared/team page** and **Data that must never leave the company**: this is the list of fields and words the team build must not contain.
- **Brand**: colours and fonts, if the company wants its own. Otherwise use the defaults below.
- **Stack map → Data warehouse / BI**: if the company already has a BI tool people trust, offer to build there instead of a new page.

## 1. Input: the warehouse

Read the tidy tables built by `code/warehouse.py` (CSV, SQLite or Parquet in one folder):
- `usage_user_week` (user, account, week, count)
- `dim_user` (id, name, email, account, role, version, created, internal flag)
- `dim_account` (account, owner, plan, paying status + source + date) – private build only for money fields
- latest health snapshot from `code/health.py` (category, reason, risk)

If there is no warehouse yet, build one from the user's exports first (playbook `01-data-and-dashboards`, workflow 1). Never build charts straight from a raw export that has not been cleaned (internal accounts, unmapped users).

## 2. What goes on the page

Tabs or sections (drop any that have no data):
1. **Overview** – KPI cards: active users (last closed week), active accounts, % of users active, new users, at risk, champions. Each card shows the change vs last week and an info bubble with the definition used.
2. **Funnel** – seats → ever used → used in last 4 weeks → active last week → power users.
3. **Cohort retention** – rows = month of first use, columns = weeks/months since, cells = % still active. Heatmap.
4. **Accounts** – bar per account: active users, total actions, trend arrow, concentration (share of top 3 users). Click an account to filter the whole page.
5. **Version / rollout** – % of recent users on the new version, stacked bar per account (moved / not yet), the "not yet" list, and ids on the new version never seen in usage. Say what "recent" means.
6. **Lists** – riskier this week, improved, at risk, never activated, champions. Each row: name, account, category, reason, copy-ID button.
7. **Private only** – money, plan, contract status, renewal date, owner notes, "who to contact" lists.

Filters at the top: account/site, owner, category, week range. Filters apply to every card.

## 3. Design rules (the ones that worked)

- **Bento grid of cards**: a calm grid of rounded cards of different sizes, one idea per card.
- **Calm palette**: light grey page, white cards, thin borders, colour only as a signal (red = problem, green = good, blue = "you are here / click"). One accent per area. No gradients, no glow.
- **No white-on-white and no low-contrast text**: check every text against its background, in both themes.
- **Light and dark mode**: every colour is a named CSS variable; follow `prefers-color-scheme` and add a toggle.
- **Font: Manrope** (500/700/800) from Google Fonts, system font fallback. Big numbers 24–28 px bold, titles 17–18 px, tables 13 px.
- **Fast**: no PNG charts. Inline SVG or a small JS chart drawn when its tab or card opens (lazy). Data embedded once as JSON. Aim for under 3 seconds to open.
- **Copy-ID buttons** next to every user and account id (copies to clipboard, shows "copied").
- **Honest labels**: the card name says exactly what is computed. Each KPI has a definition bubble and the date of the data.
- **Staleness warnings**: if a reference file (contract status, user directory) is older than 14 days, show a small warning on the private build.
- Escape every name from the data (no HTML injection). Protect CSV exports against spreadsheet formulas (prefix `=`, `+`, `-`, `@` with `'`).
- Optional language switch if the team works in two languages; keep all text in one dictionary file.

Always edit the **template**, never the generated HTML.

## 4. Build

```
python code/dashboard.py --private   # -> out/dashboard_PRIVATE.html
python code/dashboard.py --team      # -> out/dashboard_team.html
python code/check_team_build.py out/dashboard_team.html
```

The team build must drop money fields from the embedded data, not just hide them with CSS.

`check_team_build.py` fails (exit 1) if the team file:
- is not flagged as team build,
- has any non-empty money/contract/account-notes block in the data,
- contains currency or money words (amounts, currency codes and symbols, "invoice", "contract value", the CRM name if the profile lists it as sensitive),
- contains any string from the private reference files (notes, deal names).

Add the profile's Compliance words to its list. **If the check fails: publish nothing**, tell the user which item leaked.

If no scripts are installed, do the same yourself: build two files from one template, then search the team file for every word in the Compliance list and every money pattern, and show the result before publishing.

## 5. Test

- Open both files in a browser (local preview server or headless browser).
- Check: light and dark, phone width, filters, copy buttons, empty states, console errors.
- Compare with the live version: only the data should change unless the user asked for a design change.

## 6. Publish

Options (ask once, then note the choice in Claude memory):
- **claude.ai artifact**: publish the team file to the team address and the private file to the private address. Before each publish, read the live artifact's version and share mode and pass them back. Never put the private file on the team address. Remember that artifacts belong to the user's account: plan the hand-over when they leave.
- **Static file**: save to the shared drive (profile Stack map → Files) or a static host.
- **BI tool**: if the company has one, export the warehouse tables and rebuild the cards there.

Publishing a page that is already shared with the team counts as modifying shared content: do it only when the user asked for a refresh or a scheduled run book says so.

## 7. Report

Two or three lines: data date, both files built, team check result, where each was published (or why not).

## Hard rules

- The team build is checked by a script before every publish. A failed check blocks publishing.
- Two builds, two addresses, never swapped.
- No PNG charts; no secrets, tokens or internal URLs in the page.
- Never share the master page with a customer. For a customer, build a filtered copy for one account (no feedback text, no money, names hidden unless asked).
