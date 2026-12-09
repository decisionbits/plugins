#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 10 (esencial): sin la sección, sin declarar.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»):

10. Sin la sección, sin declarar (esencial). Dada una configuración sin «Cómo se trabaja», entonces la pestaña enseña
    los ocho pasos «sin declarar», con lo que pone el kit, y no migra nada. Con la sección a medias, las filas que faltan
    salen «sin declarar». Sin `configuracion.md`, sigue la frase de hoy que pide prepararla.

How, from three places:
- the page, as P110_how_we_work_in_its_place.py runs it (both verification rows written, the repository's mechanisms
  in order):
  - `dv.como_se_trabaja` {"seccion": false, "pasos": {}}: eight elements data-paso, 1 to 8 in that order, each with
    the kit's «nombre» and «fuerza» (the eight rows of the template's «Cómo se trabaja») in its data-col, «sin
    declarar» in its data-col="estado" and data-aviso;
  - the section half filled (steps 1 and 2 «declarado · 2026-11-20», the rest missing from `pasos`): steps 3 to 8
    «sin declarar», with the kit's texts and data-aviso, first, then 1 and 2 declared, without data-aviso;
  - without configuracion.md (`fuentes.configuracion` None, `como_se_trabaja`, `plataforma`, `huecos`, `verificacion`
    and `configuracion_repos` None): the eight steps «sin declarar», and today's element data-sin-configuracion whose
    text has «prepara la configuración de Portal»;
- the reader: context_core.dev_view.configuration_steps over the template without «## Cómo se trabaja» gives
  {"seccion": false} and no steps (an empty or absent «pasos»), and over the template with only rows 1 and 2 left in
  the section, «seccion» true and exactly the steps 1 and 2;
- «no migra nada»: the board's generator (build_view.py) over P61's sample root with a configuracion.md without the
  section leaves that file byte for byte as it was.
Changed in 2.3.3 (P111, scenario 1, approved by Juanjo Jiménez-Alfaro on 2026-12-09): the kit's strength of an
undeclared step is checked by the level its scale marks (W.LEVEL), no longer by the kit's text.
Usage, from the repository root: python3 -I tests/acceptance/P110_without_the_section.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402  (the sample root's paths)
import P61_page_top_to_bottom as P61  # noqa: E402  (the sample root in a folder and the generator over it)
import P110_how_we_work_in_its_place as W  # noqa: E402
import json  # noqa: E402

CONFIG_PATH = "ventas/portal/entregables/configuracion.md"


def undeclared(a, steps, problems, what):
    kit = W.kit_steps()
    for n in steps:
        st = W.step(a, n, problems, what + ": ")
        if st is None:
            continue
        got = W.col(st, "nombre")
        if got is None or kit[n]["nombre"] not in got:
            problems.append(f"{what}: step {n}'s «nombre» is «{got}», not the kit's «{kit[n]['nombre']}»")
        # 2.3.3 (P111): the kit's strength is the scale's level
        if W.level(st) != W.LEVEL[n]:
            problems.append(f"{what}: step {n}'s scale marks «{W.level(st)}», not the kit's «{W.LEVEL[n]}»")
        e = W.col(st, "estado")
        if e is None or W.NOT_DECLARED not in e:
            problems.append(f"{what}: step {n}'s «estado» is «{e}», not «{W.NOT_DECLARED}»")
        if not W.warned(st):
            problems.append(f"{what}: step {n}, «sin declarar», has no data-aviso")


def page_side(problems):
    all8 = [str(n) for n in range(1, 9)]
    what = "a configuration without «Cómo se trabaja»"
    h = W.page(W.dv_with(como_se_trabaja={"seccion": False, "pasos": {}}), problems)
    a = W.area(h, problems) if h is not None else None
    if a is not None:
        if W.steps_order(a) != all8:
            problems.append(f"{what}: the steps are {W.steps_order(a)}, not the eight in order")
        undeclared(a, all8, problems, what)
    what = "the section half filled"
    two = {k: v for k, v in W.declared_steps().items() if k in ("1", "2")}
    h = W.page(W.dv_with(como_se_trabaja={"seccion": True, "pasos": two}), problems)
    a = W.area(h, problems) if h is not None else None
    if a is not None:
        want = all8[2:] + ["1", "2"]
        if W.steps_order(a) != want:
            problems.append(f"{what}: the steps are {W.steps_order(a)}, not {want}")
        undeclared(a, all8[2:], problems, what)
        for n in ("1", "2"):
            st = W.step(a, n, problems, what + ": ")
            if st is not None and (W.warned(st) or W.NOT_DECLARED in (W.col(st, "estado") or "")):
                problems.append(f"{what}: step {n}, declared, is «sin declarar» or a warning")
    what = "without configuracion.md"
    dv = W.dv_with(como_se_trabaja=None, plataforma=None, huecos=None, verificacion=None, configuracion_repos=None)
    dv["fuentes"]["configuracion"] = None
    h = W.page(dv, problems)
    a = W.area(h, problems) if h is not None else None
    if a is not None:
        if W.steps_order(a) != all8:
            problems.append(f"{what}: the steps are {W.steps_order(a)}, not the eight in order")
        undeclared(a, all8, problems, what)
    if h is not None:
        el, at = W.element(h, "data-sin-configuracion")
        if at < 0 or "prepara la configuración de Portal" not in W.text(el):
            problems.append(f"{what}: the tab has no element data-sin-configuracion with «prepara la configuración de "
                            f"Portal» ({W.text(el)[:160] if at >= 0 else 'none'})")


def reader(problems):
    t = W.without_section(W.template_text(), W.TITLE)
    got = W.read("configuration_steps", [t], problems, "configuration_steps(the template without the section)")
    if got is not None and (not isinstance(got, dict) or got.get("seccion") is not False or got.get("pasos")):
        problems.append(f"configuration_steps without the section gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, "
                        "not «seccion» false and no steps")
    lines, inside = W.template_text().split("\n"), False
    half = []
    for l in lines:
        if l.startswith("## "):
            inside = l == "## " + W.TITLE
        if inside and l.startswith("| ") and W.cells(l)[0] in [str(n) for n in range(3, 9)]:
            continue
        half.append(l)
    got = W.read("configuration_steps", ["\n".join(half)], problems, "configuration_steps(the section with rows 1 and 2)")
    if got is not None:
        pasos = got.get("pasos") if isinstance(got, dict) else None
        if not isinstance(got, dict) or got.get("seccion") is not True or not isinstance(pasos, dict) \
                or sorted(str(k) for k in pasos) != ["1", "2"]:
            problems.append(f"configuration_steps with rows 1 and 2 gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, "
                            "not «seccion» true and the steps 1 and 2")


def no_migration(problems):
    text = W.without_section(W.template_text(), W.TITLE)
    r = P61.root([(P05.PROYECTO_MD, "Configuración de repositorios: por crear", f"Configuración de repositorios: {CONFIG_PATH}")],
                 files={CONFIG_PATH: text})
    before = (r / CONFIG_PATH).read_bytes()
    P61.development_data(*P61.generate_in(r), problems)
    if (r / CONFIG_PATH).read_bytes() != before:
        problems.append("the board's generator changed configuracion.md, which has no «Cómo se trabaja»")


def scenarios(inf):
    problems = []
    page_side(problems)
    reader(problems)
    no_migration(problems)
    inf.escenario("Sin la sección, sin declarar (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P110", scenarios)
