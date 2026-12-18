---
name: brand-kit
description: Template brand skill that applies the current company's brand (colours, fonts, logo, slide master) from the Brand section of the company profile to any deliverable - slide decks, LinkedIn visuals and carousels, one-slide internal process visuals with cards, web pages, Word or PDF documents and emails. Includes a 15-minute method to fill the brand from the company's existing deck. Use before creating or editing anything branded, and when the user says "slide", "deck", "presentation", "visual", "banner", "LinkedIn post", "carousel", "brand", "our colours", "logo", or "make it on-brand".
---

# Brand kit (template)

Load this BEFORE making any branded deliverable. All values come from the **Brand** section of `~/.claude/toolkit/company-profile.md`. This skill holds the rules; the profile holds the values.

## Step 0: Read the brand

Read the Brand section. You need:

| Token | Where it comes from | If missing |
|---|---|---|
| Primary colour (hex) | Brand → Primary | Ask, or run "Fill in 15 minutes" below |
| Secondary colour | Brand → Secondary | Same |
| Accent colour | Brand → Accent | Same |
| Dark background | Brand (or slide master) | Use near-black navy, ask to confirm |
| Light background | Brand (or slide master) | Use off-white, ask to confirm |
| Title font | Brand → Fonts (titles) | Fallback: system sans-serif, tell the user |
| Body font | Brand → Fonts (body) | Fallback: Arial, sans-serif, tell the user |
| Logo files | Brand → Logo files | Ask for colour version + white version |
| Slide master | Brand → Slide master | Ask; never start from a blank theme if one exists |
| Likes / dislikes | Brand → Visual likes / dislikes | Ask once |

Also read **Voice & tone** (words to never use) and **Compliance & approvals** (claims and numbers).

If any value is `?`, stop and ask, or offer the 15-minute fill.

## The invariants (apply everywhere)

1. **Colours**: only the palette. One dominant accent per visual. Gradients only on backgrounds and decoration, never behind body text.
2. **Fonts**: title font for titles, big numbers and hooks; body font for paragraphs. No third font.
3. **Logo**: right version for the background (colour on light, white on dark), clear space around it, never stretched, never recoloured.
4. **Contrast**: text must stay readable (aim for WCAG AA).
5. **Claims**: no number or claim without a source and approval (see Compliance & approvals). If none, leave the proof out.
6. **Punctuation house rules**: follow any rule in Brand → likes/dislikes (for example, some brands ban long dashes; use commas, colons, brackets or a middle dot instead).

## Decks

- Always start from the company slide master. Reuse its existing layouts by name (title, section divider, content, two columns, big number / KPI, full image, blank). Never rebuild a layout by hand.
- Before the first deck, list the master's layout names and map them: cover → ?, section → ?, product page → ?, comparison → ?, key number → ?, image → ?. Save the mapping in the profile notes.
- 16:9 unless the master says otherwise.
- One message per slide. Title = the takeaway, not the topic.
- Render and look at every slide before delivering (overlaps, overflow, cut-off text).

## LinkedIn visuals and carousels

- Formats: square post 1080×1080; landscape link image 1200×627; carousel = PDF of 1080×1080 pages; page banner 1128×191.
- Carousel pattern that works: one background for all frames, two colours, one font family, progress dots, a hook on frame 1, logo only on the last frame with the call to action.
- One message per frame. A big key number works well, but only if approved.
- Name the source of any study figure on the frame.
- Use `prototype` to see 3 options before finishing.

## One-slide internal process visual (cards)

- Use for onboarding flows, handover processes, "who does what".
- Layout: 4 to 7 cards in a row or a gentle zig-zag, each card = step number, short title (3 to 5 words), one line of detail, owner.
- Light background, primary colour for step numbers, accent for one highlighted step only.
- Fits one slide, readable when projected. If it doesn't fit, it's two processes.

## Web pages

- Write CSS variables from the profile:
  ```css
  :root {
    --brand-primary: <hex>;
    --brand-secondary: <hex>;
    --brand-accent: <hex>;
    --brand-dark: <hex>;
    --brand-light: <hex>;
    --font-display: "<title font>", system-ui, sans-serif;
    --font-body: "<body font>", Arial, sans-serif;
  }
  ```
- Pattern: short bold hook → one explanatory paragraph → one call-to-action button (primary background, white bold text).
- Light background by default; dark sections for contrast.
- Self-contained HTML when the page must work offline (tutorials, reports).

## Documents (Word / PDF) and emails

- Body font only for documents unless the brand says otherwise. Title around 20 pt bold in primary colour, subtitle 12 pt bold, body 11 pt.
- Logo in the header (top right is a safe default), small, colour version on white.
- Footer: confidentiality level, page X/Y.
- Emails: body font with a web-safe fallback, one CTA button, no heavy images.
- Regulated products: copy the official product mention exactly from the source named in Compliance & approvals.

## Fill this from a company's existing deck in 15 minutes

1. **(2 min)** Ask for the most recent official deck and the logo folder. Prefer the slide master file (.potx or the deck's master).
2. **(4 min)** Read the deck's theme: theme colours (hex), title and body fonts, background colours used on dark and light slides. Count which colours appear most on real slides; that's the true palette, not always the theme.
3. **(3 min)** List the master's layout names and map them to uses (cover, section, content, two columns, KPI, image, blank).
4. **(2 min)** Find the logo files: colour on light, white on dark. Note the file paths.
5. **(2 min)** Note visual habits: rounded or square corners, photo style, icon style, punctuation quirks, words the brand avoids.
6. **(2 min)** Write all of it into the Brand section of the profile. Show the user a one-slide swatch (colours, fonts, logo on light and dark) to confirm.

Tip: if the live website or product UI uses slightly different colours from the brand book, note both and ask which wins for which deliverable.

## Checklist before delivering

- [ ] Only palette colours; one dominant accent
- [ ] Title font and body font used correctly
- [ ] Right logo version, clear space, not stretched
- [ ] Deck built from the master's layouts
- [ ] Every number sourced and approved, or removed
- [ ] House punctuation and "never use" words respected
- [ ] Rendered and visually checked (no overlaps, no overflow)
