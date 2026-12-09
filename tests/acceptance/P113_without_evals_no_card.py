#!/usr/bin/env python3
"""P113 · La ficha de los evals · scenario 4: sin «Evals:», sin ficha.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («perfecto»):

4. Sin «Evals:», sin ficha. Dado un paso 5 sin «Evals:», entonces no hay «5 · Evals» ni nada que avise: los evals son
   opcionales.

How: step_five_evals over the configuration with step 5 «Revisa: el kit; Approve: solo comenta» gives None; the page
with that step 5 and «evals_paso5» None (with and without a block «evals» in the data) has no <h3> «Evals» and no
element with «data-evals»; and follow_up.py --save with that configuration (and with none) writes no block «**Evals:**»
and asks GitHub for nothing under tests/evals.
Usage, from the repository root: python3 -I tests/acceptance/P113_without_evals_no_card.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P113_card_in_its_place as E  # noqa: E402


def scenarios(rep):
    problems = []
    f = E.V.reader("step_five_evals", problems)
    got = E.V.call(f, [H.configuration(H.ONLY_COMMENTS)], problems, "step_five_evals(two values)") if f else "?"
    if got is not None:
        problems.append(f"step_five_evals without «Evals:» gives {got}, not None")
    for evals in (None, (E.PORTAL,)):
        h = W.page(E.dv_with(evals, step5=H.ONLY_COMMENTS, declared=False), problems)
        if h is None:
            continue
        hs = [P59.unnumbered(t) for t, _, _ in P59.headings(h)]
        if any("Evals" in t for t in hs) or "data-evals" in h:
            problems.append(f"without «Evals:» in step 5 (block in the data: {evals is not None}), the tab has a card of evals: {hs}")
    for step5 in (H.ONLY_COMMENTS, None):
        rc, out, root, text, gh = E.run(E.three(), step5=step5)
        what = "with step 5 without «Evals:»" if step5 else "without configuration"
        if rc != 0 or text is None:
            problems.append(f"{what}, follow_up.py --save exited with {rc}: {G.short(out, 300)}")
        elif E.block(text) is not None:
            problems.append(f"{what}, the entry has a block «{E.BLOCK}»: {E.block(text)}")
        if any(gh.asked(r, f"{E.FOLDER}/SUMMARY.md") for r in E.three()):
            problems.append(f"{what}, follow_up.py asked GitHub for {E.FOLDER}/SUMMARY.md")
    rep.escenario("Sin «Evals:», sin ficha", problems)


if __name__ == "__main__":
    flow.principal("P113", scenarios)
