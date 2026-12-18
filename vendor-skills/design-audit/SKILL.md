---
name: design-audit
description: Scan recently merged (and optionally open) PRs across configured GitHub repos for front-end/UI changes, determine whether a designer was involved, and for changes that shipped without a designer, write a design review with a concrete alternative proposal. Produces a dated report; can optionally draft alternative-design PRs. Built to run as a scheduled routine. Use when the user types /design-audit or asks to "check what shipped without design", "audit UI changes", or "find frontend changes with no designer".
argument-hint: "[--since 7d] [--repo owner/name] [--draft-prs]"
---

# /design-audit

Find UI changes that shipped without a designer. Review each one and propose a better design. **By default the output is a report for the user only.** Nothing is posted, nobody is DMed, and no PRs are opened.

## 0. Load config

Read `config.json` next to this SKILL.md. If it's missing, copy `config.example.json`, ask the user to fill in `repos` and `designers`, and stop.

| key | meaning |
|---|---|
| `repos` | `["owner/name", …]` to scan |
| `designers` | GitHub handles of designers (also names/emails for matching in docs) |
| `frontend_globs` | paths that count as front-end (has defaults) |
| `ignore_globs` | paths to skip, e.g. tests, snapshots, i18n strings, lockfiles |
| `since` | lookback window, e.g. `"7d"` (CLI `--since` overrides) |
| `include_open_prs` | also audit open, non-draft PRs (default true, the best time to catch it) |
| `report_dir` | where reports go (default `~/design-audits`) |
| `draft_prs` | `false` by default. If true, open a *draft* PR with the alternative design |

Arguments override config for this run.

## 1. Collect candidate PRs

For each repo:
```
gh pr list -R <repo> --state merged --search "merged:>=<date>" --limit 200 --json number,title,author,mergedAt,url,body,labels,files
```
(and `--state open` if `include_open_prs`). Keep a PR only if a changed file matches `frontend_globs` and isn't fully covered by `ignore_globs`. Skip bot authors (dependabot, renovate) and diffs that are purely mechanical, such as renames, dependency bumps or lint-only changes.

Skip PRs already listed in a previous report in `report_dir`, unless they changed since then.

## 2. Was a designer involved?

Check each signal and record which ones you found. **Any strong signal = involved.**

**Strong:**
- A handle in `designers` reviewed, approved or commented on the PR, or is a co-author (`Co-authored-by`).
- The PR, its linked issue or its commits link a Figma/design file (`figma.com`, plus `design_link_domains` from config).
- A linked issue has a design label or is assigned to a designer.

**Weak** (mention, but not enough on its own):
- The description mentions design approval ("per design", "approved by …").
- The author is a designer.

**Other sources:** if Slack, Google Drive/Docs, Meet transcripts, Linear or Jira connectors are available in this session, search them for the PR/feature name plus a designer's name in the PR's time window, and count real design discussion as strong. List which sources were checked and which weren't available. Never claim a source was checked when it wasn't.

Classify each PR as **Designer involved**, **Unclear** or **No designer found**.

## 3. Review the "No designer found" PRs

For each one:
1. **See it.** If a preview/staging URL is in the PR (Vercel/Netlify bot comment etc.), open it in the browser and screenshot it. Otherwise use screenshots from the PR, or reason from the diff and say you couldn't see it rendered.
2. **Critique** it against the product's existing design system (tokens, components, spacing, typography, states, accessibility such as contrast, focus and labels, empty/error/loading states, copy). Be specific: name the file and the element. Rate severity: *polish*, *inconsistent*, *usability issue*.
3. **Propose an alternative.** Describe the concrete change. If the issue is more than polish, build a small standalone HTML mock of the before/after (same approach as `/prototype`) in the report folder.
4. **Be honest about confidence.** Models aren't great at design yet. Present the proposal as a starting point for a designer, not a verdict.

Only if `draft_prs` is on (or `--draft-prs` is passed): implement the alternative on a new branch in a separate worktree and open it as a **draft** PR. Title it `design-audit: alternative for #<n>`, reference the original and include the critique. Never mark it ready, request reviews or ping people.

## 4. Write the report

Write `report_dir/<YYYY-MM-DD>-design-audit.md` (plus a mocks folder if any):

```
# Design audit — <date> (since <date>)
Repos: … · PRs with UI changes: N · designer involved: A · unclear: B · no designer: C
Sources checked: GitHub reviews/links, <connectors>… · Not available: …

## Shipped without a designer
### owner/repo#123 — <title> (@author, merged <date>)
What changed · Evidence checked · Critique (severity) · Proposed alternative · Mock: <path> · Draft PR: <url or —>

## Unclear
<one line each + what evidence would settle it>

## Designer involved
<one line each + the signal found>
```

Then reply with the totals, the top 3 issues by severity, and the report path. If notifications are available (scheduled run), send a one-line summary.

## Rules

- **Read-only toward people.** No comments, DMs, @-mentions or reviewer requests. Draft any outreach text in the report for the user to send.
- Don't modify the original PRs or their branches.
- Don't flag the same PR twice across reports unless it changed.
