#!/usr/bin/env python3
"""The sample root with a development project, for the walk of its section (F14B): the root of the acceptance tests of
P61 (ventas/portal, with «Alcance», «Lo que está abierto» and «Prototipos» in its design and its technical tables in the
architecture), the drawing pages that drawings.py writes beside it, and the board's data generated from it.
Usage: dev_root.py <output-folder>. It leaves <output-folder>/raiz-dev and <output-folder>/desarrollo (the generator's output).
"""
import pathlib, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "acceptance"))
import P61_page_top_to_bottom as P61  # noqa: E402

out = pathlib.Path(sys.argv[1])
r = P61.root(P61.DESIGN_CHANGES + P61.without_technical_tables(), {**P61.DESIGN_FILES, P61.ARCHITECTURE: P61.architecture_md()})
dest = out / "raiz-dev"
shutil.rmtree(dest, ignore_errors=True)
shutil.copytree(r, dest)
# 2.2.4 (P93): the newest entry says how the kit is in three repositories, so the walk sees «Repositorios» filled
seg = dest / "ventas" / "portal" / "entregables" / "seguimiento.md"
t = seg.read_text(encoding="utf-8")
block = ("**El kit en cada repositorio:**\n"
         "- `muestra/portal` — revisión: Con la skill `review`, a la medida del riesgo; pruebas: `pytest` con Python 3.9; camino ligero: sí\n"
         "- `muestra/api` — sin kit\n"
         "- `muestra/vieja` — revisión: Un revisor por pieza; pruebas: `make test`; camino ligero: anterior al camino ligero\n"
         "- Si la regla de `main` exige «pruebas de aceptación» no se lee: hace falta acceso de administración al repositorio.\n\n")
seg.write_text(t.replace("\n## 2026-11-10", "\n" + block + "## 2026-11-10", 1), encoding="utf-8")
code, so, se = P61.drawings(dest)
if code != 0:
    sys.exit(f"drawings.py failed ({code}): {P61.last_lines(se or so)}")
p = subprocess.run([sys.executable, "-I", str(P61.GENERATOR), str(dest), str(out / "desarrollo")],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
if p.returncode != 0:
    sys.exit(f"the generator failed ({p.returncode}): {P61.last_lines(p.stdout)}")
