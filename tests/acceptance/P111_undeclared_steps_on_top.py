#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 6 (esencial): los pasos sin declarar,
en el aviso de arriba.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

6. Los pasos sin declarar, en el aviso de arriba (esencial). Dado un proyecto con `configuracion.md` y pasos de «Cómo
   se trabaja» sin declarar, entonces «Kit incompleto» arriba de «Desarrollo» lleva una línea «Faltan N pasos de «Cómo
   se trabaja»» con la frase para pedírselo a Claude, `declara cómo se trabaja en <proyecto>`, y la misma frase sale
   bajo la sección.

How: kitIncompleto(p, dv, hoy) and the tab, run with node as P91 runs them, over P110's data (P91's complete kit,
everything declared, today 2026-12-03); <proyecto> is the project's name, «Portal» (p.nombre || p.id):
- steps 3 and 7 undeclared (both cells «», as P110 does): kitIncompleto gives exactly one item {falta: «Faltan 2 pasos
  de «Cómo se trabaja»», frase: «declara cómo se trabaja en Portal»}, and nothing else; the tab has the notice before
  «Qué es» with «Kit incompleto» and one <li> per item, this one with the phrase in <code class="pedir">; and inside
  <section class="pasos"> the same phrase in a <code class="pedir">;
- only step 3: «Falta 1 paso de «Cómo se trabaja»»; the section empty in the configuration: «Faltan 8 pasos…»;
- all eight declared: no item about «Cómo se trabaja» (kitIncompleto empty) and no notice;
- no configuration (fuentes.configuracion None, como_se_trabaja None): today's «Falta la configuración» and no item
  about «Cómo se trabaja».
This file also holds what P111_everything_pending_on_top.py shares: how an item is looked for and how the notice's <li>
are read.
Usage, from the repository root: python3 -I tests/acceptance/P111_undeclared_steps_on_top.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P91_kit_notice as K  # noqa: E402  (kitIncompleto run with node, the tab, the notice)
import P110_how_we_work_in_its_place as W  # noqa: E402
import html, re  # noqa: E402

NAME = K.NAME
ASK_STEPS = f"declara cómo se trabaja en {NAME}"
STEPS_WORD = "«Cómo se trabaja»"


def steps_line(n):
    return f"Falta 1 paso de {STEPS_WORD}" if n == 1 else f"Faltan {n} pasos de {STEPS_WORD}"


def undeclared(*ns):
    return W.dv_with(como_se_trabaja={"seccion": True, "pasos": W.declared_steps(**{f"s{n}": ("", "") for n in ns})})


def notice_lis(h):
    """[the <li> HTML] of the notice data-kit-incompleto in the tab h; None without the notice."""
    n, at = K.element(h, "data-kit-incompleto")
    if at < 0:
        return None
    return [m.group(0) for m in re.finditer(r"<li\b[^>]*>.*?</li\s*>", n, re.S | re.I)]


def li_problems(h, item, problems, what):
    """That the notice of h has one <li> with item's falta and, only if its frase is written, that phrase in a
    <code class="pedir">."""
    lis = notice_lis(h)
    if lis is None:
        problems.append(f"{what}: the tab has no notice data-kit-incompleto")
        return
    hit = [li for li in lis if P59.clean(item["falta"]) in W.text(li)]
    if len(hit) != 1:
        problems.append(f"{what}: the notice has {len(hit)} <li> that say «{item['falta']}», not one: "
                        f"{[W.text(x)[:120] for x in lis]}")
        return
    codes = [W.text(m.group(1)) for m in
             re.finditer(r"<code\b[^>]*\bclass\s*=\s*[\"'][^\"']*\bpedir\b[^\"']*[\"'][^>]*>(.*?)</code\s*>", hit[0], re.S)]
    if item["frase"] and codes != [P59.clean(item["frase"])]:
        problems.append(f"{what}: the line «{item['falta']}» carries the phrases {codes}, not «{item['frase']}»")
    if not item["frase"] and codes:
        problems.append(f"{what}: the line «{item['falta']}» has no phrase but carries {codes}")


def find(items, falta):
    return [x for x in items if P59.clean(x["falta"]) == falta]


def scenarios(inf):
    problems = []
    for what, d, n in (("steps 3 and 7 undeclared", undeclared(3, 7), 2), ("only step 3 undeclared", undeclared(3), 1),
                       ("the section empty", W.dv_with(como_se_trabaja={"seccion": False, "pasos": {}}), 8)):
        items = K.kit(d, problems)
        if items is None:
            continue
        want = {"falta": steps_line(n), "frase": ASK_STEPS}
        hit = find(items, want["falta"])
        if len(hit) != 1 or hit[0]["frase"] != ASK_STEPS:
            problems.append(f"{what}: kitIncompleto gives {items}, not one item {want}")
        others = [x for x in items if STEPS_WORD not in x["falta"]]
        if others:
            problems.append(f"{what}: kitIncompleto gives more than the steps' line: {others}")
        h = K.development_tab(d, problems)
        if h is None:
            continue
        K.notice_problems(what, h, items, problems)
        li_problems(h, want, problems, what)
        a = W.area(h, problems)
        if a is not None and not re.search(r"<code\b[^>]*\bpedir\b[^>]*>\s*" + re.escape(html.escape(ASK_STEPS, False))
                                           + r"\s*</code", a):
            problems.append(f"{what}: «{W.TITLE}» has no <code class=\"pedir\">{ASK_STEPS}</code>")
    what = "all eight declared"
    items = K.kit(W.dv_with(), problems)
    if items:
        problems.append(f"{what}: kitIncompleto gives {items}, not nothing")
    h = K.development_tab(W.dv_with(), problems)
    if h is not None and K.notice(h)[1] >= 0:
        problems.append(f"{what}: the tab has the notice data-kit-incompleto")
    what = "no configuration"
    d = W.dv_with(como_se_trabaja=None)
    d["fuentes"]["configuracion"] = None
    items = K.kit(d, problems)
    if items is not None:
        if not find(items, "Falta la configuración"):
            problems.append(f"{what}: kitIncompleto gives {items}, without «Falta la configuración»")
        if [x for x in items if STEPS_WORD in x["falta"]]:
            problems.append(f"{what}: kitIncompleto gives a line about {STEPS_WORD}: {items}")
    inf.escenario("Los pasos sin declarar, en el aviso de arriba (esencial)", problems)


if __name__ == "__main__":   # P111_everything_pending_on_top imports what it shares from here
    flow.principal("P111", scenarios)
