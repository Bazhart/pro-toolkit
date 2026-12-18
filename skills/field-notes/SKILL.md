---
name: field-notes
description: Turn raw notes from on-site trainings, customer visits or booth conversations into a clean per-person summary (engagement level, blockers, next step), an overall sentiment and a follow-up list with owners and dates. Also runs the client questionnaire pattern - build a branded questionnaire for a client, then analyse the filled questionnaires into a Word report. Use when the user pastes visit or training notes, voice memo transcripts, photos of handwritten notes, or says "clean up my notes", "visit summary", "training recap", "follow-ups from today", "build a questionnaire for this client", or "analyse these questionnaires".
---

# Field notes

Two modes: **A. Notes → summary and follow-ups**, **B. Questionnaire → analysis → Word report**.

## Before you start

Read `~/.claude/toolkit/company-profile.md`:
- **Customers** (account vs site vs user).
- **Routing** (who gets bugs, data issues, commercial questions).
- **Compliance & approvals** (data that must never leave; what can go on a shared page).
- **Voice & tone** (for follow-up emails).
- **Brand** (then load `brand-kit` for any document).

## Mode A: Raw notes → clean summary

### Input
Anything: typed notes, voice memo transcript, photos of paper notes, chat messages. Ask for the account code, date, type (training / visit / booth / call) and who attended from our side.

### Output (one file per visit: `<date>_<account-code>_<type>.md`)

1. **Header**: date, account code, type, our attendees, duration.
2. **Per person** (one row each):

   | Person (role, or initials) | Engagement | What they said / did | Blockers | Next step | Owner | Due |
   |---|---|---|---|---|---|---|

   Engagement scale:
   - `champion`: uses it, promotes it to others
   - `engaged`: uses it, positive
   - `neutral`: attended, little reaction
   - `hesitant`: open doubts, needs help
   - `resistant`: refuses or prefers another tool
   - `absent`: invited, didn't come
3. **Overall sentiment**: one of positive / mixed / negative, plus 2 to 3 sentences of why.
4. **Themes**: repeated blockers or requests (technical, workflow, training, product gap, competitor mentioned).
5. **Routing**: each issue sent to the right owner from the Routing section (bug → ?, data → ?, commercial → ?).
6. **Follow-ups**: action, owner, due date (within 48 hours for the customer email).
7. **Quotes worth keeping**: exact words, marked "internal only" unless the person agreed to be quoted.

### Rules
- Use roles or initials, not full names, in anything shared beyond the account team.
- Remove health, financial or other sensitive personal data entirely.
- Separate facts (what was said or seen) from your interpretation.
- If a competitor was mentioned, note it and suggest `competitor-battlecard`.
- Offer to draft the follow-up email in the user's voice (see `email-marketing` for sequences). Never send it.

## Mode B: Client questionnaire → analysis → Word report

A reusable pattern: a client fills one questionnaire per unit (site, team, machine, department), you compute agreed results, you deliver a branded Word report.

### B1. Build the questionnaire
1. Collect: client name, project name, client logo (optional), language, date, author, confidentiality level (always ask), target audience.
2. Show the user a short default structure and ask what to add, remove or reword:
   - How to fill it in (one questionnaire per unit; mandatory fields marked *; estimates welcome, mark them "approx."; no personal data; exports from systems replace manual entry)
   - 1 General information (organisation, unit, contact role, date)
   - 2 Current setup (equipment, tools, versions)
   - 3 Volume and operations (opening hours, volumes per period, staff)
   - 4 Top 5 activities (table: type, volume, current time per item, notes)
   - 5 Goals and constraints (what they want to improve, bottlenecks)
   - Document information (title, goal, audience, date, sources, author, confidentiality, AI use statement)
3. Keep the fields the analysis needs as mandatory.
4. Build a Word file with the `docx` skill and `brand-kit` (our logo in the header, client logo in the title area, checkboxes, answer boxes). Check page breaks and that the logo is not distorted.
5. File name: `YYYYMMDD <Project> Questionnaire <Topic> <LANG>.docx`.

### B2. Analyse filled questionnaires
1. Read each filled questionnaire (one analysis per unit).
2. Extract the mandatory fields into a table and show it to the user. Flag missing or odd values.
3. Apply the calculation model agreed with the manager. Write the model and every assumption into the report's method section. Use company reference values if provided (ask for the newest file).
4. When several reference values could fit, choose the more conservative one and note it.
5. Round sensibly and consistently (state the rounding rule).
6. Plausibility check in chat (for example: total utilisation above 95% or below 75% is suspicious).

### B3. Write the Word report
Structure: Starting point (facts table) · Executive summary (fits on page 1) · Method · Results per activity (table + 1 to 2 charts) · Capacity or time effect · Indicative value (if money is involved) · Document information (own page).

Standing rules:
- The main result is time, capacity or quality. Any money figure is **indicative only**, labelled as such, with one sentence on why it is uncertain.
- One value, not a pile of scenarios. Mention other scenarios in the chat, not the document.
- **No recommendations section** unless the manager asks (the client writes their own plan, so we can't be held to it).
- Don't promise that more data would refine "our model".
- Verify the file opens, render it to PDF, look at every page.
- File name: `YYYYMMDD <Client> <Project> <Topic> Analysis <Unit>.docx`.

### Rules for Mode B
- No customer data is stored in the skill. Client name, logo and values are inputs each time.
- Ask for confidentiality level every time.
- All numbers shown to the client that could become public go through **Compliance & approvals**.
