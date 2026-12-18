# Pro toolkit

**Claude Code tools for Customer Success, Growth and AI building.**

Run a weekly account health review, pick who to re-engage, triage product feedback, build usage dashboards, write customer emails in your own voice, produce training content and competitor battlecards. All of it from one Claude Code setup that adapts to the company you work at.

Works with Salesforce, HubSpot, Notion or a plain spreadsheet. Sends through Brevo, Mailchimp, or drafts you send yourself.

Visual overview: [`docs/overview.html`](docs/overview.html)

## How it works

```
company-profile.md   one file per company: stack, metric definitions, tone, brand, routing
        │            every skill and playbook reads it first
        ▼
playbooks/           step-by-step guides for each part of the job (10)
skills/              Claude Code skills that do the work (18, plus 11 bundled generic skills)
code/                Python kit with plug-in adapters for any CRM, email tool or usage source
claude/              session-export hook, scheduled-task templates, agents
LESSONS-LEARNED.md   38 operating rules for CS and growth work
```

The tools change from one company to the next. The method stays the same.

## Install

**macOS / Linux**
```bash
git clone https://github.com/Bazhart/pro-toolkit.git
cd pro-toolkit && bash install.sh
```

**Windows (PowerShell)**
```powershell
git clone https://github.com/Bazhart/pro-toolkit.git
cd pro-toolkit; powershell -ExecutionPolicy Bypass -File .\install.ps1
```

The installer never overwrites existing files (`--force` / `-Force` to update). Skills go to `~/.claude/skills`, everything else to `~/.claude/toolkit`, and three lines are added to `~/.claude/CLAUDE.md` so Claude knows where to look.

## Getting started

1. Open Claude Code in your work folder.
2. Run **`/new-company-setup`**. Claude asks a few questions at a time and fills `company-profile.md`: which CRM, where usage data lives, what "active" means, tone of voice, brand, who handles bugs.
3. Agree the metric definitions (section 4 of the profile) with your manager, in writing.
4. Follow the 30-day plan in `playbooks/00-cross-workflows.md`.

## Playbooks

| # | Playbook | Covers |
|---|---|---|
| 00 | Cross-workflows | Weekly cycle, version migrations, feedback to fix, new account launch, competitive response, first 30 days |
| 01 | Data & dashboards | Usage pulls, a local warehouse, team and private dashboards, quick data answers |
| 02 | Customer feedback loop | Triage, routing, ticket statuses, low-rating rates, clear bug reports |
| 03 | Adoption & account health | Usage categories with a reason, power users, version migration, account audits |
| 04 | Retention & outreach | Weekly selection of 5–8 people on usage, short emails, sent log, onboarding flows |
| 05 | Enablement & training | Deck to interactive tutorial, quick-start kit, manual, translations, tutorial videos |
| 06 | Market intel & pricing | Verified competitor grids, demo video analysis, account one-pagers |
| 07 | Marketing, events & compliance | Events, newsletters, LinkedIn visuals, brand kit, claim approvals |
| 08 | AI operating system | Memory, knowledge graph, session export, scheduled tasks, connectors, secrets, publishing |
| 09 | Everyday utilities | Batch renames, version diffs, quick spreadsheets, call prep |

## Skills

Type `/name` in Claude Code, or describe the job.

| Job | Skill |
|---|---|
| Set up at a new company | `new-company-setup` |
| Weekly account health review | `weekly-health-review` |
| Usage dashboard (team and private builds) | `usage-dashboard` |
| Ad-hoc data question | `data-question` |
| User directory vs usage audit | `account-audit` |
| Weekly re-engagement list and emails | `churn-outreach` |
| Reply to a customer thread in your voice | `client-email-reply` |
| Feedback triage, tickets, bug reports | `feedback-triage` |
| Onboarding / lifecycle email flow | `onboarding-email-flow` |
| Message for a manager, developers or team chat | `stakeholder-message` |
| Training content, translations, tutorial videos | `training-content-builder` |
| Competitor battlecard | `competitor-battlecard` |
| Pilot impact report | `impact-report` |
| Apply the company brand | `brand-kit` |
| Visit and training notes to clean summary | `field-notes` |
| Controlled document translation | `regulated-translation` |
| Map everything built with Claude | `bundle-map` |
| Hand a process over to a colleague | `handover-kit` |

**Bundled generic skills** (`vendor-skills/`): prototype, watch, explainer-film, email-toolkit, email-marketing, paid-ads, commit-push-pr, pr-shepherd, design-audit, opensource-pipeline (+ 4 agents), graphify. Licences in [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md).

## Code kit

A small Python pipeline: warehouse → health scoring → feedback rates → outreach drafts → dashboards → safety check. Runs on demo data out of the box.

```bash
cd code
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_weekly.py --demo
```

CSV works for every source from day one. Connecting HubSpot, Salesforce, Mixpanel or another tool means writing one small adapter file. Nothing is ever sent without explicit confirmation. See [`code/README.md`](code/README.md).

## Licence

MIT. Bundled third-party skills keep their own licences, see [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md).
