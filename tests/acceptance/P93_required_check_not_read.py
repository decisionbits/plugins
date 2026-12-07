#!/usr/bin/env python3
"""P93 · What GitHub alone knows is not guessed (second version of P93, «The repository's protections»: scenarios 10 to
20 of `taller/escenarios-P92-P93.md`; approved by Juanjo Jiménez-Alfaro on 2026-12-06, decisionbits-product/plugin#2026-12-06-7).

19. What GitHub alone knows is not guessed. The follow-up never reads a branch's protection or rules, which need admin
    access; whether they hold is what the audit checks and `configuracion.md` records.

Through follow_up.py --save against the fake GitHub of P93_follow_up_reads_rules.py, with a repository with the rules:
no request goes to a branch's protection or rules (no path with «/protection», «/rules» or «/rulesets», nor
«/branches/»), and the block of the rules has only the repositories' lines (nothing on what the branch's rule requires).
Usage, from the repository root: python3 -I tests/acceptance/P93_required_check_not_read.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P93_follow_up_reads_rules as K  # noqa: E402  (the fake GitHub with contents, the files, how the block is read)
import re  # noqa: E402


def scenarios(inf):
    problems = []
    rc, out, root, text, gh = K.run({"muestra/portal": K.repository("muestra/portal", K.claude_md(), K.control())})
    asked = [p for p, _ in gh.requests if re.search(r"/(protection|rules|rulesets)\b|/branches/", p)]
    if asked:
        problems.append(f"follow_up.py asked GitHub for a branch's protection or rules: {asked[0]}")
    if K.saved_problems("a repository with the rules", rc, out, text, problems):
        _, lines = K.block(text)
        other = [l for l in lines if not K.LINE.match(l)]
        if other:
            problems.append(f"the block of the rules has lines that are not a repository's: {other}")
    inf.escenario("What GitHub alone knows is not guessed", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
