#!/usr/bin/env python3
"""P94 · Paths ready to stage, closed projects skipped (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»;
decision decisionbits-product/plugin#2026-12-06-3).

4. The closed marker (esencial). Given `close.py` closes or archives a project, when it writes that project's line in
   `area.md`, then the line starts with the fixed marker `cerrado:` after the dash (`- `slug/` — cerrado: …`), and
   reopening it takes the marker off.

How: through close.py, as a subprocess, on P68_close_moves.py's sample root (`ventas/campana`, line
`- `campana/` — la campaña de fin de año`), with the close's conventions of P68 (`--cuenta` of its responsible,
`--cualquier-fecha`, `--sin-rotar`): a close whose Estatus says «Proyecto terminado el …» and whose «area.linea» is the
project's line without the marker; one «Proyecto archivado sin terminar el …» with its decision and its line; (added)
a close that brings no «area.linea». Each leaves the line `- `campana/` — cerrado: …` in ventas/area.md, once. Then a
reopening (an Estatus that does not close) without «area.linea», and another whose «area.linea» still carries the
marker: the line stays, without `cerrado:`.

Usage, from the repository root: python3 -I tests/acceptance/P94_closed_marker.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P68_close_moves as P68  # noqa: E402  (the sample root and the close's conventions)

LINE = "- `campana/` — la campaña de fin de año"
MARKED = re.compile(r"^- `campana/` — cerrado: ")


def project_lines(root, slug="campana"):
    """The lines of «- `slug/`» in ventas/area.md's «Proyectos» block."""
    t = (root / "ventas" / "area.md").read_text(encoding="utf-8")
    m = re.search(r"^## Proyectos\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    return [l for l in (m.group(1) if m else "").split("\n") if re.match(r"^- `" + re.escape(slug) + r"/?`", l)]


def closes(p, what, changes):
    root = P68.new_root(P68.sample(), P68.CLOSE)
    rc, out, j = P68.close(root, P68.PROJECT, changes)
    if rc != 0:
        p.append(f"{what}: close.py exited with {rc}: {P68.short(out)}")
        return root
    ls = project_lines(root)
    if len(ls) != 1:
        p.append(f"{what}: ventas/area.md has {len(ls)} lines of campana: {ls!r}")
    elif not MARKED.match(ls[0]):
        p.append(f"{what}: the line in ventas/area.md is «{ls[0]}», which does not start with «- `campana/` — cerrado: »")
    return root


def reopens(p, root, what, linea=None):
    h = P68.today()
    changes = {"sesion": P68.session_entry(h, "se retoma la campaña"),
               "proyecto": {"estatus": f"{h} · **Se retoma el proyecto.** Hay una segunda campaña."}}
    if linea:
        changes["area"] = {"linea": linea}
    rc, out, j = P68.close(root, P68.PROJECT, changes)
    if rc != 0:
        p.append(f"{what}: close.py exited with {rc}: {P68.short(out)}")
        return
    ls = project_lines(root)
    if len(ls) != 1:
        p.append(f"{what}: ventas/area.md has {len(ls)} lines of campana: {ls!r}")
    elif "cerrado:" in ls[0]:
        p.append(f"{what}: the line still carries the marker: «{ls[0]}»")


def scenarios(rep):
    h = P68.today()
    p = []
    finished = dict(P68.closing_changes(h), area={"linea": LINE + ", terminada"})
    root = closes(p, "closed («Proyecto terminado el …»)", finished)
    archived = {"sesion": P68.session_entry(h, "se archiva la campaña sin terminar"),
                "proyecto": {"estatus": f"{h} · **Proyecto archivado sin terminar el {h}.** No hay presupuesto este año."},
                "decisiones": [f"## {h} · Se archiva campana sin terminar\nDecidió: Ana Pérez\n"
                               "Por qué: no hay presupuesto; el paso «Escribir el plan» se deja."],
                "area": {"linea": LINE + ", archivada sin terminar"}}
    closes(p, "archived («Proyecto archivado sin terminar el …»)", archived)
    closes(p, "(added) closed with no «area.linea» in the call", P68.closing_changes(h))
    if not p:
        reopens(p, root, "reopened with no «area.linea»")
        root2 = closes(p, "closed again", finished)
        reopens(p, root2, "reopened with an «area.linea» that still carries the marker",
                linea="- `campana/` — cerrado: la campaña de fin de año, segunda vuelta")
    else:
        # the reopening, from a closed line written by hand in the form the scenario fixes
        root = P68.new_root(P68.sample(), P68.CLOSE)
        rc, out, j = P68.close(root, P68.PROJECT, P68.closing_changes(h))
        a = root / "ventas" / "area.md"
        a.write_text(a.read_text(encoding="utf-8").replace(LINE, "- `campana/` — cerrado: la campaña de fin de año"),
                     encoding="utf-8")
        reopens(p, root, "reopened with no «area.linea»")
    rep.escenario("The closed marker (esencial)", p)


if __name__ == "__main__":
    flow.principal("P94", scenarios)
