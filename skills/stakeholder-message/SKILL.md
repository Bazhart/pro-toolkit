---
name: stakeholder-message
description: Turn a messy situation into a short, clear internal message for a manager, developers, data science, or a team Slack/Teams channel. Use when the user says "explain this to my manager", "describe this bug for data science / the devs", "Monday update message", "write a Slack post", "short note sharing this Excel", "how do I tell the team", "summarise this for leadership", or pastes notes, logs, numbers or a thread and wants an internal message. Plain words, facts first, then what you need from them. Drafts only; never posts.
---

# Stakeholder message

Read `company-profile.md` first (installed copy: `~/.claude/toolkit/company-profile.md`):
- **Company & product → My manager and what they care about most**.
- **Stack map → Team chat, Dev issue tracker, Files**.
- **Rhythm → Where the weekly update is posted**.
- **Compliance & approvals → What can go on a shared/team page** (e.g. no revenue amounts, no customer health data, no customer names in public channels).

## Steps

1. **Who is it for and where?** Manager (DM/email), devs, data science, whole team channel, leadership. If unclear, ask in one line, or pick the most likely and say so.
2. **Pull out the facts** from the paste: what happened, when, how many, who is affected, what was already done. Drop opinions, history and anything the reader doesn't need.
3. **Find the ask.** What do you need from them: a decision, a fix, a review, nothing (FYI)? With a date if there is one.
4. **Write it** in the shape for that reader (below).
5. **Check against Compliance**: no amounts, customer names or personal data where they're not allowed. Replace with "Clinic A", counts, or "see attached".
6. Show the draft ready to paste. Say "Not posted." Never post or send without an explicit yes on that exact message.

## Shapes

**Manager update (DM or email)** — 3–6 lines
```
[One-line headline: the situation in plain words]
- What happened: …
- Impact: [who / how many / since when]
- Done so far: …
- Next: …
Need from you: [decision / nothing, FYI] by [date]
```

**Bug for devs** — use `feedback-triage/bug-report-template.md` if it's from feedback; otherwise:
```
[What breaks, where]
Steps: 1… 2… 3…
Expected: …  Actual: …
Seen: [n times, since date, version]   Example: [id]
Already checked: …
Ask: [fix / look / tell me if it's known]
```

**For data science** — same as devs, plus 2–3 examples of the pattern, input vs output side by side, and the question you want answered ("is this a model issue or a data issue?").

**Monday / weekly team post** — 5 lines max, emoji-free unless the channel uses them
```
Week [n] — [product/area]
- Usage: [one number + direction, no amounts if not allowed]
- Feedback: [new / bugs opened / fixed]
- Outreach: [contacted / replied / came back]
- Watch: [one risk]
Details: [link or "attached"]
```

**Short note sharing a file (Excel, deck, report)**
```
Hi [name], here's [what the file is] for [period/purpose].
Key point: [one line].
[Optional: Tabs X and Y are internal, remove before sharing outside.]
[Ask, if any.]
```

**Leadership / skip-level** — headline first, one number, one risk, one decision needed. No jargon, no tool names.

## Style rules

- Facts first, then the ask. The first line must make sense alone.
- Short sentences, everyday words. No "synergy", "leverage", "circle back".
- Numbers: one or two, rounded, with the direction (up/down since when). Never revenue or amounts unless the profile says that channel allows it.
- Say what you don't know: "Cause not confirmed yet."
- No blame. "The upload failed" not "the devs broke uploads".
- One message = one topic. Two topics → two messages.
- Match the channel's language (from the profile or the thread).

## Examples (anonymized)

**Messy input:** "the hourly job died again this morning, 14 copies stuck, killed them, rerun worked at 1pm, cause unknown, maybe the usage API, also two runs overlapped yesterday so I added a lock"

**To manager:**
> Morning data refresh failed today; the 1 pm run worked, so the dashboards are up to date.
> - Cause not confirmed yet (probably the usage data call).
> - Yesterday two runs overlapped; I added a lock so only one runs at a time.
> - Next: if it fails again, I'll run it by hand to capture the error.
> Nothing needed from you, FYI.

**Sharing a file:**
> Hi Sam, here's the low-rating rate per account, per week, since the summer.
> Key point: the rate is down a lot while usage grew about four times.
> The "internal" and "test" tabs are ours, remove them before sharing outside.
