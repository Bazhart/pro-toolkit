# Enablement and training content

Turn one source deck into every training format customers need (interactive tutorial, quick-start kit, prompt or tips library, user manual, short video), in every language, without the versions drifting apart.

## When you need this

- A new product version ships and customers need to learn what changed.
- A new customer goes live and needs a quick-start kit and a few short tutorials.
- Support keeps answering the same "how do I…" question.
- You recorded a webinar or demo and want a 5-minute tutorial out of it.
- Customers in other countries need the same content in their language.
- You want to share good practices (best prompts, best settings, tips) that real users already use.

## Tools by job (tool-agnostic)

| Job | What I used at the last company (generic) | Works with (alternatives) | Minimum version |
|---|---|---|---|
| Source of truth for each topic | One training slide deck per module, made by the product team | PowerPoint, Google Slides, Keynote, Canva, Gamma, Figma Slides | One deck per topic, with real screenshots |
| Extract text and images from the deck | Claude reads the deck, writes `content.md` plus an `images/` folder | Any deck format Claude can read (pptx, PDF export) | `content.md` with the words copied exactly |
| Interactive tutorial | Single HTML page per module, no outside dependencies, step-by-step with highlights and progress | HTML page, Scribe, Guidde, WalkMe, Userpilot, Notion page | One HTML page that opens offline |
| Quick-start kit | Slide deck exported to PDF with bookmarks, opened from inside the product | PowerPoint, Google Slides, Canva, InDesign | 10 to 25 pages, PDF |
| Tips or prompt library | Real user examples gathered, rewritten, voted on by expert reviewers, then published as a page and a PDF | Spreadsheet + HTML page, Notion, Confluence, Google Docs | Spreadsheet with source and status columns |
| User manual | Controlled document (has a reference number), updated with new screenshots | Word, PowerPoint, Google Docs, MadCap Flare, Confluence | Same structure as the signed version |
| Translation | Claude with a shared glossary file, one language at a time | DeepL plus human review, Crowdin, Lokalise, Phrase | A glossary file before the first translation |
| Video tutorial from a recording | Local transcription with word timings, a cut list, automatic assembly with subtitles and title cards | Descript, Camtasia, Loom, Clipchamp, Premiere, CapCut, ffmpeg scripts | A script, a cut list, subtitles (.srt) |
| Study a reference video | `watch` skill (frames plus transcript) | Any video player plus notes | One page of notes per video |
| Quick visual options | `prototype` skill for 3 to 4 layout options side by side | Figma, Canva | Side-by-side HTML |
| Short explainer film from scratch | `explainer-film` skill | Synthesia, Vyond, After Effects | One idea, under 2 minutes |
| Brand rules | `brand-kit` skill reading the Brand section of the company profile | Brand book PDF, Figma library, slide master | Colours, fonts, logo, master |

## Workflows

### 1. Deck to every format (the main one)
1. Put the source deck in the module folder under `01-source/`. This deck is the source of truth.
2. Run `training-content-builder`. It extracts the words exactly and the images at full size into `03-research/content.md` and `images/`.
3. It builds an interactive HTML tutorial (one page, works offline), branded with `brand-kit`.
4. Open it in a browser. Click every step. Check there are zero console errors.
5. You review and send corrections (text, cropping, icons). Fix in the deck first if the error is in the source.
6. Publish only the latest version. Keep older versions in an `archive/` folder.
7. Add the module to a single "current content" index (one line per content: name, version, date, link).

### 2. Same screenshots, same words, everywhere
1. Store all new product screenshots in one folder, numbered by where they appear (`03-dictation-button.png`).
2. Update the guide first, then the quick-start kit, then the manual, then the video subtitles.
3. Each time, write a change log: old info, new info, source.
4. Reuse the exact same feature names in every format. The glossary decides.

### 3. Translate into N languages
1. Before translating, create or update `glossary.md` (term, chosen translation per language, terms that stay in English).
2. Run `training-content-builder` in translation mode, one language at a time.
3. Check for leftover source-language text, broken quotes in code (a German quote mark broke a whole script once), and text overflow in buttons and boxes.
4. Translate ALL modules, not only the easy ones. A half-translated set looks unfinished.
5. For controlled documents (manuals, security docs), use `regulated-translation` instead.

### 4. Build a tips or prompt library from real usage
1. Gather real examples from usage exports, the expert team, and the existing guide. Strip personal data.
2. Rewrite each one in the house format (short lists, "if… then…", neutral tone). Keep a traceability column (where it came from).
3. Ask 2 to 3 expert reviewers to vote yes or no, card by card.
4. Cross the votes. Send the "at least one yes" list to the final decider.
5. Publish the approved list as a page and a PDF. Remove anything with a regulatory doubt until compliance says yes (see Compliance & approvals in the company profile).

### 5. Webinar or screen recording to a short tutorial video
1. Drop the recording in a folder. Use `watch` to get frames and a transcript, or a local transcription tool with word timings.
2. Pick ONE strong use case (5 to 7 minutes of the recording, not the whole hour).
3. Write a script and get it approved.
4. Make a cut list: title cards, screen view, speaker view, zooms.
5. Assemble the video with subtitles. Export a "words to check" list where transcription was unsure.
6. Remove any customer name, site name or personal data visible on screen or said aloud.
7. Watch the whole video yourself, start to finish, before sending it.

### 6. Internal process visual
1. Describe the process in steps.
2. Use `brand-kit` for a one-slide card layout, and `prototype` if you want options.

## What works well together

- Source deck → `content.md` → HTML tutorial → final version + home page. The deck stays the source of truth.
- Screenshot folder → guide → quick-start kit → manual → video subtitles. Same images, same words.
- Quick-start kit vocabulary → video subtitles and end card.
- `watch` + reference videos → style of your own videos and tutorials.
- Tips library ↔ guide: the guide links to the library, the library follows the guide's format.
- `training-content-builder` + `brand-kit` + `regulated-translation`: build, brand, translate safely.
- Onboarding emails (see `email-marketing`) link to the quick-start kit and the tutorials.

## Rules learned the hard way

- **One reference version of each content.** Three versions of the same guide (slides, web page, kit) confused everyone. Decide which one customers get and say it in the index.
- **Keep the deck as the source of truth.** Fix errors in the deck, then rebuild. Never fix only the HTML.
- **Translate all modules, not just some.** Only one module was translated; the rest stayed in one language for months.
- **Watch your own videos fully before sending.** Nobody had watched the later video versions end to end, and the "words to check" list was never ticked.
- **Never invent wording.** A phrase in a guide could not be traced to any source; it came from an earlier AI draft. Every sentence must trace back to the deck or a human.
- **Keep personal data out of real examples.** Real user examples, screenshots and recordings often show names. Blur or rewrite them.
- **Old screenshots betray you.** Check every screenshot against the current product before each release. A screenshot in the wrong language is also a bug.
- **A PDF opened inside the product may not support clickable links.** Test the kit where customers will open it.
- **Anything that looks like a medical, legal or financial claim goes to compliance first.** When in doubt, remove the section (see Compliance & approvals).
- **Reviewers disagree a lot.** Plan for a final decider, not a majority vote.

## Set up at a new company

**Day 1**
- Fill the Brand and Compliance & approvals sections of the company profile.
- Ask: where are the existing training decks, the user manual, and the screenshot folder?
- Ask: which content is "official" (controlled, has a reference number) and who approves changes?

**Week 1**
- Create the folder structure: one folder per module with `01-source/`, `02-output/`, `03-research/`, `archive/`.
- Create `glossary.md` with 20 to 40 key product terms and which ones stay in English.
- Create the "current content" index (one line per content).
- Fill `brand-kit` from the company deck (15 minutes).

**Month 1**
- Turn the 3 most-asked support topics into interactive tutorials.
- Build or refresh the quick-start kit.
- Record or reuse one webinar and cut a 5-minute tutorial.
- Start collecting real user tips for a library.

## Prompts to paste

1. "Use `training-content-builder`. Source deck: `<path>`. Extract the text exactly and the images to `content.md`, then build a one-page interactive HTML tutorial with steps and highlights. Use `brand-kit`. Don't add any sentence that isn't in the deck."
2. "Compare the screenshots in `<new-screenshots-folder>` with the guide `<path>`. List every slide where the screenshot or text is out of date. Write a change log: old info, new info, source. Don't change anything yet."
3. "Translate `<tutorial.html>` into `<languages>` using `glossary.md`. After each language, list leftover source-language text, broken quotes in scripts, and any button or box where the text overflows."
4. "Use `watch` on `<recording>`. Find the best 5 to 7 minute section that shows one complete use case. Give me timestamps, a draft script, and a list of anything on screen or in the audio that names a customer or a person."
5. "Here is a spreadsheet of real user examples: `<path>`. Remove personal data, rewrite each in our house format, and add a 'source' column. Flag any example that sounds like a medical, legal or financial claim."
6. "Build the 'current content' index: for each training content in `<folder>`, give name, latest version, date, language list, and which file customers should get."

## Example (from a past role)

At a software company selling to specialist doctors, training lived in seven slide decks. I turned each deck into a small interactive web tutorial with Claude, using the deck's exact words and screenshots. The same screenshots then fed a new-interface guide, a 24-page quick-start kit opened from inside the product, and the English user manual. A one-hour customer webinar became a 5-minute tutorial video, then a generic 14-minute version with all customer mentions removed. Two lessons stayed with me: only one module ever got translated (do them all), and nobody watched the final videos end to end before they went out (always do it yourself).
