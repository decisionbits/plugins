#!/usr/bin/env python3
"""P108 · La verificación sobre el producto en marcha · scenario 4: lo saltado se dice.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»):

4. Lo saltado se dice. Dado un check exigido con conclusión `skipped` o `neutral`, o con un paso saltado en su job,
   entonces `--verificacion` lo lista en `saltado` y no respalda; de la suite de «Cómo se prueba» dice que las pruebas
   saltadas dentro de ella no se ven desde la API, y el informe lo lleva a lo que no probó.

How: `collect_github.py muestra/portal --verificacion 60` against the fake of P108_reads_the_ci_of_the_commit.py, with
the pull request otherwise ready, green and with its piece active:
- the required «secretos» with conclusion `skipped`: `saltado` has {"check": "secretos", "paso": null}, its entry in
  `checks` says «skipped», `respalda` false;
- the same with `neutral`;
- the required «pruebas de aceptación» `success`, but its job (`actions/jobs/<id of the check run>`) with the step
  «Corre las pruebas» `skipped`: `saltado` has {"check": "pruebas de aceptación", "paso": "Corre las pruebas"},
  `respalda` false;
- (2.3.0, review of the version, narrowed with Juanjo Jiménez-Alfaro's yes) the required «pruebas de aceptación»
  `success` with the kit's own step «Prepara Node» `skipped` (the control skips it outside Vitest with .nvmrc) and the
  tests' step run: `saltado` has {"check": "pruebas de aceptación", "paso": "Prepara Node"}, and `respalda` is true.
  Before: any skipped step kept the CI from backing, which no pytest or own-runner repository could pass;
- with nothing skipped (scenario 1's first case): `saltado` is [], and one string of the JSON says that what is skipped
  inside a suite is not seen from the API: it carries «saltad» and «API». Where it goes (`sin_leer` or another key) is
  the piece's; «el informe lo lleva a lo que no probó» is the agent's text, checked in scenario 6.
Usage, from the repository root: python3 -I tests/acceptance/P108_what_was_skipped_is_said.py (0 passes, 1 fails, 2
could not be set up).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P108_reads_the_ci_of_the_commit as B  # noqa: E402  (the fake GitHub, the pull request, the run)


def with_secrets(conclusion):
    return [r if r["name"] != "secretos" else B.run_("secretos", conclusion) for r in B.good_runs()]


def scenarios(rep):
    problems = []
    for concl in ("skipped", "neutral"):
        what = f"the required «secretos» {concl}"
        d = B.verify(problems, B.github(runs=with_secrets(concl)), what)
        if d is None:
            continue
        if {"check": "secretos", "paso": None} not in (d.get("saltado") or []):
            problems.append(f"{what}: «saltado» is {json.dumps(d.get('saltado'), ensure_ascii=False)}, without "
                            '{"check": "secretos", "paso": null}')
        got = B.check(d, "secretos")
        if len(got) != 1 or got[0].get("conclusion") != concl:
            problems.append(f"{what}: «checks» gives it {json.dumps(got, ensure_ascii=False)}, not once with «{concl}»")
        B.not_backed(problems, what, d)
    what = f"the required «pruebas de aceptación» with its step «{B.STEP}» skipped"
    d = B.verify(problems, B.github(skipped_step=("pruebas de aceptación",)), what)
    if d is not None:
        want = {"check": "pruebas de aceptación", "paso": B.STEP}
        if want not in (d.get("saltado") or []):
            problems.append(f"{what}: «saltado» is {json.dumps(d.get('saltado'), ensure_ascii=False)}, without "
                            f"{json.dumps(want, ensure_ascii=False)}")
        B.not_backed(problems, what, d)
    what = "the required «pruebas de aceptación» with the kit's step «Prepara Node» skipped"
    runs = B.good_runs()
    acc = [r for r in runs if r["name"] == "pruebas de aceptación"][0]
    j = B.job(acc)
    j["steps"].insert(1, {"name": "Prepara Node", "status": "completed", "conclusion": "skipped", "number": 2})
    d = B.verify(problems, B.github(runs=runs, jobs={acc["id"]: j}), what)
    if d is not None:
        want = {"check": "pruebas de aceptación", "paso": "Prepara Node"}
        if want not in (d.get("saltado") or []):
            problems.append(f"{what}: «saltado» is {json.dumps(d.get('saltado'), ensure_ascii=False)}, without "
                            f"{json.dumps(want, ensure_ascii=False)}")
        if d.get("respalda") is not True:
            problems.append(f"{what}: «respalda» is {json.dumps(d.get('respalda'))}, not true: "
                            f"{json.dumps(d.get('falta'), ensure_ascii=False)[:240]}")
    d = B.verify(problems, B.github(), "nothing skipped")
    if d is not None:
        if d.get("saltado") != []:
            problems.append(f"with nothing skipped, «saltado» is {json.dumps(d.get('saltado'), ensure_ascii=False)}, not []")
        if not any("saltad" in s.lower() and "API" in s for s in B.strings(d)):
            problems.append("no string of the JSON says that the tests skipped inside the suite are not seen from the "
                            f"API («saltad…» and «API»): {B.show(d)}")
    rep.escenario("Lo saltado se dice", problems)


if __name__ == "__main__":
    flow.principal("P108", scenarios)
