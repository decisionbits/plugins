#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 7: todo lo pendiente de Desarrollo, en
el mismo aviso.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

7. Todo lo pendiente de Desarrollo, en el mismo aviso. Dado cualquier aviso de la pestaña «Desarrollo» (una protección
   «No se cumple» o «Sin comprobar», un repositorio sin reglas, una sola persona que administra, un hueco vencido, una
   verificación que no pasa, una pieza fuera del plan, el diseño sin una de sus secciones), entonces cuenta en «Kit
   incompleto» con una línea en palabras y, si Claude puede resolverlo, la frase para pedírselo. La línea de la pestaña
   «Proyecto» dice cuántos hay. Sin ninguno, no sale nada.

How: kitIncompleto(p, dv, hoy) and the tabs, run with node as P91 runs them, over P110's data (everything declared and
in order, one repository `muestra/portal`, today 2026-12-03, the project «Portal») with one change per case; each case
gives exactly the item(s) below (falta as written, frase or "" when there is none) and nothing else, and the
«Desarrollo» tab's notice has its <li> with the phrase in <code class="pedir"> only when there is one:
- R1 «no cumple · 2026-11-20»: «Una protección del repositorio no se cumple», ""; R1 and R3 so: «2 protecciones del
  repositorio no se cumplen» (one item, not two);
- R1 empty: «Una protección del repositorio sin comprobar», «audita la configuración de Portal»; R3 and R5 empty: «2
  protecciones del repositorio sin comprobar» (R5, which only a person checks, counts);
- the rules «sin reglas»: «muestra/portal: El repositorio no tiene las reglas», «pon al día las reglas del kit en
  muestra/portal»; «anteriores»: «muestra/portal: Las reglas del repositorio son de una versión anterior del método»;
  no rules read by the follow-up (kit_repositorios None): nothing (that «Sin comprobar» is the follow-up's);
- PL2 «no cumple · 2026-11-20»: «En GitHub administra una sola persona», "";
- gap H2 expired on 2026-11-30 (and H1 valid until 2027-06-30): «El hueco H2 venció el …» with that date (as written or
  as the page writes dates), "";
- P04's verification «no pasa · 2, 4»: «La verificación de P04 no pasa», «verifica la pieza P04 de Portal»; «no se pudo
  verificar · el entorno de prueba no arrancó»: «La verificación de P04 no se pudo hacer», the same phrase; «no se pudo
  verificar · H1» with H1 valid, and «sin verificación»: nothing;
- a warning «P09 es de la fase «F9», que no está en «Fases»» in dv.avisos: «P09 es de una fase que no está en el plan»,
  «pon P09 en el plan de Portal»;
- a design without «Alcance» (and no scope in the project): «El diseño no tiene «Alcance»», «completa el diseño de
  Portal».
The «Proyecto» tab: with R1 not met, one element data-kit="1" whose text says «1 pendiente»; with that, the PL2 line and
the expired gap, data-kit="3" and «3 pendientes»; with nothing (P110's data as they are), kitIncompleto empty, no
section kit-inc in «Desarrollo» and no data-kit in «Proyecto».
Added, beyond the scenario: with the project named «Portal <b>beta</b>», the notice carries it escaped.
Usage, from the repository root: python3 -I tests/acceptance/P111_everything_pending_on_top.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402
import P91_kit_notice as K  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P111_undeclared_steps_on_top as U  # noqa: E402
import re  # noqa: E402

N = K.NAME
REPO = W.REPO
NOT_MET = "no cumple · 2026-11-20"
VALID_H1 = {"id": "H1", "hueco": "El pago real", "cubre": "La verificación en local", "vence": "2027-06-30", "acepto": "Ana Pérez"}
OLD_H2 = {"id": "H2", "hueco": "Las capturas", "cubre": "Las de la vista previa", "vence": "2026-11-30", "acepto": "Ana Pérez"}


def conf(**cells):
    c = {"R1": W.OK, "R2": W.OK, "R3": W.OK, "R5": W.OK}
    c.update(cells)
    return {REPO: c}


def rules(state):
    return [{"repo": REPO, "reglas": state}]


def verification(v):
    d = W.dv_with(huecos=[VALID_H1])
    next(z for z in d["plan"]["piezas"] if z["id"] == "P04")["verificacion"] = v
    return d


def without_scope():
    d = W.dv_with()
    d["diseno"]["alcance"], d["diseno"]["no_entra"] = [], ""
    return d


def loose():
    d = W.dv_with()
    d["avisos"] = [{"parte": "plan", "texto": "P09 es de la fase «F9», que no está en «Fases»"}]
    return d


def matches(got, falta):
    """falta as written; a gap's date may be ISO or as the page writes dates."""
    t = P59.clean(got)
    if falta.startswith("El hueco H2 venció el"):
        return t.startswith("El hueco H2 venció el") and W.has_date(t, "2026-11-30")
    return t == falta


CASES = (
    ("R1 not met", W.dv_with(configuracion_repos=conf(R1=NOT_MET)),
     [("Una protección del repositorio no se cumple", "")]),
    ("R1 and R3 not met", W.dv_with(configuracion_repos=conf(R1=NOT_MET, R3=NOT_MET)),
     [("2 protecciones del repositorio no se cumplen", "")]),
    ("R1 empty", W.dv_with(configuracion_repos=conf(R1="")),
     [("Una protección del repositorio sin comprobar", f"audita la configuración de {N}")]),
    ("R3 and R5 empty", W.dv_with(configuracion_repos=conf(R3="", R5="")),
     [("2 protecciones del repositorio sin comprobar", f"audita la configuración de {N}")]),
    ("the rules «sin reglas»", W.dv_with(kit_repositorios=rules("sin reglas")),
     [(f"{REPO}: El repositorio no tiene las reglas", f"pon al día las reglas del kit en {REPO}")]),
    ("the rules «anteriores»", W.dv_with(kit_repositorios=rules("anteriores")),
     [(f"{REPO}: Las reglas del repositorio son de una versión anterior del método",
       f"pon al día las reglas del kit en {REPO}")]),
    ("no rules read by the follow-up", W.dv_with(kit_repositorios=None), []),
    ("PL2 not met", W.dv_with(plataforma={"PL1": W.OK, "PL2": NOT_MET}), [("En GitHub administra una sola persona", "")]),
    ("gap H2 expired", W.dv_with(huecos=[VALID_H1, OLD_H2]), [("El hueco H2 venció el 2026-11-30", "")]),
    ("P04 «no pasa»", verification("no pasa · 2, 4"), [("La verificación de P04 no pasa", f"verifica la pieza P04 de {N}")]),
    ("P04 could not be verified", verification("no se pudo verificar · el entorno de prueba no arrancó"),
     [("La verificación de P04 no se pudo hacer", f"verifica la pieza P04 de {N}")]),
    ("P04 not verified, H1 valid", verification("no se pudo verificar · H1"), []),
    ("P04 «sin verificación»", verification("sin verificación"), []),
    ("P09 outside the plan", loose(), [("P09 es de una fase que no está en el plan", f"pon P09 en el plan de {N}")]),
    ("a design without «Alcance»", without_scope(), [("El diseño no tiene «Alcance»", f"completa el diseño de {N}")]))


def project_line(d, n, problems, what):
    h = K.project_tab(d, problems)
    if h is None:
        return
    els = P59.elements(h, "data-kit")
    if n == 0:
        if els:
            problems.append(f"{what}: the «Proyecto» tab has an element data-kit: {els}")
        return
    want = "1 pendiente" if n == 1 else f"{n} pendientes"
    if len(els) != 1:
        problems.append(f"{what}: the «Proyecto» tab has {len(els)} elements data-kit, not one")
        return
    a, t = els[0]
    if a.get("data-kit") != str(n):
        problems.append(f"{what}: the «Proyecto» tab's data-kit is {a.get('data-kit')!r}, not \"{n}\"")
    if not re.search(r"(?<!\d)" + re.escape(want) + r"(?!\w)", t):
        problems.append(f"{what}: the «Proyecto» tab's line says «{t[:120]}», not «{want}»")


def scenarios(inf):
    problems = []
    for what, d, want in CASES:
        items = K.kit(d, problems)
        if items is None:
            continue
        left = list(items)
        for falta, frase in want:
            hit = [x for x in left if matches(x["falta"], falta)]
            if len(hit) != 1:
                problems.append(f"{what}: kitIncompleto gives {items}, not one item «{falta}»")
                continue
            left.remove(hit[0])
            if hit[0]["frase"] != frase:
                problems.append(f"{what}: the item «{falta}» carries the phrase «{hit[0]['frase']}», not «{frase}»")
        if left:
            problems.append(f"{what}: kitIncompleto gives more than {[f for f, _ in want] or 'nothing'}: {left}")
        if want:
            h = K.development_tab(d, problems)
            if h is not None:
                for falta, frase in want:
                    item = next((x for x in items if matches(x["falta"], falta)), None)
                    if item is not None:
                        U.li_problems(h, item, problems, what)
    project_line(W.dv_with(configuracion_repos=conf(R1=NOT_MET)), 1, problems, "R1 not met")
    project_line(W.dv_with(configuracion_repos=conf(R1=NOT_MET), plataforma={"PL1": W.OK, "PL2": NOT_MET},
                           huecos=[VALID_H1, OLD_H2]), 3, problems, "R1 not met, PL2 not met and H2 expired")
    what = "nothing pending"
    items = K.kit(W.dv_with(), problems)
    if items:
        problems.append(f"{what}: kitIncompleto gives {items}, not nothing")
    h = K.development_tab(W.dv_with(), problems)
    if h is not None and re.search(r"<section\b[^>]*\bkit-inc\b", h):
        problems.append(f"{what}: the «Desarrollo» tab has the section kit-inc")
    project_line(W.dv_with(), 0, problems, what)
    inf.escenario("Todo lo pendiente de Desarrollo, en el mismo aviso", problems)

    problems = []
    D = P61.d_with_development(loose())
    next(p for p in D["proyectos"] if p["id"] == K.ID)["nombre"] = "Portal <b>beta</b>"
    h = P59.html_of("paginaProyecto", [D, K.ID, P61.DEV_TAB], problems)
    if h is not None:
        n, at = K.element(h, "data-kit-incompleto")
        if at < 0:
            problems.append("a project named with markup and P09 outside the plan: there is no notice")
        elif "<b>beta</b>" in n or "&lt;b&gt;beta&lt;/b&gt;" not in n:
            problems.append(f"a project named with markup: the notice does not carry the name escaped: {n[:300]}")
    inf.escenario("Añadido: lo que dice el aviso se escapa", problems)


if __name__ == "__main__":
    flow.principal("P111", scenarios)
