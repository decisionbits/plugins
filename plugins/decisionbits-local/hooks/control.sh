#!/usr/bin/env bash
# Opening control of the plugin memoria (Stop hook). When a response ends, if the conversation has a folder
# connected and the memory has not been opened yet, it reminds Claude, once per conversation.
#
# It never blocks with an error: when it steps in it exits with 0 and leaves the reminder as context
# (Stop's hookSpecificOutput.additionalContext, which continues the conversation without showing the person an error).
# It does nothing without connected folders, and on any doubt or failure it lets things pass silently. It steps in only if:
#   1. There is a connected memory: a root with guia.md and metodo.md under $HOME/mnt (the desktop app); or, in a
#      cloud session linked to the computer, the system notice that lists the folders the person picked
#      and Claude has not looked at them yet (get_device_info, device_list_dir): if it looked and did not open, there is no memory.
#   2. There was no opening: no tool result starting with what open.py prints, nor the line
#      «Decisionbits · <org> · v<version>» (2.0.0: only the opening's box, not «Decisionbits · avisos» or «· mantenimiento»; «Memoria de trabajo ·» until 1.32, «Memoria activa» until 1.22.0) in the response that just ended.
#   3. It is not the board's update (a scheduled task that is not a work session).
#   4. This control did not step in before in this conversation: it notes it in a stamp per conversation (session_id),
#      outside the folder; if it cannot note it, it does not step in, so as not to repeat itself.
# No python or jq: grep and sed (the start hook only uses python3, with a time limit, for the opening's download).
set -u
HOME="${HOME:-}"
INPUT="$(cat 2>/dev/null)" || exit 0
# what follows a reminder from this same control is not looked at again
printf '%s' "$INPUT" | grep -Eq '"stop_hook_active"[[:space:]]*:[[:space:]]*true' && exit 0
# the response that just ended already opened (the transcript may lag behind)
printf '%s' "$INPUT" | grep -Eq 'Decisionbits (·|\\u00b7)[^|"]*(·|\\u00b7) v[0-9]|Memoria de trabajo (·|\\u00b7)|Memoria activa' && exit 0
T="$(printf '%s' "$INPUT" | sed -n 's/.*"transcript_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1)"
[ -n "$T" ] && [ -r "$T" ] || exit 0

MARK='[memoria-apertura]'
# 4. it already stepped in in this conversation
SID="$(printf '%s' "$INPUT" | sed -n 's/.*"session_id"[[:space:]]*:[[:space:]]*"\([A-Za-z0-9_.-]*\)".*/\1/p' | head -n 1)"
[ -n "$SID" ] || exit 0
STAMPS="${CLAUDE_PLUGIN_DATA:-${TMPDIR:-/tmp}/memoria-control-$(id -u 2>/dev/null || echo x)}"
STAMPS="${STAMPS%/}/memoria-control"
[ -e "$STAMPS/$SID" ] && exit 0
exit 0
