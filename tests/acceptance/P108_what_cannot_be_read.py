#!/usr/bin/env python3
"""P108 · La verificación sobre el producto en marcha · scenario 3: lo que no se puede leer.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»):

3. Lo que no se puede leer. Dados checks, regla de la rama o lista de piezas que GitHub no deja leer, o una regla leída
   solo en parte, entonces `--verificacion` dice qué y por qué, y nunca respalda.

How: `collect_github.py muestra/portal --verificacion 60` against the fake of P108_reads_the_ci_of_the_commit.py, with
the pull request otherwise ready, green and with its piece active (scenario 1's first case, which backs it), and one
refusal at a time, all 403 «Resource not accessible by integration»:
- the head commit's check runs;
- the rule of `main` (P07's fake without «reglas»: the rule, the rulesets and the classic protection);
- the list of active pieces of the head commit;
- the classic protection of `main` while the rulesets are read (a rule read only in part).
Each time `respalda` is false and one string of `sin_leer` says what (in order: «check»; «regla» or «protecci»;
«activas», «lista» or «active-pieces»; «protecci», «clásica» or «regla») and why («403», «accessible», «permiso» or
«acceso»).
Added in 2.3.0 by the version's review, with Juanjo Jiménez-Alfaro's yes: the head commit's acceptance control refused
(403). Without it the folder and the list of active pieces are the template's guesses, so `respalda` is false too, and
one string of `sin_leer` names «control». Before: the control's refusal was said but the CI still backed the commit.
Usage, from the repository root: python3 -I tests/acceptance/P108_what_cannot_be_read.py (0 passes, 1 fails, 2 could
not be set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P108_reads_the_ci_of_the_commit as B  # noqa: E402  (the fake GitHub, the pull request, the run)

WHY = re.compile(r"403|accessible|permiso|acceso", re.I)


def scenarios(rep):
    problems = []
    cases = (("GitHub refuses the head commit's check runs", dict(runs=403), r"check"),
             ("GitHub refuses the rule of main", dict(reglas=None), r"regla|protecci"),
             ("GitHub refuses the head commit's list of active pieces", dict(head=B.files_at(**{".github__active-pieces.txt": 403})),
              r"activas|lista|active-pieces"),
             ("GitHub refuses main's classic protection (the rule read only in part)", dict(proteccion=403),
              r"protecci|clásica|clasica|regla"))
    for what, kw, names in cases:
        d = B.verify(problems, B.github(**kw), what)
        if d is None:
            continue
        B.not_backed(problems, what, d)
        said = [s for s in B.strings(d.get("sin_leer")) if re.search(names, s, re.I) and WHY.search(s)]
        if not said:
            problems.append(f"{what}: no string of «sin_leer» says what ({names}) and why (403): "
                            f"{json.dumps(d.get('sin_leer'), ensure_ascii=False)[:300]}")
    what = "GitHub refuses the head commit's acceptance control"
    d = B.verify(problems, B.github(head=B.files_at(**{B.CONTROL.replace("/", "__"): 403})), what)
    if d is not None:
        B.not_backed(problems, what, d)
        if not any(re.search(r"control", s, re.I) for s in B.strings(d.get("sin_leer"))):
            problems.append(f"{what}: no string of «sin_leer» names the control: "
                            f"{json.dumps(d.get('sin_leer'), ensure_ascii=False)[:300]}")
    rep.escenario("Lo que no se puede leer", problems)


if __name__ == "__main__":
    flow.principal("P108", scenarios)
