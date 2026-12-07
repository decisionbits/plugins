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
import P05_readers as P05  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402
import P93_board_reads_configuration as C  # noqa: E402

out = pathlib.Path(sys.argv[1])
# 2.2.4 (P93): two repositories, the configuration with the audit's states for the first, and a follow-up whose newest entry
# says how the rules are in each, so the walk sees «Protecciones del repositorio» with every kind of state
def where_it_runs(text):
    """«Dónde corre» written and «Al unir» left with the template's text, so the walk sees one line of each kind."""
    return "\n".join("| Dónde corre | Una vista previa de cada pull request |" if l.startswith("| Dónde corre |") else l
                     for l in text.split("\n"))


changes = [(P05.PROYECTO_MD, "Repositorios: muestra/portal", "Repositorios: muestra/portal · muestra/api"),
           (P05.PROYECTO_MD, "Configuración de repositorios: por crear", f"Configuración de repositorios: {C.CONFIG_PATH}")]
r = P61.root(P61.DESIGN_CHANGES + P61.without_technical_tables() + changes,
             {**P61.DESIGN_FILES, P61.ARCHITECTURE: P61.architecture_md(), C.CONFIG_PATH: where_it_runs(C.configuration())})
dest = out / "raiz-dev"
shutil.rmtree(dest, ignore_errors=True)
shutil.copytree(r, dest)
seg = dest / "ventas" / "portal" / "entregables" / "seguimiento.md"
t = seg.read_text(encoding="utf-8")
block = ("**Las reglas de cada repositorio:**\n"
         "- `muestra/portal` — reglas: al día\n"
         "- `muestra/api` — reglas: sin reglas\n\n")
seg.write_text(t.replace("\n## 2026-11-10", "\n" + block + "## 2026-11-10", 1), encoding="utf-8")
code, so, se = P61.drawings(dest)
if code != 0:
    sys.exit(f"drawings.py failed ({code}): {P61.last_lines(se or so)}")
p = subprocess.run([sys.executable, "-I", str(P61.GENERATOR), str(dest), str(out / "desarrollo")],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
if p.returncode != 0:
    sys.exit(f"the generator failed ({p.returncode}): {P61.last_lines(p.stdout)}")
