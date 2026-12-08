# 06 - Memory injection and handoffs

* Limit what a memory plugin injects at session start (we cut observations 50 -> 8, sessions 10 -> 2, disabled file-read gate and per-prompt search hook). Keep the open work-state list.
* Keep an index file small: one line per memory, details in separate files opened only when the topic is in play.
* Handoff on demand (`!handoff`): one self-contained prompt (project + read-first files, goal, done+verified, exact state, next steps, decisions and failed attempts, open questions). A fresh session continues with no quality loss and a tiny context.
