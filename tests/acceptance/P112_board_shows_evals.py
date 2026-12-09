#!/usr/bin/env python3
"""P112 · Los evals, en el paso 5 · scenario 4: el tablero lo muestra en el paso 5.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

4. El tablero lo muestra en el paso 5. Dado «Evals:» en el paso 5, entonces sale en «Cómo se hace» del paso 5, después
   de «Approve:», escapado como el resto.

How: the page as P110_how_we_work_in_its_place runs it, with step 5's «Cómo se hace» «Revisa: el kit; Approve: no se
usa; Evals: <script>x</script> antes del sí, no bloquean»: step 5's data-col="como" has «Evals:» after «Approve:» (said «Claude Approvals» since 2.3.4), the
page has no «<script>x» and has it escaped, step 5 is neither «sin declarar» nor warned, and no other step says «Evals».
The reader: context_core.dev_view.configuration_steps over the template with step 5 filled with the three values gives
them as written.
Usage, from the repository root: python3 -I tests/acceptance/P112_board_shows_evals.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402

THREE = "Revisa: el kit; Approve: no se usa; Evals: <script>x</script> antes del sí, no bloquean"
PLAIN = "Revisa: el kit; Approve: no se usa; Evals: antes del sí, no bloquean"
APPROVE_SAID = "Claude Approvals"   # how the board says «Approve:» since 2.3.4


def scenarios(rep):
    problems = []
    dv = W.dv_with(como_se_trabaja={"seccion": True, "pasos": W.declared_steps(s5=(THREE, W.DECLARED))})
    h = W.page(dv, problems)
    a = W.area(h, problems) if h is not None else None
    if h is not None and "<script>x" in h:
        problems.append("what step 5 says is not escaped: the page carries «<script>x»")
    if a is not None:
        st = W.step(a, "5", problems, "step 5: ")
        if st is not None:
            como = W.col(st, "como") or ""
            # 2.3.4 (narrowed, yes of Juanjo Jiménez-Alfaro, 2026-12-09): the board says «Approve:» by its plain name
            i, j = como.find(APPROVE_SAID), como.find("Evals:")
            if j < 0 or i < 0 or j < i:
                problems.append(f"step 5's «Cómo se hace» is «{como[:200]}», without «Evals:» after «{APPROVE_SAID}»")
            if "<script>x</script>" not in como:
                problems.append("step 5's «Cómo se hace» does not show the text of «Evals:» escaped and whole")
            if W.warned(st) or W.NOT_DECLARED in (W.col(st, "estado") or ""):
                problems.append("step 5, with «Evals:», is «sin declarar» or warned")
        for n in "1234678":
            o = W.step(a, n, problems, f"step {n}: ")
            if o is not None and "evals" in W.text(o).lower():
                problems.append(f"step {n} names «Evals», which is step 5's")
    t = W.fill_rows(W.template_text(), "Cómo se trabaja", {"5": {4: PLAIN, 5: W.DECLARED}})
    got = W.read("configuration_steps", [t], problems)
    if isinstance(got, dict):
        como = ((got.get("pasos") or {}).get("5") or {}).get("como")
        if como != PLAIN:
            problems.append(f"the reader gives step 5's «Cómo se hace» as «{como}», not «{PLAIN}»")
    rep.escenario("El tablero lo muestra en el paso 5", problems)


if __name__ == "__main__":
    flow.principal("P112", scenarios)
