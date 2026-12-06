#!/usr/bin/env python3
"""P89 · The texts for threads (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, in
decisionbits-product/plugin/taller/escenarios-F15-P87-P89.md; decision decisionbits-product/plugin#2026-12-05-5).

- S1 · Line 6 stays. minimal.md has «6. If the request is work of a project» word for word, and start.sh still injects
  the notice.
- S2 · The coordinator does not open. The notice says that without the folder's tools, in a project with threads, the
  work of a project of the memory goes to a thread started with the root and the project, not to an opening.
- S3 · One opening in a thread. The notice says that a thread given the root and the project opens the full session
  directly, with the box once, without the minimal opening first.
- S4 · PLUGIN from the latest notice. The notice says a long thread takes PLUGIN from the latest notice.
- S5 · The reply tool by what it does. Neither the notice nor the session skill (SKILL.md, minimal.md, close.md) names
  SendUserMessage; they say «the tool that sends the reply to the person».
- S6 · No computer:/// in a thread. The notice says that in a thread a file of the folder goes attached or by its path,
  never as a computer:/// link; outside a thread the link stays.
- S7 · A thread proposes its close. close.md and session/SKILL.md say a thread proposes the close and waits for the yes
  before it is resolved.
- S8 · Pointers only. The instructions block of conventions/setup.md says the project's memory keeps only pointers about
  the tool, never the organization's facts.

The notice is what start.sh prints, run with a HOME whose mnt/ holds a root, so that the whole notice goes.
Usage, from the repository root: python3 -I tests/acceptance/P89_texts_for_threads.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
START = PLUGIN / "hooks" / "start.sh"
SESSION = PLUGIN / "skills" / "session"
SETUP = PLUGIN / "skills" / "conventions" / "setup.md"
LINE6 = ("6. If the request is work of a project, even if it does not name it (changing the code of a connected repository, "
         "a problem someone reports, something for a client), load the session skill and open its full session, without "
         "repeating the box and without the minimal opening before it if it was not done yet. The board's scheduled update "
         "does neither.")


def read(p):
    try:
        return p.read_text(encoding="utf-8")
    except OSError as ex:
        raise flow.Montaje(f"{p} cannot be read: {ex}")


def notice():
    home = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p89-"))
    atexit.register(shutil.rmtree, home, True)
    (home / "mnt" / "Raiz").mkdir(parents=True)
    for n in ("guia.md", "metodo.md"):
        (home / "mnt" / "Raiz" / n).write_text("# x\n", encoding="utf-8")
    env = dict(os.environ, HOME=str(home), CLAUDE_PLUGIN_ROOT=str(PLUGIN))
    r = subprocess.run(["bash", str(START)], cwd=str(REPO), env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, errors="replace")
    return r.returncode, r.stdout


def near(text, *patterns, span=600):
    """Whether every pattern appears within «span» characters of the first one's matches."""
    for m in re.finditer(patterns[0], text, re.I | re.S):
        w = text[max(0, m.start() - span): m.end() + span]
        if all(re.search(p, w, re.I | re.S) for p in patterns[1:]):
            return True
    return False


def scenarios(rep):
    rc, out = notice()
    minimal, skill, close = read(SESSION / "minimal.md"), read(SESSION / "SKILL.md"), read(SESSION / "close.md")

    p = []
    if LINE6 not in minimal:
        p.append("minimal.md does not carry line 6 word for word")
    if rc != 0 or "6. If the request is work of a project" not in out:
        p.append(f"start.sh does not inject the notice with line 6 (exit {rc})")
    rep.escenario("S1 · Line 6 stays", p)

    p = []
    if not near(out, r"without the folder's tools", r"thread", r"root", r"project", r"not (open|do the opening)|does not open|do not open"):
        p.append("the notice does not say that without the folder's tools the work goes to a thread with the root and the project, without opening")
    rep.escenario("S2 · The coordinator does not open", p)

    p = []
    if not near(out, r"thread (given|that is given|with) the root and the project", r"full session", r"box once|box, once|the box only once",
                r"without the minimal opening|minimal opening is not done|skip(s|ping)? the minimal opening"):
        p.append("the notice does not say that a thread given the root and the project opens the full session directly, with the box once")
    rep.escenario("S3 · One opening in a thread", p)

    p = []
    if not near(out, r"PLUGIN", r"latest notice"):
        p.append("the notice does not say to take PLUGIN from the latest notice")
    rep.escenario("S4 · PLUGIN from the latest notice", p)

    p = []
    for name, text in (("the notice", out), ("SKILL.md", skill), ("minimal.md", minimal), ("close.md", close)):
        if "SendUserMessage" in text:
            p.append(f"{name} names SendUserMessage")
    if "the tool that sends the reply to the person" not in out + skill + close:
        p.append("neither the notice nor the skill says «the tool that sends the reply to the person»")
    rep.escenario("S5 · The reply tool by what it does", p)

    p = []
    if not near(out, r"in a thread", r"attach", r"path", r"computer:///", r"never"):
        p.append("the notice does not say that in a thread a file goes attached or by its path, never as a computer:/// link")
    if "computer:///<root of get_device_info>" not in out:
        p.append("the notice no longer gives the computer:/// link for a conversation outside a thread")
    rep.escenario("S6 · No computer:/// in a thread", p)

    p = []
    for name, text in (("close.md", close), ("SKILL.md", skill)):
        if not near(text, r"\bthread\b", r"propos", r"close", r"(yes|sí)", r"resolved"):
            p.append(f"session/{name} does not say a thread proposes its close and waits for the yes before it is resolved")
    rep.escenario("S7 · A thread proposes its close", p)

    p = []
    s = read(SETUP)
    block = re.search(r"^Este proyecto trabaja sobre una memoria.*?^Antes de guardar algo.*?$", s, re.M | re.S)
    b = block.group(0) if block else ""
    if not b:
        p.append("setup.md has no instructions block")
    elif not re.search(r"memoria propia del proyecto.{0,200}punteros", b, re.S | re.I):
        p.append("setup.md's block does not say the project's memory keeps only pointers about the tool")
    rep.escenario("S8 · Pointers only", p)


if __name__ == "__main__":
    flow.principal("P89", scenarios)
