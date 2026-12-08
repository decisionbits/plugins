#!/usr/bin/env python3
"""P101 · What the directory refuses whatever the verification (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-07,
«Sí, los 6»; version 2.2.6, F15; taller/escenarios-P101.md).

1. (esencial) Hook commands the validator can follow. The four hooks of `hooks/hooks.json` run each script as
   `bash "${CLAUDE_PLUGIN_ROOT}/hooks/<file>.sh"`: one literal path quoted whole, with no other variable; `bash` stays
   so a PC does not depend on the file's execute permission. They behave as in 2.2.5, also when the plugin's path has a
   space. Error case: a hook command with anything else (another variable, a substitution, the root quoted apart from
   the path) fails the test.

How: each command of SessionStart, Stop, PreToolUse and PostToolUse in hooks.json must match exactly the form above,
and its script must exist; the test's own matcher is checked first against the bad forms (the root quoted apart, as in
2.2.5, another variable, a «$(…)», no quotes, an argument after it). Then the plugin folder is copied to a path with a
space and each command string runs with «bash -c», CLAUDE_PLUGIN_ROOT pointing to that copy, HOME an empty folder and
a minimal hook JSON of its event on stdin: each exits with 0, and SessionStart prints its JSON with
«"hookEventName":"SessionStart"».

Usage, from the repository root: python3 -I tests/acceptance/P101_hook_commands.py (0 passes, 1 fails, 2 not set up).
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
PLUG = REPO / "plugins" / "decisionbits-local"
HOOKS_JSON = PLUG / "hooks" / "hooks.json"
EVENTS = ("SessionStart", "Stop", "PreToolUse", "PostToolUse")
FORM = re.compile(r'bash "\$\{CLAUDE_PLUGIN_ROOT\}/hooks/([A-Za-z0-9_.-]+\.sh)"')


def script_of(command):
    """The script's name if the command has exactly the approved form; None otherwise."""
    m = FORM.fullmatch(command)
    return m.group(1) if m else None


GOOD = 'bash "${CLAUDE_PLUGIN_ROOT}/hooks/start.sh"'
BAD = [
    'bash "${CLAUDE_PLUGIN_ROOT}"/hooks/start.sh',          # the root quoted apart from the path (2.2.5)
    'bash "${HOME}/hooks/start.sh"',                        # another variable
    'bash "${CLAUDE_PLUGIN_ROOT}/hooks/${NAME}.sh"',         # another variable inside
    'bash "$(dirname "${CLAUDE_PLUGIN_ROOT}")/hooks/start.sh"',  # a substitution
    'bash "${CLAUDE_PLUGIN_ROOT}/hooks/$(echo start).sh"',   # a substitution inside
    'bash ${CLAUDE_PLUGIN_ROOT}/hooks/start.sh',              # not quoted
    'bash "${CLAUDE_PLUGIN_ROOT}/hooks/start.sh" "$HOME"',   # something after it
    '"${CLAUDE_PLUGIN_ROOT}/hooks/start.sh"',                 # without bash
    'bash "$CLAUDE_PLUGIN_ROOT/hooks/start.sh"',              # the variable not written as ${…}
]


def commands():
    try:
        data = json.loads(HOOKS_JSON.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise flow.Montaje(f"hooks.json cannot be read: {e}")
    out = {}
    for ev in EVENTS:
        found = []
        for group in (data.get("hooks", {}).get(ev) or []):
            for h in group.get("hooks") or []:
                if h.get("type") == "command":
                    found.append(h.get("command", ""))
        out[ev] = found
    return out


def hook_input(ev, tmp):
    base = {"session_id": "p101", "hook_event_name": ev, "cwd": str(tmp)}
    if ev == "SessionStart":
        base["source"] = "startup"
    elif ev == "Stop":
        base["stop_hook_active"] = False
    elif ev == "PreToolUse":
        base.update(tool_name="Write", tool_input={"file_path": str(tmp / "cualquiera.md"), "content": "x"})
    elif ev == "PostToolUse":
        base.update(tool_name="Bash", tool_input={"command": "ls"}, tool_response={})
    return json.dumps(base, ensure_ascii=False, separators=(",", ":"))


def scenarios(rep):
    p = []
    if script_of(GOOD) != "start.sh":
        p.append(f"(the test's own matcher) does not accept the approved form {GOOD}")
    for b in BAD:
        if script_of(b) is not None:
            p.append(f"(the test's own matcher) accepts a bad form: {b}")

    cmds = commands()
    for ev in EVENTS:
        if not cmds[ev]:
            p.append(f"hooks.json has no command hook for {ev}")
        for c in cmds[ev]:
            name = script_of(c)
            if name is None:
                p.append(f"the {ev} command is «{c}», not bash \"${{CLAUDE_PLUGIN_ROOT}}/hooks/<file>.sh\" "
                         "(one literal path quoted whole, no other variable)")
            elif not (PLUG / "hooks" / name).is_file():
                p.append(f"the {ev} command names hooks/{name}, which does not exist")

    bash = shutil.which("bash")
    if not bash:
        raise flow.Montaje("there is no bash")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p101-"))
    try:
        copy = tmp / "plugin con espacio" / "decisionbits-local"
        shutil.copytree(str(PLUG), str(copy))
        home = tmp / "home vacio"
        home.mkdir()
        (tmp / "datos").mkdir()
        for ev in EVENTS:
            for c in cmds[ev]:
                env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home), "TMPDIR": str(tmp),
                       "LANG": "C.UTF-8", "CLAUDE_PLUGIN_ROOT": str(copy), "CLAUDE_PLUGIN_DATA": str(tmp / "datos")}
                r = subprocess.run([bash, "-c", c], input=hook_input(ev, tmp), env=env, cwd=str(tmp),
                                   capture_output=True, text=True, errors="replace", timeout=60)
                if r.returncode != 0:
                    p.append(f"{ev}: «{c}» from a path with a space exits with {r.returncode}: "
                             f"{(r.stderr or r.stdout).strip()[-200:]}")
                elif ev == "SessionStart" and not re.search(r'"hookEventName"\s*:\s*"SessionStart"', r.stdout):
                    p.append(f"SessionStart from a path with a space does not print its JSON: {r.stdout.strip()[:200]}")
    finally:
        shutil.rmtree(str(tmp), True)
    rep.escenario("Hook commands the validator can follow (esencial)", p)


if __name__ == "__main__":
    flow.principal("P101", scenarios)
