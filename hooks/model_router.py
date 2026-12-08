#!/usr/bin/env python3
"""UserPromptSubmit hook: score a prompt and tell Claude which model tier should do the hard part.

Default session model stays cheap (Sonnet). Only prompts that look like real judgement work
(money, live/irreversible changes, architecture, root-cause hunts) are escalated to ONE Opus subagent.
Nothing is blocked; the hook only prints a one-line hint that Claude Code adds to the context.

Force a tier per prompt with `!opus` or `!sonnet`.
Tune the keyword lists in router.json (same folder). Log: router.log (score, tier, first 50 chars).
"""
import json, os, re, sys, datetime as dt

BASE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = {
    "weight3": ["budget", "production", "deploy", "architecture", "root cause", "migration", "security", "money", "live", "irreversible"],
    "weight2": ["audit", "analysis", "analyze", "debug", "compare", "plan", "refactor", "design", "decide", "risk"],
    "weight1": ["why", "fix", "improve", "optimize", "review"],
    "minus":   ["install", "open", "list", "restart", "translate", "rename", "copy", "format"],
    "hard_at": 6, "medium_at": 3,
}


def load_cfg():
    try:
        with open(os.path.join(BASE, "router.json"), encoding="utf-8") as f:
            return {**DEFAULT, **json.load(f)}
    except Exception:
        return DEFAULT


def has(word, text):
    if re.fullmatch(r"[a-z0-9 ]+", word):
        return re.search(r"\b" + re.escape(word) + r"s?\b", text) is not None
    return word in text


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        prompt = json.loads(sys.stdin.read()).get("prompt", "")
    except Exception:
        return
    if not prompt:
        return
    low = prompt.lower().strip()
    if re.search(r"(^|\s)!opus\b", low):
        print('ROUTER: user forced OPUS. Do the whole task via one Agent call with model "opus", passing full context.')
        return
    if re.search(r"(^|\s)!sonnet\b", low):
        print("ROUTER: user forced SONNET. Do it yourself, no Opus subagent.")
        return
    cfg = load_cfg()
    score, hits = 0, []
    for w, k in (("weight3", 3), ("weight2", 2), ("weight1", 1)):
        for word in cfg[w]:
            if has(word, low):
                score += k
                hits.append(word)
    score -= 2 * sum(has(w, low) for w in cfg["minus"])
    n = len(prompt)
    score += 3 if n > 1500 else 2 if n > 600 else -2 if n < 40 else 0
    if re.fullmatch(r"(ok|okay|yes|no|thanks|continue|go on|done)[\s!.?]*", low):
        score = 0
    tier = "opus-high" if score >= cfg["hard_at"] else "opus-medium" if score >= cfg["medium_at"] else "sonnet"
    try:
        with open(os.path.join(BASE, "router.log"), "a", encoding="utf-8") as f:
            f.write("%s\t%d\t%s\t%s\n" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M"), score, tier, re.sub(r"\s+", " ", prompt)[:50]))
    except Exception:
        pass
    h = ", ".join(hits[:4])
    if tier == "opus-high":
        print('ROUTER: score %d (%s) = HARD. Do lookups and mechanical steps yourself on Sonnet; hand ONLY the '
              'judgement/decision/final-writing core to ONE Agent call with model "opus" and full context.' % (score, h))
    elif tier == "opus-medium":
        print('ROUTER: score %d (%s) = MEDIUM. Do it yourself on Sonnet; only if a real judgement call appears, '
              'hand that part to ONE Agent call with model "opus".' % (score, h))


if __name__ == "__main__":
    main()
