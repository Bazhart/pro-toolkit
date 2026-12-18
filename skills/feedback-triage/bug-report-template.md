# Bug report template

Paste into the dev or data-science tracker. Keep under 200 words.

```
Title: [What breaks] when [condition] — [where in the product]

Route: Dev / Data science          Priority: High / Medium / Low
Seen: [n] times, [n] accounts, first [date], last [date]
Product version: [x.y]

What happens
[One or two plain sentences.]

Steps to reproduce
1. …
2. …
3. …

Example
Feedback id: [id]   User id: [id]   Date: [date]
Input (what the user gave): "[short quote or file name]"
Expected: "[what should come out]"
Actual: "[what came out]"

What I already checked
- [e.g. same input works on the old version / mic settings fine / file opens normally]

My guess (not confirmed)
- [optional]

Other examples: [ids]
```

## Example (anonymized)

```
Title: Template upload rejected when the file has no clear section headings — import screen

Route: Dev          Priority: Medium
Seen: 6 files in one batch, 1 account (Clinic A), last [date]
Product version: [x.y]

What happens
The user imports a batch of templates. Six files fail with "could not split sections".
The user sees a red "Error" line and sends it to support.

Steps to reproduce
1. Open the template import screen.
2. Upload a .docx template whose sections are plain bold text, not heading styles.
3. Import.

Example
Feedback id: fb-1234   User id: u-567   Date: [date]
Expected: template imported, sections detected
Actual: "could not split sections", file rejected

What I already checked
- Other files in the same batch, with heading styles, imported fine.

Ask
- Please add the file name and the error message inside the feedback itself:
  when the whole batch fails in the browser, nothing reaches the server and we can't find which file it was.
```
