#!/usr/bin/env bash
# Start hook of the plugin decisionbits-local (until 1.32.5, memoria). It injects as context the contract's block of
# instructions (its annex setup.md), how to recognize the folder, what to do with several and where
# the account writes; the skills say the rest. The block's text lives in the annex and here
# it is only read: a single source.
set -u
ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
CONTRACT="$ROOT/skills/conventions/setup.md"
VERSION="$(sed -n 's/.*"version": *"\([0-9.]*\)".*/\1/p' "$ROOT/.claude-plugin/plugin.json" 2>/dev/null | head -n 1)"
BLOCK="$(sed -n '/^Este proyecto trabaja sobre una memoria/,/^Antes de guardar algo/p' "$CONTRACT" 2>/dev/null)"
# If the contract lost the block's last line, sed would run to the end of the file: better inject nothing
[ -n "$BLOCK" ] && printf '%s\n' "$BLOCK" | tail -n 1 | grep -q '^Antes de guardar algo' || exit 0

# The minimal opening lives in its annex of the session skill (1.24.8): it is injected here so the conversation does not have
# to load the whole skill just to open. Like the block: if it lost its last line, nothing is injected.
MINIMAL="$(sed -n '/^Minimal opening, without loading the session skill/,/^6\. If the request is work of a project/p' "$ROOT/skills/session/minimal.md" 2>/dev/null)"
printf '%s\n' "$MINIMAL" | tail -n 1 | grep -q '^6\. If the request' || exit 0

# In the desktop app the connected folders are mounted under $HOME/mnt: if some folder is mounted and none is a root,
# one line is enough (1.24.8). With nothing mounted it is unknown (the cloud linked to the computer mounts nothing here, and Google
# Drive on Windows is not mounted even when connected): the whole notice goes.
HAS_ROOT=""
if [ -n "${HOME:-}" ] && [ -d "$HOME/mnt" ]; then
  for d in "$HOME"/mnt/*/; do
    [ -d "$d" ] || continue
    HAS_ROOT=no
    [ -f "$d/guia.md" ] && [ -f "$d/metodo.md" ] && { HAS_ROOT=1; break; }
  done
fi

# P102 (2.2.7): with no root under $HOME/mnt, a session on the computer (Remote Control, Claude Code) may have one in its
# working folder: the folder itself or one of its parents up to $HOME (a session started inside a project), or one at its
# first level (never at the first level of $HOME itself, where macOS would ask for access to Desktop or Documents). Every root
# found goes on its own ROOT line, and its minimal opening runs open.py directly over it with --directa. A path with a quote,
# «$», a backtick or a backslash is left out: it goes inside a command the session runs on the computer.
NL='
'
DIRECT_ROOTS=""
is_root() { [ -f "$1/guia.md" ] && [ -f "$1/metodo.md" ]; }
add_root() {
  case "$1" in *[\'\"\$\`\\]*) return ;; esac
  case "$NL$DIRECT_ROOTS$NL" in *"$NL$1$NL"*) return ;; esac
  DIRECT_ROOTS="${DIRECT_ROOTS:+$DIRECT_ROOTS$NL}$1"
}
if [ "$HAS_ROOT" != 1 ]; then
  for base in "${CLAUDE_PROJECT_DIR:-}" "${PWD:-}"; do
    [ -n "$base" ] && [ -d "$base" ] || continue
    [ "$base" = "/" ] || base="${base%/}"
    d="$base"
    while [ -n "$d" ] && [ "$d" != "/" ] && [ "$d" != "." ] && [ "$d" != "${HOME%/}" ]; do
      if is_root "$d"; then add_root "$d"; break; fi
      d="$(dirname "$d")"
    done
    [ "$base" = "${HOME%/}" ] && continue
    for d in "$base"/*/; do
      is_root "$d" && add_root "${d%/}"
    done
  done
  [ -n "$DIRECT_ROOTS" ] && HAS_ROOT=1
fi

# How it introduces itself. The scheduled tasks and prompts of 1.32.5 and earlier ask for the skills with the old prefix: it
# says once here which one is current, so they keep loading without anyone rewriting their prompt.
SOY="Plugin Decisionbits Local ${VERSION} (decisionbits-local; until 1.32.5, memoria: a skill asked for as memoria:<skill> is decisionbits-local:<skill>, with its English name: sesion→session, tablero→board, tarea-tablero→board-task, calidad→review, consulta→ask; migrar→new, and entregable, revisar and donde-va→conventions)."
if [ "$HAS_ROOT" = no ]; then
  TEXT="${SOY} None of the folders mounted in this console is a memory (with guia.md and metodo.md at its first level). If get_device_info lists a connected folder that is not in \$HOME/mnt (Google Drive on Windows), or a memory is connected later, load the session skill of this plugin and follow its «Minimal opening» (its annex minimal.md) then, before reading it. If they ask for something about the method without a folder, its annex no-folder.md. Otherwise, ignore this notice."
else
TEXT="${SOY} A connected folder with guia.md and metodo.md at its first level is the memory of an organization that follows the Memoria method. If the conversation has connected folders, belongs to a Claude project or this notice carries a ROOT line, the first call of your first answer is the one of step 1 below. Before the first call, outside threads, the answer carries only one line, «Decisionbits · trayendo el contexto…», and nothing more. In a thread with the folder's tools (device_list_dir), the first call puts instead the progress card «Decisionbits · <organización> · abriendo <área>/<proyecto>» («Decisionbits · abriendo la memoria» without the organization or the project), with the steps «Listando la carpeta», «Trayendo guía, área y proyecto» and «Leyendo decisiones y sesiones», in the same message as step 1's calls; each step is marked in the same message as the opening's calls that do it, without turns of its own, and the card ends in «Listo» before the answer. The app does not show the card's header, so the title also goes as the card's first step, already marked done (the header keeps the same text); «Decisionbits · abriendo la memoria» as the first step changes as soon as the organization and the project are known, and the first step is removed the day the app shows the header. The version is not on the card: it goes in the box, once the root's metodo.md is read. A scheduled task carries neither the line nor the card, and does no opening. Without a memory: if they ask for something about the method, the annex no-folder.md of the session skill; otherwise, ignore this notice.

${MINIMAL}

With a memory, this counts as the project's instructions:

${BLOCK}

With several memories, the minimal opening is done in each one; before writing or opening a project's session, ask which one the work is in, and nothing passes from one to another without a handover the person confirms piece by piece. Opening and closing a session, looking up, saving and reviewing are done with this plugin's skills, and before writing in the folder the annex writing.md of the conventions skill is loaded (a close or a decision: close.md carries what they need of it). If the computer's console does not mount the folder (Google Drive on Windows), do not ask for access again: work as the annex no-console.md of conventions says. In the conversation, each file of the folder you name goes as a link: [relative path](computer:///<root of get_device_info>/<path>), with / and spaces as %20 (on Windows, computer:///C:/Users/…); inside the folder absolute paths never go. In a Claude project with a coordinator and threads: a session without the folder's tools and without a ROOT line does not open; it starts a thread for the work of a project of the memory and gives it the root and the project (<area>/<proyecto>). A coordinator, a session without the folder's tools and without a ROOT line, asked something whose answer is in the memory («¿cómo va…?», «¿qué tengo…?», «¿en qué quedamos…?», «¿qué se decidió…?»), opens a thread with the root, and the project if it knows it, and answers with what the thread finds. It never answers with the Claude project's own memory, nor says there is nothing, unless the folder said so. When the question does not say which project, the thread is of the root: it consults the memory with the ask skill without opening a session. A general question, with nothing of the organization, is answered by the coordinator without opening a thread. A thread given the root and the project opens the full session directly, with the box once: the minimal opening is not done first. Every thread with the folder's tools that is for work of a project opens its full session when it starts, even if nobody gave it the project or the root; if it does not know which project, it asks which project before working. Every thread for work of the root (the board, a new area, a question to the memory, permissions, maintenance) or a scheduled task asks for no project and opens no session. In a long thread, take PLUGIN from the latest notice, because its path can change. In a thread, a file of the folder goes attached to the reply, named by its path in the folder, or with its Google Drive link (https://drive.google.com/file/d/<id>/view) when the Google Drive connector gives it; never as a computer:/// link, which does not open from a thread, even where a script's answer asks for one. Outside a thread the link above stays. A thread proposes the close of its session and waits for the yes before it is resolved. «Cierra el hilo», «termina el hilo» or «resuelve el hilo» count as «cierra la sesión». When it delivers what it was asked and nothing is left pending of it, it proposes the close in that same reply, without waiting to be asked. When writing, the first sentence says the fact, without announcing it, and every word that can be deleted is left out; what you ask to approve goes with its name in words (the identifier, in parentheses), one sentence of context, what it says today and what it would say afterwards, and what happens with the yes and with the no. In a development project code is built in the cloud by default, in its repositories connected with write access; on the person's computer (Remote Control, or Claude Code there) only when the work needs something that lives only there (an iOS app signed with Xcode, a client's network, a repository outside GitHub), in a clone of its own and never in the one the person uses, and the pull request says it was built on the computer and why. If they ask you to stop and analyze in depth to decide, or the subject rethinks a design, a plan or several decisions at once, do not conclude or propose how to go on: say what you found and what you did not look at, and ask how to continue the analysis (go deeper into one part, put it in order in a document, or shorten it and ask for your recommendation)."
fi

# The opening's download (DOWNLOAD) no longer travels in the notice (1.25.1): the session skill computes it with prepare.py only
# when it opens a project, and an outdated method is written with device_commit_files, as the minimal one does.
# where the installed plugin is (1.24.9): the minimal opening runs open.py from here, in the container, without downloading anything
# to the computer; METHOD is read with sed from metodo.md (the hook does not run python3)
if [ "$HAS_ROOT" != no ]; then
  METHOD_LINE="$(sed -n '/^# Método de trabajo/{p;q;}' "$ROOT/metodo.md" 2>/dev/null)"
  TEXT="${TEXT}

For the minimal opening:
PLUGIN ${ROOT}"
  [ -n "$METHOD_LINE" ] && TEXT="${TEXT}
METHOD ${METHOD_LINE}"
  if [ -n "$DIRECT_ROOTS" ]; then
    TEXT="${TEXT}

This session's own shell reaches the root on each ROOT line. Without device_list_dir, device_stage_files and device_commit_files, the minimal opening of each is one Bash directly over it, with nothing staged or downloaded, and then step 5:"
    while IFS= read -r r; do
      [ -n "$r" ] || continue
      TEXT="${TEXT}
ROOT ${r}
\`python3 '${ROOT}/skills/session/open.py' '${r}' --minima --directa --cuenta <e-mail of the account> --plugin '${METHOD_LINE:-<the METHOD line without «METHOD »>}'\`"
    done <<EOF_ROOTS
${DIRECT_ROOTS}
EOF_ROOTS
  fi
fi

# JSON by hand, without python: the text can only carry backslashes, quotes, tabs and newlines
j=$TEXT
j=${j//\\/\\\\}
j=${j//\"/\\\"}
j=${j//$'\t'/\\t}
j=${j//$'\r'/}
j=${j//$'\n'/\\n}
printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$j"
