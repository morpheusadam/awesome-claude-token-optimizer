# Awesome Claude Token Optimizer

### Spend fewer tokens in Claude Code without giving up capability: a playbook, two small hooks and an A/B script

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Awesome](https://img.shields.io/badge/awesome-list-fc60a8.svg)](#)
[![Claude Code](https://img.shields.io/badge/for-Claude%20Code-d97757.svg)](https://docs.claude.com/en/docs/claude-code)

**What it is:** a set of notes and working scripts for Claude Code users who keep hitting usage limits. It covers model routing (Sonnet by default, Opus only when needed), earlier auto-compact, trimming the skill list, condensing command output, and a daily budget readout.
**Who it is for:** Claude Code users on Pro/Max, and anyone watching an Anthropic API bill.

Limits run out fast when every prompt, tool result and idle skill is re-read on every turn.
The numbers below come from an audit of the author's own heavy daily setup (about 55k calls, 32M tokens in the audited window), so treat them as one real data point and re-measure on your own work.

> **The rule behind every tip:** remove waste, never remove capability. Route work to the cheapest model that can do it well,
> shrink noisy tool output, trim idle context, and measure with A/B runs. Techniques that cost quality or did not save money are listed under [What did NOT work](docs/08-what-did-not-work.md).

## Where the tokens went (author's audit)

| Finding | Number |
|---|---|
| Share of spend from the most expensive model (Opus) | 58% |
| Share of spend from subagents and workflows | 54% |
| Cache reads / cache writes / output | 47% / 29% / 24% |
| Fixed baseline per call (system prompt, skills, memory) | about 72k tokens |
| Sessions before auto-compact tuning | up to 1M tokens of context per turn |
| Bash output tokens saved by RTK over 8,201 commands | 27.8% |

## The 10 techniques (ordered by payoff)

| # | Technique | Typical effect | Quality risk | Guide |
|---|---|---|---|---|
| 1 | **Default to Sonnet, escalate to Opus only for judgement** (hook router + `!opus` / `!sonnet`) | Largest single saving | None: hard parts still get Opus | [01](docs/01-model-routing.md) |
| 2 | **Auto-compact earlier** (`CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=25`) with *compact instructions* | Stops 1M-token turns | None if instructions list what to keep | [02](docs/02-context-management.md) |
| 3 | **Trim the skill list** (`skillOverrides: name-only`, `skillListingMaxDescChars`) | Smaller fixed baseline | None: skills still load on demand | [03](docs/03-skill-trimming.md) |
| 4 | **Condense command output** with [RTK](https://github.com/rtk-ai/rtk) (PreToolUse hook) | 60-90% on noisy commands, 27.8% overall for us | None: signal kept, noise dropped | [04](docs/04-output-condensing.md) |
| 5 | **Keep big outputs out of the chat** with [context-mode](https://github.com/mksglu/context-mode) (index + search) | Large on log/web/JSON heavy work | None | [04](docs/04-output-condensing.md) |
| 6 | **Bulky reads go to one cheap subagent** that returns a summary | Raw text never re-read every turn | Low: ask for exact quotes where needed | [05](docs/05-subagent-discipline.md) |
| 7 | **Subagent model + effort policy** (`CLAUDE_CODE_SUBAGENT_MODEL=sonnet`, low/medium/high ladder) | Big on multi-agent work | None: effort follows task risk | [05](docs/05-subagent-discipline.md) |
| 8 | **Trim memory injection** (fewer observations/sessions re-injected at start) | Smaller baseline | Low: keep work-state lists | [06](docs/06-memory-and-handoff.md) |
| 9 | **Daily per-project budget + status line** (`hooks/budget.py`) | Visibility, no surprise limits | None | [07](docs/07-budget-tracking.md) |
| 10 | **Measure with fair A/B** before keeping any tool | Prevents adding tools that cost more | n/a | [09](docs/09-benchmark-method.md) |

> **Updated December 2026:** the auto-compact value moved from 15 to 25 after 15 caused repeated compactions on a heavy setup ([why](docs/02-context-management.md)). Memory index limits and direct handling of long outputs were added to the guides.

## Quick start (5 minutes)

```bash
git clone https://github.com/morpheusadam/awesome-claude-token-optimizer
cd awesome-claude-token-optimizer
bash scripts/install.sh           # copies hooks to ~/.claude/token-optimizer
```

Then merge [`templates/settings.example.json`](templates/settings.example.json) into `~/.claude/settings.json` (back it up first) and paste
[`templates/CLAUDE.snippet.md`](templates/CLAUDE.snippet.md) into `~/.claude/CLAUDE.md`. Optional tools:

```bash
npm i -g ccusage                  # cost reports from local transcripts
winget install rtk-ai.rtk         # or: cargo install / brew, see the RTK repo
# inside Claude Code: /plugin install context-mode
```

Undo anything by restoring your `settings.json` backup.

## What is in this repo

| Path | What it is |
|---|---|
| [`hooks/model_router.py`](hooks/model_router.py) | UserPromptSubmit hook: scores each prompt (money, live changes, architecture, long prompts) and hints Sonnet vs one Opus subagent. Configurable keyword lists. |
| [`hooks/budget.py`](hooks/budget.py) | Local daily per-project budget, status line (`ctx % / 5h % / week %`), once-a-day warning. Reads only your own transcripts. |
| [`scripts/ab-bench.sh`](scripts/ab-bench.sh) | Fair A/B harness: same read-only prompt, one tool ON vs OFF. |
| [`templates/`](templates) | Ready `settings.json` and `CLAUDE.md` snippets. |
| [`docs/`](docs) | One page per technique, plus [tool list](docs/10-tools-and-licenses.md) and [FAQ](docs/11-faq.md). |
| [`benchmarks/`](benchmarks/README.md) | Measured A/B results. |

## Honest results

* A/B (Sonnet, same read-only tasks, only the new tools toggled): **cost and answer quality were equal** (code task $0.243 vs $0.247, SEO check $0.179 vs $0.183). Savings from output condensing only show up in **long sessions with big outputs**, where RTK measured 27.8% fewer tool-output tokens.
* A first test with five extra MCP servers installed at once was **10-20% more expensive**, because every tool schema is re-sent each turn. More tools is not better. See [What did NOT work](docs/08-what-did-not-work.md).
* Quality claims are about *design* (cheapest model that is sufficient, lossless trimming) plus the measurement method here. Re-run the A/B on your own work before trusting any number.

## Who this is for

Claude Code power users on Pro/Max hitting limits, teams watching the Anthropic API bill, anyone running many parallel sessions, subagents or workflows, and people building agent setups who want a reproducible cost baseline.

## Keywords

claude code token optimization, reduce claude token usage, claude max limit, claude code cost reduction, claude code hooks, claude code model routing, sonnet vs opus routing, claude autocompact, claude subagents cost, claude code skills context, RTK, context-mode, ccusage, prompt caching, claude code best practices

## Contributing

Issues and PRs welcome: add a measured technique with before/after numbers and a quality check. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. Third-party tools linked here keep their own licenses ([list](docs/10-tools-and-licenses.md)).

<!-- jala:footer:start -->
---

### Connect & support

- Website: [bineret.com](https://bineret.com)
- Telegram: [@Bineretweb](https://t.me/Bineretweb)
- GitHub: [@morpheusadam](https://github.com/morpheusadam)
- Donate (crypto: USDT, BTC, ETH): https://github.com/morpheusadam/.github/blob/main/DONATE.md

If this project is useful to you, a star helps other people find it.
<!-- jala:footer:end -->
