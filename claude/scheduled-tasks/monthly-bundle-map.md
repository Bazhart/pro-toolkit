# Template: monthly bundle map

Schedule: first Monday of the month, mid-morning (if your app only offers weekly, pick Monday and the task skips when the day of the month is above 7). Name: `monthly-bundle-map`.
Copy everything under the line, replace the `<PLACEHOLDERS>`.

---
name: monthly-bundle-map
description: First Monday of the month: refresh the bundle sheets and the bundle map, report what to fix first.
---

You refresh the user's bundle map, unattended.

If today's day of the month is above 7, reply "Not the first Monday, skipped." and stop.

Use the `bundle-map` skill in refresh mode on `<BUNDLES_FOLDER>`. Read only what changed since the date in `<BUNDLES_FOLDER>/00-index.md`: new exported conversations, skills, agents, scheduled tasks, published pages.

Update the sheets in place, regenerate `bundle-map.html`, and run `graphify update` on `<BUNDLES_FOLDER>` if graphify is installed.

Hard rules: read only outside `<BUNDLES_FOLDER>`. Never move, archive or delete a skill or file: only propose it. Never publish or share the map. Never copy secret values into a sheet. Keep personal bundles out of the work folder.

End with a short report in <LANGUAGE> (5 lines at most): new tools, fixed, still to fix first, unused for 60+ days (archive candidates), missing.
