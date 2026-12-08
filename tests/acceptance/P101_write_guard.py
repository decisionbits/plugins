#!/usr/bin/env python3
"""P101 · What the directory refuses whatever the verification (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-07,
«Sí, los 6»; version 2.2.6, F15; taller/escenarios-P101.md).

2. (esencial) The write guard never approves and the validator reads both guards whole. The `PreToolUse` hook runs its
   own script, apart from the `PostToolUse` one. That script has no inline program (`awk '…'`, `python3 -c` and the
   like), no printf `%` conversion and no backslash escape in its text, prints nothing on standard output, sends its
   message to standard error without `2>&1`, and refuses only by exiting with 2. It still refuses a write into a memory
   root's «Claude outputs», and into `$HOME/mnt/outputs` when it is that same folder, and lets everything else pass.
   The `PostToolUse` script keeps its warning as in 2.2.5. Both are read whole by the validator: neither reassigns
   `HOME`, neither runs `awk`, and no value goes over the validator's limits. Error cases: a path with an apostrophe, a
   percent sign, a backslash or «Claude Outputs» in other case is still refused; a path outside any root passes; it
   runs with macOS's bash 3.2. Amended on 8 December 2026 (Juanjo Jiménez-Alfaro, «Sí, una línea en cada uno»), after
   the Validate of the branch named them: `start.sh` takes its root only from `CLAUDE_PLUGIN_ROOT` and, without it,
   says nothing; `control.sh` no longer expands «~» in the transcript's path. Amended again the same day («B ajustada, probada en tu Mac»), after the Validates of
   one hook at a time showed the blocker came from `control.sh` writing its stamp: `control.sh` writes nothing to disk
   and reads from the transcript whether it already reminded.

How: the scripts are the ones hooks.json names (the PreToolUse one read from there; the PostToolUse one stays
outputs.sh). Their text is checked, comments included, since the validator reads the text: the PreToolUse script with
no awk, perl, python or «node -e», no backslash at all, no printf line with «%», no «2>&1», no HOME= and no permission
decision; outputs.sh with no awk and no HOME=. Then the PreToolUse script is fed hook JSON on stdin, as
tests/hook/test_outputs.sh does, with the same «refuses» (exit 2, empty stdout, stderr's first line starting
«[memoria-salidas]») and «silent» (exit 0, no output) conditions; and outputs.sh, as PostToolUse, still warns with its
additionalContext of a new file in a root's «Claude outputs» under $HOME/mnt. macOS's bash 3.2 is not here: the
verification on a Mac covers it.

Usage, from the repository root: python3 -I tests/acceptance/P101_write_guard.py (0 passes, 1 fails, 2 not set up).
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
PLUG = REPO / "plugins" / "decisionbits-local"
HOOKS = PLUG / "hooks"
MARK = "[memoria-salidas]"
NAME = re.compile(r"/hooks/([A-Za-z0-9_.-]+\.sh)")


def named_scripts():
    """{event: [script names]} as hooks.json names them, read leniently (the exact form is scenario 1's)."""
    try:
        data = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise flow.Montaje(f"hooks.json cannot be read: {e}")
    out = {}
    for ev in ("PreToolUse", "PostToolUse"):
        names = []
        for group in (data.get("hooks", {}).get(ev) or []):
            for h in group.get("hooks") or []:
                m = NAME.search(h.get("command", ""))
                if m:
                    names.append(m.group(1))
        out[ev] = names
    return out


def assigns_home(text):
    return [l.strip() for l in text.splitlines() if re.search(r"(?<![A-Za-z0-9_$])HOME=", l)]


def text_problems(pre_name, pre, post):
    p = []
    for word, rx in (("awk", r"\bawk\b"), ("perl", r"\bperl\b"), ("python", r"\bpython"), ("node -e", r"\bnode\s+-e\b")):
        if re.search(rx, pre):
            p.append(f"{pre_name} has «{word}» in its text")
    if "\\" in pre:
        lines = [l.strip() for l in pre.splitlines() if "\\" in l]
        p.append(f"{pre_name} has a backslash in its text ({len(lines)} lines, the first: {lines[0][:120]})")
    pf = [l.strip() for l in pre.splitlines() if re.search(r"\bprintf\b", l) and "%" in l]
    if pf:
        p.append(f"{pre_name} has a printf with «%»: {pf[0][:120]}")
    if "2>&1" in pre:
        p.append(f"{pre_name} has «2>&1»")
    if re.search(r"permissionDecision|\"decision\"", pre):
        p.append(f"{pre_name} can answer with a permission decision")
    h = assigns_home(pre)
    if h:
        p.append(f"{pre_name} reassigns HOME: {h[0][:120]}")
    if re.search(r"\bawk\b", post):
        p.append("outputs.sh (PostToolUse) has «awk» in its text")
    h = assigns_home(post)
    if h:
        p.append(f"outputs.sh (PostToolUse) reassigns HOME: {h[0][:120]}")
    return p


class Guard:
    def __init__(self, script, tmp, bash):
        self.script, self.tmp, self.bash = script, tmp, bash

    def run(self, home, payload):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home), "LANG": "C.UTF-8",
               "TMPDIR": str(self.tmp), "CLAUDE_PLUGIN_DATA": str(self.tmp / "datos")}
        text = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        r = subprocess.run([self.bash, str(self.script)], input=text, env=env, cwd=str(self.tmp), capture_output=True,
                           text=True, errors="replace", timeout=60)
        return r.returncode, r.stdout, r.stderr

    def pre(self, home, tool, key, path):
        return self.run(home, {"session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": tool,
                               "tool_input": {key: path, "content": "x"}})


def refuses(r):
    rc, out, err = r
    first = err.splitlines()[0] if err.splitlines() else ""
    return rc == 2 and not out and first.startswith(MARK)


def silent(r):
    rc, out, err = r
    return rc == 0 and not out and not err


def show(r):
    rc, out, err = r
    return f"exit {rc}, stdout «{out.strip()[:100]}», stderr «{err.strip()[:100]}»"


def scenarios(rep):
    bash = shutil.which("bash")
    if not bash:
        raise flow.Montaje("there is no bash")
    names = named_scripts()
    if not names["PreToolUse"] or not names["PostToolUse"]:
        raise flow.Montaje(f"hooks.json does not name a script for PreToolUse and PostToolUse: {names}")
    pre_name, post_name = names["PreToolUse"][0], names["PostToolUse"][0]
    pre_script, post_script = HOOKS / pre_name, HOOKS / post_name
    for f in (pre_script, post_script):
        if not f.is_file():
            raise flow.Montaje(f"hooks.json names hooks/{f.name}, which does not exist")

    p = []
    if pre_name == post_name:
        p.append(f"PreToolUse and PostToolUse run the same script ({pre_name}): the write guard has no script of its own")
    if post_name != "outputs.sh":
        p.append(f"the PostToolUse script is {post_name}, not outputs.sh")
    p += text_problems(pre_name, pre_script.read_text(encoding="utf-8", errors="replace"),
                       (HOOKS / "outputs.sh").read_text(encoding="utf-8", errors="replace"))
    start = (HOOKS / "start.sh").read_text(encoding="utf-8", errors="replace")
    control = (HOOKS / "control.sh").read_text(encoding="utf-8", errors="replace")
    if 'dirname "$0"' in start or re.search(r"ROOT=.*\$\(", start):
        p.append("start.sh still works out its root from its own path (COMMAND_PATH_COMPUTED, Validate of 8 December)")
    if re.search(r"\$\{T/#", control):
        p.append("control.sh still expands «~» in the transcript's path (MCP_FORWARDS_CREDENTIAL_ENV, Validate of 8 December)")
    if re.search(r"\bmkdir\b|:\s*>|\bmv\b|\btouch\b", control):
        p.append("control.sh still writes to disk at a path it builds (COMMAND_PATH_COMPUTED, Validate of 8 December)")

    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p101-"))
    try:
        (tmp / "datos").mkdir()
        home = tmp / "home"
        M = home / "mnt" / "Memoria TuOpinas"
        A = home / "mnt" / "Memoria d'Ana 100%"
        C = home / "mnt" / "Code"
        for d in (M / "Claude outputs", M / "ventas" / "cuentas" / "entregables", A / "Claude outputs",
                  C / "Claude outputs", tmp / "empty"):
            d.mkdir(parents=True, exist_ok=True)
        for r in (M, A):
            (r / "guia.md").write_text("# Raíz\n", encoding="utf-8")
            (r / "metodo.md").write_text("# Método de trabajo\n", encoding="utf-8")
        linked = tmp / "linked"
        L = linked / "mnt" / "Memoria"
        (L / "Claude outputs").mkdir(parents=True)
        (L / "guia.md").write_text("# Raíz\n", encoding="utf-8")
        (L / "metodo.md").write_text("# Método de trabajo\n", encoding="utf-8")
        os.symlink(str(L / "Claude outputs"), str(linked / "mnt" / "outputs"))
        loose = tmp / "loose"
        (loose / "mnt" / "outputs").mkdir(parents=True)

        g = Guard(pre_script, tmp, bash)
        must_refuse = [
            ("a Write into the root's «Claude outputs» (path with spaces)", home, "Write", "file_path",
             f"{M}/Claude outputs/propuesta.pdf"),
            ("an Edit with «claude OUTPUTS»", home, "Edit", "file_path", f"{M}/claude OUTPUTS/notas.md"),
            ("a Write with «Claude Outputs»", home, "Write", "file_path", f"{M}/Claude Outputs/notas.md"),
            ("a NotebookEdit", home, "NotebookEdit", "notebook_path", f"{M}/Claude outputs/a.ipynb"),
            ("a path with an apostrophe", home, "Write", "file_path", f"{M}/Claude outputs/l'informe.pdf"),
            ("a path with a percent sign", home, "Write", "file_path", f"{M}/Claude outputs/100% final.md"),
            ("a path with a backslash", home, "Write", "file_path", f"{M}/Claude outputs/a\\b.md"),
            ("a root whose name has an apostrophe and a percent sign", home, "Write", "file_path",
             f"{A}/Claude outputs/x.md"),
            ("the same root, «CLAUDE outputs» and a %s in the name", home, "Write", "file_path",
             f"{A}/CLAUDE outputs/%s'x.md"),
            ("$HOME/mnt/outputs when it is a link to the root's «Claude outputs»", linked, "Write", "file_path",
             f"{linked}/mnt/outputs/informe.pdf"),
            ("the path rules even if the root is not under this HOME", tmp / "empty", "Write", "file_path",
             f"{M}/Claude outputs/x.md"),
        ]
        for what, h, tool, key, path in must_refuse:
            r = g.pre(h, tool, key, path)
            if not refuses(r):
                p.append(f"the PreToolUse guard does not refuse {what}: {show(r)}")
        r = g.pre(home, "Write", "file_path", f"{M}/Claude outputs/propuesta.pdf")
        if refuses(r) and not ("restringido/" in r[2] and "outside mnt/" in r[2]):
            p.append("the refusal no longer says where it goes, what is confidential and what is temporary")

        must_pass = [
            ("a path in a project folder", home, {"tool_name": "Write", "tool_input": {
                "file_path": f"{M}/ventas/cuentas/entregables/propuesta.md", "content": "x"}}),
            ("«Claude outputs» of a folder that is not a root", home, {"tool_name": "Write", "tool_input": {
                "file_path": f"{C}/Claude outputs/x.py", "content": "x"}}),
            ("a path whose folder is not a root", home, {"tool_name": "Write", "tool_input": {
                "file_path": f"{home}/x/Claude outputs/y.md", "content": "x"}}),
            ("$HOME/mnt/outputs when it is another folder", loose, {"tool_name": "Write", "tool_input": {
                "file_path": f"{loose}/mnt/outputs/borrador.py", "content": "x"}}),
            ("no path", home, {"tool_name": "Write", "tool_input": {}}),
        ]
        for what, h, extra in must_pass:
            payload = {"session_id": "s1", "hook_event_name": "PreToolUse"}
            payload.update(extra)
            r = g.run(h, payload)
            if not silent(r):
                p.append(f"the PreToolUse guard is not silent for {what}: {show(r)}")
        r = g.run(home, "esto no es JSON")
        if not silent(r):
            p.append(f"the PreToolUse guard is not silent with broken input: {show(r)}")

        post = Guard(HOOKS / "outputs.sh", tmp, bash)
        (M / "Claude outputs" / "cv.pdf").write_text("x", encoding="utf-8")
        r = post.run(home, {"session_id": "p101post", "hook_event_name": "PostToolUse", "tool_name": "Bash",
                            "tool_input": {"command": "ls"}, "tool_response": {}})
        try:
            d = json.loads(r[1])["hookSpecificOutput"]
            ok = (r[0] == 0 and d["hookEventName"] == "PostToolUse" and d["additionalContext"].startswith(MARK)
                  and "Claude outputs/cv.pdf" in d["additionalContext"])
        except (ValueError, KeyError, TypeError):
            ok = False
        if not ok:
            p.append(f"outputs.sh as PostToolUse no longer warns of a new file in the root's «Claude outputs»: {show(r)}")
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home), "LANG": "C.UTF-8"}
        r = subprocess.run([bash, str(HOOKS / "start.sh")], env=env, cwd=str(tmp), capture_output=True, text=True,
                           errors="replace", timeout=60)
        if r.returncode != 0 or r.stdout or r.stderr:
            p.append(f"start.sh without CLAUDE_PLUGIN_ROOT is not silent: {show((r.returncode, r.stdout, r.stderr))}")
    finally:
        shutil.rmtree(str(tmp), True)
    rep.escenario("The write guard never approves and the validator reads both guards whole (esencial)", p)


if __name__ == "__main__":
    flow.principal("P101", scenarios)
