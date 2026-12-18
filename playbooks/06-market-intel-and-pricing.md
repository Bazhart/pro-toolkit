# Market intel and pricing

Know what competitors really do, answer "why you and not them?" for a specific account with verified facts, and keep pricing and partner work organised and checked.

## When you need this

- A customer or prospect hesitates between your product and a competitor.
- A trial site quietly starts testing a competitor (low usage, but no churn yet).
- A competitor posts a demo video or a big announcement.
- Sales asks for a one-page comparison before a meeting.
- A new partner or reseller arrives and you need a pricing simulation or an onboarding path.
- Your manager wants a quarterly view of the market.

## Tools by job (tool-agnostic)

| Job | What I used at the last company (generic) | Works with (alternatives) | Minimum version |
|---|---|---|---|
| Team competition grid | A shared wiki table, one column per competitor | Confluence, Notion, Google Sheets, Excel, Airtable, Klue, Crayon | One row per capability, one column per competitor |
| Read competitor sites | Claude in a browser (pages, FAQ, pricing page, docs) | Any browser, website archive | Source URL and date per fact |
| Background (funding, mergers, founders) | Web search + fetch | Crunchbase, LinkedIn, press releases | Source and date |
| Competitor demo videos | `watch` skill (frames + transcript) | Manual viewing + notes | Transcript file + 5 key observations |
| Comparison page | Tick/cross page in brand colours, exported to PDF and spreadsheet | Claude artifact, Google Slides, Canva, Word | One page, "verified on" date |
| Account one-pager | Neutral "what our product lets you do" sheet + short FAQ | Word, Google Docs, PDF, email | One page |
| Pricing simulation | Model page or spreadsheet per partner or offer | Excel, Google Sheets, Causal, Claude artifact | Inputs, assumptions, outputs clearly split |
| Supplier/partner register | Owner per partner, contract territories and models | Spreadsheet, CRM custom object | Owner + contract date + territory |
| Internal sales arguments | Internal pitch kit (not for customers) | Sales enablement tool, wiki | One file, marked internal |

## Workflows

### 1. Fill a competitor column (battlecard)
1. Open the team grid. Find the empty column or the stale cells.
2. Run `competitor-battlecard`. It reads the competitor's site and public sources, row by row.
3. Every cell gets: answer, source, date, confidence (verified / likely / not confirmed).
4. Compare with your internal pitch kit. Use your own product's real facts only.
5. Ask a colleague who knows the product to check the "our product" cells.
6. Publish a tick/cross page with `brand-kit`, plus a PDF. Copy rows back into the team grid yourself.
7. Write a "verified on" date at the top. Competitors change fast (mergers, new features).

### 2. Analyse a competitor demo video
1. Run `watch` on the video URL or file.
2. Save the transcript and key frames in a dated file.
3. Note: what they show, what they claim, what is not shown, and how they talk (user's task or feature list?).
4. Add facts to the battlecard with confidence "claimed in demo".
5. Steal good writing habits, not claims. Example: talking about the user's daily task instead of features works well in emails too.

### 3. A specific account is looking at a competitor
1. Check usage data first (see the impact-report and adoption playbooks). Is it low usage, or a real move?
2. Run `competitor-battlecard` in account mode. It builds a neutral one-page "what our product lets you do" sheet for that account.
3. Only list features the account actually has or can have. No attacks on the competitor by name in customer-facing material.
4. Add a short FAQ with the account's real questions.
5. Check claims against Compliance & approvals in the company profile before sending.
6. Send it with a personal email (see `email-marketing`), not as a mass mailing.

### 4. Pricing simulation for a partner or offer
1. Start from the company's pricing strategy (ask your manager for the official document).
2. Build the model with inputs, assumptions and outputs on separate tabs.
3. Check contract territories and commercial model in the partner register.
4. Check who owns the partner relationship.
5. Mark the model "draft, internal" until finance or management approves. Never put numbers in a public or shared page without approval.

### 5. New partner onboarding
1. Follow the company's partner onboarding path (or write one: contract, technical setup, training, launch, review).
2. Add the partner to the pipeline update.
3. Build a short product training with `training-content-builder`.
4. Track deployment in the CRM (see Stack map).

### 6. Quarterly master table
1. Once a quarter, run `competitor-battlecard` in "master table" mode for all competitors in the Competitors section of the company profile.
2. Only re-check rows marked "not confirmed" or older than 3 months.
3. Share a one-page summary: what changed this quarter, what it means for us, what we should do.

## What works well together

- Team grid + browser + internal pitch kit: the base of every comparison.
- Comparison page + PDF + spreadsheet: same content, three formats (web, sending, wiki).
- Battlecard → account one-pager: the analysis feeds the customer sheet directly.
- `watch` + competitor demo + your own emails: competitor intel also improves your writing.
- Pricing model + contract audit + partner owner: price, rights and owner of the same partner in one place.
- Usage data + competitor watch: a drop in usage at one site can mean a competitor trial, not churn.

## Rules learned the hard way

- **Only verified facts.** Every cell has a source and a date, or says "not confirmed". Never fill a gap with a guess.
- **Put a "verified on" date on every comparison.** A competitor merged mid-year and half the old analysis was wrong.
- **Update the team grid yourself.** Claude made great comparison pages, but the shared team table was never updated. If it isn't in the team's tool, it doesn't exist for them.
- **Customer-facing = neutral.** Say what your product lets them do. Don't attack a competitor by name in a document that can be forwarded.
- **No public number without compliance approval.** A time-saving percentage from a conference poster still needs approval before it goes on a slide or a post.
- **Internal pitch kits are internal.** Never paste their content into a customer document without checking.
- **Check billing before you panic.** A "lost to competitor" site may never have been a paying customer. Check the Paying customer definition in the profile.
- **Personal projects stay out.** Keep side research out of company folders and graphs.
- **One master table, refreshed quarterly**, beats ten one-off comparisons nobody maintains.

## Set up at a new company

**Day 1**
- Fill the Competitors section of the company profile (name → one-line positioning).
- Ask where the team's competition grid lives and who owns it.
- Ask for the internal pitch kit and the public brochure.

**Week 1**
- Read every competitor's site once. Start the battlecard with sources and dates.
- Ask sales and support: which competitors come up most, in which accounts, with which objections?
- Fill Compliance & approvals: who approves comparative claims and numbers?

**Month 1**
- Finish one battlecard per main competitor, reviewed by a product colleague.
- Watch the top 3 competitor demo videos with `watch`.
- Make one account one-pager for a live deal or an at-risk account.
- Set a quarterly reminder for the master table.

## Prompts to paste

1. "Use `competitor-battlecard` for Competitor A. Use the rows of our grid: `<file or pasted rows>`. For each row give: answer, source URL, date checked, confidence (verified / likely / not confirmed). Never guess."
2. "Use `watch` on `<video URL>`. Give me: what they demo, what they claim, what they don't show, how they talk about the user's job, and 3 phrases worth learning from (style, not claims)."
3. "Account `<account code>` is testing Competitor A. Using our battlecard and the features this account actually has (`<list>`), write a neutral one-page 'what our product lets you do' sheet plus a 5-question FAQ. No competitor names. Flag any sentence that needs compliance approval."
4. "Build a pricing simulation for `<offer>` with three tabs: inputs, assumptions, outputs. Use placeholders for every price. Mark it 'Draft · internal'."
5. "Quarterly refresh: for each competitor in the Competitors section of my company profile, re-check only cells older than 3 months or marked 'not confirmed'. Give me a one-page 'what changed and what it means for us'."

## Example (from a past role)

A specialist user abroad told me he was choosing between our reporting tool and a local start-up (Competitor A). I filled our team's competition grid row by row with Claude, checking each line on the competitor's site and marking what was not confirmed. The real difference turned out to be "made by local specialists", not features, and our answer was a localisation plan, not a feature war. When a trial site later started testing another competitor, usage data plus a short neutral sheet of what our product let them do, sent with a personal email, kept the conversation open. The lesson: my comparison pages were good, but I never copied them back into the team's own grid, so the team didn't benefit. Update the shared tool.
