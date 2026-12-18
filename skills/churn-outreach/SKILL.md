---
name: churn-outreach
description: Weekly retention outreach. Use when the user says "Monday selection", "who should I contact this week", "churn list", "relances", "win-back emails", "quiet users", or asks to draft or track re-engagement emails. Picks 5–8 people on usage only (3+ closed quiet weeks after real use, max 2 per account, exclusions, sent-log check), writes short non-salesy emails with A/B variants and subject lines, sends only after an explicit human yes (through the profile's email tool or as drafts for manual send), keeps a sent log, and tracks opens, replies and before/after usage.
---

# Churn outreach

Read `company-profile.md` first (installed copy: `~/.claude/toolkit/company-profile.md`):
- **Metric definitions** → core action, active week (N), at risk, closed weeks.
- **Stack map → Product usage data, User directory, Email sending, Inbox, CRM, Meeting booking link**.
- **Voice & tone** → language, address, sign-off, words to avoid.
- **Compliance & approvals** → what data can go where.
If a needed field is `?`, ask once. Don't guess thresholds.

## Inputs

- Usage: one row per user per day or week: `date, account, user, count` (from `warehouse.py` / `health.py`, a BI export, or a CSV).
- Users: `user, email, name, account, role` (+ language if known).
- Sent log: `sent_log.csv` or `.jsonl` (see `sent-log-format.md`). Create it if missing.
- Exclusion list: `do_not_contact.csv` (people handled in person, staff, test accounts, accounts on hold, unsubscribed, replied). Ask the user to confirm it the first time.

## Step 1: Select (usage ONLY)

1. Use **closed weeks only** (Monday → Sunday). Drop the week in progress.
2. For each user, read the week-by-week series. Ignore any ready-made label like "short gap" or a health score: look at the numbers.
3. Candidate if BOTH:
   - was really active: at least one active week (≥ N core actions) in the past, and
   - then **3+ closed quiet weeks in a row** (zero, or well below N), or a clear drop that has lasted 3+ weeks.
4. 1–2 quiet weeks → **re-check next Monday** list, not contacted (holiday, no shifts, travel).
5. Never use feedback, ratings or complaints to pick or rank people, and never mention them in the email. They have their own channel (`feedback-triage`).
6. Exclude:
   - anyone in the exclusion list;
   - anyone in the sent log in the last 30 days (or the profile's window), unless this is the planned follow-up;
   - anyone who replied, booked, or unsubscribed;
   - accounts still onboarding (go to `onboarding-email-flow`);
   - internal staff, founders, test/admin/shared accounts;
   - accounts the profile or the user says to leave alone.
7. Rank by past volume (biggest past users first). Keep **5–8 people**, **max 2 per account**.
8. Show the list as a table: name, account, past level (e.g. "regular, 3–4 active weeks/month"), quiet since, reason in one line. Plus the "re-check next Monday" list. Wait for the user to agree before drafting if this is the first run at this company.

## Step 2: Draft (short, human, not salesy)

For each person, an **A** and a **B** variant, each with its own subject line. See `email-templates.md`.
- 60–90 words. Language and address from Voice & tone.
- Structure: greeting → who I am (one line; they may not know you) → one usage sentence, before vs now, **no numbers** → one offer (short call, quick tip, visit, access to a new version) → booking link on its own line in plain text, or "reply and I'll…" → short closing.
- Compliment past use only if it was really high. Never "a bit less", "not at all anymore", "we noticed you stopped".
- No imposed slot ("10 min this week?"), no "just checking in", no "a simple yes is enough", no feature list.
- A and B should differ in ONE thing (subject, or offer, or opening) so the result means something. Name the variants in the log (e.g. `A-call`, `B-reply`).

Write drafts to the outreach tab / tracker named in the profile, or to `outreach_drafts_<date>.csv` (id, user, email, account, variant, subject, body, status=draft).

## Step 3: Send (only after an explicit yes)

Never send automatically. Never schedule a send. A scheduled job may sync opens; it never sends.
1. The user reviews, edits, and marks rows `ready` (or says "send these 6" in chat, naming them).
2. Before sending, re-check each row against the sent log. Already there → skip and say so.
3. **If Stack map → Email sending has a tool with an API** (Brevo, Customer.io, HubSpot, Mailchimp Transactional, SendGrid…): use `outreach.py send` (or the tool's connector) one email at a time, from the user's named address, replies to the user's inbox, optional BCC to the user. Read the key with `secrets_store.py`; never print it.
4. A few seconds after sending, check the tool's log for drops (no credits, expired plan, blocked IP). A drop = not sent: tell the user, keep it out of the log.
5. **If no tool, or the tool is down**: give each email ready to paste (To, Cc, Subject, Body). The user sends from their inbox and says which ones went; mark them `sent_by_hand`.
6. Append one line per sent email to the sent log. Set follow-up date = +5 working days.

## Step 4: Track

Next Monday (or when asked):
1. Sync opens/deliveries/bounces from the tool (`outreach.py sync`) for emails in the last 45 days. Only count events for the customer's own address (your BCC is not an open). An "open" within a few seconds of delivery is a mail scanner: flag, don't count.
2. Replies: from an inbox connector if allowed, else ask the user to mark them.
3. Usage before vs after: closed weeks, 2–4 weeks each side, per person. This is the main result.
4. Due follow-ups (no open after 5 working days): one follow-up with a NEW subject line, same short body. After that, stop and move to a later list.
5. Monthly: table by variant → sent, opened, replied, usage-after up. Keep the winner, write a new challenger.

## Output (each run)

1. This week's list (table) + re-check list + who was excluded and why (counts only).
2. Drafts A/B with subjects.
3. Due follow-ups.
4. Last batch results: opened / replied / usage before → after.
5. "Nothing sent." (unless the user said yes in this conversation, then: what was sent, to whom, how).

## Bigger campaigns

If the user wants 50–100 contacts (e.g. new release): same exclusions and sent-log dedupe, segment by past usage (heavy → call offer; light → "reply and I'll open access"; never used → "your account is ready, here's step one"), send in batches of 20–30 a day, still only after a yes.
