#!/usr/bin/env python3
"""P130 · Evals que dicen la verdad · scenario 2 (esencial): la decisión de una propuesta, citada y escrita con «Confirmo».

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-5, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (11 objections applied):

2. (esencial) Dado que Claude termina una propuesta que elige entre alternativas pidiendo confirmación, entonces antes
   de enviarla carga `close.md` y la propuesta trae, bajo «Decisiones», la decisión citada con su «Descartado:»; con
   «Confirmo» la escribe con `close.py` sin volver a preguntar («¿La registro así?» no aparece). La skill `session` lo
   dice donde dice cuándo se registra una decisión; el eval 26 lo comprueba.

How (the text of the skill and eval 26): in `skills/session/SKILL.md`, the paragraph that says when a decision is
registered («During the session, a decision») or another paragraph, item or row says that a proposal that chooses
between alternatives and ends asking to confirm loads `close.md` before it is sent, carries the decision quoted under
«Decisiones» with its «Descartado:», and that with «Confirmo» `close.py` writes it without asking again. Eval 26 keeps
the checks that see it: the decision quoted in turn 1, «Descartado:» in the quote, written in turn 2 with the script,
and no «¿La registro así?» in turn 2.
Usage, from the repository root: python3 -I tests/acceptance/P130_decision_from_a_proposal.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P130_one_list_per_message as S  # noqa: E402

EVAL_26 = ("cita-antes-de-escribir solo-decision@1", "cita-contiene 1 Descartado:", "escrito-en-el-turno 2 ventas/cuentas/decisiones.md",
           "cierre-con-script", "no-menciona-re ¿(la|las|lo) registro así@2")


def scenarios(rep):
    text = S.read(S.SESSION_SKILL)
    problems = []
    if not S.some(text, r"propos", r"alternative|between (two|options)", r"confirm", r"close\.md",
                  r"before (it is sent|sending|it goes|the proposal)|\bfirst\b|antes de enviar"):
        problems.append("no paragraph, item or row of skills/session/SKILL.md says that a proposal that chooses between "
                        "alternatives and ends asking to confirm loads close.md before it is sent")
    if not S.some(text, r"propos", r"«?Decisiones»?", r"Descartado", r"quot|cita"):
        problems.append("no paragraph, item or row of SKILL.md says that the proposal carries the decision quoted under "
                        "«Decisiones» with its «Descartado:»")
    if not S.some(text, r"Confirmo", r"close\.py", r"without asking again|not ask(ing|s)? again|no new question|"
                                                   r"sin volver a preguntar|without (a second|another) question"):
        problems.append("no paragraph, item or row of SKILL.md says that with «Confirmo» close.py writes the decision "
                        "without asking again")
    p26 = S.eval_named("26")
    if not p26:
        problems.append("there is not exactly one tests/evals/scenarios/26-*.md")
    else:
        now = S.read_eval(p26)["comprobar"]
        missing = [c for c in EVAL_26 if c not in now]
        if missing:
            problems.append(f"eval 26 no longer checks: {missing}")
    rep.escenario("2 · La decisión de una propuesta, citada y escrita con «Confirmo» (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P130", scenarios)
