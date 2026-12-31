# 06 - Memory injection and handoffs

* Limit what a memory plugin injects at session start (we cut observations 50 -> 8, sessions 10 -> 2, disabled file-read gate and per-prompt search hook). Keep the open work-state list.
* Keep an index file small: one line per memory, details in separate files opened only when the topic is in play.
* Watch the index limit: Claude Code warned us that only part of a 35 KB `MEMORY.md` was loaded (limit about 24 KB), so the last lines were silently missing from the session. Shorten the lines before adding new ones.
* Working on several projects? Give each project folder its own short index with the shared rules plus that project's lines, instead of one long index loaded everywhere.
* Handoff on demand (`!handoff`): one self-contained prompt (project + read-first files, goal, done+verified, exact state, next steps, decisions and failed attempts, open questions). A fresh session continues with no quality loss and a tiny context.
