#!/usr/bin/env python3
"""P93 · A kit in Spanish (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

12. A kit in Spanish. «Cómo se revisa», «Cómo se prueba» and «El camino ligero» are read the same as their English names.

Through follow_up.py --save against the fake GitHub of P93_follow_up_reads_kit.py, with two repositories: `muestra/portal`
with the kit in English and `muestra/api` with the same CLAUDE.md in Spanish: its rows «Cómo se revisa» («Con la skill
`review`, a la medida del riesgo: un revisor para una pieza; tres para una versión. El resultado va…») and «Cómo se
prueba» («`npm test` con Node 22, sin la carpeta de aceptación»), its rules under «## Reglas» with «El camino ligero: …»,
and its control with `ready_for_review`. The line of `muestra/api` reads «revisión: Con la skill `review`, a la medida
del riesgo: un revisor para una pieza; tres para una versión; pruebas: `npm test` con Node 22, sin la carpeta de
aceptación; camino ligero: sí» (a final period of a value is not looked at), as the English one reads its own.
Usage, from the repository root: python3 -I tests/acceptance/P93_kit_in_spanish.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P93_follow_up_reads_kit as K  # noqa: E402  (the fake GitHub with contents, the files, how the block is read)


def scenarios(inf):
    problems = []
    repos = {"muestra/portal": K.repository("muestra/portal", K.claude_md(), K.control()),
             "muestra/api": K.repository("muestra/api", K.claude_md(tested=K.TESTED_ES, spanish=True), K.control(), pulls=[])}
    rc, out, root, text, gh = K.run(repos)
    if K.saved_problems("a kit in English and one in Spanish", rc, out, text, problems):
        lines = K.repo_lines(text)
        en, es = K.detail(lines.get("muestra/portal")), K.detail(lines.get("muestra/api"))
        if en is None or en[2] != "sí":
            problems.append(f"the English kit is not read with its three values and «sí»: «{(lines.get('muestra/portal') or '')[:160]}»")
        if es is None:
            problems.append(f"the Spanish kit has no line «`muestra/api` — revisión: …; pruebas: …; camino ligero: …»: "
                            f"«{(lines.get('muestra/api') or '')[:200]}»")
        else:
            K.cut_problems("the review of the Spanish kit («Cómo se revisa»)", es[0], K.REVIEWED_ES, problems)
            if es[1].rstrip(".") != K.first_sentence(K.TESTED_ES):
                problems.append(f"the tests of the Spanish kit («Cómo se prueba») say «{es[1]}», not «{K.TESTED_ES}»")
            if es[2] != "sí":
                problems.append(f"the light path of the Spanish kit («El camino ligero») says «{es[2]}», not «sí»")
    inf.escenario("A kit in Spanish", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
