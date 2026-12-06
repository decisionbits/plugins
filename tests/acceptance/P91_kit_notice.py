#!/usr/bin/env python3
"""P91 · The notice lists what is missing (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

8. (esencial) The notice lists what is missing. Given a development project with no architecture and a follow-up of
   20 days, when the «Desarrollo» tab opens, then a notice at the top reads «Kit incompleto» with one line per gap,
   each with the sentence to ask Claude for it.

Through the pure functions of the «paginas» block of view.html, run with node as P59 does (decided in the scenarios'
brief): paginaProyecto(D, "ventas--portal", {tab: "desarrollo"}) over P59's «D» with P61's development project, its
development data (dv) complete but without architecture (nor its drawings) and with the follow-up 20 days before D.hoy.
Before the <h3> «Qué es» there is one element data-kit-incompleto that says «Kit incompleto», with one <li> per gap,
in the order and with the sentence the new pure function kitIncompleto(p, dv, hoy) gives: the architecture («genera la
arquitectura de Portal») and the follow-up («haz el seguimiento de Portal»), each <li> with its «falta» and its «frase».
«One line per gap» is read as one <li> per gap inside that element.

This file also keeps what P91's tests share (the complete kit, how each gap is switched on, how kitIncompleto is run and
how the notice is read): the other P91_* import it. How the notice looks is left to the verification on screen.
Usage, from the repository root: python3 -I tests/acceptance/P91_kit_notice.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the «paginas» block is run and how the HTML is read)
import P61_page_top_to_bottom as P61  # noqa: E402  (the «D» with a development project, its dv by hand)
import datetime, json, re  # noqa: E402

TODAY = P59.TODAY                      # D.hoy of P59's «D»: 2026-12-03
ID = P61.PORTAL_ID
NAME = "Portal"                        # p.nombre of the development project
TITLE = "Kit incompleto"
CONFIGURATION = "ventas/portal/entregables/configuracion.md"
DRAWINGS = [{"nombre": "Modelo de datos", "ruta": P61.DATA_PAGE}, {"nombre": "Arquitectura", "ruta": P61.ARCH_PAGE}]
DESIGN_DATE = "2026-11-15"             # fuentes.diseno.actualizado in P61's dev_by_hand()

# the gaps, in the order the notice gives them, with the sentence to ask Claude for each
ORDER = ["diseno", "prototipos", "arquitectura", "modelo", "dibujo_arquitectura", "plan", "configuracion",
         "seguimiento", "arquitectura_vieja"]
SENTENCE = {"diseno": f"prepara el diseño de {NAME}", "prototipos": f"haz los prototipos de {NAME}",
            "arquitectura": f"genera la arquitectura de {NAME}", "modelo": f"genera la arquitectura de {NAME}",
            "dibujo_arquitectura": f"genera la arquitectura de {NAME}", "plan": f"haz el plan de {NAME}",
            "configuracion": f"prepara la configuración de {NAME}", "seguimiento": f"haz el seguimiento de {NAME}",
            "arquitectura_vieja": f"genera la arquitectura de {NAME}"}
ALL_SENTENCES = sorted(set(SENTENCE.values()))


def days_before(n):
    return (datetime.date.fromisoformat(TODAY) - datetime.timedelta(days=n)).isoformat()


def complete():
    """The development data of ventas--portal with nothing missing: design, prototypes, architecture newer than the
    design, its two drawings, plan, configuration and a follow-up of two days ago."""
    dv = P61.dev_by_hand()
    dv["fuentes"]["arquitectura"] = {"ruta": P61.ARCHITECTURE, "actualizado": "2026-11-16"}
    dv["fuentes"]["configuracion"] = {"ruta": CONFIGURATION}
    dv["fuentes"]["seguimiento"]["fecha"] = days_before(2)
    dv["dibujos"] = [dict(x) for x in DRAWINGS]
    return dv


def with_gaps(*gaps, follow_up_days=None):
    """complete() with those gaps switched on; follow_up_days: the follow-up that many days before D.hoy (one of more
    than 7 is the gap «seguimiento»; «seguimiento» alone takes the follow-up away)."""
    dv = complete()
    f = dv["fuentes"]
    for g in gaps:
        if g == "diseno":
            f["diseno"], dv["diseno"] = None, None
        elif g == "prototipos":
            dv["prototipos"] = []
        elif g == "arquitectura":
            f["arquitectura"], dv["dibujos"] = None, []
        elif g == "modelo":
            dv["dibujos"] = [x for x in dv["dibujos"] if x["nombre"] != "Modelo de datos"]
        elif g == "dibujo_arquitectura":
            dv["dibujos"] = [x for x in dv["dibujos"] if x["nombre"] != "Arquitectura"]
        elif g == "plan":
            f["plan"] = None
        elif g == "configuracion":
            f["configuracion"] = None
        elif g == "seguimiento":
            f["seguimiento"] = None
        elif g == "arquitectura_vieja":
            f["arquitectura"]["actualizado"] = "2026-11-14"   # the design is of 2026-11-15
        else:
            raise flow.Montaje(f"unknown gap {g}")
    if follow_up_days is not None:
        f["seguimiento"] = {"ruta": P61.P05.SEGUIMIENTO, "fecha": days_before(follow_up_days)}
    return dv


def project(D):
    return next(p for p in D["proyectos"] if p["id"] == ID)


def kit(dv, problems, hoy=TODAY):
    """kitIncompleto(p, dv, hoy) for ventas--portal: a list of {falta, frase}, or None with the reason in problems."""
    D = P61.d_with_development(dv)
    before = len(problems)
    r = P59.run_js("kitIncompleto", [project(D), dv, hoy], problems)
    if len(problems) > before:
        return None
    if not isinstance(r, list) or any(not isinstance(x, dict) or not isinstance(x.get("frase"), str)
                                      or not isinstance(x.get("falta"), str) or not x.get("falta").strip() for x in r):
        problems.append(f"kitIncompleto(...) returned {json.dumps(r, ensure_ascii=False)[:200]}, not a list of "
                        "{falta, frase} with both written")
        return None
    return r


def element(h, attribute):
    """The whole HTML (with its tag) of the first element of h that carries attribute, and where it starts; ('', -1)."""
    m = re.search(r"<([a-zA-Z][\w-]*)\b[^>]*\b" + re.escape(attribute) + r"\b[^>]*>", h)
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


def notice(h):
    """(the notice's HTML, where it starts, its <li> texts) in a page; ('', -1, []) without it."""
    n, at = element(h, "data-kit-incompleto")
    return n, at, P61.lis(n)


def development_tab(dv, problems):
    return P59.html_of("paginaProyecto", [P61.d_with_development(dv), ID, P61.DEV_TAB], problems)


def project_tab(dv, problems):
    return P59.html_of("paginaProyecto", [P61.d_with_development(dv), ID, {}], problems)


def notice_problems(what, h, expected, problems):
    """That the tab h has the notice before «Qué es», with «Kit incompleto» and one <li> per item of expected (the list
    kitIncompleto gives), each with its falta and its frase."""
    n, at, items = notice(h)
    if at < 0:
        problems.append(f"{what}: there is no element data-kit-incompleto")
        return
    if TITLE not in P59.text_of(n):
        problems.append(f"{what}: the notice does not say «{TITLE}»")
    heads = [s for t, s, _ in P59.headings(h) if t == "Qué es"]
    if not heads:
        problems.append(f"{what}: the tab has no <h3> «Qué es»")
    elif at > heads[0]:
        problems.append(f"{what}: the notice comes after «Qué es», not at the top")
    if len(items) != len(expected):
        problems.append(f"{what}: the notice has {len(items)} <li>, not one per gap ({len(expected)}): {items}")
        return
    for i, (li, g) in enumerate(zip(items, expected)):
        for k in ("frase", "falta"):
            if P59.clean(g[k]) not in li:
                problems.append(f"{what}: line {i + 1} of the notice does not say its {k} «{g[k]}»: «{li[:160]}»")


def scenarios(inf):
    problems = []
    dv = with_gaps("arquitectura", follow_up_days=20)
    k = kit(dv, problems)
    if k is not None:
        got = [x["frase"] for x in k]
        want = [SENTENCE["arquitectura"], SENTENCE["seguimiento"]]
        if got != want:
            problems.append(f"kitIncompleto without architecture and with a follow-up of 20 days gives the sentences "
                            f"{got}, not {want}")
    h = development_tab(dv, problems)
    if h is not None and k is not None:
        notice_problems("the «Desarrollo» tab without architecture and with a follow-up of 20 days", h, k, problems)
    elif h is not None and notice(h)[1] < 0:
        problems.append("the «Desarrollo» tab without architecture and with a follow-up of 20 days has no element "
                        "data-kit-incompleto")
    inf.escenario("The notice lists what is missing (esencial)", problems)


if __name__ == "__main__":   # the other P91_* import what they share from here
    flow.principal("P91", scenarios)
