#!/usr/bin/env python3
"""Per-project daily token budget for Claude Code, from your own local transcripts. No network, no cost.

Units = API-equivalent USD (cost-weighted tokens), the closest local proxy for plan usage.
100% weekly is calibrated from the status line's rate_limits.seven_day.used_percentage; until the first
status-line render arrives it falls back to "last 7 days of local spend = 100%".
Daily pool = weekly / 7, split by the shares in budget.json.

Modes:
  budget.py hook        UserPromptSubmit hook (stdin JSON): once per project per day, prints a BUDGET: line
                        telling Claude to add one warning line. NEVER blocks.
  budget.py statusline  Status line command (stdin JSON): prints "model | ctx % | 5h % | week %" and stores the rate limits.
  budget.py report      Prints today's usage per project.

Configure projects in budget.json next to this file, e.g.
  {"days_per_week": 7,
   "projects": {"webshop": {"share": 0.4, "markers": ["webshop", "my-shop"]},
                "blog":    {"share": 0.2, "markers": ["blog"]}},
   "other_share": 0.4}
A session belongs to the project whose marker appears in its working directory (or most in its messages).
"""
import json, os, sys, glob, time, datetime as dt

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, "budget_state.json")
CONF = os.path.join(BASE, "budget.json")
ROOT = os.path.expanduser("~/.claude/projects")
PRICE = {"opus": (5, 25), "fable": (5, 25), "sonnet": (3, 15), "haiku": (1, 5)}  # $/Mtok in, out - adjust to current pricing
DEFAULT_CONF = {"days_per_week": 7, "projects": {}, "other_share": 1.0}


def load(p, default):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save(p, d):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(tmp, p)


def cost(model, u):
    pi, po = next((v for k, v in PRICE.items() if k in model), (3, 15))
    return (u.get("input_tokens", 0) * pi + u.get("cache_read_input_tokens", 0) * pi * 0.1
            + u.get("cache_creation_input_tokens", 0) * pi * 1.25 + u.get("output_tokens", 0) * po) / 1e6


def hour_key(ts):
    return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H")


def session_of(path):
    p = path.replace(os.sep, "/")
    if "/subagents/" in p:
        return p.split("/")[-3]
    return os.path.splitext(os.path.basename(p))[0]


def scan(st, conf):
    markers = {n: [m.lower() for m in v.get("markers", [n])] for n, v in conf["projects"].items()}
    files, sess, buckets = st.setdefault("files", {}), st.setdefault("sessions", {}), st.setdefault("buckets", {})
    cutoff = time.time() - 9 * 86400
    for f in glob.glob(ROOT + "/**/*.jsonl", recursive=True):
        try:
            mt, size = os.path.getmtime(f), os.path.getsize(f)
        except OSError:
            continue
        if mt < cutoff:
            continue
        fi = files.setdefault(f, {"off": 0, "last": ""})
        if size <= fi["off"]:
            continue
        sid = session_of(f)
        s = sess.setdefault(sid, {"cwd": "", "n": {}})
        with open(f, "rb") as fh:
            fh.seek(fi["off"])
            chunk = fh.read()
        end = chunk.rfind(b"\n")
        if end < 0:
            continue
        fi["off"] += end + 1
        for raw in chunk[:end].split(b"\n"):
            line = raw.decode("utf-8", "ignore")
            low = line.lower()
            if not s["cwd"] and '"cwd"' in line:
                try:
                    c = json.loads(line).get("cwd", "").lower().replace("\\", "/")
                    s["cwd"] = next((n for n, ms in markers.items() if any(m in c for m in ms)), "other")
                except Exception:
                    pass
            if '"type":"assistant"' in line:
                for n, ms in markers.items():
                    k = sum(low.count(m) for m in ms)
                    if k:
                        s["n"][n] = s["n"].get(n, 0) + k
            if '"usage"' not in line:
                continue
            try:
                d = json.loads(line)
            except Exception:
                continue
            m = d.get("message") or {}
            u, mid, model = m.get("usage"), m.get("id", ""), m.get("model", "")
            if not u or not mid or mid == fi["last"] or model == "<synthetic>" or not d.get("timestamp"):
                continue
            fi["last"] = mid
            b = buckets.setdefault(hour_key(d["timestamp"]), {})
            b[sid] = b.get(sid, 0) + cost(model, u)
    old = (dt.datetime.now() - dt.timedelta(days=9)).strftime("%Y-%m-%d %H")
    for k in [k for k in buckets if k < old]:
        del buckets[k]
    for k in [k for k in files if not os.path.exists(k)]:
        del files[k]


def project(s, conf):
    if s.get("cwd") in conf["projects"]:
        return s["cwd"]
    n = s.get("n", {})
    if not n:
        return "other"
    p, k = max(n.items(), key=lambda x: x[1])
    return p if k >= 3 else "other"


def weekly_units(st):
    b, rl = st.get("buckets", {}), st.get("rate", {})
    pct, resets = rl.get("week_pct"), rl.get("week_resets")
    if pct and pct >= 3 and resets:
        start = dt.datetime.fromtimestamp(resets - 7 * 86400).strftime("%Y-%m-%d %H")
        used = sum(sum(v.values()) for k, v in b.items() if k >= start)
        if used > 0:
            return used / (pct / 100.0), "calibrated (week %d%%)" % pct
    start = (dt.datetime.now() - dt.timedelta(days=7)).strftime("%Y-%m-%d %H")
    return sum(sum(v.values()) for k, v in b.items() if k >= start), "estimate (last 7 days = 100%)"


def names(conf):
    return list(conf["projects"]) + ["other"]


def shares(conf):
    s = {n: v.get("share", 0) for n, v in conf["projects"].items()}
    s["other"] = conf.get("other_share", 1.0 - sum(s.values()))
    return s


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "report"
    conf = {**DEFAULT_CONF, **load(CONF, {})}
    raw = sys.stdin.read() if mode in ("hook", "statusline") else ""
    try:
        inp = json.loads(raw) if raw else {}
    except Exception:
        inp = {}
    st = load(STATE, {})
    if mode == "statusline":
        rl = inp.get("rate_limits") or {}
        sd, fh = rl.get("seven_day") or {}, rl.get("five_hour") or {}
        if sd.get("used_percentage") is not None:
            r = sd.get("resets_at")
            if isinstance(r, str):
                try:
                    r = dt.datetime.fromisoformat(r.replace("Z", "+00:00")).timestamp()
                except Exception:
                    r = None
            st["rate"] = {"week_pct": sd["used_percentage"], "week_resets": r, "five_pct": fh.get("used_percentage"), "ts": time.time()}
            save(STATE, st)
        ctx = (inp.get("context_window") or {}).get("used_percentage")
        parts = [(inp.get("model") or {}).get("display_name", "")]
        if ctx is not None:
            parts.append("ctx %d%%" % ctx)
        if fh.get("used_percentage") is not None:
            parts.append("5h %d%%" % fh["used_percentage"])
        if sd.get("used_percentage") is not None:
            parts.append("week %d%%" % sd["used_percentage"])
        print(" | ".join(p for p in parts if p))
        return
    scan(st, conf)
    w, how = weekly_units(st)
    daily = w / conf["days_per_week"]
    sh = shares(conf)
    lim = {n: daily * sh.get(n, 0) for n in names(conf)}
    day = dt.datetime.now().strftime("%Y-%m-%d")
    used = {n: 0.0 for n in names(conf)}
    for k, v in st.get("buckets", {}).items():
        if k.startswith(day):
            for sid, c in v.items():
                used[project(st["sessions"].get(sid, {}), conf)] += c
    if mode == "report":
        save(STATE, st)
        print("100%% weekly ~ %.0f units, %s; daily pool %.0f" % (w, how, daily))
        for n in names(conf):
            print("%-14s used %7.1f / limit %7.1f  = %4.0f%%" % (n, used[n], lim[n], 100 * used[n] / lim[n] if lim[n] else 0))
        return
    tp = inp.get("transcript_path") or ""
    sid = inp.get("session_id") or (session_of(tp) if tp else "")
    p = project(st.get("sessions", {}).get(sid, {}), conf)
    warned = st.setdefault("warned", {})
    for k in [k for k in warned if k != day]:
        del warned[k]
    if lim.get(p) and used[p] >= lim[p] and p not in warned.setdefault(day, []):
        warned[day].append(p)
        print('BUDGET: project "%s" passed its daily share today (%.0f%% of its daily limit). Keep working on the request, '
              'but at the END of your reply add ONE line: "Warning: you reached today\'s budget share for project %s."'
              % (p, 100 * used[p] / lim[p], p))
    save(STATE, st)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
