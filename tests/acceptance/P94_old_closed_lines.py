#!/usr/bin/env python3
"""P94 · Paths ready to stage, closed projects skipped (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»;
decision decisionbits-product/plugin#2026-12-06-3).

7. Old closed lines. Given a project closed before 2.2.3, whose line has no marker and whose `decisiones.md` is not in
   its place, when the folder's maintenance runs, then it proposes adding the marker to that line, written only with
   its responsible's yes.

How: maintenance.py (`--cuenta` of Ana Pérez, responsible of `ventas` and of its projects, `--hoy` today), as a
subprocess, on P68_close_moves.py's sample root with: `ventas/campana`, live; `ventas/feria`, closed before 2.2.3
(«Proyecto terminado el 2026-10-01», moved to `ventas/_ARCHIVO/feria/`, line `- `feria/` — la feria de octubre, terminada
el 2026-10-01`, no marker); and (added) `ventas/expo`, also in `_ARCHIVO`, whose line already carries `cerrado:`. The
output has a line that names `feria`, carries `cerrado:` and the line's own text («la feria de octubre») and names Ana
Pérez, whose yes it waits for; no line proposes the marker for `campana` or (added) for `expo`; and the root is the same
byte for byte afterwards: like guia.md's rows in an old form, it is proposed and the session writes it with the yes.

Usage, from the repository root: python3 -I tests/acceptance/P94_old_closed_lines.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P68_close_moves as P68  # noqa: E402  (the sample root, running a script)


def sample():
    a = {"guia.md": P68.guide(), "metodo.md": "# Método de trabajo · versión 2.2.2\n",
         "ventas/area.md": P68.area_md("Ventas", [("campana", "la campaña de fin de año"),
                                                  ("feria", "la feria de octubre, terminada el 2026-10-01"),
                                                  ("expo", "cerrado: la expo de primavera")]),
         "compras/area.md": P68.area_md("Compras", [])}
    a.update(P68.package("ventas/campana", "Campaña"))
    a.update(P68.package("ventas/_ARCHIVO/feria", "Feria",
                         status="2026-10-01 · **Proyecto terminado el 2026-10-01.** Se hizo la feria."))
    a.update(P68.package("ventas/_ARCHIVO/expo", "Expo",
                         status="2026-05-01 · **Proyecto terminado el 2026-05-01.** Se hizo la expo."))
    return a


def scenarios(rep):
    root = P68.new_root(sample(), P68.MAINTENANCE)
    before = P68.snapshot(root)
    rc, out = P68.run(P68.MAINTENANCE, root, "--cuenta", P68.ANA, "--hoy", P68.today())
    p = []
    if rc not in (0, 1):
        p.append(f"maintenance.py exited with {rc}: {P68.short(out)}")
    ls = (out or "").splitlines()
    feria = [l for l in ls if re.search(r"(?<![\w-])feria(?![\w-])", l) and "cerrado:" in l]
    if not feria:
        p.append("no line of the maintenance proposes «cerrado:» for ventas/feria, closed before 2.2.3 and in "
                 "ventas/_ARCHIVO/ with its line without the marker")
    else:
        if not any("la feria de octubre" in l for l in feria):
            p.append(f"the proposal does not carry feria's line with the marker: «{feria[0].strip()[:200]}»")
        if not any("Ana Pérez" in l for l in feria):
            p.append(f"the proposal does not name Ana Pérez, whose yes it waits for: «{feria[0].strip()[:200]}»")
    if any("campana" in l and "cerrado:" in l for l in ls):
        p.append("the maintenance proposes «cerrado:» for ventas/campana, which is live")
    if any(re.search(r"(?<![\w-])expo(?![\w-])", l) and "cerrado:" in l for l in ls):
        p.append("(added) the maintenance proposes «cerrado:» for ventas/expo, whose line already carries it")
    changed = P68.differs(before, P68.snapshot(root))
    if changed:
        p.append(f"without the yes, the maintenance wrote or moved: {', '.join(changed[:6])}")
    rep.escenario("Old closed lines", p)


if __name__ == "__main__":
    flow.principal("P94", scenarios)
