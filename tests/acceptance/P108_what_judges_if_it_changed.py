#!/usr/bin/env python3
"""P108 · La verificación sobre el producto en marcha · scenario 2: lo que juzga, si cambió.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»):

2. Lo que juzga, si cambió. Dado un pull request que cambia un workflow, el corredor de aceptación, el `CLAUDE.md`, la
   lista de piezas activas más allá de sus piezas o pruebas de otras piezas, entonces `--verificacion` los lista por su
   ruta, con el mismo criterio de kit que la auditoría (el kit, el arnés que comparten las pruebas y la configuración
   del corredor); si GitHub da la lista de archivos cortada, lo dice y no respalda.

How: `collect_github.py muestra/portal --verificacion 60` against the fake of P108_reads_the_ci_of_the_commit.py, whose
head commit's control says `ACEPTACION: tests/acceptance`, `ACTIVAS: .github/active-pieces.txt` and `CORREDOR:
./scripts/run_acceptance.py` (an own runner, outside the folder).
- #60 «P01 + P05 · 2.3.0» changes `src/catalogo.py` and `tests/acceptance/P01_lista.py` (its own piece's test, not
  listed) and also `tests/acceptance/P02_precios.py` (another piece's test), `tests/acceptance/flow.py` (the harness the
  tests share), `.github/workflows/pruebas-aceptacion.yml` and `.github/workflows/otro.yml` (workflows),
  `scripts/run_acceptance.py` (the runner), `CLAUDE.md`, and `.github/active-pieces.txt` with a patch that adds P01 and
  P02: `cambia_lo_que_juzga` is exactly those seven paths;
- the same with only `src/catalogo.py`, its own test and the list adding P01 (its piece): `cambia_lo_que_juzga` is [];
- GitHub's list of files cut: `changed_files` 3100 and the list giving its 3000 (GitHub's limit), all ready and green
  otherwise: `respalda` false, and `falta` or `sin_leer` says it: a string with «archivos» and «cortad…», «incomplet…»,
  «entera» or «3000».
Usage, from the repository root: python3 -I tests/acceptance/P108_what_judges_if_it_changed.py (0 passes, 1 fails, 2
could not be set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P108_reads_the_ci_of_the_commit as B  # noqa: E402  (the fake GitHub, the pull request, the run)

JUDGES = [f"{B.FOLDER}/P02_precios.py", f"{B.FOLDER}/flow.py", B.CONTROL, ".github/workflows/otro.yml", B.RUNNER,
          "CLAUDE.md", B.ACTIVE]
CUT = re.compile(r"archivos.*(cortad|incomplet|entera|3\s?000)|(cortad|incomplet|entera|3\s?000).*archivos", re.I)


def scenarios(rep):
    problems = []
    files = ["src/catalogo.py", f"{B.FOLDER}/P01_lista.py"] + [f for f in JUDGES if f != B.ACTIVE] \
        + [(B.ACTIVE, B.patch(["P01", "P02"]))]
    d = B.verify(problems, B.github(files=files), "a pull request that changes what judges it")
    if d is not None:
        got = d.get("cambia_lo_que_juzga")
        if not isinstance(got, list) or sorted(got) != sorted(JUDGES):
            problems.append(f"«cambia_lo_que_juzga» is {json.dumps(got, ensure_ascii=False)}, not exactly {JUDGES}")
    d = B.verify(problems, B.github(), "a pull request that changes only its code, its test and its piece in the list")
    if d is not None and d.get("cambia_lo_que_juzga") != []:
        problems.append("with only its code, its own test and the list adding its piece, «cambia_lo_que_juzga» is "
                        f"{json.dumps(d.get('cambia_lo_que_juzga'), ensure_ascii=False)}, not []")
    many = ["src/catalogo.py", f"{B.FOLDER}/P01_lista.py"] + [f"src/generado/m{i:04d}.py" for i in range(2998)]
    d = B.verify(problems, B.github(files=many, changed=3100), "GitHub's list of files cut at 3000 of 3100")
    if d is not None:
        B.not_backed(problems, "with GitHub's list of files cut", d)
        if not any(CUT.search(s) for s in B.strings(d.get("falta")) + B.strings(d.get("sin_leer"))):
            problems.append("with GitHub's list of files cut, neither «falta» nor «sin_leer» says it: "
                            f"{json.dumps({k: d.get(k) for k in ('falta', 'sin_leer')}, ensure_ascii=False)[:300]}")
    rep.escenario("Lo que juzga, si cambió", problems)


if __name__ == "__main__":
    flow.principal("P108", scenarios)
