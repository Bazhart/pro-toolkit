---
name: prototype
description: Generate N distinctly different prototype options for a feature or UI idea as a single side-by-side HTML file, preview it in a browser, self-critique and iterate a few rounds, then recommend one option with reasons. Use when the user types /prototype, or asks to "prototype", "explore options", "show me a few versions", or "mock up different approaches" for a feature, before anything is built for real.
argument-hint: "[n] <feature description>"
---

# /prototype

Explore the design space for a feature *before* building it: make N genuinely different options, look at them, improve them, then pick one and say why.

## 1. Parse arguments

`/prototype [n] <feature>`
- If the first token is an integer, it is `n` (clamp to 2–8). Otherwise `n = 5`.
- The rest is the feature. If it's empty, ask for it in one line and stop.

Examples: `/prototype autocomplete for the search box` → 5 options. `/prototype 3 onboarding checklist` → 3 options.

## 2. Gather context (keep it quick)

- **Inside a codebase:** find where the feature would live and pull in the real visual language: colors/CSS variables, fonts, spacing, existing components, icon style. The prototypes should look like they belong in this product. Note the stack, but **don't touch app source code**; prototypes are standalone HTML.
- **Research:** if the user said research is fine, or the feature is a known pattern (autocomplete, command palette, empty states…), briefly look at how well-known products handle it for inspiration. Skip this for trivial requests.
- **No codebase:** use a clean, neutral design and say so.

## 3. Design N *distinct* options

Before writing any code, list the N options in one line each. They must differ in **interaction model or concept**, not just color or spacing. For autocomplete, for example: inline ghost text, a dropdown list, a command-palette overlay, chips/tokens, or a suggestion sidebar. If two options would feel the same to use, replace one.

Give each option a short name and a one-sentence pitch.

## 4. Build one HTML file

Write `prototypes/<feature-slug>/index.html` in the project. With no project, use the scratchpad or the current directory.

- One self-contained file: inline CSS/JS, no build step. Load external libraries only from a CDN with pinned versions, and only if needed.
- Show every option on one page, side by side or in a grid, each in a labeled card: **Option N — Name**, the pitch, then the live prototype.
- **Make each one interactive**: typing, hover, keyboard navigation, open/close states. Use realistic fake data, never lorem ipsum.
- Show the important states (empty, loading, populated, error) when they matter.
- Add a small toggle at the top for light/dark mode if the product supports both.

## 5. Preview and iterate (2–3 rounds)

1. Open the file in a browser. Prefer the built-in browser pane (`preview_start` with a `file://` URL) or Claude in Chrome. If neither is available, open it with the OS (`start` / `open` / `xdg-open`).
2. Screenshot it and actually exercise the interactions: type, click, use the keyboard.
3. Critique each option honestly: broken interactions, overflow, contrast, things that don't match the product, ideas that are weaker than they first seemed.
4. Fix and improve, then re-check. Stop after 2–3 rounds or when nothing meaningful is left to change.

## 6. Pick one and report

End with a short message:
- The path to the HTML file (as a link), and leave it open in the browser.
- A one-line summary of each option.
- **My pick: Option X — Name**, with 2–4 concrete reasons (fit with the existing UI, discoverability, implementation cost, edge cases), plus the strongest runner-up and when you'd choose it instead.
- Ask which one they want to take forward. **Don't implement it in the real codebase** unless the user asks.

If the user picks one (e.g. "go with 2"), implement that option for real. Match existing styles, verify it in the browser, and open a PR with a screenshot if they asked for one.
