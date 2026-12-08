# 03 - Skill list trimming

Each installed skill adds its name and description to every request. With hundreds of skills this is a large fixed baseline.

* `"skillListingMaxDescChars": 250` shortens descriptions.
* `"skillOverrides": { "skill-name": "name-only" }` keeps the skill callable but removes its description from the listing. Do this for niche skills (we did ~150 of ~300).
* Disable whole plugins you duplicate (`enabledPlugins: { "x@y": false }`).

**Quality:** none lost for skills you invoke by name or that Claude loads from a clear name. Keep descriptions for the 20-30 skills you use daily.
