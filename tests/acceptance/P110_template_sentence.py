#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 11: la frase de la plantilla.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»):

11. La frase de la plantilla. Dada la plantilla de configuración, entonces la frase de «Verificación» «El tablero
    muestra las dos primeras filas arriba de «Protecciones del repositorio».» pasa a «El tablero muestra las dos primeras
    filas en los pasos 5 y 6 de «Cómo se trabaja».», y la prueba P62 lo admite como un cambio aprobado más; nada más de
    la plantilla cambia.

How (text, and P62 run as it is):
- the template skills/development/templates/configuration.md has the new sentence once, in its section «##
  Verificación», and not the old one;
- with the new sentence put back as the old one, the template is byte for byte the one P106 left in 2.3.0 (commit
  fded5b5), by its SHA-256 as P62 computes a template's (hashlib.sha256 of the bytes): nothing else of it changed;
- `tests/acceptance/P62_root_keeps_its_names.py`, run as its control runs it (`python3 -I`, from the repository root),
  exits with 0 over the changed template.
Usage, from the repository root: python3 -I tests/acceptance/P110_template_sentence.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P134_rows_and_notice as P134  # noqa: E402
import hashlib, subprocess  # noqa: E402

OLD = "El tablero muestra las dos primeras filas arriba de «Protecciones del repositorio»."
NEW = "El tablero muestra las dos primeras filas en los pasos 5 y 6 de «Cómo se trabaja»."
BEFORE = "f2ab4d57ffc25e4eeec0dd2c6485adda6158b31b21a9b2610e4fa620095131d9"   # the template at fded5b5 (P106, 2.3.0)
P62 = pathlib.Path(__file__).resolve().parent / "P62_root_keeps_its_names.py"
P112_SENTENCE = (" Un producto construido sobre un modelo puede añadir después un tercer valor, «Evals: <cuándo corren y si "
                 "bloquean>» (decisionbits-product/method#2026-12-09). Si nombra entre comillas invertidas la carpeta de su "
                 "resumen («Evals: `tests/evals` corren antes del sí; no bloquean»), el seguimiento los cuenta y el tablero "
                 "los muestra en «5 · Evals».")


def scenarios(inf):
    problems = []
    t = W.template_text()
    if t.count(NEW) != 1:
        problems.append(f"the configuration template has the new sentence {t.count(NEW)} times, not once: «{NEW}»")
    else:
        start = t.find("## Verificación")
        end = t.find("\n## ", start + 1)
        if start < 0 or not start < t.find(NEW) < (end if end > 0 else len(t)):
            problems.append("the new sentence is not in the template's section «## Verificación»")
    if OLD in t:
        problems.append(f"the configuration template still has the old sentence «{OLD}»")
    # 2.3.1 (P112, scenario 5, approved by Juanjo Jiménez-Alfaro on 2026-12-09): step 5's sentence on «Evals:» is the one
    # other change the template carries since; it is taken out too, and P112_template_names_evals checks it alone
    back = t.replace(NEW, OLD).replace(P112_SENTENCE, "")
    # 2.3.3 (P111, scenario 11, approved by Juanjo Jiménez-Alfaro on 2026-12-09): step 1's example names the root too
    back = back.replace(W.P111_STEP_1, W.P111_STEP_1_BEFORE)
    # 2.4.0 (P134, scenario 1, approved by Juanjo Jiménez-Alfaro on 2026-12-16; this narrowing, shown in the version's pull request): the section «Pruebas» appended at the
    # end is taken out once too; P134_rows_and_notice checks it alone
    back = P134.without(back)
    if hashlib.sha256(back.encode("utf-8")).hexdigest() != BEFORE:
        problems.append("with the new sentence put back as the old one, the template is not the one of 2.3.0 before P110 "
                        f"(sha256 {BEFORE[:12]}…): something else of it changed")
    if not P62.is_file():
        raise flow.Montaje(f"there is no {P62.name}")
    try:
        r = subprocess.run([sys.executable, "-I", str(P62)], cwd=str(W.P59.REPO), stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=240)
    except subprocess.TimeoutExpired:
        raise flow.Montaje(f"{P62.name} took over 240 seconds")
    if r.returncode != 0:
        last = [l for l in r.stdout.splitlines() if l.strip()][-4:]
        problems.append(f"{P62.name} exited with {r.returncode}, not 0: " + " | ".join(l.strip()[:200] for l in last))
    inf.escenario("La frase de la plantilla", problems)


if __name__ == "__main__":
    flow.principal("P110", scenarios)
