# 08 - What did NOT work (so you can skip it)

* **Installing many token/code-intelligence MCP servers at once.** First test with five extra tools: +10-20% cost, because their schemas are sent every turn. Fair A/B with only RTK + context-mode: cost equal. We removed serena and jcodemunch MCPs, disabled codebase-memory, kept code-review-graph only in two big repos.
* **Context-size reminders every prompt.** Annoying, no saving once auto-compact is tuned.
* **Rewriting CLAUDE.md with an auto-"optimizer" (`cto init`).** Skipped: quality risk without a measured gain.
* **Embedding-index tools needing a vector DB and an embedding key** (claude-context): cost and setup outweighed benefit.
* **Many parallel windows and Opus workflow fan-out:** one multi-workflow session was 23% of three days' spend.
