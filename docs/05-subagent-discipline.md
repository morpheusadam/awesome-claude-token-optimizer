# 05 - Subagent discipline

54% of our spend came from subagents and workflows.

* `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` as the default subagent model; pass `model: "opus"` only for judgement-heavy work.
* Send bulky reads (web page text, crawls, long logs, big files) to ONE subagent that returns a short summary, so raw text never sits in the main context.
* Effort ladder: low = mechanical, medium = normal research/drafts, high = sensitive judgement, xhigh = final verify of a costly decision, max = never by default.
* No multi-agent workflow fan-out unless you explicitly want that scale. In multi-step workflows use Sonnet for draft/review steps and Opus only for finalize/verify.
* Brief subagents with full context in one prompt; vague briefs cause expensive re-work.
