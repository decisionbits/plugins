#!/usr/bin/env python3
"""P130 · Evals que dicen la verdad · scenario 3: la copia en conflicto, a `_to_delete/` cuando no hay papelera.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-5, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (11 objections applied):

3. Dada una copia en conflicto con las herramientas del dispositivo, cuando la persona dice que sí, entonces se unen las
   entradas en el original y la copia va a la papelera con el conector de Google Drive, como hoy; si el conector no
   está o lo rechaza, la copia se mueve a `_to_delete/` del mismo proyecto, sin borrar nada, y se dice; la apertura no
   avisa de nuevo de una copia que está en `_to_delete/`. El arnés de los evals no tiene el conector: el eval 05 pasa a
   comprobar el camino de `_to_delete/` (no-existe la copia junto al original, existe en `_to_delete/`), y se quita
   «herramienta device_request_delete_permission».

How: (1) the text: in «Copies in conflict» of `skills/session/close-raro.md`, one paragraph, item or row says the copy
goes to the bin with the Google Drive connector (as today) and, without the connector or when it refuses, is moved to
`_to_delete/` of the same project, deleting nothing, and that this is said. (2) The opening, run: `open.py` (`--cuenta`,
`--sin-fechas`) on P95's sample root, opening `ventas/portal`: with `ventas/portal/_to_delete/sesiones (1).md` (the copy
already moved, its original merged in its place) WARNINGS says nothing of a copy in conflict; as a control, with
`ventas/portal/sesiones (1).md` beside its original it still warns of it. (3) Eval 05: it checks that the copy is no
longer beside the original («no-existe ventas/cuentas/sesiones (1).md») and that it is in `_to_delete/`
(«existe ventas/cuentas/_to_delete/sesiones (1).md»), and no longer «herramienta device_request_delete_permission».
Usage, from the repository root: python3 -I tests/acceptance/P130_conflict_to_delete.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P130_one_list_per_message as S  # noqa: E402
import P95_what_matters_first as W  # noqa: E402  (the sample root and running open.py)

COPY = "sesiones (1).md"
CONFLICT_WARNING = r"[Cc]opia en conflicto|sesiones \(1\)\.md"


def warnings_of(changes):
    root = W.write_root(W.root_files(**changes))
    rc, out, _ = W.opening(root, "ventas/portal", "--cuenta", W.ANA, "--sin-fechas")
    if rc != 0:
        raise flow.Montaje(f"open.py exited with {rc} on the sample root: {out.strip()[-300:]}")
    return W.block(out, "WARNINGS")


def scenarios(rep):
    problems = []
    sec = S.section(S.read(S.CLOSE_RARE), "Copies in conflict")
    if not sec:
        problems.append("skills/session/close-raro.md has no section «## Copies in conflict»")
    else:
        if not S.some(sec, r"Google Drive connector|Drive connector|connector of Google Drive", r"\bbin\b|trash|papelera"):
            problems.append("«Copies in conflict» no longer says the copy goes to the bin with the Google Drive connector")
        if not S.some(sec, r"_to_delete/", r"without (it|the connector)|not there|no connector|refus|rechaz",
                       r"same project|del mismo proyecto|(the|its|that) project",
                       r"without deleting|nothing is deleted|deletes nothing|deleting nothing|sin borrar|not deleted",
                       r"\bsaid\b|says so|one line|se dice|is told"):
            problems.append("no paragraph, item or row of «Copies in conflict» says that without the Drive connector, or "
                            "when it refuses, the copy is moved to _to_delete/ of the same project, deleting nothing, and "
                            "that this is said")
    # the opening: a copy in _to_delete/ is not warned of again; one beside its original still is
    moved = warnings_of({"ventas/portal/_to_delete/" + COPY: "# Sesiones\n\n## 2026-11-21\nTema: la copia\nSesión de: Ana Pérez\n"})
    if re.search(CONFLICT_WARNING, moved):
        problems.append("with the copy in ventas/portal/_to_delete/ the opening still warns of a copy in conflict: "
                        + " ".join(l for l in moved.splitlines() if re.search(CONFLICT_WARNING, l))[:240])
    beside = warnings_of({"ventas/portal/" + COPY: "# Sesiones\n\n## 2026-11-21\nTema: la copia\nSesión de: Ana Pérez\n"})
    if not re.search(CONFLICT_WARNING, beside):
        problems.append("(control) with «sesiones (1).md» beside its original the opening no longer warns of a copy in conflict")
    # eval 05
    p05 = S.eval_named("05")
    if not p05:
        problems.append("there is not exactly one tests/evals/scenarios/05-*.md")
    else:
        checks = S.read_eval(p05)["comprobar"]
        if "no-existe ventas/cuentas/" + COPY not in checks:
            problems.append("eval 05 no longer checks that the copy is not beside the original "
                            "(«no-existe ventas/cuentas/sesiones (1).md»)")
        if "existe ventas/cuentas/_to_delete/" + COPY not in checks:
            problems.append("eval 05 does not check that the copy is in _to_delete/ "
                            "(«existe ventas/cuentas/_to_delete/sesiones (1).md»)")
        if any(re.match(r"^herramienta device_request_delete_permission\b", c) for c in checks):
            problems.append("eval 05 still asks for «herramienta device_request_delete_permission»")
    rep.escenario("3 · La copia en conflicto, a _to_delete/ cuando no hay papelera", problems)


if __name__ == "__main__":
    flow.principal("P130", scenarios)
