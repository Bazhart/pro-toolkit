# Pro toolkit — Customer Success, Growth & AI building with Claude Code

Everything I built with Claude Code in my last role (CSM on a B2B AI SaaS), rewritten so it works at **any company, with any tools**. No old customer data, no old company names, no secrets.

It works with Salesforce or HubSpot or a spreadsheet. With Brevo or Mailchimp or "I send it by hand". The tools change; the method stays.

Visual overview: open `docs/overview.html` in a browser.

## How it works in one picture

```
company-profile.md  ← the ONE file you fill at each new company (stack, metric definitions, tone, brand, routing)
        │  every skill and playbook reads it first
        ▼
playbooks/   how I do each job, step by step (10 guides)
skills/      Claude Code skills that do the work (18 of mine + 11 generic ones)
code/        Python scripts with plug-in "adapters" for any CRM / email tool / usage source (32 tests)
claude/      session-export hook, scheduled-task templates, agents
LESSONS-LEARNED.md   38 rules that cost me something to learn
```

## Install (5 minutes)

**Mac / Linux**
```
cd pro-toolkit
bash install.sh
```

**Windows**
```powershell
cd pro-toolkit; powershell -ExecutionPolicy Bypass -File .\install.ps1
```

The installer never overwrites what you already have (add `--force` / `-Force` to update). It puts skills in `~/.claude/skills`, everything else in `~/.claude/toolkit`, and adds 3 lines to `~/.claude/CLAUDE.md` so Claude knows the toolkit exists.

## First day at a new company

1. Open Claude Code in your work folder.
2. Type **`/new-company-setup`**. Claude asks a few plain questions at a time and fills `company-profile.md`: which CRM, where usage data lives, what "active" means, your tone, the brand, who gets bugs.
3. Agree the **metric definitions** (section 4 of the profile) with your manager, in writing.
4. Follow the **first 30 days** plan in `playbooks/00-cross-workflows.md`.

## The playbooks

| # | Playbook | In one line |
|---|---|---|
| 00 | Cross-workflows | The map: the weekly cycle, version migrations, feedback → fix, new account launch, countering a competitor, keeping memory, first 30 days |
| 01 | Data & dashboards | Pull usage, build one local warehouse, two dashboards (team + private), quick data answers |
| 02 | Customer feedback loop | Triage in-product feedback, route it, tickets, low-rating rates, clear bug reports |
| 03 | Adoption & account health | Who uses it, how much, categories with a reason, power users, version migration, account audits |
| 04 | Retention & outreach | Monday pick of 5–8 people on usage only, short emails, sent log, onboarding flows, client replies |
| 05 | Enablement & training content | Deck → interactive tutorial, quick-start kit, tips library, manual, translations, tutorial videos |
| 06 | Market intel & pricing | Verified competitor grids, demo video analysis, one-page account sheets, partner pricing prep |
| 07 | Marketing, events & compliance | Booth, newsletter, LinkedIn visuals, brand kit, "no public number without approval" |
| 08 | AI operating system | How I run Claude Code: memory, knowledge graph, session export, scheduled tasks, connectors, secrets, publishing |
| 09 | Everyday utilities | Batch renames, folder splits, version diffs, quick Excel, call prep |

## The skills (type `/name` in Claude Code, or just describe the job)

| Job | Skill |
|---|---|
| Start at a new company | `new-company-setup` |
| Monday health cycle | `weekly-health-review` |
| Usage dashboard (team + private) | `usage-dashboard` |
| Quick data question | `data-question` |
| Audit users vs usage (beta groups, old version, no email) | `account-audit` |
| Who to contact this week + emails | `churn-outreach` |
| Reply to a customer thread in my voice | `client-email-reply` |
| Feedback triage, tickets, bug reports | `feedback-triage` |
| Onboarding / lifecycle email flow | `onboarding-email-flow` |
| Message to manager / devs / team chat | `stakeholder-message` |
| Training content from a deck, translations, videos | `training-content-builder` |
| Competitor battlecard | `competitor-battlecard` |
| Pilot impact report | `impact-report` |
| Apply the company brand | `brand-kit` |
| Visit / training notes → clean summary | `field-notes` |
| Translate controlled documents | `regulated-translation` |
| Map everything I've built | `bundle-map` |
| Leave a role cleanly | `handover-kit` |

**Generic skills included** (in `vendor-skills/`, see `claude/third-party-skills.md`; licences in `THIRD-PARTY-NOTICES.md`): prototype, watch, explainer-film, email-toolkit, email-marketing, paid-ads, commit-push-pr, pr-shepherd, design-audit, opensource-pipeline (+ 4 agents), graphify.

## The code (optional)

`code/` is a small Python kit: warehouse → health scoring → feedback rates → outreach drafts → dashboards → safety check. It runs on fake demo data out of the box:

```
cd code
python -m venv .venv          # then activate it
pip install -r requirements.txt
python run_weekly.py --demo
```

To plug a new tool (HubSpot, Mixpanel…), you write one small adapter file. CSV works for everything from day one. See `code/README.md`.

## Not in here, on purpose
- Career tools (job-apply, CVs, cover letters): they live in the separate career kit.
- Any data, names, links or files from my last company.

## Before you share any of this publicly
Run `/opensource verify` and add your old company's words to the denylist (company profile, section 7).
