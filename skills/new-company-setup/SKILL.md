---
name: new-company-setup
description: Set up the toolkit at a new company. Interviews the user a few plain questions at a time and checks which connectors and MCP tools are available, then fills ~/.claude/toolkit/company-profile.md from the template, and proposes which skills and scheduled tasks to switch on, which connectors to add, the metric definitions to agree with the manager, and a first-week plan. Use when the user types /new-company-setup, says "I just started at a new company", "set up my toolkit", "fill my company profile", or when company-profile.md is missing or mostly "?".
---

# New company setup

Goal: in about 30 minutes, the user has a filled company profile and a clear first week. Every other skill reads that profile.

## Files
- Template: `~/.claude/toolkit/company-profile.template.md` (if missing, look for `company-profile.template.md` in the toolkit folder).
- Output: `~/.claude/toolkit/company-profile.md`. If it already exists, read it and only fill the `?` and empty fields. Never wipe what is there. Back it up first (`company-profile.md.bak-<date>`).
- Playbooks: `~/.claude/toolkit/playbooks/` (00 to 08).

## How to talk
- Plain words. Short sentences. The user is not a developer.
- Ask **2–4 questions at a time**, grouped by section. Never a wall of 30 questions.
- Accept "I don't know" and write `?`. Skills will ask later instead of guessing.
- Offer examples in each question ("e.g. HubSpot, Salesforce, a spreadsheet").
- Write the answers into the file after each group, so nothing is lost if the session stops.
- Never ask for passwords, API keys or tokens. If the user pastes one: don't repeat it, don't save it, tell them to rotate it and to store it in the OS keychain.

## Steps

### 1. Look before asking (silent, 1 minute)
- List the connectors and MCP tools available in this session (names only). Note which ones look like CRM, email, docs, files, chat, data warehouse, browser, artifacts, calendar, meetings, design.
- Check which Claude account is in use if possible (or ask the user to run `/status`). Work tasks should run on the work account.
- Read the existing profile if there is one.
- Tell the user in 3 lines what you found: "I can already reach X and Y. I don't see a CRM connector."

### 2. Interview, section by section
Follow the template order. Suggested groups:
1. **Company & product**: company, product, what it does in a customer's words, business model, market, your role, what your manager cares about most.
2. **Customers**: who buys, who uses it daily, how the company groups people (account / site / user), rough numbers, customer languages.
3. **Stack map**: go row by row in groups of 4–5. For each job: the real tool (or `none` / `export only`), and how Claude reaches it (connector found in step 1 / API / CSV export / browser).
4. **Metric definitions**: explain each one in one sentence, propose the default from the template, and ask for the core action. Mark them "to agree with manager" (see step 4). Weeks Monday → Sunday, closed weeks only.
5. **Voice & tone**: languages, formal or informal, sign-off, 2–3 emails they are proud of (paste), words to never use.
6. **Brand**: colours, fonts, logo path, slide master path, likes/dislikes. "Skip for now" is fine.
7. **Compliance & approvals**: regulated industry? who approves public numbers? data that must never leave? what can go on a team page?
8. **Routing**: who gets bugs, data issues, support, commercial, marketing. Teams or roles are enough; names are optional and stay in this private file.
9. **Rhythm**: weekly review day/time, where updates are posted, monthly/quarterly reviews, working hours.
10. **Competitors**: name and one-line positioning.

### 3. Find missing connectors
- For each stack row with a real tool but no connector, search the MCP registry (if the registry tools exist) for that tool.
- Prefer official vendor connectors. Read-only first for CRM and billing.
- Do not install or connect anything yourself. List them with one line each: what it would let Claude do, read-only or not, who must approve (IT?).
- If none exists: write "CSV export" in the profile and say which export to ask for.

### 4. Metric definitions to agree with the manager
Write a short message the user can send to their manager (use `stakeholder-message` style):
- The core action, active week threshold N, power user (2 × N), at risk (3 quiet closed weeks after being active), dormant, trial only, paying customer (ONE source of truth).
- Ask the manager to confirm or change each in writing.
- Once agreed, save the definitions as a memory note with the date, and update the profile.

### 5. Propose what to switch on
A short table. Only what fits this company's stack and role:

| Switch on | Why here | Needs |
|---|---|---|
| Skills (from: weekly-health-review, usage-dashboard, data-question, account-audit, client-email-reply, churn-outreach, feedback-triage, onboarding-email-flow, stakeholder-message, training-content-builder, competitor-battlecard, impact-report, brand-kit, field-notes, regulated-translation, bundle-map) | one line each | profile fields or connectors it needs |
| Scheduled tasks (templates in `~/.claude/toolkit/scheduled-tasks/`: weekly-review, daily-refresh, monthly-bundle-map) | | a project folder, an instruction file, working hours |
| Export hook (`~/.claude/toolkit/hooks/add_hook.py`) | | a work folder and a personal folder |

Suggest archiving skills that do not fit this job (move to `~/.claude/skills-archive/`, never delete).

### 6. First-week plan
Write a day-by-day plan (Day 1 to Day 5) taken from `00-cross-workflows.md` → "First 30 days", adapted to the answers. Max 3 items per day. Include: the manager meeting on metrics, the first usage export, the first feedback triage, sidebar groups, the export hook.

### 7. Wrap up
- Show the list of fields still `?` and who could answer each.
- Save 2–3 memory notes: voice & tone, routing, metric definitions (marked "draft" until the manager agrees).
- End with: file path of the profile, connectors to request, skills to switch on, first-week plan.

## Never
- Never put the profile on a shared drive or a published page. It can contain names and internal details.
- Never invent tools or numbers. `?` is better than a guess.
- Never connect, install or send anything without the user saying yes.
