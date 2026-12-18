# AI operating system

How I run Claude Code as my work OS: it remembers what I decided, finds what I built, runs the boring jobs on a schedule, and never leaks a secret. This is the layer under every other playbook.

## When you need this

- You start at a new company and want Claude to know your tools, rules and voice from week one.
- You have built many things with Claude and can no longer find them ("where was that script?", "which chat had the pricing table?").
- You correct Claude the same way twice. That rule should be written down once.
- A weekly job (export, refresh, publish) depends on you remembering to do it.
- You have 40 skills installed and don't know which ones you use.
- You are leaving a role and must hand over what runs on your PC (see the `handover-kit` skill).

## Tools by job (tool-agnostic)

Read the profile first: **Stack map** (all rows), **Compliance & approvals**, **Rhythm → My working hours**.

| Job | What I used | Works with alternatives | Minimum version |
|---|---|---|---|
| Find anything I built | Knowledge graph (`graphify`) over exported chats, bundle sheets and docs | Cursor codebase index, ChatGPT Projects files, Notion AI Q&A, Obsidian graph | A folder of markdown files + "search this folder for X" |
| Keep every chat as a file | `export_sessions.py` SessionEnd hook: one markdown file per session, secrets masked, work and personal in separate folders | ChatGPT data export, Cursor chat history export, manual copy into Notion | Run `export_sessions.py --all` once a month |
| Remember rules and preferences | Claude memory notes (one note per rule) + an index file | ChatGPT custom instructions / memory, Cursor rules, Notion AI pinned page | One `rules.md` file you paste at the start of a chat |
| Know what each toolbox contains | Bundle sheets (one per toolbox, fixed sections) + a visual bundle map page | Notion wiki, Confluence space, Miro board | One markdown table: tool, what it does, where it lives |
| Find old conversations | Sidebar groups in the Claude app (one group per toolbox) | ChatGPT Projects folders, Cursor chat tabs, bookmarks | Good chat titles: `<toolbox> - <what>` |
| Run jobs on a schedule | Claude scheduled tasks (desktop app) that follow a written instruction file | n8n / Make / Zapier, cron (Mac/Linux), Task Scheduler (Windows), launchd (Mac), cloud scheduled agents | A calendar reminder + one prompt you paste |
| Reach company tools | Connectors / MCP servers: CRM (read-only), browser, artifacts, docs | Zapier / Make actions, native AI add-ons (CRM copilots), CSV exports | Export a CSV and drop it in the chat |
| Reuse know-how | Skills (a folder with `SKILL.md`), grouped into a few toolkits | Cursor rules, ChatGPT custom GPTs, saved prompt library in Notion | A `prompts.md` file with your best prompts |
| Share a page with the team | Published artifacts (private by default), team version and private version | Notion public page, Google Sites, Looker Studio, Netlify drop | An HTML file sent by email or on the shared drive |
| Keep secrets safe | OS keychain (Windows Credential Manager / macOS Keychain) read by scripts | 1Password / Bitwarden CLI, cloud secret manager, `.env` file outside sync folders | A `.env` file that is never synced, shared or pasted |
| Publish my work in a portfolio | `opensource-pipeline` skill (fork → sanitize → package) | Manual review + `gitleaks` / `trufflehog` scan, GitHub secret scanning | Copy the project, delete data and `.env`, search for names and keys by hand |

## Workflows

### 1. Keep memory of everything (automatic, 0 min a day)
1. Install the export hook once: `python ~/.claude/toolkit/hooks/add_hook.py --out-dir "~/Claude-conversations/work" --personal-dir "~/Claude-conversations/personal" --personal-words "cover letter" "job application"`.
2. At the end of each session the hook writes `<date>_<title>_<id>.md` into the work folder, or the personal folder if a personal word appears. Keys, tokens and passwords are masked.
3. Sessions with a `private_words` word are not exported at all. They are listed in `_skipped.txt`.
4. The hook drops a `.needs_update` flag. When you see it (or once a week), run `graphify update` on the work folder.
5. Never move or rename the exported files: the graph cache depends on the path.

### 2. Ask the graph instead of searching (2 min)
1. First time: `/graphify <folder>` on the folder with your exported chats, bundle sheets and docs.
2. Then ask: `graphify query "how did we decide who to contact on Mondays?"`.
3. Open `graphify-out/graph.html` to explore. `GRAPH_REPORT.md` lists the main topics.
4. Files graphify cannot read (slides, files outside the folder): ask Claude to convert them to text into an `imported-files/` folder, then update.
5. Keep junk out with a `.graphifyignore` (exports, `.env`, video frames, the hook's log, ID documents).

### 3. Save a rule the moment you give it
1. When you correct Claude or state a lasting rule, say "remember this".
2. Claude writes one memory note: type (profile / feedback / project / reference), the rule, why, and how to apply it.
3. It adds one line to the index (`MEMORY.md`).
4. What to save: preferences ("plain language", "short sentences"), rules ("only closed weeks count", "team page never shows amounts"), decisions ("active week = N core actions, agreed with manager on <date>"), where things live.
5. What not to save: customer data, secrets, one-off facts, anything from a meeting unless you ask.
6. Once a month run `consolidate-memory` to merge duplicates and fix stale notes.

### 4. Bundle sheets and the bundle map (monthly, 30 min)
1. Run the `bundle-map` skill. It reads exported chats, skills, scripts and published pages.
2. It writes one sheet per toolbox with the same sections: **Tools / Workflows / What works together / Related conversations / Links / Gaps & ideas**.
3. Plus an index (`00-index.md`) with the cross-toolbox workflows and a "fix first" list.
4. Plus an interactive HTML map: one node per toolbox, links between them, click for details, flags for "fix first / unused / missing".
5. When you build a new tool, add it to the right sheet the same day. One line is enough.

### 5. Sidebar grouping (weekly, 5 min)
1. One sidebar group per toolbox (same names as the bundle sheets) plus "Personal".
2. Say "update the groups": Claude lists new sessions and files them by title.
3. Vague titles: Claude reads the session, then renames it `<toolbox> - <what>`.
4. Claude cannot move scheduled-task runs, pinned sessions, or sessions still running. It tells you which.

### 6. Scheduled tasks (set up once, then check the reports)
1. Write the steps in an instruction file inside the project (e.g. `docs/AUTO_REFRESH.md`), not in the task. The task only says "open this file and follow mode X".
2. Start from the templates in `~/.claude/toolkit/scheduled-tasks/` (weekly review, daily refresh, monthly bundle map).
3. Typical rhythm: weekly export Monday morning; quick refresh morning and early afternoon on workdays; bundle map first Monday of the month.
4. Every task starts with a lock (`run_lock.py acquire`) and ends with `release`, even after a failure. "Busy" = another run is going: skip, it is not an error.
5. Run each task once by hand ("Run now") and accept the permissions, or it stops at the first question.
6. Desktop scheduled tasks only run when the PC is on and the app is open. A late task can start at the same time as the next one: that is why the lock exists.
7. For jobs that must run when you are away, use a server-side scheduler (cloud scheduled agent, n8n, cron on a server), not your laptop.

### 7. Connectors and MCP servers
1. List what is connected: ask Claude "which connectors and MCP tools do you have?".
2. Missing one? Search the registry ("search the MCP registry for HubSpot"). Prefer the vendor's official connector.
3. CRM: start read-only. Writes go through you.
4. Browser: the built-in browser for pages you build and preview; Chrome (with your logins) only for sites you are signed into.
5. Artifacts: for pages you publish. Docs connector: for documents people comment on.
6. Write in the company profile how Claude reaches each tool (connector / API / CSV / browser).

### 8. Skills and plugins
1. Few toolkits, not many skills: group 20 small skills into one toolkit with a `modules/` folder (e.g. `email-toolkit`).
2. Archive, don't delete: move old skills to `~/.claude/skills-archive/`. Keep cloned sources in `~/.claude/skill-sources/`.
3. Before installing a third-party skill or plugin: Claude reads it first (licence, scripts, network calls, what it installs). Then you say yes.
4. Never install a hook from someone else that logs or uploads your sessions. Read every hook line by line.
5. If Node or a tool is blocked by IT, ask IT. Don't work around security software.
6. Every quarter: list skills never used and archive them. The `bundle-map` skill flags them.

### 9. Publish a page (team vs private)
1. Artifacts start private. Share only on purpose.
2. Build two versions from the same data when needed: a team page (no amounts, no contracts, no personal data) and a private page.
3. Add a check script that blocks the team build if it contains money or names that must not be there (see **Compliance → What can go on a shared/team page**).
4. Always republish to the same address. Never publish the private file to the team address. Compare file sizes after publishing.
5. Pages belong to your account. Before you leave, transfer them or let a colleague republish them (see `handover-kit`).

### 10. Secrets
1. Never paste a key, token or password in the chat. If it happens: rotate it at the provider the same day.
2. Scripts read secrets from the OS keychain (Python `keyring`: Windows Credential Manager, macOS Keychain). A `.env` is only a fallback and is never synced or committed.
3. Store them with a small `store_secrets.py` (masked input). `--check` tells where each secret is, never its value.
4. Typing a secret on someone else's PC: sit together, they type it. Never by email or chat.

### 11. Open-source a project for your portfolio
1. Run `opensource-pipeline` on a copy, never on the original.
2. Forker: copies, strips secrets, replaces internal names with placeholders, makes `.env.example`.
3. Sanitizer: scans again (keys, personal data, internal URLs, company names). Must say PASS.
4. Packager: README, licence, setup script.
5. You read the result. Check: no customer names, no colleague names, no internal URLs, no real data, no revenue. Ask your manager if the code itself belongs to the company.

## What works well together

- **Export hook + graphify + memory notes**: nothing gets lost, with no effort from you.
- **Bundle sheets + graph + bundle map**: sheets feed the graph, the map shows them on one page.
- **Instruction file + scheduled task + lock**: the task stays two lines long; fixes go in one file; runs never collide.
- **OS keychain + scheduled tasks**: jobs run unattended without anyone pasting a token.
- **Team page + safety check script**: you can share widely without fear.
- **Company profile + every skill**: change the profile, every skill adapts.
- **Sidebar groups = bundle names**: one vocabulary everywhere.

## Rules learned the hard way

- A key pasted once in a chat stays in the raw history. The hook masks copies, not the original. Rotate it.
- Two scheduled runs started at the same time and fought over the same files. Add a lock from day one. A lock older than 2 hours counts as a crash and can be taken over.
- Scheduled tasks on a laptop stop when you leave. List them before your last day.
- The steps a task follows must live in a file in the project, not in the task text. Otherwise you edit five tasks for one fix.
- Scripts that only worked in one IDE: the IDE was adding the project folder to the path silently. Make scripts set their own path.
- A team page once nearly carried private amounts. A check script now blocks the build.
- Two Claude accounts (work and personal) behave differently: connectors may not work on the personal one. Check `/status` before a work task.
- Too many small skills = none get used. Group them into toolkits.
- A third-party "helpful" MCP server was not installed because it could not be verified. Say no when in doubt.
- graphify does not read slide decks. Convert them to text first.
- Moving exported chat files breaks the graph cache. Pick the folder once.

## Set up at a new company

**Day 1**
- Install the toolkit (`install.ps1` on Windows, `install.sh` on Mac).
- Run `/new-company-setup` to fill `~/.claude/toolkit/company-profile.md`.
- Install the export hook with a work folder and a personal folder.
- Check which Claude account is logged in (`/status`).

**Week 1**
- Connect the CRM read-only, the docs tool and the browser. Search the MCP registry for the rest.
- Create sidebar groups that match the playbooks (data, feedback, adoption, retention, content, market, marketing, AI OS, personal).
- Store any API key in the OS keychain. Write `store_secrets.py --check` into your notes.
- Write the first memory notes: metric definitions agreed with your manager, voice and tone, routing.

**Month 1**
- First `/graphify` on your work folder. First `bundle-map`.
- Switch on 1–2 scheduled tasks (weekly review, daily refresh) with a lock and an instruction file.
- Archive skills you won't use in this job.
- Decide what a team page may show, write the check, publish the first team page.

## Prompts to paste

- "Remember this as a rule: <rule>. Save it as a memory note with why and how to apply it."
- "Search my exported conversations and the graph: where did I build <thing>, and what did we decide?"
- "Run bundle-map. Then tell me the 3 things to fix first and the tools I never used."
- "Update my sidebar groups with this week's sessions. Rename vague titles."
- "Read this skill/plugin before installing: <link>. Tell me what it runs, what it sends over the network, and its licence. Don't install yet."
- "Create a scheduled task from the template `daily-refresh.md`: project folder <path>, instruction file <file>, days Mon–Fri, 9:15 and 13:00. Run it once now."
- "Check this file for anything that must not go on the team page: amounts, names, internal links."
- "Prepare <project> for my public portfolio with opensource-pipeline. Show me the sanitizer report before anything is published."

## Example

At my last company the whole weekly cycle ran on this layer. Three scheduled tasks rebuilt two dashboards on workdays: a weekly export Monday morning, and a quick refresh each morning and early afternoon. Each task was two lines: "open the instruction file, follow mode WEEKLY or QUICK". The steps, the hard rules (never send email, never write to the CRM, never publish the private page to the team address) and the lock lived in one file in the project. When two runs collided one afternoon, the fix was one lock script and one paragraph in that file. Secrets sat in the Windows keychain, so nobody pasted tokens. Every session ended up as a masked markdown file, the graph grew to a few thousand nodes, and nine bundle sheets plus a bundle map made the handover take an afternoon instead of a week.
