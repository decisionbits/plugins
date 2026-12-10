#!/usr/bin/env python3
"""P114 · Lo que dejan los bots y las alertas, en el paso 7 · scenario 7: lo de antes, igual.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

7. Lo de antes, igual. Dado un repositorio sin pull requests de bots ni alertas legibles, entonces el resto de la
   entrada, la columna de cada pieza y «Fuera del plan» quedan como hoy, y los pull requests de bots siguen fuera del
   plan y fuera de «Publicado por quien no acepta» cuando los une quien acepta.

How: follow_up.py --save over P81's root with `muestra/portal` holding P81's pull requests but its bot's (#7), the kit's
CLAUDE.md and control, and no route for its alerts (404): the newest entry, without its block «**Bots y alertas:**» and
with its date as «<FECHA>», is ENTRY below, which 2.3.1 wrote for the same root; the block's line says «ninguno
abierto» and «alertas: sin comprobar (». With P81's pull requests whole (#7 by «dependabot[bot]», merged by «ana», who
accepts), the table, «Publicado por quien no acepta» and «Unido fuera del plan» are the same, and none names #7.
Usage, from the repository root: python3 -I tests/acceptance/P114_the_rest_stays.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P93_follow_up_reads_rules as K  # noqa: E402
import P114_follow_up_lists_them as B  # noqa: E402
import re  # noqa: E402

ENTRY = """## <FECHA>
Pidió: Ana Pérez · desde: el principio

| Pieza | Estado | Pull request | Versión | Escenarios | Verificación |
|---|---|---|---|---|---|
| P01 | entregada | muestra/portal#1 | — | — | sin verificación |
| P02 | en curso | muestra/portal#2 | — | — | — |
| P03 | revertida | muestra/portal#4 | — | — | sin verificación |
| P04 | pendiente | — | — | — | — |

**Las reglas de cada repositorio:**
- `muestra/portal` — reglas: al día

**Escenarios aprobados:**
- `muestra/portal` — sin escenarios aprobados

**Publicado por quien no acepta:**
- muestra/portal#5 «Arregla la portada», unido por @luis

**Unido fuera del plan:**
- muestra/portal#5 «Arregla la portada» (sin pieza)
- muestra/portal#8 «P09 · Exportar» (nombra P09, que el plan no tiene)"""


def without_block(text):
    """The newest entry with its block «**Bots y alertas:**» (to the next blank line) taken out and its date as <FECHA>.
    Since 2.3.6 the block «**Diseño:**» (P90), which 2.3.1 did not write, is taken out the same way (narrowed with the yes
    of Juanjo Jiménez-Alfaro, 2026-12-10)."""
    e = B.S.newest(text)
    e = re.sub(r"(?ms)^\*\*(?:Bots y alertas|Diseño):\*\*\n.*?(?:\n\n|\Z)", "", e)
    return re.sub(r"^## \d{4}-\d{2}-\d{2}", "## <FECHA>", e).strip()


def portal(pulls):
    merged = {n: who for n, who in G.MERGED_BY.items() if any(p["number"] == n for p in pulls)}
    return K.repository("muestra/portal", K.claude_md(), B.S.control_in("tests/acceptance"), pulls=pulls, merged_by=merged)


def scenarios(rep):
    problems = []
    rc, out, text, gh = B.run({"muestra/portal": portal([p for p in G.PULLS if p["number"] != 7])})
    if B.saved("without bots", rc, out, text, problems):
        got = without_block(text)
        if got != ENTRY:
            problems.append(f"without its block, the entry is not 2.3.1's: {G.short(got, 900)}")
        line = B.block(text)[0][1]
        if not line.startswith("ninguno abierto") or "alertas: sin comprobar (" not in line:
            problems.append(f"the block's line is «{line}», not «ninguno abierto · alertas: sin comprobar (…)»")
    rc, out, text, gh = B.run({"muestra/portal": portal(list(G.PULLS))})
    if B.saved("with #7 of a bot", rc, out, text, problems):
        got = without_block(text)
        if got != ENTRY:
            problems.append(f"with #7, merged by who accepts, the rest of the entry changes: {G.short(got, 900)}")
        if re.search(r"#7\b", got):
            problems.append("with #7, merged by who accepts, the rest of the entry names #7")
    rep.escenario("Lo de antes, igual", problems)


if __name__ == "__main__":
    flow.principal("P114", scenarios)
