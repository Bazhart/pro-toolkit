# Lessons learned

Operating rules for customer success and growth work. Each one comes from a real mistake: a broken dashboard, a wrong email or a lost hour. They apply at any company, whatever the tools.

## Definitions and data
1. **One definition, written once, read everywhere.** "Active", "at risk" and "paying" each get one definition and one source of truth. Agree them with your manager in week 1, in writing. Every script, dashboard and email reads the same value.
2. **Only closed weeks count.** Weeks run Monday to Sunday. Never score the week in progress: on a Monday morning, everyone would look "quiet".
3. **1–2 quiet weeks is a holiday. Act at 3.** Someone who did 140 actions last week and 0 this week is probably away, not churning.
4. **Clean before you count.** Remove internal and test accounts with one shared list. Show unmapped users and how old each export is.
5. **When a rule changes, back up, then recompute history.** Otherwise last month and this month don't compare.
6. **Explainable beats clever.** Each person gets a category plus one sentence you could say on the phone ("No activity for 4 weeks, used to do 30 a week"). Call any weighted "health score" an opinion until the team agrees on it.

## Retention and outreach
7. **Pick who to contact on usage only.** Feedback and complaints are handled on another track. Never mention them in a retention email.
8. **5–8 people a week, max 2 per account.** Skip people you see in person, accounts still onboarding, and anyone contacted in the last 30 days.
9. **Keep a sent log and check it before every send.** Nobody gets the same email twice.
10. **Short, human, one ask.** 60–90 words, no sales tone, one offer, the booking link in plain text. A and B variants differ in one thing only.
11. **Judge emails by usage before vs after, not by opens.**
12. **In a reply, never reuse a phrase already in the thread.** If you said "I completely understand" last time, don't say it again.
13. **Nothing is sent without an explicit yes.** Claude drafts. You send, or you say "yes, send".

## Feedback
14. **Every feedback goes in exactly one bucket:** user error, product bug, data/model quality, feature request, unclear. Each bucket has one route (see company profile → Routing).
15. **Rates are divided by usage, not by number of feedbacks**, and shown per account per week.
16. **A good bug report has:** steps to reproduce, one real example, expected vs actual. Group duplicates into one ticket.
17. **Give every feedback a stable ID** and a copy button. People will ask "which one?".

## Dashboards and publishing
18. **Two builds: team and private.** The team page is checked by a script for money and sensitive fields before every publish. If the check fails, nothing is published.
19. **Never share the master page with a customer.** Build a filtered copy for one account.
20. **Fast pages.** Inline charts drawn in the browser, no PNG images. Show "last updated" so a silent failure is visible.
21. **Notes and tickets live in one shared place**, not on your private page where the team can't see them.

## Automation
22. **Scheduled runs need a lock.** Two runs at once corrupt the data. A lock older than ~2 hours means a crash: take it over.
23. **Scheduled tasks only run when the computer is on.** Plan for it, and plan the handover.
24. **Secrets live in the OS keychain**, never in chat, code or logs. A key pasted in chat gets rotated the same day.
25. **Tokens that expire in 5 minutes break automation.** Find a proper service login before you build on it.

## Content and claims
26. **One source of truth per content.** The deck is the master. Fix it there, then rebuild the guide, kit, manual and video. Keep one index of "the version to send".
27. **Translate everything, not just some modules.** Use a glossary. Check text overflow in each language.
28. **Watch your own video fully before you send it.**
29. **No public number or claim without written approval** from the person named in the profile (Compliance & approvals).
30. **Competitor facts need a source, a date and a confidence level.** "Not confirmed" is a valid answer.

## Working with Claude
31. **Ask for plain language.** Short sentences, one example per choice, the answer first.
32. **Paste the whole thread, say what's already been said.**
33. **Ask for a dry run** before any batch rename, move, delete or send.
34. **Save decisions as memory notes**, not just in the chat. Next week you will have forgotten why.
35. **Read any third-party skill before installing it.** Never install someone else's hook that logs or uploads your sessions.
36. **Merge many small skills into a few toolkits. Archive, don't delete.**
37. **Keep personal and work separate** — folders, accounts, GitHub identities and memory.
38. **Before leaving a role, write the handover** (`/handover-kit`): what runs on your machine and accounts stops the day you leave.
