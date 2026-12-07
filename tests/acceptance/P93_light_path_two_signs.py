#!/usr/bin/env python3
"""P93 · The light path, by two signs (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Sí, los dos»,
decisionbits-product/plugin#2026-12-06-4).

11. The light path, by two signs. «sí» when the rules of `CLAUDE.md` carry the light path's sentence and
    `.github/workflows/pruebas-aceptacion.yml` has `ready_for_review` among its triggers; «anterior al camino ligero»
    when the control lacks `ready_for_review`; when only one of the two signs is there, it says which one is missing.

Through follow_up.py --save against the fake GitHub of P93_follow_up_reads_kit.py, with four repositories in
«Repositorios», each with the kit's CLAUDE.md and its control:
- `muestra/portal`: the sentence and `ready_for_review` → «camino ligero: sí»;
- `muestra/api`: the sentence, a control without `ready_for_review` → «anterior al camino ligero» (the scenario's rule
  for a control without it, whatever CLAUDE.md says);
- `muestra/web`: no sentence, a control with `ready_for_review` → it says what is missing: its value starts with
  «falta» and does not name `ready_for_review`, which is there;
- `muestra/vieja`: neither → «anterior al camino ligero».
The sentence is the line «The light path: …» of the template's rules, taken out whole when it is missing. It exits with
0 and saves the entry.
Usage, from the repository root: python3 -I tests/acceptance/P93_light_path_two_signs.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P93_follow_up_reads_kit as K  # noqa: E402  (the fake GitHub with contents, the files, how the block is read)

CASES = [("muestra/portal", True, True, "sí"), ("muestra/api", True, False, "anterior al camino ligero"),
         ("muestra/web", False, True, "falta"), ("muestra/vieja", False, False, "anterior al camino ligero")]


def scenarios(inf):
    problems = []
    repos = {}
    for i, (repo, sentence, ready, _) in enumerate(CASES):
        repos[repo] = K.repository(repo, K.claude_md(light=sentence), K.control(ready), pulls=None if i == 0 else [])
    rc, out, root, text, gh = K.run(repos)
    if K.saved_problems("four repositories with and without each sign", rc, out, text, problems):
        lines = K.repo_lines(text)
        for repo, sentence, ready, expected in CASES:
            d = K.detail(lines.get(repo))
            if d is None:
                problems.append(f"the kit's block has no line «`{repo}` — revisión: …; pruebas: …; camino ligero: …» "
                                f"(it has «{(lines.get(repo) or '')[:160]}»)")
                continue
            got = d[2].strip()
            signs = f"(sentence {'yes' if sentence else 'no'}, ready_for_review {'yes' if ready else 'no'})"
            if expected == "falta":
                if not got.startswith("falta") or "ready_for_review" in got:
                    problems.append(f"`{repo}` {signs}: «camino ligero: {got}» does not say that the sentence is what is missing")
            elif got != expected:
                problems.append(f"`{repo}` {signs}: «camino ligero: {got}», not «{expected}»")
    inf.escenario("The light path, by two signs", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
