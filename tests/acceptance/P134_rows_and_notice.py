#!/usr/bin/env python3
"""P134 · Etapa, presupuesto y la medida de la auditoría · scenarios 1 and 2: the configuration's rows and the level's
annotation.

Approved by Juanjo Jiménez-Alfaro on 2026-12-16 with decision decisionbits-product/plugin#2026-12-16, in
decisionbits-product/plugin/taller/escenarios-F26.md:

1. (esencial) `templates/configuration.md` has three new rows with their default value:
   - «Etapa»: construcción or producción. In producción, to Prod only from a green main and with a smoke test, and each
     incident leaves an essential test.
   - «Presupuesto de pruebas»: each draft run 4 minutes; from marking ready to green, 10 minutes of waiting; 60
     estimated minutes per merged pull request, not counting main's run of its merge, which is measured apart.
   - «Modo de pruebas»: normal.
2. (esencial) The new control leaves its level in an annotation of the check (`::notice title=Nivel::borrador`, `listo`
   or `main`), which the audit reads through the API, and also in the summary, for people.

How: 1 reads the template's two-column rows («| Etapa | … |») and the paragraph of their section; each one is a set of
terms, case and accents aside. 2 runs the template's job (flow.comprobar) as a draft, ready and on a push to main, and
reads the output's annotation lines and the summary.
Usage, from the repository root: python3 -I tests/acceptance/P134_rows_and_notice.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys, unicodedata

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

TEMPLATE = flow.RAIZ / "plugins" / "decisionbits-local" / "skills" / "development" / "templates" / "configuration.md"
# What P134 appends to the configuration template, as P106 asks (decisionbits-product/plugin#2026-12-08-9: it only grows
# by appending). P62, P106, P110, P111 and P112 take it out once before comparing with their earlier template (2.4.0, P134).
SECTION = (
    '\n'
    '## Pruebas\n'
    'Cuánto pueden costar las pruebas y con qué cautela llega algo a Prod (kit 2.4, decisionbits-product/plugin#2026-12-16). Las tres filas llevan su valor por defecto; el proyecto lo cambia con una decisión. «Etapa» es `construcción` mientras no haya usuarios en Prod, y `producción` desde entonces: en las dos etapas solo se despliega un commit de main en verde, y en producción, además, con una prueba de humo después de desplegar, y cada incidente deja una prueba esencial que lo habría detectado. «Presupuesto de pruebas» es lo que la auditoría de la configuración compara con lo que midió en GitHub Actions: los minutos de cada corrida en borrador, la espera desde que el pull request se marca listo hasta que el control de aceptación está en verde en su último commit, y los minutos estimados de cada pull request unido; la corrida de main de su commit de unión se mide aparte y no cuenta en esos 60. Pasarse no bloquea nada: la auditoría lo avisa y, si se repite, propone qué cambiar. «Modo de pruebas» es `normal`, y cambia solo con una decisión que lo diga.\n'
    '\n'
    '| | |\n'
    '|---|---|\n'
    '| Etapa | construcción |\n'
    '| Presupuesto de pruebas | borrador 4 min por corrida; de listo a verde 10 min; 60 min por pull request unido |\n'
    '| Modo de pruebas | normal |\n'
)


def without(text):
    """The configuration template's text without P134's section at its end, once; as it was if it does not end with it."""
    return text[:-len(SECTION)] if text.endswith(SECTION) else text


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def row(text, name):
    """The cell of the two-column row «| name | … |», or None."""
    for l in text.split("\n"):
        c = [x.strip() for x in l.strip().strip("|").split("|")] if l.strip().startswith("|") else []
        if len(c) == 2 and fold(c[0]) == fold(name):
            return c[1]
    return None


def section_of(text, name):
    """The text of the section (from its «## » heading to the next) that holds the row «| name |»."""
    out, cur = {}, None
    for l in text.split("\n"):
        if l.startswith("## "):
            cur = l
        out.setdefault(cur, []).append(l)
    for k, ls in out.items():
        if any(re.match(r"^\|\s*" + re.escape(name) + r"\s*\|", l) for l in ls):
            return "\n".join(ls)
    return ""


def missing(text, *terms):
    f = fold(text)
    return [t for t in terms if not re.search(t, f)]


def scenarios(inf):
    if not TEMPLATE.is_file():
        raise flow.Montaje(f"the configuration template is not at {TEMPLATE}")
    t = TEMPLATE.read_text(encoding="utf-8")

    # 1 · the three rows
    p = []
    stage = row(t, "Etapa")
    if stage is None:
        p.append("there is no row «Etapa»")
    else:
        if not fold(stage).startswith("construccion"):
            p.append(f"«Etapa» is «{stage}», not «construcción» by default")
        sec = section_of(t, "Etapa")
        p += [f"«Etapa»'s section does not say «{x}»" for x in
              missing(sec, r"produccion", r"main en verde|main esta en verde|corrida de main en verde",
                      r"prueba de humo", r"incidente", r"prueba esencial")]
    budget = row(t, "Presupuesto de pruebas")
    if budget is None:
        p.append("there is no row «Presupuesto de pruebas»")
    else:
        p += [f"«Presupuesto de pruebas» («{budget}») does not say «{x}»" for x in
              missing(budget, r"borrador\D{0,40}\b4\b", r"listo a verde\D{0,40}\b10\b|\b10\b\D{0,40}listo a verde",
                      r"\b60\b\D{0,40}pull request unido")]
        p += [f"«Presupuesto de pruebas»'s section does not say «{x}»" for x in
              missing(section_of(t, "Presupuesto de pruebas"), r"corrida de main", r"aparte")]
    if not t.endswith(SECTION):
        p.append("the template does not end with P134's section «## Pruebas» as written here (the template only grows by "
                 "appending, P106)")
    mode = row(t, "Modo de pruebas")
    if mode is None:
        p.append("there is no row «Modo de pruebas»")
    elif fold(mode) != "normal":
        p.append(f"«Modo de pruebas» is «{mode}», not «normal»")
    inf.escenario("1 · The configuration has the rows «Etapa», «Presupuesto de pruebas» and «Modo de pruebas» (esencial)", p)

    # 2 · the level in an annotation and in the summary
    p = []
    acc, active = flow.plantilla_activas()
    base = {active: "P01\n", f"{acc}/P01_alta.py": flow.sembrada("P01_alta", "pasa"), f"{acc}/conftest.py": "\n"}
    for what, kw, level in (("a draft", {"borrador": True}, "borrador"), ("ready", {"borrador": False}, "listo"),
                            ("a push to main", {"evento": "push"}, "main")):
        extra, _ = flow.marcas()
        rc, out = flow.comprobar(base, {"src/app.py": "x = 1\n"}, "" if level == "main" else "P01 · Algo", extra, **kw)
        notes = [l.strip() for l in out.splitlines() if l.strip().startswith("::notice title=Nivel::")]
        if notes != [f"::notice title=Nivel::{level}"]:
            p.append(f"{what}: the level's annotations are {notes}, not one «::notice title=Nivel::{level}»")
        if f"Nivel: {level}" not in flow.resumen(out):
            p.append(f"{what}: the summary does not say «Nivel: {level}»")
    inf.escenario("2 · The control leaves its level in an annotation and in the summary (esencial)", p)


if __name__ == "__main__":
    flow.principal("P134", scenarios)
