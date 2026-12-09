#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 12: cuándo se aprueban los escenarios.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

12. Cuándo se aprueban los escenarios. Dado el paso 4, entonces su fila dice que quien acepta aprueba los escenarios de
    cada pieza antes de construirla: la etiqueta de la persona dice «aprueba los escenarios» (o «aprueba los escenarios
    y construye» si es la misma persona) y la de Claude «los propone y escribe el código»; «Cómo se hace» enlaza «4 ·
    Escenarios de prueba» de la base.

It refines scenario 4 for step 4 (where they differ, this one wins).

How: the page as P111_strength_on_a_scale.py runs it. Step 4's data-col="quien" holds exactly the tags (see P111_who_
with_tags.py for how a tag is read): with Luis Gómez accepting and Ana Pérez building, «Luis Gómez · aprueba los
escenarios», «Ana Pérez · construye» and Claude «Claude · los propone y escribe el código»; with Ana in both, «Ana Pérez
· aprueba los escenarios y construye» and the same Claude tag. Step 4's data-col="como" holds an <a href="#ID"> whose
text says «4 · Escenarios de prueba», and the base's section whose <h3> is «4 · Escenarios de prueba» (the <section>
that holds it, or the <h3>) carries id="ID".
Usage, from the repository root: python3 -I tests/acceptance/P111_when_scenarios_are_approved.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P111_strength_on_a_scale as S  # noqa: E402
import html, re  # noqa: E402

L, A = W.ACCEPTS, W.BUILDS
CLAUDE = ("claude", "Claude · los propone y escribe el código")
SCENARIOS = "4 · Escenarios de prueba"


def scenarios(inf):
    problems = []
    for what, roles, want in (("Luis accepts, Ana builds", {"acepta": [L], "construye": [A]},
                               [("persona", f"{L} · aprueba los escenarios"), ("persona", f"{A} · construye"), CLAUDE]),
                              ("Ana accepts and builds", {"acepta": [A], "construye": [A]},
                               [("persona", f"{A} · aprueba los escenarios y construye"), CLAUDE])):
        a = S.area(S.dv(roles), problems, what)
        if a is None:
            continue
        st = W.step(a, "4", problems, what + ": ")
        if st is not None:
            S.tag_problems(st, "4", want, problems, what)
    what = "everything declared"
    h = W.page(S.dv(), problems)
    a = W.area(h, problems) if h is not None else None
    st = W.step(a, "4", problems, what + ": ") if a is not None else None
    c = S.column(st, "como") if st is not None else None
    if st is not None and c is None:
        problems.append(f"{what}: step 4 has no element data-col=\"como\"")
    if c is not None:
        links = [(html.unescape(m.group(1)), W.text(m.group(2)))
                 for m in re.finditer(r"<a\b[^>]*\bhref\s*=\s*[\"']#([^\"']+)[\"'][^>]*>(.*?)</a\s*>", c[1], re.S)]
        link = next((x for x in links if SCENARIOS in x[1]), None)
        if link is None:
            problems.append(f"{what}: step 4's «Cómo se hace» has no <a href=\"#…\"> that says «{SCENARIOS}»: {links}")
        else:
            hs = [(t, s) for t, s, _ in P59.headings(h) if t == SCENARIOS]
            if len(hs) != 1:
                problems.append(f"{what}: the tab has {len(hs)} <h3> «{SCENARIOS}»")
            else:
                at = hs[0][1]
                sec = h.rfind("<section", 0, at)
                tags = [h[sec:h.find(">", sec) + 1] if sec >= 0 else "", h[at:h.find(">", at) + 1]]
                ids = [html.unescape(m.group(1)) for t in tags for m in re.finditer(r"\sid\s*=\s*[\"']([^\"']+)[\"']", t)]
                if link[0] not in ids:
                    problems.append(f"{what}: the link goes to #{link[0]}, but the section «{SCENARIOS}» carries the ids "
                                    f"{ids}")
    inf.escenario("Cuándo se aprueban los escenarios", problems)


if __name__ == "__main__":
    flow.principal("P111", scenarios)
