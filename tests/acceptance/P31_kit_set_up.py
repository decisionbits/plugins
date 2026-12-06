#!/usr/bin/env python3
"""P31 · The kit set up, or said (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-25, in the plan; scenario 1 changed
by P87 with his yes of 2026-12-05: the development skill asks to check the kit when it connects the repository).

- The opening asks to check the repository. Dado a development project with «Repositorios: org/repo», Cuando its
  session opens, Entonces the opening's answer tells the session to check, in each repository it connects, the kit's
  rules, the control and its runner, and to say in one line what is missing.
- Nothing is said in other projects. Dado a project without the «Desarrollo» section, Cuando its session opens, Entonces
  the opening says nothing about it.

As P23: the session opening (plugins/decisionbits-local/skills/session/open.py) on P05_readers.py's sample root
(MUESTRA), written in a temporary folder, and what it prints in its «=== RESPONSE» section. That the session really
checks the repository is left to the verification: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P31_kit_set_up.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from P05_readers import MUESTRA, flow  # noqa: E402  (the sample root; flow: Informe, principal and Montaje)

REPO = HERE.parents[1]
OPEN = REPO / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"
ACCOUNT = "ana@muestra.mx"
PORTAL, CAMPAIGN = "ventas/portal", "ventas/campana"   # with the «## Desarrollo» section and without it
REPOSITORY = "muestra/portal"                          # the portal's «Repositorios:» one in the sample
DOES_NOT_SAY = ("runner", "tests control")


def open_session(project):
    """Writes MUESTRA in a temporary folder and opens the project's session with the plugin's opening, from the
    repository's root. Returns (exit code, output)."""
    if not OPEN.is_file():
        raise flow.Montaje(f"the session opening is not at {OPEN}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p31-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    for path, text in MUESTRA.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    # no limit of its own: run.py sets it, which cuts the whole run and counts it as not run (2), not as failed
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), project, "--cuenta", ACCOUNT], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       errors="replace")
    return r.returncode, r.stdout


def response(rc, output, problems):
    """The text of the «=== RESPONSE…» section, up to the next «=== » or the end; None (with the reason) if there is none."""
    if rc != 0:
        last = [l for l in (output or "").splitlines() if l.strip()][-3:]
        problems.append(f"the opening exited with {rc}, not with 0: {' | '.join(last)}")
        return None
    inside, seen, out = False, False, []
    for l in output.splitlines():
        if l.startswith("=== "):
            if inside:
                break
            inside = l.startswith("=== RESPONSE")
            seen = seen or inside
            continue
        if inside:
            out.append(l)
    if not seen:
        problems.append("the opening printed no «=== RESPONSE» section")
        return None
    return "\n".join(out)


def steps(text):
    """The RESPONSE's numbered steps: each from its «N. » line up to the next or the end."""
    out = []
    for l in text.splitlines():
        if re.match(r"^\s*\d+\.\s", l):
            out.append(l.strip())
        elif out and l.strip():
            out[-1] += "\n" + l.strip()
    return out


def scenarios(inf):
    # 1 · Changed by P87 (2.1.0) with Juanjo Jiménez-Alfaro's yes of 2026-12-05 (decisionbits-product/plugin#2026-12-05-5):
    #     the opening connects no repository, so it no longer asks to check the kit; the development skill says it, in
    #     its section on the repositories, for the session that connects them when the work touches code
    from repositories_moved import moved_problems
    inf.escenario("The opening asks to check the repository",
                  moved_problems(["checks in the clone that it has the kit", "CLAUDE.md", "pruebas-aceptacion.yml",
                                  "never set up without a yes"], MUESTRA, PORTAL, ACCOUNT, [REPOSITORY]))

    # 2 · Nothing is said in other projects: the campaign, without «## Desarrollo». That there is a RESPONSE with steps,
    #     so that it does not pass by saying nothing at all
    problems = []
    text = response(*open_session(CAMPAIGN), problems)
    if text is not None:
        if not steps(text):
            problems.append("the campaign's RESPONSE has no numbered steps: there is no opening to judge")
        for f in DOES_NOT_SAY:
            for l in text.splitlines():
                if f in l.lower():
                    problems.append(f"the RESPONSE of the campaign, which has no «Desarrollo», says «{f}»: {l.strip()[:200]}")
    inf.escenario("Nothing is said in other projects", problems)


flow.principal("P31", scenarios)
