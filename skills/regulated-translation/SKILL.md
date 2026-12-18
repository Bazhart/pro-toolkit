---
name: regulated-translation
description: Translate controlled documents (user manuals, security or privacy documents, SOP-like procedures, labelling, instructions for use) while keeping the exact structure, a terms glossary, what must stay in English, file naming rules, a safe resume after interruption, and a change log of every choice for the reviewer. Use when the user says "translate the manual", "translate this procedure", "translate the security document", "controlled document", "IFU", "SOP translation", or when a document has a reference number, revision or approval signature.
---

# Regulated translation

A controlled document is one with a reference number, a revision, or an approval. Translating it is not rewriting it. The goal is a faithful copy a reviewer can approve quickly.

## Before you start

1. Read `~/.claude/toolkit/company-profile.md`:
   - **Compliance & approvals** (who reviews and approves translations; regulated industry).
   - **Customers** (target languages).
   - **Brand** (only to keep the existing look; don't restyle).
2. Ask:
   - Source file and its exact reference and revision.
   - Target language(s).
   - Is there an approved glossary or a previous translation of this document? (Reuse its terms.)
   - Who reviews? By when?
   - Is the signed/approved PDF available? (You will check against it.)
3. Confirm you will **not** change the reference number, revision, approval block or regulatory statements' meaning.

## Golden rules

1. **Same structure.** Same sections, numbering, tables, page breaks where possible, same image positions. Don't merge, split, reorder or "improve".
2. **Same meaning, plain and exact.** No additions, no omissions, no softening of warnings.
3. **Glossary first.** Every key term is decided once, then used everywhere.
4. **Some things stay as they are** (see below).
5. **Every non-obvious choice goes in the change log.**
6. **The translation is a draft until approved** by the person in Compliance & approvals.

## What stays in the source language (or unchanged)

- Document reference numbers, revision codes, form IDs.
- Product names, trademarks, model names.
- UI labels that appear in the source language in the actual product (if the product UI is not localised). Add the translation in brackets only if the house rule allows.
- Standard and regulation names and numbers (for example ISO / IEC references, regulation article numbers).
- Symbols and their official short texts when the standard defines them.
- Legal entity names and addresses.
- Anything the approved glossary marks "keep".

If unsure, keep it, and log it.

## Glossary file (`glossary-<doc-ref>.md`)

| Source term | Context / section | Target term | Keep as source? | Source of decision (approved glossary / previous version / my choice) |
|---|---|---|---|---|

- Build it before translating, from a first pass over the whole document.
- Ask the user to confirm the "my choice" rows for safety-critical terms (warnings, contraindications, security controls).

## Process

1. **Inventory**: list every section, table, image with text, header, footer. Save as `progress-<doc-ref>-<lang>.md` with a checkbox per item.
2. **Glossary**: build and confirm (above).
3. **Translate section by section**, in order. After each section:
   - tick it in the progress file,
   - save the working file,
   - add any choices to the change log.
4. **Images with text**: if a screenshot shows source-language UI, either use a new screenshot in the target language (preferred, ask the user) or mask and overlay the translated text; log which.
5. **Layout check**: look for overflow in tables, boxes and headers (target languages are often 20 to 35% longer). Fix by adjusting font size within the template's allowed range, never by cutting text.
6. **Check against the approved source** (signed PDF): same number of pages/slides or sections, every table row present, every warning present.
7. **Final pass**: glossary consistency (search each glossary term), leftover source-language text, numbers and units unchanged, cross-references still point to the right section.

## Resume safely after an interruption

- The progress file is the truth. On restart, read it first, then reopen the last saved working file.
- Re-check the last ticked section before continuing (it may have been saved half-done).
- Never restart from the beginning over a partial file without asking; keep the partial file as `..._partial_<time>`.

## File naming

- Keep the source naming pattern and change only the language code: `<DOC-REF>_<Title>_<LANG>_r<rev>.<ext>`.
- Working files: add `_DRAFT` until approved. Never reuse the approved file name for a draft.
- Don't bump the revision yourself; the quality process does that.

## Change log for the reviewer (`changelog-<doc-ref>-<lang>.md`)

| # | Location (section / page / table) | Source text | Translation | Why this choice | Needs reviewer decision? |
|---|---|---|---|---|---|

Include: glossary choices, kept-in-source terms, ambiguous sentences, possible errors found in the source (report them, don't fix them silently), image handling, layout adjustments.

## Deliver

1. Translated file (`_DRAFT`), glossary, change log, progress file (all ticked).
2. A short message: what was translated, what needs a reviewer decision (count + top 3), any source errors found.
3. Remind the user: this is a draft until approved through the quality process.

## Don't

- Don't restyle, rebrand or modernise the layout.
- Don't change the reference number, revision or approval block.
- Don't translate only some sections and call it done; list what remains.
- Don't paste the document into outside tools that the Compliance section doesn't allow.
