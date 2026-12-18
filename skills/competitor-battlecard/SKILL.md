---
name: competitor-battlecard
description: Build or refresh a competitor battlecard with verified facts only - fill the team's competition grid row by row with a source, date and confidence for every cell, analyse competitor demo videos with the watch skill, produce a neutral one-page "what our product lets you do" sheet for a specific account, and run a quarterly master table refresh. Use when the user says "compare us to Competitor A", "fill the competition grid", "battlecard", "a customer is testing a competitor", "analyse this competitor video", or "quarterly competitor update".
---

# Competitor battlecard

Verified facts only. Every cell has a source and a date, or says "not confirmed".

## Before you start

1. Read `~/.claude/toolkit/company-profile.md`:
   - **Competitors** (names and positioning).
   - **Company & product** (what our product does).
   - **Compliance & approvals** (who approves comparative claims and numbers).
   - **Brand** (then load `brand-kit` for any visual output).
2. Ask for: the team's existing grid (file or pasted rows), the internal pitch kit, the public brochure. If none exists, propose the default rows below.

## Default grid rows (adapt to the company)

Company basics (founded, HQ, funding, owner, recent mergers) · Target customers · Core features (one row each) · Integrations · Languages · Deployment (cloud, on-site) · Security and privacy (certifications, data location) · Regulatory status · Pricing model (model only, never figures unless public and sourced) · Support and training · Known strengths · Known weaknesses · Recent news.

## Mode 1: Fill a competitor column

For each row:

| Row | Competitor A | Source | Date checked | Confidence | Our product | Source (ours) |
|---|---|---|---|---|---|---|

- **Confidence**: `verified` (seen on their site, docs, or a public demo), `likely` (indirect source: press, review site, partner page), `claimed in demo` (they say it, not shown working), `not confirmed` (no source found).
- Read their website, FAQ, docs and pricing page in a browser. Use web search for background (funding, mergers, founders).
- Use internal sources (pitch kit, product docs) for "our product". Mark internal-only facts as `internal`.
- Never fill a gap with a guess. "Not confirmed" is a valid answer.
- At the end, list: rows where we are ahead, level, behind, and the 3 real reasons a customer would pick them.
- Ask the user to have a product colleague check the "our product" column.

Outputs:
1. Tick/cross comparison page with `brand-kit`, with "Verified on <date>" at the top.
2. PDF export of that page.
3. Spreadsheet in the team grid's format, so the user can paste rows back into the shared tool. Remind them to do it.

## Mode 2: Analyse a competitor demo video

1. Run the `watch` skill on the URL or file.
2. Save `competitor-a-demo-<date>.md`: source, date, transcript, key frames list.
3. Write 5 sections: what they demo · what they claim · what they do not show · how they talk (user's task vs feature list) · phrases worth learning from (style only, not claims).
4. Add new facts to the grid with confidence `claimed in demo` or `verified` if shown working.

## Mode 3: Account one-pager (customer-facing)

When a specific account is evaluating or testing a competitor.

1. Ask: account code (not name, if the file will be shared), features the account has or can have, their real questions or objections.
2. Write ONE page, neutral title: "What <our product> lets you do".
   - 4 to 6 benefit blocks, phrased as the user's daily task, each tied to a feature the account actually has.
   - Short FAQ (4 to 6 questions) from their real objections.
   - How to get help (contact, booking link from the Stack map).
3. **No competitor names** and no attacks. It can be forwarded.
4. Flag every number and every medical, legal or performance claim for approval by the person in **Compliance & approvals**. If no approved number exists, leave it out.
5. Suggest sending it inside a personal email (see `email-marketing` for the email), not a mass mailing.

## Mode 4: Quarterly master table

1. One table: rows from the grid, one column per competitor from the profile.
2. Re-check only cells older than 3 months or marked `not confirmed` / `likely`.
3. Output a one-page summary: what changed this quarter · what it means for us · 3 suggested actions (product, sales, CS).
4. Keep the previous quarter's table in an archive folder for comparison.

## Rules

- Source + date + confidence on every cell. No exceptions.
- Put "Verified on <date>" on every output. Competitors merge and change fast.
- Pricing: model only. No figures unless public, sourced and approved for use.
- Customer-facing material is neutral and names no competitor.
- Internal pitch kits stay internal. Don't paste them into customer documents.
- Before calling an account "lost to a competitor", check usage and billing (Paying customer definition in the profile).
- The shared team grid is the home of the truth. Always give the user rows ready to paste back.
