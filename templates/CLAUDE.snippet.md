# Token discipline (paste into your global ~/.claude/CLAUDE.md)

- Search before reading: Grep/Glob to locate, then Read only the needed line range.
- Don't re-read files you just edited or already have in context.
- Batch independent tool calls in one turn; prefer one combined shell command over many small ones.
- Bulky reads (web page text, crawls, long logs, big files/exports, multi-page research) go to ONE
  Sonnet subagent that returns a short summary. Raw output must not land in the main chat
  (it is re-read on every later turn).
- Subagents only for broad multi-file searches or truly parallel work. They default to Sonnet;
  use Opus only for judgement-heavy work.
- Make minimal, targeted edits. No unrequested refactors, comments or docs.
- Reply concisely: answer first, no preamble, no restating the question, no closing recap.

# Effort policy for subagents
- low: mechanical work (fetch, grep, copy, format, summaries)
- medium: normal research, drafts, read-only checks
- high: sensitive judgement (money, live changes, root-cause hunts)
- xhigh: only the final verify/judge step of a big decision. max: never by default.

# Compact instructions (what the auto-compaction summary must keep)
Keep: the active project and folder, the current task and exact next step, approvals given and what they
cover, "do not touch" items and safety limits, live values (IDs, URLs, paths, counts), decisions and why,
failed attempts not to retry. Drop: raw tool output, file dumps, page text, finished side topics.
