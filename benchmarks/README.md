# Benchmarks

Fair A/B, Sonnet, read-only tasks, only RTK + context-mode (+ one code graph) toggled, 2 runs per side.

| Task | OFF cost | ON cost | OFF turns | ON turns |
|---|---|---|---|---|
| Code question (find a flow, name a bug with file:line) | $0.243 | $0.247 | 4 | 8 |
| SEO page check (curl + 3 fixes) | $0.179 | $0.183 | 2 | 2 |

Read: no saving and no loss on short tasks. Gains appear in long, output-heavy sessions (RTK: 27.8% fewer tool-output tokens over 8,201 commands).
First unfair test (five extra MCP servers on at once) cost 10-20% MORE: tool schemas are re-sent every turn.
Raw JSON files are not published because they contain private repo content; reproduce with `scripts/ab-bench.sh`.
