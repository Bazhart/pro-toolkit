# Everyday utilities

Small jobs that came up again and again. Each one takes Claude a minute. Keep this list so you remember to ask.

## When you need this
Any day. These are the "can you just…" tasks that eat 30 minutes by hand.

## The list

| Job | What to say to Claude | Watch out for |
|---|---|---|
| Rename a batch of files to a rule | "Rename every .docx in this folder: add the initials XY before the extension, all caps, no `-` or `_`." | Ask for a dry-run list first. Keep a log of old → new names. |
| Split a big folder | "Split this folder into sub-folders of 100 files each, titles in capitals." | Check the count at the end. |
| Clean duplicates | "Delete every file whose name matches the ones in this screenshot." | Move to a `_to-delete` folder first. Delete only after you check. |
| Make test files | "Create 26 dummy .docx files to test if the import tool accepts more than 25." | Put them in their own folder. |
| Read an odd file | "Can you read this .numbers / .odp / .doc file?" | Claude converts it with LibreOffice if needed. |
| Compare two versions of a doc | "Remove the highlights. What changed compared to the previous version? Show me only the changes." | Ask for a table: section, before, after. |
| Find the latest version | "Open the latest version of the user manual." | Name files with dates or v-numbers so "latest" is obvious. |
| Excel for a colleague | "Make an Excel I can share: by account, dates as dd/mm/yyyy, one tab per question." | Add a one-line note on top: what it shows and where the data comes from. |
| Short message to share a file | "Write a short Slack message: here is the Excel showing X that my manager asked for." | Two sentences. What it is, what to look at. |
| Translate one prompt or text "for the same use" | "As an expert in this product, translate this prompt to English so it does the same job." | Ask it to keep product words in the product's language. |
| Icons and small visuals | "Make these 3 symbols as separate PNGs, same size, same stroke." | Give one reference image. Ask for all in one folder. |
| Open things for you | "Open it in Explorer / Finder / Chrome." | Saves hunting through folders. |
| Note-taking from audio | "Here is a voice memo transcript. Turn it into: meeting key notes / a draft email / a to-do list." | Say which structure you want. |
| Prepare a short interview or call | "I have a 15-minute call with X in 10 minutes. What do they do, 3 questions to ask, 3 points to make." | Works for client calls too. |

## Rules learned the hard way
- Ask for a dry run before any batch rename, move or delete.
- Never delete for good. Move to a folder, check, then delete.
- Tell Claude which file is the latest. Otherwise it may pick an old copy.
- Paste the whole email thread when asking for a reply. Say what you already said, so it does not repeat you.

## Prompts to paste
- "Dry run first: list what you would rename, then wait for my OK."
- "Open the folder when you're done."
- "Make it shorter. Keep only what I need to act."
