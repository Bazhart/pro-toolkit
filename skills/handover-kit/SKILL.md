---
name: handover-kit
description: Prepare a clean handover when leaving a role or passing a process to a colleague. Inventories what runs on your PC and accounts (scheduled tasks, OS schedulers, secrets, published pages, repos, shared folders, connectors, email-tool settings), writes a handover guide (install on a new PC for Windows and Mac, commands, known failures, business rules), builds a neutral team version with no personal info, separates personal and career files, and drafts the handover email to the colleague. Use when the user says "I'm leaving", "handover", "passation", "hand this over to <colleague>", "my last day is", or "someone else will run this now".
---

# Handover kit

Goal: the day you leave, nothing silently stops, nothing private leaks, and your colleague can run everything from their own PC and accounts.

Read `~/.claude/toolkit/company-profile.md` first (Compliance, Routing, Rhythm).

## Plain rules
- Plain words, short sentences. Write for a colleague who is not a developer.
- Never copy secret values anywhere. List secret **names** and where they live. The colleague types them in person or creates their own.
- Do not stop, delete or change anything yourself. Propose; the user does or says yes.
- Ask first: who takes over (role), the last day, and which processes are in scope.

## Step 1. Inventory (what runs on me)
Look, don't guess. For each item record: name, what it does, where it lives, schedule, owner account, what breaks when the user's PC or accounts are gone.

| Area | Where to look |
|---|---|
| Claude scheduled tasks | `~/.claude/scheduled-tasks/*/SKILL.md`, or the scheduled-tasks tools (list) |
| OS schedulers | Windows: `Get-ScheduledTask` (non-Microsoft paths). Mac: `launchctl list` + `~/Library/LaunchAgents`. Linux/Mac: `crontab -l` |
| Automation platforms | n8n / Make / Zapier scenarios owned by the user (ask) |
| Secrets | Windows Credential Manager (`cmdkey /list`, names only), macOS Keychain (`security dump-keychain` names only, or ask), `.env` files in projects (keys only, never values), `store_secrets.py --check` if present |
| Published pages | Artifacts owned by the user (list them), Notion public pages, dashboards in BI tools. Note who each is shared with |
| Repos | Local git repos (`git remote -v`), GitHub/GitLab repos on the personal account |
| Shared folders | Project folders on OneDrive / Google Drive / SharePoint; what is only on the local disk (not synced) |
| Connectors on my account | CRM, email tool, docs, chat. Which ones the scheduled tasks need |
| Email tool settings | Sender address, signature, booking link, IP allow-list, API key owner, templates and drafts still pending |
| Hooks and Claude setup | `~/.claude/settings.json` hooks, `~/.claude/hooks/`, memory notes, skills built for this job |
| Open items | Drafts not sent, tickets in progress, promises made to customers |

Write the inventory as a table in `handover/00-inventory.md` in the project (or a folder the user picks).

## Step 2. The handover guide (`handover/HANDOVER.md`)
Sections, in this order:
1. **In one minute**: what this does, the pages it produces, what runs on its own.
2. **What I do before leaving** (table with a "Done?" column): give edit rights on pages, transfer repos, sit together for secrets, switch off my tasks **after** theirs run (so two PCs never publish to the same page).
3. **Install on your PC**, two tracks:
   - **Windows**: copy the folder to `%USERPROFILE%\<project>`, install Python (`py -3 --version`), `py -3 -m venv .venv`, `.venv\Scripts\python.exe -m pip install -r requirements.txt`, store secrets in Credential Manager, first test run.
   - **Mac**: copy to `~/<project>`, `brew install python`, `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, store secrets in Keychain, first test run.
   - Recreate scheduled tasks (with exact schedules and the text to paste), run each once by hand and accept permissions. Windows Task Scheduler / Mac launchd for non-Claude jobs.
   - "Easier: open Claude Code in the folder and say: follow HANDOVER.md part 3 with me."
4. **What runs on its own**: table task | when | what it does. Mention the lock and what "busy" means.
5. **Useful commands**: table need | command (run from the project folder).
6. **When it breaks**: table what you see | what it means | what to do. Include: login expired, tool unreachable (IP allow-list, VPN), lock busy, safety check stopped the build, wrong page published, my account closed (republish under your account, new addresses, update tasks).
7. **Business rules to keep**: metric definitions, what the team page may never show, who to contact and when, known exceptions (accounts with low usage for a known reason).
8. **Where things are**: table what | where.
9. **Open problems on <date>**: numbered, with what to do.

## Step 3. Neutral team version
Make a copy for the team folder (e.g. a `<team>-claude-kit`):
- Remove personal info: your name in paths (`C:\Users\<you>` → `%USERPROFILE%`, `/Users/<you>` → `~`), personal email, phone, booking link, personal account names.
- Remove career or personal files and any session about them.
- Replace links to pages only you can open with "ask for a copy" or the local HTML file.
- Keep the bundle sheets, memory notes that hold team rules, skills built for the job, the export hook (optional, off by default).
- Include an installer for Windows (`install-windows.ps1`) and Mac (`install-mac.sh`) that never deletes: existing skills are moved to a backup folder.
- Run a final scan for keys, tokens, personal emails and phone numbers (use the `opensource-sanitizer` agent if available). Report PASS before sharing.

## Step 4. Separate personal and career files
- List files and folders that are personal (job search, CV, cover letters, ID documents, private notes) and sit in a work-synced folder.
- Propose moving them to a personal folder outside the work sync. The user moves them.
- Personal memory notes and personal skills stay with the user, not in the team kit.
- Remind: your work Claude account, connectors and published pages may be closed on the last day. Export what you are allowed to keep (personal items only).

## Step 5. Handover email
Draft (never send) a short email to the colleague:
- What they get and where (folder, kit, guide).
- The 3–5 things to do first, with dates (accept repo invite, edit rights on pages, 15-minute session for secrets, recreate tasks, first run).
- What stops on the last day if not done.
- Open items with owners.
- One line offering a call before the last day.
Keep it under 200 words. Use the user's voice from the profile.

## Output
1. `handover/00-inventory.md`
2. `handover/HANDOVER.md`
3. The neutral team kit folder (or a list of what to copy into it)
4. A list of personal files to move
5. The email draft in the chat
End with a checklist: done / to do before last day / to do by the colleague.
