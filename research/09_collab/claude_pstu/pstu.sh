#!/usr/bin/env zsh
# Run a task on the claude-pstu account (second Claude account) and keep the chat history.
# usage: pstu.sh <chat-name> <prompt-file>     -> new chat, or continues <chat-name> if it already has a session
# Session ids are kept in sessions/<chat-name>.id; every turn's prompt and JSON result are kept in logs/.
# Full transcripts are stored by Claude Code itself under ~/.claude-pstu/projects/.
set -u
HERE="${0:A:h}"; NAME="$1"; PROMPT_FILE="${2:A}"
mkdir -p "$HERE/sessions" "$HERE/logs"
TS=$(date +%Y%m%d-%H%M%S)
cp "$PROMPT_FILE" "$HERE/logs/${NAME}_${TS}_prompt.md"
RESUME=()
[[ -s "$HERE/sessions/$NAME.id" ]] && RESUME=(--resume "$(cat "$HERE/sessions/$NAME.id")")
source ~/.zshrc >/dev/null 2>&1
cd "$HERE/../.."   # repo research/ root
claude-pstu -p "${RESUME[@]}" --output-format json --permission-mode acceptEdits \
  --allowedTools "${EXTRA_TOOLS:-}Read,Write,Edit,Glob,Grep,WebSearch,WebFetch,Bash(ls:*),Bash(cat:*),Bash(head:*),Bash(tail:*),Bash(wc:*),Bash(grep:*),Bash(find:*),Bash(sha256sum:*),Bash(/usr/bin/python3:*),Bash(python3:*),Bash(mkdir:*),Bash(diff:*)" \
  < "$PROMPT_FILE" \
  > "$HERE/logs/${NAME}_${TS}_result.json" 2> "$HERE/logs/${NAME}_${TS}_stderr.txt"
RC=$?
/usr/bin/python3 -I -c "
import json,sys
d=json.load(open(sys.argv[1]))
open(sys.argv[2],'w').write(d.get('session_id',''))
print('session', d.get('session_id'), 'error', d.get('is_error'), 'turns', d.get('num_turns'), 'cost', d.get('total_cost_usd'))
print((d.get('result') or '')[-3000:])
" "$HERE/logs/${NAME}_${TS}_result.json" "$HERE/sessions/$NAME.id"
echo "$TS $NAME rc=$RC session=$(cat "$HERE/sessions/$NAME.id" 2>/dev/null)" >> "$HERE/SESSIONS.log"
exit $RC
