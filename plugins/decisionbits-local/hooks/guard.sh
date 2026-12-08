#!/usr/bin/env bash
# Write guard of the plugin decisionbits-local (PreToolUse hook on Write, Edit, MultiEdit and NotebookEdit). It refuses
# writing into «Claude outputs» of a memory root (the folder with guia.md and metodo.md that contains it), and into
# $HOME/mnt/outputs when that is the same folder, and says where it goes. «Claude outputs» is where the Claude app leaves
# what it produces on a connected folder: it is not part of the memory, nobody finds it and, in a shared folder, the whole
# team reads it. What appears there after a command is the job of outputs.sh (PostToolUse).
#
# It only blocks, by exiting with 2 and its reason on standard error; it prints nothing on standard output, so it can
# never let a call through. Without a memory root, on any doubt or failure, it lets things pass silently.
# 2.2.6 (P101): a script of its own, apart from outputs.sh, plain enough for Claude's directory to read whole; the
# path is taken from the input with the shell's own patterns and tr, nothing else.
set -u
H="${HOME:-}"
INPUT="$(cat 2>/dev/null)" || exit 0
Q='"'
MARK='[memoria-salidas]'

case "$INPUT" in
  *"${Q}file_path${Q}"*) KEY=file_path ;;
  *"${Q}notebook_path${Q}"*) KEY=notebook_path ;;
  *) exit 0 ;;
esac
# the value after «"<key>":», up to its closing quote
REST=${INPUT#*"$Q$KEY$Q"}
REST=${REST#*:}
REST=${REST#"${REST%%[! ]*}"}
case "$REST" in "$Q"*) ;; *) exit 0 ;; esac
REST=${REST#"$Q"}
P=${REST%%"$Q"*}
case "$P" in /*) ;; *) exit 0 ;; esac

IN_OUTPUTS=""
# «…/<root>/Claude outputs/…», any case: the folder before the first such segment has to be a memory root
LOWER="$(echo "$P" | LC_ALL=C tr '[:upper:]' '[:lower:]')"
HEAD=${LOWER%%/claude outputs/*}
if [ "$HEAD" != "$LOWER" ] && [ -n "$HEAD" ]; then
  PARENT=${P:0:${#HEAD}}
  [ -f "$PARENT/guia.md" ] && [ -f "$PARENT/metodo.md" ] && IN_OUTPUTS=1
fi

# $HOME/mnt/outputs, when it is the «Claude outputs» of a root under $HOME/mnt: the same folder, or, if the app mounts it
# apart, the same content, not empty
if [ -z "$IN_OUTPUTS" ] && [ -n "$H" ] && [ -d "$H/mnt/outputs" ]; then
  case "$P" in
    "$H/mnt/outputs/"*)
      A="$(ls -A "$H/mnt/outputs" 2>/dev/null)"
      for G in "$H"/mnt/*/guia.md; do
        R="$(dirname "$G")"
        [ -f "$G" ] && [ -f "$R/metodo.md" ] || continue
        for D in "$R"/*/; do
          D=${D%/}
          [ -d "$D" ] || continue
          [ "$(basename "$D" | LC_ALL=C tr '[:upper:]' '[:lower:]')" = "claude outputs" ] || continue
          [ "$H/mnt/outputs" -ef "$D" ] && IN_OUTPUTS=1
          B="$(ls -A "$D" 2>/dev/null)"
          [ -n "$A" ] && [ "$A" = "$B" ] && IN_OUTPUTS=1
        done
      done
      ;;
  esac
fi

[ -n "$IN_OUTPUTS" ] || exit 0
echo "$MARK Nothing is written in «Claude outputs»: it is not part of the memory, nobody finds it and, in a shared folder, the whole team reads it. Save it in its project, in entregables/ or taller/ as a draft, and what is confidential (a contract, a proposal with a price, a resume, data of a client or of people) in restringido/; if it is not clear which project it belongs to, ask, and if it belongs to no project and the person wants it for themselves, ask them where they want it. What is temporary goes in the console's home folder, outside mnt/." >&2
exit 2
