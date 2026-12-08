# 07 - Budget tracking

[`hooks/budget.py`](../hooks/budget.py) reads your own transcripts in `~/.claude/projects` (no network).

1. Create `~/.claude/token-optimizer/budget.json`:
   `{"days_per_week":7,"projects":{"shop":{"share":0.4,"markers":["shop"]},"blog":{"share":0.2,"markers":["blog"]}},"other_share":0.4}`
2. Add the hook (warns once per project per day, never blocks) and the status line (shows `ctx % | 5h % | week %` and calibrates 100% from your real weekly percentage).
3. `python budget.py report` prints today's use per project. Install `ccusage` for per-day/model reports.

Caveat: web and other machines are not in local transcripts.
