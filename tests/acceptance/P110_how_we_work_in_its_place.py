#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 1 (esencial): «Cómo se trabaja» en su sitio.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»), for version 2.3.0:

1. «Cómo se trabaja» en su sitio (esencial). Dada la pestaña «Desarrollo», entonces «Cómo se trabaja» va después de
   «Cómo funciona y reglas» y antes de «Base del desarrollo», y «Protecciones del repositorio» deja de salir como
   sección.

How (the brief's contract, field 3, A): view.html's pure functions run with node as P59 runs them,
paginaProyecto(D, "ventas--portal", {tab: "desarrollo"}) over P91's complete kit with, written by hand, what the board
receives (`dv`): the roles, «Cómo se trabaja» with its eight steps declared, the platform, the verification rows, one
repository with its rules and its configuration. The tab has exactly one <h3> «Cómo se trabaja», inside a <section>
whose class has «pasos»; it comes after the <h3> «Cómo funciona y reglas» and before the group «Base del desarrollo»
(its label) and before every <h3> of that group; no <h3> «Protecciones del repositorio» is left. The same with the
section empty in the configuration (the eight steps «sin declarar»).

This file also holds what the other P110_* files share: the kit's eight steps (read from the configuration template,
whose texts the page carries), what the board receives, how the page and a piece's card are run, how the steps' block,
a step, its columns and its warning are read, the readers of context_core.dev_view (imported inside the test) and one
follow-up entry written by follow_up.py with P109's data (its «Verificación» column and its «**Huecos aceptados:**»
block). How the steps look and the warning's colour are left to the verification on screen.
Usage, from the repository root: python3 -I tests/acceptance/P110_how_we_work_in_its_place.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the «paginas» block is run and the HTML read)
import P61_page_top_to_bottom as P61  # noqa: E402  (the «D» with ventas--portal)
import P91_kit_notice as P91  # noqa: E402  (the complete kit)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)
import copy, html, re  # noqa: E402

TEMPLATE = P59.PLUGIN / "skills" / "development" / "templates" / "configuration.md"
TITLE = "Cómo se trabaja"
HOW = "Cómo funciona y reglas"
BASE_LABEL = "Base del desarrollo"
OLD_TITLE = "Protecciones del repositorio"
BASE = ["1 · Alcance", "2 · Diseño", "3 · Plan", "4 · Escenarios de prueba"]   # 2.3.3 (P111, scenario 10): «2 · Prototipos» and
# «2 · Diseño técnico» joined in «2 · Diseño»; before: ["1 · Alcance", "2 · Prototipos", "2 · Diseño técnico", "3 · Plan", "4 · Escenarios de prueba"]
TODAY = P59.TODAY                       # D.hoy: 2026-12-03
DECLARED = "declarado · 2026-11-20"
NOT_DECLARED = "sin declarar"
COLUMNS = ("numero", "nombre", "quien", "fuerza", "como", "estado")   # 2.3.3 (P111): «responde» is «quien», with tags
# 2.3.3 (P111, scenarios 1 and 2, approved by Juanjo Jiménez-Alfaro on 2026-12-09): the strength is a scale; the level each
# step marks, with two people (Ana Pérez builds, Luis Gómez accepts) as this file's data has
LEVEL = {"1": "guiado", "2": "guiado", "3": "guiado", "4": "obligatorio", "5": "obligatorio", "6": "obligatorio",
         "7": "decides", "8": "decides"}


# 2.3.3 (P111, scenario 11): the one cell of the template P111 changes, and what it said before
P111_STEP_1 = "[la raíz de la organización, que abre cada sesión, y dónde están el alcance y las personas: el `proyecto.md`]"
P111_STEP_1_BEFORE = "[dónde están el alcance y las personas: el `proyecto.md`]"


def level(st):
    """The level a step's scale marks (data-fuerza), or None."""
    m = re.search(r"\sdata-fuerza\s*=\s*[\"']([^\"']+)[\"']", st or "")
    return m.group(1) if m else None
BUILDS, ACCEPTS = "Ana Pérez", "Luis Gómez"
WHERE = "La candidata instalada en una raíz de prueba"
ON_MERGE = "Se publica sola: al unir la versión, el plugin llega a todos los que lo usan"
REPO = "muestra/portal"
OK = "cumple · 2026-11-28"
# what the project writes in «Cómo se hace» of each step: plain words, no codes, no file names
HOW_IT_IS_DONE = {"1": "El alcance y las personas, en la ficha del proyecto",
                  "2": "El diseño y sus prototipos, con cómo se probará",
                  "3": "El plan, que aprueba quien acepta",
                  "4": "La suite, el control y la regla de la rama principal",
                  "5": "Revisa: el kit; Approve: no se usa",
                  "6": "Une quien acepta y la versión se publica sola",
                  "7": "El monitoreo avisa a quien administra",
                  "8": "Quien acepta usa lo entregado antes del sí de la fase"}


# ---------- the kit's eight steps, from the template ----------
def template_text():
    if not TEMPLATE.is_file():
        raise flow.Montaje(f"the configuration template is not at {TEMPLATE.relative_to(P59.REPO)}")
    return TEMPLATE.read_text(encoding="utf-8")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def kit_steps():
    """{"1": {"nombre", "responde", "fuerza", "como", "estado"}, …}: the eight rows of the template's «Cómo se trabaja»."""
    lines = template_text().split("\n")
    try:
        i = lines.index("## " + TITLE)
    except ValueError:
        raise flow.Montaje(f"the configuration template has no section «## {TITLE}»")
    out = {}
    for l in lines[i + 1:]:
        if l.startswith("## "):
            break
        c = cells(l) if l.startswith("|") else []
        if len(c) == 6 and c[0].isdigit():
            out[c[0]] = {"nombre": c[1], "responde": c[2], "fuerza": c[3], "como": c[4], "estado": c[5]}
    if sorted(out) != [str(n) for n in range(1, 9)]:
        raise flow.Montaje(f"the template's «{TITLE}» has not the eight rows 1 to 8: {sorted(out)}")
    return out


def declared_steps(**states):
    """The eight steps as the board receives them, each with its kit texts, its «Cómo se hace» and «declarado · fecha»;
    states: {"s3": (como, estado)} changes a step ("" for a cell still in brackets)."""
    out = {}
    for n, k in kit_steps().items():
        como, estado = states.get("s" + n, (HOW_IT_IS_DONE[n], DECLARED))
        out[n] = {"nombre": k["nombre"], "responde": k["responde"], "fuerza": k["fuerza"], "como": como, "estado": estado}
    return out


# ---------- what the board receives ----------
def dv_with(**over):
    """P91's complete kit with everything P110 reads, all declared and in order: roles (Ana Pérez builds, Luis Gómez
    accepts), «Cómo se trabaja» with its eight steps declared, the platform with PL2 met, no gaps, both verification rows,
    one repository with its rules up to date and R1, R2, R3 and R5 met. over: {key: value} replaces a key (None too)."""
    dv = P91.complete()
    dv.update({"roles": {"construye": [BUILDS], "acepta": [ACCEPTS]},
               "como_se_trabaja": {"seccion": True, "pasos": declared_steps()},
               "plataforma": {"PL1": OK, "PL2": OK}, "huecos": None, "huecos_citas": None,
               "verificacion": {"donde_corre": WHERE, "al_unir": ON_MERGE},
               "repositorios": [REPO], "kit_repositorios": [{"repo": REPO, "reglas": "al día"}],
               "configuracion_repos": {REPO: {"R1": OK, "R2": OK, "R3": OK, "R5": OK}}})
    for k, v in over.items():
        dv[k] = copy.deepcopy(v)
    return dv


def page(dv, problems, see_all=False):
    """The «Desarrollo» tab's HTML (with «Ver todo» of the steps open when see_all), or None with the reason."""
    ver = {"tab": "desarrollo", "pasos": True} if see_all else {"tab": "desarrollo"}
    return P59.html_of("paginaProyecto", [P61.d_with_development(dv), P61.PORTAL_ID, ver], problems)


def card(dv, pid, problems):
    return P59.html_of("tarjetaPieza", [dv, pid], problems)


# ---------- reading the HTML ----------
def element(h, attribute, value=None):
    """The whole HTML of the first element of h that carries attribute (with that value, as the page escapes it, if
    given), and where it starts; ('', -1) without one."""
    v = "" if value is None else r"\s*=\s*([\"'])" + re.escape(html.escape(value)) + r"\2"
    m = re.search(r"<([a-zA-Z][\w-]*)\b[^>]*\s" + re.escape(attribute) + v + r"(?=[\s>/=])[^>]*>", h)
    if not m:
        return "", -1
    tag, depth = m.group(1).lower(), 0
    for t in re.finditer(r"<(/?)([a-zA-Z][\w-]*)\b[^>]*?(/?)>", h[m.start():]):
        if t.group(2).lower() != tag or t.group(3):
            continue
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return h[m.start():m.start() + t.end()], m.start()
    return h[m.start():], m.start()


def opening(el):
    m = re.match(r"<[^>]*>", el or "")
    return m.group(0) if m else ""


def warned(el):
    """The element's own tag carries data-aviso (not one of its children)."""
    return bool(re.search(r"\sdata-aviso\b", opening(el)))


def text(el):
    return P59.text_of(el)


def area(h, problems):
    """The HTML of «Cómo se trabaja»: from the <section> that holds its <h3> to the next <h3> of the tab; None with the
    reason."""
    hs = [x for x in P59.headings(h) if x[0] == TITLE]
    if len(hs) != 1:
        problems.append(f"the «Desarrollo» tab has {len(hs)} <h3> «{TITLE}» (it must have one): "
                        f"{[t for t, _, _ in P59.headings(h)]}")
        return None
    start = h.rfind("<section", 0, hs[0][1])
    after = [s for _, s, _ in P59.headings(h) if s > hs[0][1]]
    end = after[0] if after else len(h)
    return h[start if start >= 0 else hs[0][1]:end]


def steps_order(a):
    return re.findall(r"\sdata-paso\s*=\s*[\"'](\d+)[\"']", a)


def step(a, n, problems, what=""):
    el, at = element(a, "data-paso", str(n))
    if at < 0:
        problems.append(f"{what}«{TITLE}» has no element data-paso=\"{n}\"")
        return None
    return el


def col(st, name):
    el, at = element(st or "", "data-col", name)
    return text(el) if at >= 0 else None


def steps_end(a):
    """Where the last step's element ends in a (-1 without steps)."""
    ends = []
    for n in set(steps_order(a)):
        el, at = element(a, "data-paso", n)
        if at >= 0:
            ends.append(at + len(el))
    return max(ends) if ends else -1


def has_date(h, iso):
    """The date is there as written (also as datetime="…") or as the page writes dates («28 nov 2026», «28 nov»)."""
    y, m, d = iso.split("-")
    months = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
    return iso in h or bool(re.search(rf"(?<!\d){int(d)} {months[int(m) - 1]}(?![a-z])", text(h)))


# ---------- the readers (context_core.dev_view, imported inside the test) ----------
def read(name, args, problems, what=None):
    """dev_view.<name>(*args), or None with the reason (no function, or what it raised)."""
    f = V.reader(name, problems)
    if f is None:
        return None
    return V.call(f, list(args), problems, what or f"{name}(…)")


def fill_rows(t, section, values):
    """The template's text with, in the table of «## section», the cells of the rows whose first cell is a key of values
    replaced: values {first cell: {column index: text}}."""
    lines, inside = t.split("\n"), False
    for i, l in enumerate(lines):
        if l.startswith("## "):
            inside = l == "## " + section
            continue
        if inside and l.startswith("|"):
            c = cells(l)
            if c and c[0] in values:
                for k, v in values[c[0]].items():
                    while len(c) <= k:
                        c.append("")
                    c[k] = v
                lines[i] = "| " + " | ".join(c) + " |"
    return "\n".join(lines)


def without_section(t, section):
    """The text without «## section» (up to the next «## »)."""
    out, skip = [], False
    for l in t.split("\n"):
        if l.startswith("## "):
            skip = l == "## " + section
        if not skip:
            out.append(l)
    return "\n".join(out)


_ENTRY = None


def follow_up_entry():
    """The seguimiento.md follow_up.py saves with P109's scenario-11 data: its table with «Verificación» (P01 and P02
    «no se pudo verificar · H1», P04 «… · H2», P07 «… · el entorno de prueba no arrancó») and its block «**Huecos
    aceptados:**» (H1 cited by 2, H2 by 1, H3 by 1)."""
    global _ENTRY
    if _ENTRY is None:
        import P108_the_cited_gap_is_checked as C   # the configuration with «Huecos aceptados»
        import P109_count_of_each_gap as G9   # the gaps and the pull requests that cite them
        import P109_verification_of_each_piece as B   # how follow_up.py is run
        rc, out, _, t = B.run(G9.PULLS, config=C.configuration(G9.gaps()))
        if t is None:
            raise flow.Montaje(f"follow_up.py --save with P109's data left no seguimiento.md (exit {rc}): {out[-300:]}")
        _ENTRY = t
    return _ENTRY


# ---------- scenario 1 ----------
def in_its_place(what, h, problems):
    hs = P59.headings(h)
    titles = [t for t, _, _ in hs]
    if OLD_TITLE in titles:
        problems.append(f"{what}: «{OLD_TITLE}» still comes out as a section (<h3>)")
    if titles.count(TITLE) != 1:
        problems.append(f"{what}: the tab has {titles.count(TITLE)} <h3> «{TITLE}» (it must have one): {titles}")
        return
    at = [s for t, s, _ in hs if t == TITLE][0]
    how = [s for t, s, _ in hs if t == HOW]
    if not how:
        problems.append(f"{what}: the tab has no <h3> «{HOW}» to compare with: {titles}")
    elif how[0] > at:
        problems.append(f"{what}: «{TITLE}» comes before «{HOW}»: {titles}")
    base = h.find(BASE_LABEL)
    if base < 0:
        problems.append(f"{what}: the tab does not say «{BASE_LABEL}»")
    elif base < at:
        problems.append(f"{what}: «{TITLE}» comes after «{BASE_LABEL}»")
    later = [t for t, s, _ in hs if s < at and t in BASE + ["Alcance", "Diseño", "Prototipos", "Diseño técnico", "Plan",
                                                              "Escenarios de prueba"]]
    if later:
        problems.append(f"{what}: «{TITLE}» comes after {later} of «{BASE_LABEL}»")
    sec = h[h.rfind("<section", 0, at):at] if h.rfind("<section", 0, at) >= 0 else ""
    if not re.search(r"<section\b[^>]*\bclass\s*=\s*[\"'][^\"']*\bpasos\b", sec):
        problems.append(f"{what}: the <h3> «{TITLE}» is not inside a <section class=\"pasos\">")


def scenarios(inf):
    problems = []
    for what, dv in (("all declared", dv_with()),
                     ("the section empty in the configuration", dv_with(como_se_trabaja={"seccion": False, "pasos": {}}))):
        h = page(dv, problems)
        if h is not None:
            in_its_place(what, h, problems)
    inf.escenario("«Cómo se trabaja» en su sitio (esencial)", problems)


if __name__ == "__main__":   # the other P110_* import what they share from here
    flow.principal("P110", scenarios)
