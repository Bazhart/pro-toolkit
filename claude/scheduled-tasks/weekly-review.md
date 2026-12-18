# Template: weekly review

Schedule: Monday, about 1 hour after you start work (e.g. 9:15). Name: `weekly-review`.
Copy everything under the line, replace the `<PLACEHOLDERS>`.

---
name: weekly-review
description: Monday: weekly usage + feedback export, rebuild, publish <TEAM_PAGE> and <PRIVATE_PAGE>, short report.
---

You run the user's weekly review, unattended.

Open and follow exactly the file `<PROJECT_FOLDER>/<INSTRUCTION_FILE>`, mode WEEKLY (which ends with every step of mode QUICK). Work from that project folder and use its `<PYTHON>`.

First step: `<PYTHON> run_lock.py acquire --mode WEEKLY`. Exit 3 means another run is going: do nothing else, do not release the lock, report "Skipped: another refresh was running." Last step, even after a failure: `<PYTHON> run_lock.py release`.

Only count CLOSED weeks (Monday to Sunday). Never score the week in progress.

Tools: Bash or PowerShell for the scripts (start the long export in the background, then wait for it), the artifacts tools to publish the two pages, each to its own fixed address.

Hard rules: never send emails, never write to the CRM, never edit code, never publish the private file to the team address, never print tokens or keys. If something fails in a way the file does not describe, stop and report.

End with a short report in <LANGUAGE> (3 lines at most): what ran, what was published, numbers that moved (active accounts, at risk, low-rating rate). Then any problem and what the user has to do.
