---
name: onboarding-email-flow
description: Design a usage-based onboarding / lifecycle email sequence for new customers after go-live. Use when the user says "onboarding emails", "welcome sequence", "post-go-live email", "lifecycle flow", "activation emails", "what do we send after launch", or "draw the email flow". Produces T0 after go-live, a day 3–5 branch on usage (high → go further, low → help), the event and branching logic map, a data-gaps check, a standalone post-go-live email, and delivers it as a doc plus a flow diagram. Designs and drafts only; never sets anything to send automatically without an explicit human yes.
---

# Onboarding email flow

Read `company-profile.md` first (installed copy: `~/.claude/toolkit/company-profile.md`):
- **Metric definitions** → core action, active week (N), power user. Milestones below use these, never new numbers.
- **Customers** → account vs site vs user, languages.
- **Stack map → Email sending, User directory, Product usage data, CRM, Meeting booking link**.
- **Voice & tone**, **Brand**, **Compliance & approvals**, **Rhythm**.

## Step 1: Data gaps check (always first)

Before designing, check the inputs and list problems with counts:
- Users without an email address (or with an old export: accounts created after the export date have none).
- Users with no usage rows (never used, or created after the usage window) → they enter as ZERO, not missing.
- Staff, test, admin, shared/secretariat accounts mixed in → remove.
- No go-live / creation date per account → say what you'll use instead (first time seen in the export) and ask for the real field.
- Language per user unknown → guess from email domain only as a fallback, flag ambiguous ones.
- No owner per account (the internal person who handles escalations) → list them.
- No admin/champion per account → list them; ask the account owner.
- Replied / unsubscribed / bounced lists: where do they come from?

Output this as a short table: gap | count | fix | owner.

## Step 2: Milestones (from Metric definitions)

| Milestone | Default definition (replace with the profile) |
|---|---|
| M0 Tried | at least 1 core action |
| M1 Activated | more than a handful of core actions, over more than 2 weeks |
| M2 Habit | active weeks (≥ N) in the recent window |
| M3 Power | average ≥ 2 × N per active week |

## Step 3: The sequence

Counts **working days** from go-live (T0). Never on weekends; a step on Sat/Sun moves to Monday. Default send window: Tue–Thu, mid-morning recipient time (adjust in **Rhythm**).

| Step | When | Everyone / HIGH branch | LOW / ZERO branch |
|---|---|---|---|
| E0 | T0 (go-live) | Welcome: one first action in 2 minutes, a short video, who to contact | same |
| E1 | day 3–5 | **High usage → "Go further"**: one advanced tip, invite to power-user group / early access | **Low or zero → "Stuck?"**: setup check (install, access, mic/integration), "reply and we fix it", short call offer |
| E2 | day 7–10 | Tip from a top user in the same role | Second tip + 15–20 min call offer; tell the account owner |
| E3 | day 14 | Exit to "adopted" monthly track | Last email, then a human reaches out |
| Human | ~day 21 | — | Account owner / CSM call if still below M2 |

**Usage is re-checked before every send.** First matching rule wins:
1. Unsubscribed / bounced / replied in last 14 days → STOP.
2. Dormant or churned → STOP → human win-back (`churn-outreach`).
3. Reached M2 or more → EXIT onboarding → "go further" track.
4. No usage yet → ZERO branch.
5. Everything else → LOW branch.

Keep two lists separate: **out of onboarding** (with a destination) is not **do not contact** (only unsubscribed, bounced, replied).

Existing accounts at first run (backlog) don't get a welcome; review them as one batch and send a single re-introduction to ZERO/LOW users.

## Step 4: Write the emails

- Plain or near-plain text, under 120 words, from a named person (never no-reply), one call to action, one short video instead of a feature list.
- Subjects concrete: "Your first [core action] in 2 minutes".
- Two subject lines per email for A/B.
- Language and address from Voice & tone.
- Booking link in plain text.

## Step 5: Standalone post-go-live email

One email to send right after go-live even if no flow exists: thank them, the one first action, where help is (guide / video / booking link), who their contact is, and what happens next ("I'll check in next week"). Under 120 words. EN and the customer language if different.

## Step 6: Before launch

- Test-send every email to a few real addresses on different providers and a spam checker. Check SPF/DKIM/DMARC with whoever owns the domain.
- Check link rewriting, images-off view, mobile view.
- Agree with the manager: who presses "send" for each step (manual send is a valid v1).
- **No step sends without a human yes.** If the email tool supports automation, set each step to "draft / requires approval", or run it as a weekly list the user approves.

## Output

1. A doc (markdown, or the docs tool the profile lists) with: data gaps table, milestones, sequence table, branching rules, exit lists, all email drafts with A/B subjects, the standalone post-go-live email, launch checklist.
2. A flow diagram: a Mermaid block in the doc (template in `flow-diagram.md`), and on request an SVG/FigJam/whiteboard version.
3. Per-account state file if data is given: `flow_state_<date>.csv` (user, account, branch, next_step, next_send_date, destination, do_not_contact).
