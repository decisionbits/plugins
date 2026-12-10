#!/usr/bin/env python3
"""P100 · The close reminds the follow-up (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-08; version 2.2.8).

Text in skills/session/close.md, no new script: the close uses the existing follow_up.py. The follow-up stays on
request and never at opening.

1. (esencial) La sesión movió una pieza: el cierre lo recuerda.
2. (esencial) Unido al cerrar, por quien sea: lo corre el cierre. Narrowed by P119 (2.3.5, decisionbits-product/plugin
   #2026-12-09-4, which replaces #2026-12-07-4): it was «Unió en la sesión, con el repositorio conectado con escritura».
3. Un seguimiento que falla no para el cierre.
4. Sin unir al cerrar: solo la línea. Narrowed by P119: it was «Abrió o revirtió, o unió sin escritura: solo la línea»;
   a merged revert now counts as merged, and write access is no longer asked.
5. Sin seguimiento todavía.
6. Nada que recordar.

What carries it is the plugin's text, so the test reads close.md with the near() of P89, as P99 does; the two lines the
close gives are checked word for word. Usage, from the repository root:
python3 -I tests/acceptance/P100_close_reminds_follow_up.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P89_texts_for_threads as P89  # noqa: E402

Q = "[\"“”]"
LINE1 = r"El seguimiento es del <fecha de su entrada más reciente>; di " + Q + "seguimiento" + Q + " para actualizarlo"
LINE5 = r"No hay seguimiento todavía; di " + Q + "seguimiento" + Q + " para hacer el primero"
FU = r"(follow-up|follow_up|seguimiento)"


def scenarios(rep):
    near = P89.near
    close = P89.read(P89.SESSION / "close.md")

    # 1
    p = []
    if not re.search(LINE1, close):
        p.append("close.md does not carry word for word «El seguimiento es del <fecha de su entrada más reciente>; di "
                 "\"seguimiento\" para actualizarlo»")
    if not near(close, LINE1, r"«Desarrollo»", r"open\w*", r"merg\w*", r"revert\w*", r"pull request",
                r"(names?|naming) a piece|piece of the plan"):
        p.append("close.md does not say the line is given when, in a project with «Desarrollo», the session opened, "
                 "merged or reverted a pull request whose title names a piece of the plan")
    if not near(close, LINE1, r"(ends?|last line|at the end)", r"(under|below|after) the box"):
        p.append("close.md does not say the close's answer ends with that line, under the box")
    rep.escenario("La sesión movió una pieza: el cierre lo recuerda (esencial)", p)

    # 2
    p = []
    if not near(close, r"follow_up\.py", r"--save", r"merg\w*", r"whoever merged|already merged",
                r"(without|no) (asking for )?(another|a second|other|a new) yes"):
        p.append("close.md does not say that when a piece's pull request the session moved is merged at the close, "
                 "whoever merged it, the close runs follow_up.py --save without asking for another yes")
    if not near(close, r"follow_up\.py", r"after", r"written", r"(returned|given back|goes back|sent back)"):
        p.append("close.md does not say the follow-up runs after the close is written and returned")
    if not near(close, r"follow_up\.py|seguimiento\.md", r"seguimiento\.md", r"folder", r"row", r"box",
                r"no (reminder )?line|without the (reminder )?line|(does not|doesn't) give the line"):
        p.append("close.md does not say it returns seguimiento.md to the folder, adds its row to the close's box and "
                 "gives no reminder line")
    if not near(close, FU, r"never[^.]{0,30}at (the )?opening|not[^.]{0,30}at (the )?opening"):
        p.append("close.md does not say the follow-up never runs at the opening")
    rep.escenario("Unido al cerrar, por quien sea: lo corre el cierre (esencial)", p)

    # 3
    p = []
    if not near(close, FU, r"(exits?|salida)( with| code)? 3", r"(exits?|salida)( with| code)? 4", r"GitHub[^.]{0,40}(refuses|rejects|declines)|(refused|rejected) by GitHub",
                r"nothing[^.]{0,40}(is )?saved|saves nothing"):
        p.append("close.md does not say that a follow-up that exits with 3, with 4 or is refused by GitHub saves nothing")
    if not near(close, FU, r"(exits?|salida)( with| code)? 3", r"already (written|returned)|(stays|is) written", r"one line",
                r"could not (be )?read|cannot read|what it (did|could) not read", r"line|El seguimiento es del"):
        p.append("close.md does not say that then the close is already written and returned, and the answer says in one "
                 "line what could not be read and gives the line of scenario 1")
    rep.escenario("Un seguimiento que falla no para el cierre", p)

    # 4
    p = []
    if not near(close, FU, r"still open|closed without (being )?merg\w*",
                r"(does not|doesn't|never|not) (run|runs)[^.]{0,40}" + FU + "|" + FU + r"[^.]{0,40}(is not|isn't) run",
                r"connects? nothing|(does not|doesn't|never) connect", r"only[^.]{0,30}line"):
        p.append("close.md does not say that when no piece's pull request the session moved is merged at the close (still "
                 "open, or closed without merging), the close does not run the follow-up nor connect anything, and only "
                 "gives a line")
    rep.escenario("Sin unir al cerrar: solo la línea", p)

    # 5
    p = []
    if not re.search(LINE5, close):
        p.append("close.md does not carry word for word «No hay seguimiento todavía; di \"seguimiento\" para hacer el "
                 "primero»")
    if not near(close, LINE5, r"seguimiento\.md", r"list\w*|folder"):
        p.append("close.md does not say that line is given when entregables/seguimiento.md is not in the folder's "
                 "listing")
    rep.escenario("Sin seguimiento todavía", p)

    # 6
    p = []
    if not near(close, FU, r"names? no piece|(does not|doesn't) name (a|any) piece|no piece",
                r"(none|no pull request)", r"without[^.]{0,30}«Desarrollo»|no «Desarrollo»",
                r"(says|said) nothing|nothing (is said )?(of|about)|no line"):
        p.append("close.md does not say that a session that touched no piece's pull request (one naming no piece, or "
                 "none), or a project without «Desarrollo», says nothing of the follow-up at the close")
    rep.escenario("Nada que recordar", p)


if __name__ == "__main__":
    flow.principal("P100", scenarios)
