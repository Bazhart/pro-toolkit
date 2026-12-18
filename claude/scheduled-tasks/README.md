# Scheduled task templates

Prompt templates for Claude scheduled tasks (desktop app: Code tab → Scheduled tasks → New task). Copy everything under the `---` line of a template, replace the `<PLACEHOLDERS>`, and set the schedule.

| Template | Suggested schedule | What it does |
|---|---|---|
| `weekly-review.md` | Monday, 1 hour after you start work | Weekly export, rebuild, publish, short report. Mode WEEKLY |
| `daily-refresh.md` | Workdays, morning and early afternoon | Quick refresh and republish. Mode QUICK |
| `monthly-bundle-map.md` | First Monday of the month | Runs the `bundle-map` skill and reports what to fix |

## Placeholders
| Placeholder | Example |
|---|---|
| `<PROJECT_FOLDER>` | `~/work/usage-monitoring` (Mac) or `%USERPROFILE%\usage-monitoring` (Windows) |
| `<INSTRUCTION_FILE>` | `docs/AUTO_REFRESH.md` (inside the project) |
| `<PYTHON>` | Windows: `.venv\Scripts\python.exe`. Mac: `.venv/bin/python` |
| `<LANGUAGE>` | the language of your reports (English, French…) |
| `<TEAM_PAGE>` / `<PRIVATE_PAGE>` | the names of your two published pages (no links needed in the task) |
| `<BUNDLES_FOLDER>` | `~/Claude-work/bundles` |

## Rules for every task
1. **Keep the task short.** The steps live in `<INSTRUCTION_FILE>` in the project. The task says "open that file and follow mode X". One fix = one file to edit.
2. **Lock first, release last.** First step: `run_lock.py acquire --mode <MODE>`. Exit 3 = another run is going: do nothing, don't release, report "skipped". Last step: `run_lock.py release`, even after a failure. A lock older than 2 hours is treated as a crash and taken over.
3. **Hard rules in every task:** never send emails, never write to the CRM, never edit code, never publish the private file to the team address, never print tokens or keys. If something fails in a way the file does not describe: stop, publish nothing more, report.
4. **Run once by hand** ("Run now") and accept the permissions it asks for. Otherwise it stops at the first question next time.
5. **It only runs when the PC is on and the Claude app is open.** A task missed while the laptop slept may start late, at the same time as the next one: that is why the lock exists.
6. **Inside working hours only** (see the company profile → Rhythm). Somebody must be able to read the report.
7. **Short report at the end:** 3 lines max, then any problem and what the user has to do.
8. **Before leaving a job:** list your tasks and switch them off once the colleague's run (see `handover-kit`). Two PCs must never publish to the same page.

## Jobs that must run when you are away
Desktop scheduled tasks are tied to your laptop. For "every hour, always", use:
- Windows: Task Scheduler (a `.bat` that runs the script).
- Mac: launchd (a `.plist` in `~/Library/LaunchAgents`) or `cron`.
- A server or cloud: cloud scheduled agents, n8n, Make, Zapier, a CI schedule.
Scripts run there must read secrets from the OS keychain or the platform's secret store, never from a file in a synced folder.
