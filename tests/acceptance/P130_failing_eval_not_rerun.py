#!/usr/bin/env python3
"""P130 · Evals que dicen la verdad · scenario 6 (esencial): un eval que falla no se repite hasta que pase.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-5, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (11 objections applied):

6. (esencial) Dado un eval que falla, entonces no se repite hasta que pase: se lee el turno donde falla y se decide si
   es una comprobación desfasada (se arregla el eval, con el antes y después a quien acepta), un fallo del producto (se
   arregla el plugin) o un parpadeo (se arregla, o se borra con el sí de quien acepta). `SUMMARY.md` y `README.md` lo
   dicen así, como la regla del `CLAUDE.md`.

Definitions approved with the scenarios: «Comprobación desfasada»: la que pide algo que el diseño de hoy ya no hace.
«Fallo del producto»: lo que el diseño de hoy pide y el plugin no hace. «Parpadeo»: lo que pasa y falla sin cambiar nada.

How (the texts): in `tests/evals/SUMMARY.md` and in `tests/evals/README.md`, each: that a failing eval is not run again
until it passes; that the turn where it fails is read; the three causes within one stretch of text (a stale check, a
product failure, a flicker); a stale check is fixed in the eval with its before and after to whoever accepts; a product
failure, in the plugin; a flicker is fixed or deleted with the yes of whoever accepts. Neither says any longer that a
failing eval is run again before calling it broken.
Usage, from the repository root: python3 -I tests/acceptance/P130_failing_eval_not_rerun.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P130_one_list_per_message as S  # noqa: E402

RERUN_OLD = r"(run|ran|repeat\w*)[^.]{0,30}\bagain\b[^.]{0,40}before calling it broken|run it again once|is run again before"
NOT_RERUN = (r"(is |are )?(not|never) (be )?(re-?run|run again|repeated|retried)|no se repite|without (re-?running|running it again|repeating)")
UNTIL = r"until it passes|until (it is |it turns )?green|hasta que pase"
STALE = r"stale|out[- ]of[- ]date|outdated|desfasad"
PRODUCT = r"product('s)? failure|failure of the product|fallo del producto|the product fail"
FLICKER = r"flicker|parpade|flak"
WHOEVER = r"whoever accepts|quien acepta"


def scenarios(rep):
    problems = []
    for name, p in (("tests/evals/SUMMARY.md", S.EVALS_SUMMARY), ("tests/evals/README.md", S.EVALS_README)):
        t = S.read(p)
        for m in re.finditer(RERUN_OLD, t, re.I):
            if re.search(r"\b(not|never|no longer)\b[^.]{0,20}$", t[max(0, m.start() - 25):m.start()] + m.group(0)[:12], re.I):
                continue   # «is not run again before…» denies it
            problems.append(f"{name} still says a failing eval is run again: «{m.group(0)[:120]}»")
        if not S.near(t, NOT_RERUN, UNTIL):
            problems.append(f"{name} does not say that a failing eval is not run again until it passes")
        if not S.near(t, NOT_RERUN, r"turn", r"read|lee"):
            problems.append(f"{name} does not say that the turn where it fails is read")
        if not S.near(t, STALE, PRODUCT, FLICKER):
            problems.append(f"{name} does not name the three causes together: a stale check, a product failure, a flicker")
        if not S.near(t, STALE, r"(fix|correct|update)\w*[^.]{0,30}\beval\b|\beval\b[^.]{0,30}(is |gets )?(fixed|corrected|updated)",
                      r"before and after|before/after|antes y despu", WHOEVER, span=300):
            problems.append(f"{name} does not say that a stale check is fixed in the eval, with its before and after to whoever accepts")
        if not S.near(t, PRODUCT, r"(fix|correct)\w*[^.]{0,30}\bplugin\b|\bplugin\b[^.]{0,30}(is )?(fixed|corrected)|arregla el plugin", span=300):
            problems.append(f"{name} does not say that a product failure is fixed in the plugin")
        if not S.near(t, FLICKER, r"fix|arregl", r"delet|remov|borr", WHOEVER, span=300):
            problems.append(f"{name} does not say that a flicker is fixed, or deleted with the yes of whoever accepts")
    rep.escenario("6 · Un eval que falla no se repite hasta que pase (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P130", scenarios)
