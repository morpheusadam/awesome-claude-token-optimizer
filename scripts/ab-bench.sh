#!/bin/bash
# Fair A/B: run the SAME read-only prompts with a token tool OFF and ON, compare cost + turns.
# Usage: ab-bench.sh <repo-dir> "<read-only prompt>"
# Only toggle ONE thing between runs, and run each side at least twice (variance is large).
set -u
DIR="$1"; PROMPT="$2"; OUT="${OUT:-./bench-out}"; mkdir -p "$OUT"
S="$HOME/.claude/settings.json"; cp "$S" "$OUT/settings.keep.json"
restore(){ cp "$OUT/settings.keep.json" "$S"; }; trap restore EXIT
run(){ (cd "$DIR" && claude -p "$PROMPT" --model sonnet --output-format json --max-turns 30 \
  --allowedTools "Read,Grep,Glob,Bash" --disallowedTools "Edit,Write,NotebookEdit" > "$OUT/$1.json" 2> "$OUT/$1.err"); }
# OFF: remove the rtk PreToolUse hook only
python - "$S" <<'PY'
import json,sys
p=sys.argv[1]; d=json.load(open(p,encoding='utf-8'))
d.setdefault('hooks',{})['PreToolUse']=[h for h in d['hooks'].get('PreToolUse',[]) if 'rtk' not in json.dumps(h)]
json.dump(d,open(p,'w',encoding='utf-8'),indent=2,ensure_ascii=False)
PY
run off1; run off2
restore
run on1; run on2
python - "$OUT" <<'PY'
import json,sys,glob,os
for f in sorted(glob.glob(os.path.join(sys.argv[1],'*.json'))):
    if 'settings' in f: continue
    d=json.load(open(f,encoding='utf-8')); u=d.get('usage',{})
    print(os.path.basename(f), 'cost=$%.3f'%d.get('total_cost_usd',0), 'turns=',d.get('num_turns'),
          'cache_read=',u.get('cache_read_input_tokens'), 'out=',u.get('output_tokens'))
PY
