#!/usr/bin/env python3
"""P113 · La ficha de los evals · scenario 5: el seguimiento lo guarda.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («perfecto»):

5. El seguimiento lo guarda. Dado el seguimiento, entonces su entrada lleva, tras «Escenarios aprobados», un bloque
   «Evals» con una línea por repositorio; las entradas viejas no se reescriben, y sin el bloque la ficha dice que el
   próximo seguimiento los contará, con la frase para pedirlo.

How: follow_up.py --save with three repositories and step 5 with «Evals:»: the newest entry has «**Evals:**» once, as
the next «**…**» after «**Escenarios aprobados:**», with one line per repository in the order of «Repositorios»; the
reader context_core.dev_view.follow_up_evals over that file gives the three repositories as the board receives them
({repo, ruta, evals}, {repo, ruta, sin_forma: True}, {repo, sin: True}), and over an entry written before (P97's, with
no block) gives None; and the card with «evals» None says «haz el seguimiento de Portal» (or «… de ventas/portal») and
no count.
Usage, from the repository root: python3 -I tests/acceptance/P113_follow_up_keeps_it.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P97_row_in_the_base as R  # noqa: E402
import P113_card_in_its_place as E  # noqa: E402
import re  # noqa: E402


def norm(r):
    return {k: (str(v) if k == "evals" else v) for k, v in r.items()} if isinstance(r, dict) else r


def scenarios(rep):
    problems = []
    rc, out, root, text, gh = E.run(E.three())
    if rc != 0 or text is None:
        problems.append(f"follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
    else:
        e = E.S.newest(text)
        if e.count(E.BLOCK) != 1:
            problems.append(f"the newest entry has «{E.BLOCK}» {e.count(E.BLOCK)} times")
        i = e.find(R.BLOCK)
        nxt = re.search(r"(?m)^\*\*[^*\n]+\*\*", e[i + len(R.BLOCK):]) if i >= 0 else None
        if i < 0 or not nxt or nxt.group(0) != E.BLOCK:
            problems.append(f"the block after «{R.BLOCK}» is «{nxt.group(0) if nxt else '(none)'}», not «{E.BLOCK}»")
        if [r for r, _ in E.repo_lines(text)] != list(E.three()):
            problems.append(f"the block's lines {E.block(text)} are not one per repository in the order {list(E.three())}")
        got = E.reader("follow_up_evals", [text], problems)
        want = {"repos": [norm(E.PORTAL), norm(E.OTRA), norm(E.API)]}
        if got is not None and (not isinstance(got, dict) or {"repos": [norm(r) for r in got.get("repos") or []]} != want):
            problems.append(f"follow_up_evals gives {got}, not {want}")
    old = R.entry(R.ROWS, [R.PORTAL])
    f = E.V.reader("follow_up_evals", problems)
    if f is not None:
        got = E.V.call(f, [old], problems, "follow_up_evals(an entry without the block)")
        if got is not None:
            problems.append(f"follow_up_evals over an entry without «{E.BLOCK}» gives {got}, not None")
    h, sec = E.card(E.dv_with(None), problems)
    if sec is not None:
        t = P59.text_of(sec)
        if not any(x in t for x in R.FOLLOW):
            problems.append(f"without the block, the card does not give the sentence «{R.FOLLOW[0]}»: {t[:300]}")
        if re.search(r"\d+ evals", t):
            problems.append(f"without the block, the card gives a count: {t[:300]}")
    rep.escenario("El seguimiento lo guarda", problems)


if __name__ == "__main__":
    flow.principal("P113", scenarios)
