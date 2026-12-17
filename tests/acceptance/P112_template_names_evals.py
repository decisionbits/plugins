#!/usr/bin/env python3
"""P112 · Los evals, en el paso 5 · scenario 5: la plantilla lo dice.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

5. La plantilla lo dice. Dada la plantilla de configuración, entonces la frase del paso 5 nombra «Evals:» como tercer
   valor opcional para productos construidos sobre un modelo; P62 lo admite como un cambio aprobado y nada más cambia.

How (text, and P62 run as it is):
- the template skills/development/templates/configuration.md has, once and in «## Cómo se trabaja», the sentence of
  step 5 of 2.3.0 followed by NEW;
- with NEW taken out, the template is byte for byte the one 2.3.0 left (its SHA-256, as P62 computes a template's);
- `tests/acceptance/P62_root_keeps_its_names.py`, run as its control runs it, exits with 0.
Usage, from the repository root: python3 -I tests/acceptance/P112_template_names_evals.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P134_rows_and_notice as P134  # noqa: E402
import hashlib, subprocess  # noqa: E402

STEP5 = ("En el paso 5, «Cómo se hace» lleva dos valores fijos, separados por «; »: «Revisa: el kit» o «Revisa: Claude "
         "Ship» (nunca los dos), y «Approve: no se usa» o «Approve: solo comenta» (decisionbits-product/method#2026-12-08-6).")
NEW = (" Un producto construido sobre un modelo puede añadir después un tercer valor, «Evals: <cuándo corren y si "
       "bloquean>» (decisionbits-product/method#2026-12-09). Si nombra entre comillas invertidas la carpeta de su "
       "resumen («Evals: `tests/evals` corren antes del sí; no bloquean»), el seguimiento los cuenta y el tablero "
       "los muestra en «5 · Evals».")
BEFORE = "83c883df34f97a1aaf66f5bdeeb2c7622a4f1fb16eb682b09bcb77bcc2691766"   # the template at 68768de (2.3.0)
P62 = pathlib.Path(__file__).resolve().parent / "P62_root_keeps_its_names.py"


def scenarios(inf):
    problems = []
    t = W.template_text()
    if t.count(STEP5 + NEW) != 1:
        problems.append(f"the configuration template does not have step 5's sentence followed by «{NEW.strip()}» once")
    else:
        start = t.find("## Cómo se trabaja")
        end = t.find("\n## ", start + 1)
        if start < 0 or not start < t.find(STEP5 + NEW) < (end if end > 0 else len(t)):
            problems.append("the new sentence is not in the template's section «## Cómo se trabaja»")
    back = t.replace(NEW, "")
    # 2.3.3 (P111, scenario 11, approved by Juanjo Jiménez-Alfaro on 2026-12-09): step 1's example names the root too
    back = back.replace(W.P111_STEP_1, W.P111_STEP_1_BEFORE)
    # 2.4.0 (P134, scenario 1, approved by Juanjo Jiménez-Alfaro on 2026-12-16; this narrowing, shown in the version's pull request): the section «Pruebas» appended at the
    # end is taken out once too; P134_rows_and_notice checks it alone
    back = P134.without(back)
    if hashlib.sha256(back.encode("utf-8")).hexdigest() != BEFORE:
        problems.append(f"with the new sentence taken out, the template is not the one of 2.3.0 (sha256 {BEFORE[:12]}…): "
                        "something else of it changed")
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
    inf.escenario("La plantilla lo dice", problems)


if __name__ == "__main__":
    flow.principal("P112", scenarios)
