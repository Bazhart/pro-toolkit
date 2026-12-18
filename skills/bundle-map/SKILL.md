---
name: bundle-map
description: Inventory everything built with Claude (session transcripts in ~/.claude/projects or exported markdown chats, skills, agents, scripts, scheduled tasks, published pages) and organise it into bundle sheets, one per toolbox, with fixed sections (Tools / Workflows / What works together / Related conversations / Links / Gaps & ideas), an index with the cross-toolbox workflows, and an interactive HTML bundle map (nodes = bundles, links, click for details, "fix first / unused / missing"). Use when the user types /bundle-map, asks "what have I built?", "map my tools", "update my bundles", "where is everything", or for the monthly refresh.
---

# Bundle map

Goal: one place that says what exists, where it lives, how pieces connect, and what to fix. Refresh monthly.

Read `~/.claude/toolkit/company-profile.md` (Compliance: what may appear on a shared page).

## Where to write
- Ask once, then remember (memory note): the bundles folder, e.g. `~/Claude-work/bundles/`.
- Files: `00-index.md`, `01-<bundle>.md` … `NN-<bundle>.md`, `bundle-map.html`.
- A personal bundle (career, private projects) goes in a separate personal folder, never in the work folder or the map shared with others.

## Step 1. Collect (read only)
| Source | Where |
|---|---|
| Exported chats | the export hook's work folder (see `~/.claude/toolkit/hooks/export_sessions.config.json`, key `out_dir`) |
| Raw transcripts (if no export) | `~/.claude/projects/*/*.jsonl`: read title, date, first prompts, tools used. Skip sidechains |
| Skills | `~/.claude/skills/*/SKILL.md` (+ `skills-archive/`), plugin skills listed in the session |
| Agents | `~/.claude/agents/*.md` |
| Scheduled tasks | `~/.claude/scheduled-tasks/*/SKILL.md` |
| Hooks | `~/.claude/settings.json` → `hooks` |
| Scripts and projects | project folders the user names; `README`, `docs/`, script names |
| Published pages | artifacts list (titles, who they are shared with) |
| Connectors | the connectors / MCP tools available in this session |
| Graph | `graphify-out/GRAPH_REPORT.md` if it exists |

For a big history, split the reading across sub-agents by month or by folder, each returning: tools found, what they do, dates, which session.

Count usage: how many sessions mention each skill / script / page. Zero = "unused".

## Step 2. Group into bundles
- Default bundles follow the playbooks: data & dashboards, customer feedback, adoption & account health, retention & outreach, enablement & content, market intel & pricing, marketing/events/compliance, AI operating system, (personal, separate).
- Merge or split to fit what really exists. 6–10 bundles. Each tool lives in ONE bundle; links show the rest.
- Propose the grouping to the user in a short table before writing.

## Step 3. Write each bundle sheet
Same headings in every sheet, in this order:

```
# Bundle: <name>
Updated <date>.

## In one sentence

## Tools
| Tool | Type (script / skill / agent / scheduled task / hook / page / connector / file) | Where it lives | What it does (1 line) | Status (active / old / never used / abandoned) |

## Workflows
### Workflow: <name>
When: ...
1. ...

## What works together
- A + B: why

## Related conversations
- `<date>_<title>_<id>.md`: one line

## Links
- **<other bundle>**: what connects them

## Gaps & ideas
- **Fix first** / **Unused** / **Missing** / **Risk**: one line each
```

Rules: plain words, short lines. Use generic `~` paths. No secret values, ever. Strike through (`~~old~~`) what changed instead of deleting history, with the date of the fix.

## Step 4. Write the index (`00-index.md`)
- "Start here" list (3–4 lines).
- Table of bundles: # | bundle | file | in short | size (tools, workflows).
- How the bundles chain (numbered list).
- Cross-toolbox workflows: name, bundles involved (A → B → C), 4–6 steps.
- What works best together.
- Fix first (numbered). Installed but never used. What the graph is missing.

## Step 5. The HTML map (`bundle-map.html`)
One self-contained file (no internet needed, no external scripts), openable by double-click.
- Nodes = bundles (size by number of tools, colour by health: ok / has fix-first / mostly unused).
- Edges = links between bundles (thicker = more shared tools or workflows).
- Click a node: side panel with the one-sentence summary, tools (with status), workflows, gaps.
- A "Cross workflows" view: pick a workflow, its path lights up across nodes.
- Three filter chips: **Fix first**, **Unused**, **Missing**.
- Header: last updated date, counts (bundles, tools, workflows, sessions read).
- Use the brand colours from the profile if set (`brand-kit`), else a calm neutral palette. Works in light and dark.
- Preview it in the browser pane and fix layout problems before handing over.

If the user wants a link: publish as a **private** artifact. For a team version, first remove personal bundles, money, customer names and internal links (check **Compliance → What can go on a shared/team page**), then publish separately. Never overwrite the team page with the private one.

## Step 6. Monthly refresh
- Re-read only what changed since the date in `00-index.md` (new exported chats, skills, tasks).
- Update sheets in place; strike through what is fixed; move new tools in.
- Re-flag: unused for 60+ days → propose archive (move to `~/.claude/skills-archive/`, never delete).
- Regenerate the HTML. If graphify is installed, run `graphify update` on the bundles folder.
- End with a 5-line report: new tools, fixed, still to fix first, unused, missing.

A scheduled task template exists: `~/.claude/toolkit/scheduled-tasks/monthly-bundle-map.md`.
