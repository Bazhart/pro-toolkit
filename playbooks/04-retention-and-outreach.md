# Retention and outreach

Every week, find the few people who are quietly drifting away, write them a short human email, and check if it worked, using usage data only.

## When you need this

- Usage is dropping on some accounts and nobody notices until renewal.
- You have hundreds of users and only time for a handful of personal emails a week.
- New accounts go live and then nothing happens: no welcome, no check at day 3, no help for people who are stuck.
- A new version or feature ships and you need a reason to reach out.
- Customers reply to you and you need quick, warm answers that don't sound copied.

## Tools by job (tool-agnostic)

Read the profile first: **Metric definitions**, **Stack map → Product usage data, User directory, Email sending, Inbox (1:1 email), CRM, Meeting booking link**, **Voice & tone**, **Compliance & approvals**.

| Job | What I used at the last company (generic words) | Works with (2–4 common alternatives) | Minimum version (only CSV + Claude + manual send) |
|---|---|---|---|
| Usage per user per week | Python pull from the product API into CSV tables (`warehouse.py`), user classes from `health.py` | Amplitude / Mixpanel / Pendo export, a SQL query on the product database, Segment, a BI tool | Weekly CSV `date, account, user, count` |
| User emails and roles | Export from the identity/login system | CRM contacts (HubSpot, Salesforce), Intercom users, the admin console of the product | CSV `user, email, account, role` |
| Weekly selection | `churn-outreach` skill on the warehouse | Churn Radar, Gainsight / ChurnZero / Vitally health scores, HubSpot lists | `churn-outreach` skill on the two CSVs |
| Sending 1:1 emails with open tracking | An email platform with an API via `outreach.py`, send only on a human "ready" tick | Customer.io, Mailchimp Transactional, HubSpot sequences, Outreach / Lemlist, SendGrid | Drafts in a file; you copy each into your own inbox and send |
| Remember who was contacted | Append-only `sent_log.jsonl` + a "Relances / Outreach" tab on the team dashboard | CRM activity log, HubSpot timeline, Airtable, Google Sheet | `sent_log.csv`: date, user, account, subject, variant, how sent |
| Track opens and replies | Scheduled sync of delivered / opened / bounced; replies marked by hand | ESP reports, CRM email tracking, Gmail/Outlook add-ons | Mark "replied" by hand; check usage before/after |
| Booking a call | Calendar booking page, link in plain text | Calendly, HubSpot Meetings, Google Calendar booking, Microsoft Bookings | Ask them to reply with a time |
| Onboarding emails after go-live | Designed flow with branches on usage (`onboarding-email-flow` skill) | Customer.io, HubSpot workflows, Intercom series, Userlist | 3 drafted emails you send by hand on day 0, 3–5, 14 |
| Replies to customers | `client-email-reply` skill | Any inbox | Same skill, paste the thread |

## Workflows

### 1. Monday selection (every week, 20 min) — skill `churn-outreach`
1. Make sure last week's usage is in (closed week only, Monday → Sunday). Run `warehouse.py` then `health.py`, or the `weekly-health-review` skill.
2. Run `churn-outreach`. It reads each user's week-by-week series, not a label.
3. Rule: the user was really active once (at least one active week per **Metric definitions**), then **3+ closed quiet weeks** or a clear drop lasting 3+ weeks. 1–2 quiet weeks = holiday or no shifts: put them on a "re-check next Monday" list.
4. Exclusions: people you handle in person, accounts still onboarding, internal/test/staff accounts, anyone in the sent log in the last 30 days, anyone who replied, anyone on a do-not-contact list, anyone the profile says never to contact.
5. Keep 5–8 people, max 2 per account, ranked by how much they used it before (biggest past users first: most to win back).
6. Claude writes one short draft per person, with an A and B variant (subject too). Drafts go in the outreach tab or a file.
7. You read, edit, and tick "ready". Nothing goes out before that.

### 2. Send and log
1. **If the profile lists an email-sending tool** with an API: `outreach.py send` sends only rows ticked "ready", one at a time, from your own address, and writes each to `sent_log` with a message id. A row already in the log is never sent again.
2. Check the send really went: look at the tool's log a few seconds later (a "201 accepted" can still be dropped for no credits or an expired plan).
3. **If not** (or the tool is down): copy each draft into your inbox, send it yourself, then mark it "sent by hand" so it lands in the same log.
4. Set a follow-up date (+5 working days).

### 3. Follow-up and measure (next Monday)
1. Sync opens (`outreach.py sync`, or the tool's report). Count only the customer's own opens: your BCC copy and mail scanners (an "open" 3 seconds after delivery) are not real opens.
2. Mark replies by hand if there is no inbox connector.
3. Compare each person's usage in the 2–4 weeks before and after the email. This is the real result, not the open rate.
4. No open after 5 working days: one follow-up with a new subject line. Still nothing: stop and put them on a later list.
5. Every month: compare reply rate and usage-after by variant (A vs B). Keep the winner, write a new challenger.

### 4. Bigger campaign (new version, new feature)
1. Use the release as the reason to write. Segment by past usage: heavy users → offer a call; light users → "reply and I'll open access"; never-used accounts → "your account is active, here's how to start".
2. Still exclude the same people as in workflow 1, and dedupe against the sent log.
3. Send in small batches (20–30 a day) from a named person, never a no-reply address.
4. For people who didn't open, change the subject, not the body.

### 5. Onboarding after go-live — skill `onboarding-email-flow`
1. Day 0 (go-live): welcome + one first action + who to contact.
2. Day 3–5: branch on usage. High → "go further" tips, invite to a power-user group. Low or zero → "stuck?" + help offer.
3. Day 14: second check; still low → human call.
4. Re-check usage before every send. Someone who already got going exits the "help" branch.
5. Before launch, check data gaps: users without an email, accounts without an owner, staff/test accounts mixed in.

### 6. Replying to customers — skill `client-email-reply`
1. Paste the whole thread.
2. Claude lists the phrases already used and writes a short reply with different words and one clear ask.
3. You read, edit and send. Claude never sends.

## What works well together

- **Weekly usage + `churn-outreach` + sent log**: data picks who, the log stops double-sending, the next Monday shows if it worked.
- **A release + a quiet user list**: "we just shipped something you asked for" is the most natural reason to write.
- **Plain-text booking link**: tracked links can be rewritten by the email tool; plain text stays exactly as you typed it.
- **Before/after usage per person**: proves the work to your manager better than any open rate.
- **`client-email-reply` on every answer**: the first email gets a reply; the reply is where the relationship starts.
- **Outreach tab visible to the team**: colleagues see who you contacted, even for emails sent from your own inbox.

## Rules learned the hard way

1. **Usage only.** Pick people on usage, never on complaints or ratings. Feedback is answered in its own channel and is not mentioned in the email.
2. **3+ closed quiet weeks.** One or two quiet weeks is a holiday. Read the week-by-week series yourself; don't trust a "short gap" label.
3. **Closed weeks only.** Monday morning, the current week is empty for everyone. Never score it.
4. **Few, not many.** 5–8 well-chosen people beat 100 generic emails. Max 2 per account so one account doesn't feel targeted.
5. **Never double-send.** One append-only log; check it before every send, and after a crash.
6. **A human says yes to every send.** Scheduled jobs may sync opens, never send. No auto-send, ever.
7. **Short and not salesy.** About 60–90 words. Introduce yourself (they may not know you), one sentence about their usage (before vs now, no numbers), one offer, one link. No "just a quick check-in", no imposed slot, no "a simple yes is enough".
8. **Compliment only if true.** "You were one of the most regular users" only when it's real. Avoid "not at all anymore" or "a bit less".
9. **Exclude the right people.** People you see in person, accounts still onboarding, co-founders and staff using the product, test accounts, accounts on hold for a known reason.
10. **Opens lie.** Your BCC copy and security scanners count as opens unless you filter by recipient. Prefer replies and usage-after.
11. **Check the send really left.** An expired plan or no credits can drop emails after "accepted". Re-check the tool's log.
12. **Allowed-IP lists and keys break on new networks.** Store keys with `secrets_store.py`, never in chat or in files you share.
13. **Email lists go stale.** New accounts often have no email in old exports. Check gaps before every campaign.
14. **Know the site admin.** When users drift, the site's admin or champion is the best person to tell. Find them early.
15. **Hand-over risk.** If everything runs on your laptop and your accounts, write down what stops when you leave.

## Set up at a new company

**Day 1**
- [ ] Fill **Metric definitions** (core action, active week, at risk) and **Stack map → Product usage data, Email sending, Inbox, Meeting booking link** in the profile.
- [ ] Fill **Voice & tone**: language, formal or not, sign-off, 2 emails you like.
- [ ] Get one usage export (3+ months, per user per day or week) and one user list with emails.

**Week 1**
- [ ] Agree the at-risk rule and the exclusions with your manager (write them in the profile).
- [ ] Run `churn-outreach` once in "drafts only" mode. Review the list with your manager before sending anything.
- [ ] Create the sent log (even a CSV). Decide: send through a tool, or by hand.
- [ ] Find your booking link; check it survives the email tool unchanged.

**Month 1**
- [ ] Monday selection running every week (**Rhythm**).
- [ ] First before/after usage check on the people you contacted.
- [ ] A/B variants named and tracked in the log.
- [ ] Onboarding flow designed with `onboarding-email-flow` (even if sent by hand).
- [ ] Hand-over note: what runs where, under whose login.

## Prompts to paste

1. **Monday list**
   > Read `company-profile.md`. Use the churn-outreach skill on `usage.csv` and `users.csv`, with `sent_log.csv` for exclusions. Closed weeks only. Give me 5–8 people, max 2 per account, each with the reason in one line, plus a "re-check next Monday" list. Then draft emails with A/B variants. Don't send anything.

2. **Did it work?**
   > Compare usage in the 4 closed weeks before and after the email for everyone in `sent_log.csv` sent in the last 2 months. Show opened / replied / usage before / usage after, and which variant did better. 3-line summary for my manager.

3. **Release campaign**
   > We just shipped [feature]. From the quiet-user list, segment by past usage (heavy / light / never used) and draft one short email per segment in my Voice & tone, with two subject lines each. Exclude anyone contacted in the last 30 days.

4. **Reply to a customer**
   > Use client-email-reply. Here's the thread: [paste]. They want [X]. Reply short, warm, one ask.

5. **Onboarding flow**
   > Use onboarding-email-flow for accounts going live this month. Day 0, day 3–5 branch on usage, day 14. Check data gaps first (missing emails, staff/test accounts). Give me the doc and the flow diagram.

## Example (from a past role)

At a B2B SaaS for doctors, the team wanted "more outreach". Instead of a big list, every Monday I picked 5–8 people who had been real users and then went quiet for 3+ closed weeks, max 2 per account, skipping people I saw in person and accounts still onboarding. Early on, I nearly emailed a heavy user who had one empty week and lots of complaints: he was on holiday, and complaints were already handled elsewhere. That became the two core rules: usage only, 3+ quiet weeks. Emails were about 80 words, from me, with a before/now sentence and a plain booking link. Open tracking had traps (my own BCC copy counted as an open; a mail scanner "opened" in 3 seconds), so I judged success by usage after: one doctor went from zero to a full week of use right after opening. When the email plan expired mid-week, the same drafts went out by hand from my inbox and were logged the same way.
