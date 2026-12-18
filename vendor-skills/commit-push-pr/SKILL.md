---
name: commit-push-pr
description: Run the repo's own checks (format, lint, typecheck, tests), then commit the current changes on a feature branch, push, and open a GitHub pull request with a clear description (and a screenshot for UI changes). Use when the user types /commit-push-pr, or says "ship this", "open a PR", "commit and push", or "put up a PR".
argument-hint: "[optional PR title or notes] [--draft]"
---

# /commit-push-pr

Take the current working-tree changes all the way to an open PR, but only after the repo's own checks pass.

## 1. Look at the state

Run these in parallel:
- `git status`, `git diff` and `git diff --staged` to see what's changing
- `git branch --show-current`, plus the default branch (`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`, falling back to `origin/HEAD`)
- `git log -5 --oneline` to match the repo's commit message style
- `gh auth status` to confirm the GitHub CLI is logged in

Stop and tell the user if:
- there are no changes and no unpushed commits (nothing to ship)
- `gh` isn't installed or authenticated (give them the `gh auth login` command)
- there are merge conflicts or a rebase is in progress

**Scan the diff for things that shouldn't be committed:** `.env` files, keys and tokens, credentials, large binaries, debug leftovers (`console.log`, `print(` debugging, `debugger`, `.only(` in tests), and stray files. Leave those out and list them for the user. Never commit secrets.

## 2. Run the repo's checks

Find the checks the project already defines. Don't invent new ones.
- **JS/TS:** `package.json` scripts such as `format`, `lint`, `typecheck`/`tsc`, `test` (run tests once, not in watch mode). Use the package manager the lockfile shows (pnpm, yarn, bun or npm).
- **Python:** `pyproject.toml`/`Makefile`/`tox.ini` tools such as ruff/black, mypy/pyright, pytest.
- **Others:** `Makefile` targets (`make lint`, `make test`), `cargo fmt --check` / `clippy` / `test`, `go vet` / `go test ./...`.
- **Pre-commit:** if there's a `.pre-commit-config.yaml`, run `pre-commit run --files <changed files>`.
- Also read `CONTRIBUTING.md`, `CLAUDE.md` or the PR template for required steps.

Run formatters first and keep their changes. If a check fails:
- Fix it if the failure is caused by these changes, then re-run.
- If it was already failing on the default branch, or the fix isn't obvious, stop and explain. **Never skip hooks (`--no-verify`) or weaken or delete tests to get green.**

If the repo has no checks, say so in the PR body.

## 3. Branch

If you're on the default branch (or detached), create a feature branch first: `<type>/<short-kebab-summary>`, e.g. `feat/search-autocomplete`. Use the branch prefix the repo already uses if there is one. If you're already on a feature branch, stay on it.

## 4. Commit

- Stage specific files by name, not `git add -A`, so excluded files stay out.
- Write the message in the repo's style (conventional commits if that's what `git log` shows): a short imperative subject (≤72 chars), then a body that says *why*, not just what.
- Split the work into a few logical commits only if the changes are clearly unrelated. Otherwise make one commit.
- End the message with whatever attribution lines the session's instructions specify.

## 5. Push and open the PR

- `git push -u origin <branch>`
- If a PR already exists for the branch (`gh pr view`), push and report its link instead of creating a new one.
- Otherwise `gh pr create --base <default> --title "<title>" --body-file <tmpfile>`. Add `--draft` if the user asked for it or checks couldn't all run. Use the repo's PR template if it has one. If not, use:

```
## What
<1–3 bullets: what changed>

## Why
<the problem or goal>

## How it was tested
<the checks you ran and their results, plus any manual verification>

## Screenshots
<UI changes only>
```

End the PR body with whatever attribution lines the session's instructions specify.

**UI changes:** if the diff touches front-end code and the app can be run, start it, screenshot or record the change in the browser, and attach it. If you can't host the image, say so in the PR body and tell the user. Don't block the PR on this.

## 6. Report

Reply with:
- the PR link (full URL)
- the branch name and commit subject(s)
- each check and whether it passed, failed, was fixed or was skipped
- anything you deliberately left out of the commit, and why

Don't merge, enable auto-merge or request reviewers unless the user asks.
