# 01 - Model routing: Sonnet by default, Opus only when it matters

**Why:** in our audit the most expensive model was 58% of spend, mostly on tasks a cheaper model does equally well.

**How**
1. Set `"model": "sonnet"` in `~/.claude/settings.json`. Never leave it on `opus` (it drifts back after experiments; re-check now and then).
2. Install [`hooks/model_router.py`](../hooks/model_router.py) as a `UserPromptSubmit` hook. It scores the prompt:
   money/live/irreversible words (+3), analysis/design words (+2), weak hints (+1), mechanical words (-2), long prompt (+2/+3), very short (-2).
   Score >= 6 = hand only the judgement core to ONE Opus subagent; 3-5 = Sonnet unless a real judgement call appears; below = Sonnet silently.
3. Force per prompt with `!opus` or `!sonnet`.
4. Tune keywords in `router.json` (same folder as the hook) and look at `router.log` after a week.

**Quality:** hard decisions still get Opus. The router only stops easy work from paying Opus prices.
**Check:** run your 5 most typical tasks on Sonnet vs Opus once; keep Opus only where output is visibly worse.
