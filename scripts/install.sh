#!/usr/bin/env bash
# Installs the hooks into ~/.claude/token-optimizer. Does NOT touch settings.json: merge
# templates/settings.example.json yourself (it prints a reminder). Safe to re-run.
set -eu
DEST="$HOME/.claude/token-optimizer"
mkdir -p "$DEST"
cp "$(dirname "$0")/../hooks/model_router.py" "$(dirname "$0")/../hooks/budget.py" "$DEST/"
[ -f "$DEST/budget.json" ] || echo '{"days_per_week":7,"projects":{},"other_share":1.0}' > "$DEST/budget.json"
echo "Hooks copied to $DEST"
echo "Next: merge templates/settings.example.json into ~/.claude/settings.json (back it up first),"
echo "      paste templates/CLAUDE.snippet.md into ~/.claude/CLAUDE.md,"
echo "      then optionally: npm i -g ccusage ; cargo/winget/brew install rtk ; /plugin install context-mode"
