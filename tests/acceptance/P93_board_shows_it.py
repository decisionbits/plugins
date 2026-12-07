#!/usr/bin/env python3
"""P93 · The board shows it (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

17. (esencial) The board shows it. Given the newest entry has that block, when the «Desarrollo» tab opens, then a section
    «Repositorios» shows each repository with its three values, the date of that follow-up beside the heading, and a
    repository «sin kit» or «anterior al camino ligero» marked as a warning.

From the three places the kit goes through (decided in the scenarios' brief):
- the reader, pure Python: context_core.dev_view.follow_up_kit(text) over a follow-up whose newest entry has the block
  «**El kit en cada repositorio:**» with three lines (`muestra/portal` with its three values and «sí», `muestra/api`
  «sin kit», `muestra/vieja` «anterior al camino ligero») and the line on the required check gives a list of three
  {"repo", "revision", "pruebas", "camino_ligero", "aviso"} in that order: the first with its review, its tests, «sí»
  and no warning (an empty or false «aviso»); the second with a warning and «sin kit» in «aviso» or «camino_ligero»;
  the third with «anterior al camino ligero» in «camino_ligero» and a warning;
- the board's generator over P61's sample root with that follow-up: desarrollo/ventas--portal.json carries the same
  three repositories, in order, in «kit_repositorios», and the entry's date in fuentes.seguimiento.fecha;
- the page, run with node as P59 does: paginaProyecto(D, "ventas--portal", {tab: "desarrollo"}) over P91's complete kit
  with «kit_repositorios» written by hand (the shape above; «aviso» is the warning's text, "" when there is none). The
  tab has one <h3> «Repositorios»; its section (up to the next <h3>) has the follow-up's date (fuentes.seguimiento.fecha,
  as written, e.g. in a <time datetime>, as «Plan» does) before the first repository; one element data-repo="<owner/
  repo>" per repository, in order, with its three values in its text; and the attribute data-aviso on the element of
  the «sin kit» repository and on that of the «anterior al camino ligero» one (on the element or on one inside it), not
  on that of the «sí» one.

This file also keeps what P93's board-side tests share (the block written by hand, the dv with it, how the section and
each repository's element are read): the other P93_* import it. How the section looks, where it sits and the warning's
colour are left to the verification on screen: SUMMARY.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P93_board_shows_it.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402  (the sample root's paths)
import P59_home_without_tabs as P59  # noqa: E402  (how the «paginas» block is run and how the HTML is read)
import P61_page_top_to_bottom as P61  # noqa: E402  (the sample root in a folder and the generator over it)
import P91_kit_notice as P91  # noqa: E402  (the complete kit, the «Desarrollo» tab, kitIncompleto)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test, a follow-up entry)
import copy, html, json, re  # noqa: E402

TITLE = "Repositorios"
BLOCK = "**El kit en cada repositorio:**"
CHECK_LINE = ("Si la regla de `main` exige «pruebas de aceptación» no se lee: hace falta acceso de administración al "
              "repositorio.")
# what the board receives, written by hand: «aviso» is the warning's text, "" when there is none
KIT = [{"repo": "muestra/portal", "revision": "Con la skill review, a la medida del riesgo",
        "pruebas": "pytest con Python 3.9", "camino_ligero": "sí", "aviso": ""},
       {"repo": "muestra/api", "revision": "", "pruebas": "", "camino_ligero": "", "aviso": "sin kit"},
       {"repo": "muestra/vieja", "revision": "Un revisor por pieza", "pruebas": "make test",
        "camino_ligero": "anterior al camino ligero", "aviso": "anterior al camino ligero"}]
BLOCK_LINES = ["- `muestra/portal` — revisión: Con la skill review, a la medida del riesgo; pruebas: pytest con Python 3.9; "
               "camino ligero: sí",
               "- `muestra/api` — sin kit",
               "- `muestra/vieja` — revisión: Un revisor por pieza; pruebas: make test; camino ligero: anterior al camino ligero",
               CHECK_LINE]
ROWS = [("P01 · Lista de productos", "entregada", "muestra/portal#12", "2.2.0"),
        ("P02 · Precios", "en curso", "muestra/portal#13", "—")]


def follow_up_with_block(lines=None):
    """A seguimiento.md whose newest entry has the pieces' table and, after it, the kit's block."""
    t = V.entry_with_versions(ROWS)
    b = BLOCK + "\n" + "\n".join(BLOCK_LINES if lines is None else lines) + "\n\n"
    return t.replace("**Publicado por quien no acepta:**", b + "**Publicado por quien no acepta:**", 1)


def dv_with_kit(kit=KIT, key=True):
    """P91's complete kit with «kit_repositorios» (None, or a list); key False: without the key."""
    dv = P91.complete()
    if key:
        dv["kit_repositorios"] = copy.deepcopy(kit)
    return dv


def section(dv, problems):
    """(the «Desarrollo» tab, its section «Repositorios»), or (None, None) with the reason."""
    h = P91.development_tab(dv, problems)
    if h is None:
        return None, None
    n = [t for t, _, _ in P59.headings(h)].count(TITLE)
    if n != 1:
        problems.append(f"the «Desarrollo» tab has {n} <h3> «{TITLE}» (it must have one)")
        return h, None
    return h, P59.section(h, TITLE)


def element(h, attribute, value):
    """The whole HTML of the first element of h whose attribute is value (as the page escapes it), and where it
    starts; ('', -1) without one."""
    m = re.search(r"<([a-zA-Z][\w-]*)\b[^>]*\b" + re.escape(attribute) + r"\s*=\s*([\"'])" + re.escape(html.escape(value))
                  + r"\2[^>]*>", h)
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


def warned(el):
    return bool(re.search(r"\bdata-aviso\b", el))


def board_problems(sec, kit, date, problems):
    """That the section shows each repository of kit, in order, with its three values, the date before them, and the
    warning only where there is one."""
    starts = []
    for k in kit:
        el, at = element(sec, "data-repo", k["repo"])
        if at < 0:
            problems.append(f"«{TITLE}» has no element data-repo=\"{k['repo']}\"")
            continue
        starts.append(at)
        t = P59.text_of(el)
        for name in ("revision", "pruebas", "camino_ligero"):
            if k[name] and P59.clean(k[name]) not in t:
                problems.append(f"the repository {k['repo']} does not show its «{name}» «{k[name]}»: «{t[:200]}»")
        if not k["revision"] and k["aviso"] and k["aviso"] not in t:
            problems.append(f"the repository {k['repo']} does not say «{k['aviso']}»: «{t[:200]}»")
        if bool(k["aviso"]) != warned(el):
            problems.append(f"the repository {k['repo']} ({k['aviso'] or k['camino_ligero']}) "
                            + ("is not marked with data-aviso" if k["aviso"] else "is marked with data-aviso"))
    if starts != sorted(starts):
        problems.append(f"«{TITLE}» does not list the repositories in their order {[k['repo'] for k in kit]}")
    first = min(starts) if starts else len(sec)
    d = sec.find(date)
    if d < 0 or d > first:
        problems.append(f"«{TITLE}» does not have the follow-up's date ({date}) beside its heading, before the repositories")


def scenarios(inf):
    problems = []
    text = follow_up_with_block()
    # the reader
    f = V.reader("follow_up_kit", problems)
    if f is not None:
        got = V.call(f, [text], problems, "follow_up_kit(an entry with the block)")
        if got is not None:
            if not isinstance(got, list) or len(got) != 3 or any(not isinstance(x, dict) for x in got):
                problems.append(f"follow_up_kit(an entry with three lines) gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, "
                                "not a list of three objects")
            else:
                a, b, c = got
                if [x.get("repo") for x in got] != [k["repo"] for k in KIT]:
                    problems.append(f"follow_up_kit gives the repositories {[x.get('repo') for x in got]}, not {[k['repo'] for k in KIT]}")
                for name in ("revision", "pruebas", "camino_ligero"):
                    if str(a.get(name) or "").rstrip(".") != KIT[0][name]:
                        problems.append(f"follow_up_kit gives muestra/portal «{name}» {json.dumps(a.get(name), ensure_ascii=False)}, not «{KIT[0][name]}»")
                if a.get("aviso"):
                    problems.append(f"follow_up_kit gives muestra/portal («sí») the warning {json.dumps(a.get('aviso'), ensure_ascii=False)}")
                if not b.get("aviso") or "sin kit" not in f"{b.get('aviso')} {b.get('camino_ligero')}":
                    problems.append(f"follow_up_kit does not give muestra/api a warning that says «sin kit»: {json.dumps(b, ensure_ascii=False)}")
                if c.get("camino_ligero") != "anterior al camino ligero" or not c.get("aviso"):
                    problems.append(f"follow_up_kit does not give muestra/vieja «anterior al camino ligero» with a warning: {json.dumps(c, ensure_ascii=False)}")
    # the generator
    r = P61.root(files={P05.SEGUIMIENTO: text})
    d = P61.development_data(*P61.generate_in(r), problems)
    if d is not None:
        k = d.get("kit_repositorios")
        if not isinstance(k, list) or [x.get("repo") for x in k if isinstance(x, dict)] != [x["repo"] for x in KIT]:
            problems.append(f"the generator's kit_repositorios is {json.dumps(k, ensure_ascii=False)[:200]}, not the three repositories in order")
        if P05.saca(d, "fuentes", "seguimiento", "fecha") != V.FOLLOW_UP_DATE:
            problems.append(f"the generator's fuentes.seguimiento.fecha is not the entry's date {V.FOLLOW_UP_DATE}")
    # the page
    dv = dv_with_kit()
    h, sec = section(dv, problems)
    if sec is not None:
        board_problems(sec, KIT, dv["fuentes"]["seguimiento"]["fecha"], problems)
    inf.escenario("The board shows it (esencial)", problems)


if __name__ == "__main__":   # the other P93_* import what they share from here
    flow.principal("P93", scenarios)
