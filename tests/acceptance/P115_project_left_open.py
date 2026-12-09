#!/usr/bin/env python3
"""P115 · Apertura visible y más corta · scenario 3: la línea del proyecto abierto (esencial).

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

3. La línea del proyecto abierto (esencial). Dada una apertura completa, entonces la RESPONSE de `open.py` termina con
   «Sesión abierta en decisionbits-product/plugin · con su diseño, su plan, sus decisiones y su último seguimiento»,
   nombrando solo lo que leyó. En un proyecto sin «Desarrollo» dice «con sus decisiones y sus sesiones». Si en la misma
   conversación se abre otro proyecto, sale otra línea igual para ese proyecto, y la caja no se repite.

How: open.py as P87 runs it (`python3 -I open.py <root> <project> --cuenta ana@muestra.mx`), over P87's sample root:
- `ventas/portal` (with «Desarrollo», diseno.md, plan.md and seguimiento.md): RESPONSE carries
  «Sesión abierta en ventas/portal · con su diseño, su plan, sus decisiones y su último seguimiento»;
- the same without diseno.md: «… · con su plan, sus decisiones y su último seguimiento», and «diseño» is not named;
- without seguimiento.md: «… · con su diseño, su plan y sus decisiones»;
- `ventas/campana` (no «Desarrollo»), the second project of the same root: «Sesión abierta en ventas/campana · con sus
  decisiones y sus sesiones», and RESPONSE still says the box is not repeated if it already came out;
- the minimal opening (`--minima`) and an opening without a project carry no «Sesión abierta en» line.
The line is read exactly, with its «·», whatever goes around it on its RESPONSE line.

Usage, from the repository root: python3 -I tests/acceptance/P115_project_left_open.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P87_opening_reads_less as O  # noqa: E402  (the sample root, how open.py runs, RESPONSE)

OPEN = O.PLUGIN / "skills" / "session" / "open.py"
LINE = "Sesión abierta en "


def run(root, *args):
    if not OPEN.is_file():
        raise flow.Montaje(f"open.py is not at {OPEN}")
    rc, out = O.run(OPEN, root, *args)
    return rc, out


def check(p, what, root, project, want, absent=()):
    rc, out = run(root, project, "--cuenta", O.ANA)
    if rc != 0:
        p.append(f"{what}: open.py exited with {rc}: {out.strip()[-200:]}")
        return
    resp = O.response(out)
    if want not in resp:
        got = [l.strip() for l in resp.splitlines() if LINE in l]
        p.append(f"{what}: RESPONSE does not carry «{want}» (it has {got or 'no such line'})")
    for a in absent:
        for l in resp.splitlines():
            if LINE in l and a in l:
                p.append(f"{what}: the line names «{a}», which it did not read: «{l.strip()[:200]}»")
    return resp


def scenarios(rep):
    p = []
    root = O.write_root()
    check(p, "ventas/portal", root, "ventas/portal",
          "Sesión abierta en ventas/portal · con su diseño, su plan, sus decisiones y su último seguimiento")
    r2 = O.write_root()
    (r2 / "ventas/portal/entregables/diseno.md").unlink()
    check(p, "without diseno.md", r2, "ventas/portal",
          "Sesión abierta en ventas/portal · con su plan, sus decisiones y su último seguimiento", absent=("diseño",))
    r3 = O.write_root()
    (r3 / "ventas/portal/entregables/seguimiento.md").unlink()
    check(p, "without seguimiento.md", r3, "ventas/portal",
          "Sesión abierta en ventas/portal · con su diseño, su plan y sus decisiones", absent=("seguimiento",))
    resp = check(p, "ventas/campana, the second project", root, "ventas/campana",
                 "Sesión abierta en ventas/campana · con sus decisiones y sus sesiones")
    if resp is not None and "it is not repeated" not in resp:
        p.append("ventas/campana: RESPONSE no longer says the box is not repeated if it already came out")
    for what, args in (("the minimal opening", ("--minima", "--cuenta", O.ANA)), ("without a project", ("--cuenta", O.ANA))):
        rc, out = run(root, *args)
        if rc != 0:
            p.append(f"{what}: open.py exited with {rc}: {out.strip()[-200:]}")
        elif LINE in O.response(out):
            p.append(f"{what}: RESPONSE carries a «{LINE}» line")
    rep.escenario("La línea del proyecto abierto (esencial)", p)


if __name__ == "__main__":
    flow.principal("P115", scenarios)
