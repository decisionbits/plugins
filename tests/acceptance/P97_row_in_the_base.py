#!/usr/bin/env python3
"""P97 · The row in «Base del desarrollo» (esencial) (scenarios of P97, «The approved scenarios on the board», approved
by Juanjo Jiménez-Alfaro on 2026-12-07, «Sí, los 12»).

8. (esencial) The row in «Base del desarrollo». Given the newest entry has the block, when the «Desarrollo» tab opens,
   then a section «Escenarios de prueba», between «Protecciones del repositorio» and «Plan», shows per repository «349
   escenarios aprobados en 56 piezas · 40 esenciales», the date of that follow-up, a link «Ver el resumen ↗» to the file
   on GitHub, and two sentences: «Todas las pruebas corren solas en cada cambio que se propone.» and «Las esenciales se
   vuelven a comprobar, aparte, en la verificación de cada fase posterior.»

From the three places the counts go through (decided in the scenarios' brief):
- the reader, pure Python: context_core.dev_view.follow_up_scenarios(text), imported inside the test as P92's tests
  import follow_up_versions, over a follow-up written here as follow_up.py writes it (the five columns, the rules' block
  and «**Escenarios aprobados:**» with `muestra/portal` — 349 escenarios en 56 piezas, 40 esenciales ·
  tests/acceptance/SUMMARY.md and `muestra/api` — 12 escenarios en 3 piezas, 2 esenciales · tests/aceptacion/RESUMEN.md)
  gives {"repos": [{"repo", "ruta", "escenarios", "piezas", "esenciales"} for each, in order], "piezas": {…}}; the
  numbers are compared as text, so 349 and "349" both count;
- the generator (build_view.py) over P61's sample root with that follow-up: desarrollo/ventas--portal.json carries the
  same under «escenarios»;
- the page, run with node as P93 runs it: paginaProyecto(D, "ventas--portal", {tab: "desarrollo"}) over P91's complete
  kit with «escenarios» written by hand (the follow-up of 2026-12-01). The tab has one <h3> «Escenarios de prueba», after
  the <h3> «Protecciones del repositorio» and before the <h3> «Plan»; its section (up to the next <h3>) has «349
  escenarios aprobados en 56 piezas · 40 esenciales» before «12 escenarios aprobados en 3 piezas · 2 esenciales», two
  links whose text has «Ver el resumen ↗», with href https://github.com/muestra/portal/blob/HEAD/tests/acceptance/
  SUMMARY.md and https://github.com/muestra/api/blob/HEAD/tests/aceptacion/RESUMEN.md, the follow-up's date (as
  `datetime="2026-12-01"`, «2026-12-01», or as the page writes dates, «1 dic 2026» or «1 dic»), and the two sentences.

Changed in 2.3.0 (P110, scenario 8, approved by Juanjo Jiménez-Alfaro on 2026-12-08 with the table of changes to
P97, «P97 · 8»): before, the section sat between «Protecciones del repositorio» and «Plan»; after, it is «4 · Escenarios
de prueba», right after «3 · Plan», and «Protecciones del repositorio» is no longer a section of the base. The heading is
read with its step's number or without it (P59.unnumbered); the rest is checked as before.

This file also keeps what P97's board-side tests share (the follow-up with the block, what the board receives, the
section, its links): the other P97_* import it. How the section looks and where it sits is left to the verification on
screen.
Usage, from the repository root: python3 -I tests/acceptance/P97_row_in_the_base.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402  (the sample root's paths)
import P59_home_without_tabs as P59  # noqa: E402  (how the «paginas» block is run and the HTML read)
import P61_page_top_to_bottom as P61  # noqa: E402  (the generator over the sample root)
import P91_kit_notice as P91  # noqa: E402  (the complete kit, the «Desarrollo» tab)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)
import copy, html, json, re  # noqa: E402

TITLE = "Escenarios de prueba"
BEFORE = "Plan"   # 2.3.0 (P110): before, between «Protecciones del repositorio» and «Plan»
SENTENCES = ("Todas las pruebas corren solas en cada cambio que se propone.",
             "Las esenciales se vuelven a comprobar, aparte, en la verificación de cada fase posterior.")
LINK_TEXT = "Ver el resumen ↗"
FOLLOW = ("haz el seguimiento de Portal", "haz el seguimiento de ventas/portal")
BLOCK = "**Escenarios aprobados:**"
DATE = P91.days_before(2)   # the follow-up's date in P91's complete kit

PORTAL = {"repo": "muestra/portal", "ruta": "tests/acceptance/SUMMARY.md", "escenarios": 349, "piezas": 56, "esenciales": 40}
API = {"repo": "muestra/api", "ruta": "tests/aceptacion/RESUMEN.md", "escenarios": 12, "piezas": 3, "esenciales": 2}


def counts_text(r):
    return f"{r['escenarios']} escenarios aprobados en {r['piezas']} piezas · {r['esenciales']} esenciales"


def href(r):
    return f"https://github.com/{r['repo']}/blob/HEAD/{r['ruta']}"


def block_line(r):
    if r.get("sin_forma"):
        return f"- `{r['repo']}` — resumen sin la forma del kit, sin contar · {r['ruta']}"
    if r.get("sin"):
        return f"- `{r['repo']}` — sin escenarios aprobados"
    return f"- `{r['repo']}` — {r['escenarios']} escenarios en {r['piezas']} piezas, {r['esenciales']} esenciales · {r['ruta']}"


# ---------- a follow-up as follow_up.py writes it with the block ----------
def entry(rows, repos=None, date=V.FOLLOW_UP_DATE, older=""):
    """A seguimiento.md with one entry (and «older» after it); rows: [(piece cell, state, pull request, version, count)];
    repos: the block's repositories (PORTAL-shaped dicts, or {"repo", "sin": True}); None: no block and four columns."""
    five = repos is not None
    head = ("| Pieza | Estado | Pull request | Versión | Escenarios |\n|---|---|---|---|---|\n" if five
            else "| Pieza | Estado | Pull request | Versión |\n|---|---|---|---|\n")
    body = "".join("| " + " | ".join(r if five else r[:4]) + " |\n" for r in rows)
    rules = "**Las reglas de cada repositorio:**\n- `muestra/portal` — reglas: al día\n\n"
    blk = (BLOCK + "\n" + "".join(block_line(r) + "\n" for r in repos) + "\n") if five else ""
    return (f"---\nestado: vigente\nactualizado: {date}\n---\n\n# Seguimiento\n\n## {date}\n"
            f"Pidió: Ana Pérez · desde: 2026-11-10\n\n{head}{body}\n{rules}{blk}**Publicado por quien no acepta:**\n- nada\n\n"
            "**Unido fuera del plan:**\n- nada\n" + older)


ROWS = [("P01 · Lista de productos", "entregada", "muestra/portal#12", "2.2.0", "14"),
        ("P02 · Precios", "en curso", "muestra/portal#13", "—", "—"),
        ("P03 · Pedido en línea", "pendiente", "—", "—", "3")]


# ---------- the reader and the generator ----------
def norm_repo(r):
    """A repository of follow_up_scenarios as text, to compare 349 and "349" alike; None if it is not a dict."""
    if not isinstance(r, dict):
        return None
    if r.get("sin_forma"):
        return {"repo": r.get("repo"), "ruta": r.get("ruta"), "sin_forma": True}
    if r.get("sin"):
        return {"repo": r.get("repo"), "sin": True}
    return {k: (str(r.get(k)) if r.get(k) is not None else None) for k in ("repo", "ruta", "escenarios", "piezas", "esenciales")}


def norm_expected(r):
    if r.get("sin_forma"):
        return {"repo": r["repo"], "ruta": r["ruta"], "sin_forma": True}
    return {"repo": r["repo"], "sin": True} if r.get("sin") else {k: str(r[k]) for k in ("repo", "ruta", "escenarios", "piezas", "esenciales")}


def scenarios_of(text, problems, what):
    """follow_up_scenarios(text), or the marker False with the reason when the function is missing or raises."""
    f = V.reader("follow_up_scenarios", problems)
    if f is None:
        return False
    before = len(problems)
    got = V.call(f, [text], problems, f"follow_up_scenarios({what})")
    return False if len(problems) > before else got


def repos_problems(what, got, expected, problems):
    """That a follow_up_scenarios-shaped value has these repositories, in order."""
    if not isinstance(got, dict) or not isinstance(got.get("repos"), list):
        problems.append(f"{what} is {json.dumps(got, ensure_ascii=False, default=str)[:200]}, not a dict with «repos»")
        return
    have = [norm_repo(r) for r in got["repos"]]
    want = [norm_expected(r) for r in expected]
    if have != want:
        problems.append(f"{what} gives the repositories {json.dumps(have, ensure_ascii=False)[:300]}, not {json.dumps(want, ensure_ascii=False)[:300]}")


def generated(text, problems, changes=()):
    """desarrollo/ventas--portal.json of the generator over P61's sample root with that follow-up, or None."""
    r = P61.root(changes=changes, files={P05.SEGUIMIENTO: text})
    return P61.development_data(*P61.generate_in(r), problems)


# ---------- the page ----------
def dv_with(repos=None, key=True, follow_up=True):
    """P91's complete kit with «escenarios» as follow_up_scenarios gives it ({"repos": repos, "piezas": {}}); repos None:
    «escenarios» None; key False: without the key; follow_up False: no follow-up at all."""
    dv = P91.complete()
    dv["repositorios"] = ["muestra/portal", "muestra/api"]
    if key:
        dv["escenarios"] = None if repos is None else {"repos": copy.deepcopy(repos), "piezas": {}}
    if not follow_up:
        dv["fuentes"]["seguimiento"] = None
    return dv


def section(dv, problems):
    """(the «Desarrollo» tab, its section «Escenarios de prueba»), or (h, None) / (None, None) with the reason."""
    h = P91.development_tab(dv, problems)
    if h is None:
        return None, None
    hs = [P59.unnumbered(t) for t, _, _ in P59.headings(h)]
    if hs.count(TITLE) != 1:
        problems.append(f"the «Desarrollo» tab has {hs.count(TITLE)} <h3> «{TITLE}» (it must have one): {hs}")
        return h, None
    if BEFORE not in hs or hs.index(TITLE) != hs.index(BEFORE) + 1:
        problems.append(f"«{TITLE}» is not right after «{BEFORE}»: {hs}")
    return h, P59.section(h, TITLE)


def links(sec):
    """[(href, text)] of the <a> of the section, the href unescaped."""
    out = []
    for m in re.finditer(r"<a\b([^>]*)>(.*?)</a\s*>", sec or "", re.S | re.I):
        h = re.search(r"""\bhref\s*=\s*(["'])(.*?)\1""", m.group(1), re.S)
        out.append((html.unescape(h.group(2)) if h else None, P59.text_of(m.group(2))))
    return out


def summary_links(sec):
    return [(h, t) for h, t in links(sec) if LINK_TEXT in t]


def date_shown(sec, date, problems):
    """That the section gives the follow-up's date: datetime="<date>", the date as written or as the page writes it."""
    forms = [date]
    for f in ("fmtL", "fmtD"):
        x = P59.run_js(f, [date], [])
        if isinstance(x, str) and x:
            forms.append(x)
    t = P59.text_of(sec)
    return re.search(r"""datetime\s*=\s*["']""" + re.escape(date), sec) or any(x in t for x in forms)


def scenarios(inf):
    problems = []
    text = entry(ROWS, [PORTAL, API])
    got = scenarios_of(text, problems, "an entry with the block")
    if got is not False:
        repos_problems("follow_up_scenarios(an entry with the block)", got, [PORTAL, API], problems)
    d = generated(text, problems)
    if d is not None:
        repos_problems("the generator's «escenarios»", d.get("escenarios"), [PORTAL, API], problems)
    h, sec = section(dv_with([PORTAL, API]), problems)
    if sec is not None:
        t = P59.text_of(sec)
        at = [t.find(counts_text(r)) for r in (PORTAL, API)]
        for r, i in zip((PORTAL, API), at):
            if i < 0:
                problems.append(f"«{TITLE}» does not say «{counts_text(r)}»: «{t[:300]}»")
        if all(i >= 0 for i in at) and at != sorted(at):
            problems.append(f"«{TITLE}» does not give the repositories in their order")
        want = [href(PORTAL), href(API)]
        got_links = [x for x, _ in summary_links(sec)]
        if got_links != want:
            problems.append(f"the links «{LINK_TEXT}» of «{TITLE}» go to {got_links}, not {want}")
        if not date_shown(sec, DATE, problems):
            problems.append(f"«{TITLE}» does not give the follow-up's date {DATE}: «{t[:300]}»")
        for s in SENTENCES:
            if s not in t:
                problems.append(f"«{TITLE}» does not say «{s}»")
    inf.escenario("The row in «Base del desarrollo» (esencial)", problems)


if __name__ == "__main__":   # the other P97_* import what they share from here
    flow.principal("P97", scenarios)
