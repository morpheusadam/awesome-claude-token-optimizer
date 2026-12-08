# 04 - Condense and offload tool output

* **RTK** (https://github.com/rtk-ai/rtk, Apache-2.0): a Rust binary and a PreToolUse Bash hook that rewrites noisy commands (git, ls, test runners, build logs) into condensed output with the signal kept. Measured here: 8,201 commands, 2.5M input tokens, **27.8% saved**. After `rtk init -g`, `rtk gain` shows savings. Re-run as `rtk bypass <cmd>` if a result looks wrong.
* **context-mode** (https://github.com/mksglu/context-mode): large tool results are indexed and cut to the best-matching parts; `ctx_search` retrieves the rest, `ctx_execute` runs code and prints only the answer.
* Cap runaway output: `MAX_MCP_OUTPUT_TOKENS=15000`, `BASH_MAX_OUTPUT_LENGTH=20000`.
* Prefer Grep/Glob then Read with offset/limit over reading whole files.

**Quality:** lossless in intent (noise removed, errors and results kept). Savings are small on short sessions and large on long ones.
