#!/usr/bin/env python3
"""P98 · The fold line (esencial) (scenarios of P98, approved by Juanjo Jiménez-Alfaro on 2026-12-07, with the fold line
at the start).

2. (esencial) The fold line. The folded phases are gathered in one line at the start of the plan, «N fases terminadas ·
   M piezas». That line is a button: pressed, they open below it, in the plan's order, each with its ✓, name, version,
   «N entregadas» (scenario 6), hours and pieces. Pressed again, they fold.

Over the plan of P98_what_folds.py: folded, the element data-fases-cerradas="2" is a <button> whose text says
«2 fases terminadas · 2 piezas», with aria-expanded="false" and data-ver="fases", and it comes before the first
data-fase (F3). With ver {fases: true}: the same button with aria-expanded="true" and «2 fases terminadas»; after it,
data-fase F1, F2, then F3, F4 and F5; F1 and F2 say «1 entregada» and carry the ✓ (data-fase-completa), F3 says
«0 de 1 entregadas»; F1's version «1.0.0» is in its line. (Narrowed on 2026-12-07 with scenarios 1 and 6.) What a click does in the browser is left for the verification.
Usage, from the repository root: python3 -I tests/acceptance/P98_fold_line.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402
import P98_what_folds as W  # noqa: E402


def check_button(f, expanded, problems, what):
    c = W.fold_control(f)
    if c is None:
        problems.append(f"{what}: «Plan» has no data-fases-cerradas")
        return
    tag, a, t = c
    if tag != "button":
        problems.append(f"{what}: the fold line is a <{tag}>, not a <button>")
    if a.get("aria-expanded") != expanded:
        problems.append(f"{what}: the fold line has aria-expanded={a.get('aria-expanded')!r}, not {expanded!r}")
    if a.get("data-ver") != "fases":
        problems.append(f"{what}: the fold line has data-ver={a.get('data-ver')!r}, not «fases»")
    if not re.search(r"2 fases terminadas", t) or (expanded == "false" and not re.search(r"2 piezas", t)):
        problems.append(f"{what}: the fold line says «{t[:120]}», not «2 fases terminadas · 2 piezas»")
    first = f.find("data-fase=")
    if first >= 0 and f.find("data-fases-cerradas") > first:
        problems.append(f"{what}: the fold line comes after the first phase, not at the start of the plan")


def scenarios(inf):
    problems = []
    f = W.plan_of(W.dev(), problems)
    if f is not None:
        check_button(f, "false", problems, "folded")
    f = W.plan_of(W.dev(), problems, {"fases": True})
    if f is not None:
        check_button(f, "true", problems, "unfolded")
        if W.phases_shown(f) != ["F1", "F2", "F3", "F4", "F5"]:
            problems.append(f"unfolded, «Plan» shows {W.phases_shown(f)}, not [F1, F2, F3, F4, F5]")
        lines = {a.get("data-fase"): t for _, a, t in P61.with_tag(f, "data-fase")}
        for pid, n in (("F1", "1 entregada"), ("F2", "1 entregada"), ("F3", "0 de 1 entregadas")):
            if pid in lines and n not in lines[pid]:
                problems.append(f"unfolded, {pid}'s line says «{lines[pid][:120]}», not «{n}»")
        if "F1" in lines and "1.0.0" not in lines["F1"]:
            problems.append(f"unfolded, F1's line does not carry its version «1.0.0»: «{lines['F1'][:120]}»")
        complete = [a.get("data-fase-completa") for _, a, _ in P61.with_tag(f, "data-fase-completa")]
        if complete[:2] != ["F1", "F2"]:
            problems.append(f"unfolded, the phases with the ✓ are {complete}, not F1 and F2 first")
    inf.escenario("The fold line (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P98", scenarios)
