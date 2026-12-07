#!/usr/bin/env python3
"""P91 · One count (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, «Sí»).

12. One count. The tab's list and the project page's number come from the same computation and always agree.
    (Narrowed on 2026-12-07 with 11: the project page's line no longer shows the number; it carries it in data-kit.)

Through the «paginas» block of view.html, run with node as P59 does (decided in the scenarios' brief), over several
development data built from the complete kit of P91_kit_notice.py (one, three, six and nine... gaps): the number in
data-kit="N" of the «Proyecto» tab's line «Kit incompleto», the <li> of the «Desarrollo» tab's notice and kitIncompleto(p, dv, hoy).length are
the same. And view.html as text: paginaProyecto calls kitIncompleto(, and every function of the «paginas» block that
writes «Kit incompleto» or data-kit-incompleto calls it (none counts the gaps on its own).
Usage, from the repository root: python3 -I tests/acceptance/P91_one_count.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P91_kit_notice as K  # noqa: E402
import re  # noqa: E402

CASES = [("one gap", K.with_gaps("plan")),
         ("three gaps", K.with_gaps("prototipos", "configuracion", follow_up_days=13)),
         ("without architecture and an old follow-up", K.with_gaps("arquitectura", follow_up_days=20)),
         ("seven gaps", K.with_gaps("prototipos", "modelo", "dibujo_arquitectura", "plan", "configuracion",
                                    "arquitectura_vieja", follow_up_days=30)),
         ("six gaps with the design", K.with_gaps("diseno", "prototipos", "arquitectura", "plan", "configuracion",
                                                  "seguimiento"))]


def functions(block):
    """{name: body} of the top-level functions of the block («function name(» or «const name = (…) =>» at column 0)."""
    starts = [(m.start(), m.group(1) or m.group(2)) for m in
              re.finditer(r"^(?:async\s+)?function\s+(\w+)\s*\(|^const\s+(\w+)\s*=", block, re.M)]
    return {name: block[s:(starts[i + 1][0] if i + 1 < len(starts) else len(block))] for i, (s, name) in enumerate(starts)}


def scenarios(inf):
    problems = []
    for what, dv in CASES:
        before = len(problems)
        k = K.kit(dv, problems)
        if k is None:
            if len(problems) > before and "define kitIncompleto" in problems[-1]:
                break   # the function is missing: once is enough
            continue
        h1, h2 = K.project_tab(dv, problems), K.development_tab(dv, problems)
        if h1 is None or h2 is None:
            continue
        m = [a.get("data-kit") for a, t in P59.elements(h1, "data-kit") if "Kit incompleto" in t]
        number = int(m[0]) if len(m) == 1 and (m[0] or "").isdigit() else None
        items = len(K.notice(h2)[2])
        if not (number == items == len(k)):
            problems.append(f"with {what}: the «Proyecto» tab says {number}, the notice has {items} lines and "
                            f"kitIncompleto gives {len(k)}")
    block = P59.block(problems, "kitIncompleto")
    if block is not None:
        fs = functions(block)
        if "kitIncompleto(" not in fs.get("paginaProyecto", ""):
            problems.append("paginaProyecto does not call kitIncompleto(")
        for name, body in fs.items():
            if name == "kitIncompleto":
                continue
            if ("Kit incompleto" in body or "data-kit-incompleto" in body) and "kitIncompleto(" not in body:
                problems.append(f"{name} writes «Kit incompleto» without calling kitIncompleto(: a second computation")
    inf.escenario("One count", problems)


if __name__ == "__main__":
    flow.principal("P91", scenarios)
