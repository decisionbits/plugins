#!/usr/bin/env python3
"""P130 · Evals que dicen la verdad · scenario 4: el `Estatus` del área, solo cuando su responsable lo pide.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-5, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (11 objections applied):

4. Dado `writing.md`, entonces dice, como `close-raro.md`, que el `Estatus` del área se reescribe solo cuando su
   responsable lo pide; ya no «al cierre de sesión».

How (the text): in `skills/conventions/writing.md`, prohibition 5 («Do not touch files outside the active project») and
the paragraph of the area's `Estatus` («the area's executive summary») say that the area's `Estatus` is rewritten when
its responsible asks, and neither says it is written at a session close («at session close», «by the close of a
session»). Prohibition 5 keeps the rest of its exceptions (the project's line and its vigente deliverables, the board's
update, the maintenance's fixes) and that the area's `Estatus` belongs only to its responsible. `close-raro.md` still
says it is rewritten only when its responsible asks (regression).
Usage, from the repository root: python3 -I tests/acceptance/P130_area_status_on_request.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P130_one_list_per_message as S  # noqa: E402

AT_CLOSE = r"(at|on|in) (the |a )?session('s)? clos|close of a session|session close|at (the )?clos(e|ing)\b|al cierre"
ASKS = r"(when|only when|if) (its|the area's|their) responsible asks|cuando su responsable lo pide"
NOT = r"\bnot\b|\bnever\b|no longer|\bnor\b|ya no|\bno\b"


def at_close(text):
    """The sentences that have it written at a session close, without denying it («not at the close» is not one)."""
    return [s.strip() for s in re.split(r"(?<=[.;])\s+", text or "") if re.search(AT_CLOSE, s, re.I) and not re.search(NOT, s, re.I)]


def scenarios(rep):
    text = S.read(S.WRITING)
    problems = []
    rule5 = [u for u in S.units(text) if re.match(r"\s*5\. Do not touch files outside the active project", u)]
    if len(rule5) != 1:
        problems.append("writing.md has no prohibition «5. Do not touch files outside the active project…»")
    else:
        r = rule5[0]
        m = re.search(r"`Estatus` of (that|its|the) `?area\.md`?[^,;]*", r)
        if not m:
            problems.append("prohibition 5 no longer names the `Estatus` of the area.md among its exceptions")
        else:
            if at_close(m.group(0)):
                problems.append(f"prohibition 5 still lets the area's Estatus be written at session close: «{m.group(0).strip()}»")
            if not re.search(ASKS, m.group(0), re.I):
                problems.append(f"prohibition 5 does not say the area's Estatus is written when its responsible asks: «{m.group(0).strip()}»")
        for what, p in (("the project's line and its vigente deliverables", r"line[^.]{0,80}vigente deliverables"),
                        ("the board's update", r"board"), ("the maintenance's fixes", r"maintenance"),
                        ("that the area's Estatus belongs only to its responsible", r"area's `Estatus` belongs only to its responsible")):
            if not re.search(p, r, re.I):
                problems.append(f"prohibition 5 no longer keeps {what}")
    para = [u for u in S.units(text) if re.search(r"area's executive summary", u)]
    if not para:
        problems.append("writing.md has no paragraph of the area's `Estatus` («the area's executive summary»)")
    else:
        for u in para:
            for hit in at_close(u):
                problems.append(f"the paragraph of the area's Estatus still has it written at a session close: «{hit[:200]}»")
            if not re.search(ASKS, u, re.I):
                problems.append("the paragraph of the area's Estatus does not say it is rewritten when its responsible asks")
    rare = S.section(S.read(S.CLOSE_RARE), "The area's `Estatus`")
    if not re.search(r"rewritten only when its responsible asks", rare, re.I):
        problems.append("close-raro.md no longer says the area's Estatus is rewritten only when its responsible asks")
    rep.escenario("4 · El Estatus del área, solo cuando su responsable lo pide", problems)


if __name__ == "__main__":
    flow.principal("P130", scenarios)
