---
name: training-content-builder
description: Turn a training slide deck (the source of truth) into customer training content - content.md extraction, one-page interactive HTML tutorial, quick-start kit PDF, tips or prompt library, user manual updates - and translate it into several languages with a glossary and an overflow check. Also turns a webinar or screen recording into a short tutorial video plan. Use when the user says "make a tutorial from this deck", "quick-start kit", "onboarding guide", "prompt library", "tips library", "translate the tutorial", "update the guide with new screenshots", or "turn this webinar into a short video".
---

# Training content builder

One source deck → every training format, in every language, with the same words and screenshots everywhere.

## Before you start

1. Read `~/.claude/toolkit/company-profile.md`:
   - **Brand** (colours, fonts, logo, slide master). Then load the `brand-kit` skill.
   - **Compliance & approvals** (who approves claims, data that must never leave).
   - **Customers** (main languages).
   - **Voice & tone** (formal or informal, words to never use).
2. If a field you need is `?`, ask the user. Don't guess.
3. Ask which output(s) they want: HTML tutorial, quick-start kit, library, manual update, translation, video plan.

## Folder layout (create if missing)

```
<module-name>/
  01-source/        the deck (source of truth), never edited by you
  02-output/        published files, latest version only
  03-research/      content.md, images/, notes, change logs
  archive/          older versions
glossary.md         one per content set, shared by all modules
CONTENT-INDEX.md    one line per content: name, version, date, languages, file to send
```

## Mode 1: Deck → content.md

1. Read the deck slide by slide.
2. Write `03-research/content.md`: slide number, title, every text box **word for word**, speaker notes, and image file names.
3. Save every image at full resolution to `03-research/images/` with names like `s04-dictation-button.png`.
4. Do not rewrite, summarise or "improve" the text in this step.

## Mode 2: content.md → interactive HTML tutorial

1. One self-contained HTML file. No outside scripts, fonts loaded with a safe fallback. Works offline.
2. Structure: title, short "what you'll learn", steps (one screenshot + 1 to 3 short sentences each), highlight boxes on the screenshot pointing at the right control, progress indicator, "back / next", final recap.
3. Text comes only from `content.md`. If you need a linking sentence, mark it in the review list for the user.
4. Apply `brand-kit` (colours, fonts, logo placement).
5. Test in a browser (preview tool or Chrome): click every step, check highlights don't hide their target, zero console errors.
6. Give the user a review list: steps, any sentence not in the deck, any crop you're unsure about.
7. Save as `<module>_<lang>_v<N>.html` in `02-output/`. Move the previous version to `archive/`.
8. Update `CONTENT-INDEX.md`.

## Mode 3: Quick-start kit (PDF)

1. Start from the user manual or the decks. Pick only the first-week tasks (sign in, the core action, 3 to 5 key features, where to get help).
2. 10 to 25 pages, slide format, branded via `brand-kit` and the slide master in the profile.
3. Run an overlap check (text boxes overlapping each other or the screenshot) before export.
4. Export to PDF with bookmarks.
5. Ask where customers will open it. If inside the product's PDF viewer, assume clickable links and a clickable table of contents may not work.

## Mode 4: Tips or prompt library

1. Gather real examples (usage exports, expert team, existing guides). Remove personal data and any customer, site or person name.
2. Put them in a spreadsheet: id, original text, source, rewritten text, category, status.
3. Rewrite in the house format from the existing guide (short lists, "if… then…", neutral tone).
4. Build a simple review page or sheet: each reviewer votes yes / no / comment per card.
5. Cross votes. Send "at least one yes" to the final decider. Reviewers often disagree; one person decides.
6. Publish the approved list as a page and a PDF. Remove anything with a regulatory or legal doubt until **Compliance & approvals** says yes.

## Mode 5: Manual or guide update with new screenshots

1. The user puts new screenshots in one folder, numbered by where they go.
2. Compare with the current version. List every out-of-date screenshot or sentence.
3. Write `03-research/change-log-<date>.md`: location, old info, new info, source.
4. Update in this order: guide → quick-start kit → manual → video subtitles. Same images, same feature names.
5. If the manual is a controlled document (has a reference number or approval), stop and hand over to `regulated-translation` / the quality process. Never change its reference yourself.

## Mode 6: Translation

1. Open or create `glossary.md`:

   | Term (source) | Meaning | EN | DE | ES | … | Keep in English? |
   |---|---|---|---|---|---|---|

   Product names, button labels that stay in English in the UI, and regulated terms go here first.
2. Translate one language at a time. Use the glossary every time.
3. After each language, check and report:
   - leftover source-language text,
   - broken quotes or special characters inside scripts (local quote marks can break JavaScript strings, use escaped quotes),
   - **overflow**: buttons, labels, boxes where the translated text is longer than the space (German and French often run 20 to 35% longer),
   - screenshots that still show the source language (mask and overlay, or ask for new screenshots).
4. Translate **all** modules in the set, not only some. If time is short, say which ones remain in `CONTENT-INDEX.md`.
5. File name: `<module>_<lang>_v<N>.html`.

## Mode 7: Webinar or recording → short tutorial video plan

1. Use the `watch` skill on the recording (frames + transcript), or a local transcription with word timings.
2. Find ONE complete use case of 5 to 7 minutes. Give timestamps and why.
3. Draft a script using the quick-start kit vocabulary (same words as the written content).
4. Make a cut list table: start, end, view (screen / speaker / both / zoom), title card text, subtitle notes.
5. List everything to remove: customer names, site names, people's names, faces without consent, personal data on screen.
6. Produce subtitles (.srt) and a "words to check" list where the transcription was unsure.
7. Assembly can be done with ffmpeg scripts, Descript, Camtasia or similar. For a from-scratch animated piece, use `explainer-film`.
8. Remind the user: **watch the final video fully before sending**, and tick the "words to check" list.

## Rules

- The deck is the source of truth. Fix errors in the deck first, then rebuild.
- Never invent a sentence. Anything not traceable to the deck or the user goes in the review list.
- One reference version per content, recorded in `CONTENT-INDEX.md`.
- Keep personal data out of every example, screenshot and recording.
- Medical, legal, financial or performance claims need approval from the person in **Compliance & approvals**.
- Use the same screenshots and the same words across guide → kit → manual → video.

## Done checklist

- [ ] Output opens and works (browser test, zero console errors, or PDF opens in the target viewer)
- [ ] Brand applied (`brand-kit`)
- [ ] No sentence without a source, or listed for review
- [ ] No personal data
- [ ] Glossary used; overflow and leftover-text check done per language
- [ ] Previous version archived; `CONTENT-INDEX.md` updated
