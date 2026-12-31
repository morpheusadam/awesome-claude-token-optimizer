# 02 - Context management: compact early, keep the right things

Every turn re-reads the whole context (cache read). Sessions that grow to ~1M tokens make each turn expensive.

* `env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE = "25"` makes auto-compaction fire near 250k tokens on a 1M window (percent of the window). We stepped 20 -> 12 -> 15 -> 25; pick what fits your work.
* **Do not set it too low.** With many skills, rules and MCP servers, our context right after a compaction was already about 140k tokens. A 150k trigger then compacted again almost at once, over and over. Check your own size after a compaction with `/context` and leave clear room above it.
* Add a **Compact instructions** section to `CLAUDE.md` ([snippet](../templates/CLAUDE.snippet.md)) listing what the summary must keep (task, next step, approvals, limits, live values, decisions, failed attempts) and drop (raw output, file dumps).
* Start new unrelated tasks with `/clear`; long mixed contexts are the biggest hidden cost.
* A persistent work-state/memory tool that re-injects open tasks after compaction (e.g. claude-mem) removes the fear of compacting.

**Quality:** no loss if the compact instructions are good. Test by compacting mid-task and checking the next step is still correct.
