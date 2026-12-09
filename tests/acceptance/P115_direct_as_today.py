#!/usr/bin/env python3
"""P115 · Apertura visible y más corta · scenario 7: lo de antes, igual.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

7. Lo de antes, igual. Dada una sesión con `--directa` (Remote Control o Claude Code en la computadora), entonces no hay
   tarjeta ni rondas de copia, y la caja, los avisos y las secciones de la apertura salen como hoy. La caja sigue
   saliendo una vez por conversación, y una tarea programada no hace la apertura.

How: open.py with `--directa` over P102's sample root, behind and up to date (as P102_direct_opening.py runs it): the
headings are P102's (METHOD, then RESPONSE and WARNINGS, then GUIDE … INVENTORY, in P102's order), the box's row is
there, RESPONSE names no device tool (device_list_dir, device_stage_files, device_commit_files, mirror.py) nor
expectedMtimeMs nor «ÚLTIMA»; it carries the line «Sesión abierta en ventas/cuentas»; and RESPONSE still says the box
is not repeated if it already came out. The start notice ties the card to a thread with the folder's tools (a session
with --directa has none), and still says a scheduled task does not do the opening.

Usage, from the repository root: python3 -I tests/acceptance/P115_direct_as_today.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P102_direct_opening as D  # noqa: E402
import P115_card_from_the_first_call as C  # noqa: E402


def scenarios(rep):
    p = []
    for behind in (True, False):
        what = "a root behind" if behind else "a root up to date"
        root = D.sample_root(behind=behind, prefix="aceptacion-p115-d-")
        rc, out = D.run_open(root, D.PROJECT, "--cuenta", D.ANA, "--plugin", D.plugin_line(), "--directa")
        if rc != 0:
            p.append(f"{what}: open.py --directa exited with {rc}: {out.strip()[-200:]}")
            continue
        hs = [h.split()[0] for h in D.headings(out) if h != "METHOD"]
        want = list(D.SECTIONS)
        got = [h for h in hs if h in want]
        if got != want:
            p.append(f"{what}: the headings are {hs}, not P102's {want} in that order")
        if not D.box(out):
            p.append(f"{what}: RESPONSE has no box row «| Decisionbits · … |»")
        resp = D.block(out, "RESPONSE")
        for bad in ("device_list_dir", "device_stage_files", "device_commit_files", "mirror.py", "expectedMtimeMs", "ÚLTIMA"):
            if bad in resp:
                p.append(f"{what}: RESPONSE names «{bad}»")
        if f"Sesión abierta en {D.PROJECT}" not in resp:
            p.append(f"{what}: RESPONSE does not carry «Sesión abierta en {D.PROJECT}»")
        if "it is not repeated" not in resp:
            p.append(f"{what}: RESPONSE no longer says the box is not repeated if it already came out")
    out = C.notice()
    if not D.near(out, r"progress card", r"thread", r"(folder's tools|device tools|device_list_dir)"):
        p.append("the notice does not tie the progress card to a thread with the folder's tools")
    if not D.near(out, r"scheduled (update|task)", r"does neither|does not|no opening|nor the opening"):
        p.append("the notice no longer says a scheduled task does not do the opening")
    rep.escenario("Lo de antes, igual", p)


if __name__ == "__main__":
    flow.principal("P115", scenarios)
