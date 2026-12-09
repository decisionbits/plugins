#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 9: la apertura lo dice.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

9. La apertura lo dice. Dado un proyecto de desarrollo con pasos sin declarar, entonces la apertura lo dice en una
   línea «Desarrollo: …», como hoy los demás huecos del kit.

How: open.py run as P87_opening_reads_less.py runs it (`python3 -I open.py <root> ventas/portal --cuenta …`), over
P87's fixture root with `ventas/portal/proyecto.md` carrying a «Desarrollo» section of today (Repositorios, Diseño,
Prototipos, Acepta, Construye) and `ventas/portal/entregables/configuracion.md` made from the kit's template:
- the template as it is (the eight steps still in brackets): WARNINGS holds exactly one line (after its «- ») starting «Desarrollo: » that
  names «Cómo se trabaja», the number 8 and the phrase `declara cómo se trabaja en ventas/portal`;
- steps 1, 2, 4, 5 and 6 declared («declarado · 2026-11-20», with «Dónde corre» and «Al unir» of «Verificación»
  written), 3, 7 and 8 not: that line with the number 3;
- all eight declared (and both rows of «Verificación»): no line «Desarrollo: » names «Cómo se trabaja»;
- without configuracion.md: no such line either;
- on a copy without configuracion.md whose listing of entregables/ (noted with `mirror.py listado`) names it, run with
  the project's `--listado`: no such line (what is not in the copy is not said).
Usage, from the repository root: python3 -I tests/acceptance/P111_opening_says_it.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P87_opening_reads_less as O  # noqa: E402  (the fixture root, how open.py and mirror.py are run)
import P110_how_we_work_in_its_place as W  # noqa: E402  (the template and how its rows are filled)
import re, shutil  # noqa: E402

PROJECT = "ventas/portal"
CONF = PROJECT + "/entregables/configuracion.md"
ASK = f"declara cómo se trabaja en {PROJECT}"
SECTION = (O.H + "# Portal\n\n## Objetivo\nPedidos en línea.\n\n## Quién participa\nAna Pérez\n\n## Desarrollo\n"
           "Repositorios: muestra/portal\n\nDiseño: ventas/portal/entregables/diseno.md\n\n"
           "Prototipos: ventas/portal/taller/prototipo.html\n\nAcepta: Ana Pérez (ana@muestra.mx)\n\n"
           "Construye: Ana Pérez (ana@muestra.mx)\n")


def configuration(declared):
    t = W.template_text()
    t = W.fill_rows(t, W.TITLE, {n: {4: W.HOW_IT_IS_DONE[n], 5: W.DECLARED}
                                 for n in declared})
    if "5" in declared or "6" in declared:
        t = W.fill_rows(t, "Verificación", {"Dónde corre": {1: W.WHERE}, "Al unir": {1: W.ON_MERGE}})
    return t


def root_with(conf_text):
    root = O.write_root()
    (root / PROJECT / "proyecto.md").write_text(SECTION, encoding="utf-8")
    if conf_text is None:
        (root / CONF).unlink()
    else:
        (root / CONF).write_text(conf_text, encoding="utf-8")
    return root


def lines(out):
    """The lines of WARNINGS (without their «- ») that start with «Desarrollo: » and name «Cómo se trabaja»."""
    ws = [re.sub(r"^[-*]\s+", "", w) for w in O.warnings(out)]
    return [w for w in ws if w.startswith("Desarrollo: ") and "Cómo se trabaja" in w]


def run_open(root, problems, what, *extra):
    rc, out = O.run(O.OPEN, root, PROJECT, "--cuenta", O.ANA, *extra)
    if rc != 0:
        problems.append(f"{what}: open.py exited with {rc}: {out.strip()[-300:]}")
        return None
    return out


def scenarios(rep):
    problems = []
    if not O.OPEN.is_file():
        raise flow.Montaje(f"open.py is not at {O.OPEN}")
    for what, declared, n in (("the template as it is", (), 8), ("steps 3, 7 and 8 undeclared", ("1", "2", "4", "5", "6"), 3)):
        out = run_open(root_with(configuration(declared)), problems, what)
        if out is None:
            continue
        got = lines(out)
        if len(got) != 1:
            problems.append(f"{what}: WARNINGS has {len(got)} lines «Desarrollo: …» that name «Cómo se trabaja», not one: "
                            f"{[w[:160] for w in O.warnings(out)]}")
            continue
        if not re.search(rf"(?<!\d){n}(?!\d)", got[0]) or ASK not in got[0]:
            problems.append(f"{what}: the line is «{got[0][:240]}», without {n} or «{ASK}»")
    for what, conf in (("all eight declared", configuration(tuple(W.HOW_IT_IS_DONE))), ("without configuracion.md", None)):
        out = run_open(root_with(conf), problems, what)
        if out is not None and lines(out):
            problems.append(f"{what}: WARNINGS has {lines(out)}")
    what = "a copy without configuracion.md, named in the noted listing"
    root = root_with(configuration(()))
    copy = O.tmp("aceptacion-p111-c-") / "raiz"
    shutil.copytree(root, copy)
    (copy / CONF).unlink()
    project_listing = O.listing(root, PROJECT, False)
    for folder, f in ((PROJECT, project_listing), (PROJECT + "/entregables", O.listing(root, PROJECT + "/entregables", False))):
        rc, out = O.run(O.MIRROR, "listado", copy, folder, f)
        if rc != 0:
            raise flow.Montaje(f"mirror.py listado {folder} exited with {rc}: {out.strip()[:200]}")
    out = run_open(copy, problems, what, "--sin-fechas", "--listado", project_listing)
    if out is not None and lines(out):
        problems.append(f"{what}: WARNINGS has {lines(out)}")
    rep.escenario("La apertura lo dice", problems)


if __name__ == "__main__":
    flow.principal("P111", scenarios)
