---
name: pr-shepherd
description: Shepherd the user's open GitHub PRs toward merge. Each pass fixes failing CI, resolves merge conflicts, addresses review comments, and flags PRs that are stuck waiting on a reviewer. Designed to run on repeat via /loop ("/loop /pr-shepherd"), but one pass works on its own. Use when the user types /pr-shepherd, or asks to "babysit", "shepherd", "get my PRs green", or "keep my PRs moving".
argument-hint: "[repo or PR numbers] [--reply] [--stale-days N]"
---

# /pr-shepherd

One **pass** over the user's open PRs. Fix what can be fixed, flag what needs a human, then report briefly. Under `/loop`, each pass ends with "sleeping until the next pass".

## Arguments

- **Scope:** by default, the current repo and PRs authored by the user (`gh pr list --author @me --state open`). The user can name another repo (`owner/repo`) or specific PR numbers (`#134 #128`).
- `--reply`: also post short replies on review threads you addressed. **Off by default.** Without it, write the replies into the report for the user to post.
- `--stale-days N`: how long a review request can sit before you flag it. The default is 1 business day.

## Hard rules

- **Only touch PRs the user authored**, or ones they named explicitly. Never push to someone else's branch.
- **Never merge, approve, enable auto-merge, close PRs, or dismiss reviews** unless the user explicitly asked in chat.
- **Never force-push.** Resolve conflicts by merging the base branch into the PR branch, not by rebasing.
- **Never skip hooks, delete or weaken tests, or mark checks as skipped** to get a PR green.
- **Nothing outward-facing without permission:** no comments, @-mentions, Slack/DMs or reviewer requests unless the user passed `--reply` or explicitly asked. Draft them in the report instead.
- **Don't disturb the user's working tree.** Do each PR's work in its own git worktree (`git worktree add <scratch>/pr-<n> <branch>`) and remove it when done. If the user is already on that branch locally with uncommitted changes, skip that PR and say why.

## One pass

### 1. Collect

```
gh pr list --author @me --state open --json number,title,headRefName,baseRefName,isDraft,mergeable,reviewDecision,updatedAt,url
```

For each PR, gather the check status (`gh pr checks <n>`), mergeability, review threads and comments (`gh pr view <n> --comments` and `gh api repos/{owner}/{repo}/pulls/<n>/comments`), and the requested reviewers with when they were requested.

Sort the PRs into: **failing CI**, **conflicts**, **changes requested / unresolved comments**, **waiting on review**, **green and ready**, and **draft** (by default, only report drafts).

### 2. Fix: failing CI

- Read the failure itself, not just the job name: `gh run view <run-id> --log-failed`. Then read the relevant test and the diff.
- **If this PR caused the failure,** fix the root cause, run the relevant check locally, commit with a message like `fix: <what>`, and push.
- **If it's flaky or unrelated** (it also fails on the base branch, or an infra or timeout error), re-run it once with `gh run rerun <id> --failed`. If it fails again, flag it and don't retry repeatedly.
- **If the fix needs a product decision** or is large, don't guess. Flag it with your diagnosis.

### 3. Fix: merge conflicts

Merge the base branch into the PR branch in its worktree. Resolve conflicts by understanding both sides, not by blindly choosing one. Run the checks, commit the merge, and push. If a conflict is ambiguous (logic that both sides changed), stop and flag it with the exact files and hunks.

### 4. Fix: review comments

- For each unresolved comment with a clear, actionable request, make the change, run the checks, and push. Keep a note of the commit that addresses it.
- If a comment is a question, disagrees with the approach, or the right change isn't obvious, **don't change the code**. Draft a reply for the user.
- With `--reply`, post short factual replies on the threads you addressed, such as "Fixed in abc1234 — moved the reset into `clearSelection()`". Don't resolve threads unless the repo's convention is for the author to resolve them.

### 5. Flag: stale reviews

If a PR is green, has no unresolved comments, and its review request is older than `--stale-days`, list it under **needs a nudge** with the reviewer's handle and a one-line draft nudge. Only send it if the user asked, using whatever channel they named.

### 6. Report

Keep it short, one block per PR you worked on, like:

```
#134 had a failing check: stale selection wasn't cleared on unmount.
  Patched src/filters/…, pulled the duplicated reset into one helper.
  npm test 24/24 · all checks passing → green and ready.
#128 merged main to resolve conflict in api/client.ts · checks running.
#131 needs you: reviewer asked to rename the endpoint; affects the
  public API, so I didn't change it. Draft reply: "…"
Needs a nudge: #129 waiting on @alex for 3 days. Draft: "…"
Pass 1 done. Sleeping until the next pass.
```

PRs with nothing to do get one summary line, e.g. "#120, #122 unchanged (waiting on review, <1 day)".

## Under /loop

- Remember across passes (in this conversation) what you've already tried, so you don't re-run the same flaky job, re-flag the same PR, or redo a fix that was rejected.
- **Pacing:** check back soon (~5–10 min) while CI you just triggered is running. When everything is waiting on humans, back off to ~30–60 min.
- **Stop the loop** when there are no open PRs left in scope, or when every remaining PR is blocked on a human. Say so instead of sleeping forever.
