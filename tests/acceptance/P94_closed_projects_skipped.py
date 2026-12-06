#!/usr/bin/env python3
"""P94 · Paths ready to stage, closed projects skipped (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»;
decision decisionbits-product/plugin#2026-12-06-3).

5. Closed projects are skipped (esencial). Given an area whose block has a line with the marker, when `rutas` runs for
   another project of that area, then it does not ask for that project's `decisiones.md`, and the opening says in
   INVENTORY which projects it skipped.

How: P94_absolute_paths.py's sample root with two closed projects in `ventas`, `viejo` (moved to
`ventas/_ARCHIVO/viejo/`, line `- `viejo/` — cerrado: el tablero viejo…`) and `feria` (closed and still in its place,
line `- `feria/` — cerrado: la feria de octubre`), and (added) one in another area, `compras/licitacion` (in
`compras/_ARCHIVO/`, with the marker). The session's rounds for `ventas/portal` over an empty copy, with the project
and its entregables/ listed and noted (as P87): no path of `viejo`, `feria` or `licitacion`'s decisiones.md is asked
for, in its place or in _ARCHIVO, while `ventas/campana/decisiones.md` is. Then `open.py` on that copy
(`--sin-fechas --listado`): its INVENTORY block names `viejo` and `feria` (and, added, `licitacion`).

Usage, from the repository root: python3 -I tests/acceptance/P94_closed_projects_skipped.py (0 passes, 1 fails, 2 not set
up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P94_absolute_paths as A  # noqa: E402  (the sample root and the rounds)

CLOSED = {"viejo": "ventas/_ARCHIVO/viejo", "feria": "ventas/feria", "licitacion": "compras/_ARCHIVO/licitacion"}


def block(out, name):
    m = re.search(r"^=== " + re.escape(name) + r".*?(?=^=== |\Z)", out or "", re.M | re.S)
    return m.group(0) if m else ""


def scenarios(rep):
    files = A.sample(
        ventas_lines=["- `portal/` — el portal", "- `campana/` — la campaña",
                      "- `viejo/` — cerrado: el tablero viejo, terminado el 2026-10-01",
                      "- `feria/` — cerrado: la feria de octubre"],
        compras_lines=["- `proveedores/` — los proveedores",
                       "- `licitacion/` — cerrado: la licitación de papelería, adjudicada"])
    for slug, path in CLOSED.items():
        files.update(A.project(path, slug, extra_decision="\n## 2026-10-01 · Cierra\nDecidió: Ana Pérez\nPor qué: sí.\n"
                                                         "Afecta a: ventas/portal\n"))
        files[f"{path}/proyecto.md"] = files[f"{path}/proyecto.md"].replace(
            "2026-11-20 · **En marcha.**", "2026-10-01 · **Proyecto terminado el 2026-10-01.**")
    root = A.write_root(files)
    copy = A.new_copy()
    noted = A.note_listings(root, copy, ["ventas/portal", "ventas/portal/entregables"])
    rounds, asked, p = A.relative_rounds(root, copy, project_listing=noted["ventas/portal"])
    for slug, path in CLOSED.items():
        area = path.split("/")[0]
        for r in (f"{area}/{slug}/decisiones.md", f"{area}/_ARCHIVO/{slug}/decisiones.md"):
            if r in asked:
                p.append(f"rutas asks for {r}, of a project whose line says «cerrado:»" + (" (added: another area)" if area != "ventas" else ""))
    if "ventas/campana/decisiones.md" not in asked:
        p.append("rutas does not ask for ventas/campana/decisiones.md, a live project's")
    rc, out, err = A.run(A.OPEN, copy, A.ACTIVE, "--cuenta", A.ANA, "--sin-fechas", "--listado", noted["ventas/portal"])
    if rc != 0:
        p.append(f"open.py on the copy exited with {rc}: {(out + err).strip()[-300:]}")
    else:
        inv = block(out, "INVENTORY")
        if not inv:
            p.append("open.py prints no INVENTORY block")
        for slug in CLOSED:
            if not re.search(r"(?<![\w-])" + slug + r"(?![\w-])", inv):
                p.append(f"INVENTORY does not name {slug} as skipped" + (" (added: another area)" if slug == "licitacion" else ""))
    rep.escenario("Closed projects are skipped (esencial)", p)


if __name__ == "__main__":
    flow.principal("P94", scenarios)
