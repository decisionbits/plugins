#!/usr/bin/env python3
"""P119 · El seguimiento cuando el PR ya está unido · scenarios 10 to 13.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Adelante con los escenarios»), in
decisionbits-product/plugin/taller/escenarios-F21.md; decided in decisionbits-product/plugin#2026-12-09-4, which replaces
#2026-12-07-4 (P100):

10. Unido al cerrar, seguimiento al cerrar (esencial). Dado un proyecto con «Desarrollo» y una sesión que abrió el PR de
    una pieza, cuando se cierra y ese PR ya está unido, lo uniera quien lo uniera, entonces el cierre corre
    `follow_up.py --save` sin otro sí, después de escribir y devolver el cierre, y en un hilo antes de resolverlo.
    `seguimiento.md` vuelve a la carpeta y suma su fila a la caja.
11. Cómo lo sabe. `follow_up.py` encuentra los PR de las piezas por su título (la regla del plan), sin números recordados
    por la conversación; primero sin `--save`, mira si una pieza que la sesión movió quedó unida o entregada, y solo
    entonces guarda. Basta con leer el repositorio (REST, sin `gh`); no conecta nada. Un repositorio privado sin adjuntar
    va al escenario 13.
12. Sin unir, la línea con el número. Dado un PR que sigue abierto, entonces el cierre da «El PR #N sigue abierto; cuando
    lo unas, di "seguimiento"». Un revert unido cambia el estado de la pieza y cuenta como unido. Un PR cerrado sin unir
    no corre nada.
13. Lo de P100, igual. [failures, --directa, no seguimiento.md: P100's own tests, narrowed in this version.]

How: over close.md with the near() of P89, as P100 does.

Usage, from the repository root: python3 -I tests/acceptance/P119_follow_up_when_merged.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P89_texts_for_threads as P89  # noqa: E402

Q = "[\"“”]"
OPEN_LINE = r"El PR #<n(úmero)?> sigue abierto; cuando lo unas, di " + Q + "seguimiento" + Q


def scenarios(rep):
    near = P89.near
    close = P89.read(P89.SESSION / "close.md")

    p = []
    if not near(close, r"follow_up\.py", r"--save", r"(already )?merged", r"whoever merged|by whoever|whoever it was",
                r"open\w*", r"(without|no) (asking for )?(another|a second|other|a new) yes"):
        p.append("close.md does not say that when a piece's pull request the session opened is already merged at the close, "
                 "whoever merged it, the close runs follow_up.py --save without another yes")
    if not near(close, r"follow_up\.py", r"after", r"written", r"(returned|given back|goes back)", r"thread", r"resolved"):
        p.append("close.md does not say the follow-up runs after the close is written and returned, and in a thread before it is resolved")
    rep.escenario("Unido al cerrar, seguimiento al cerrar (esencial)", p)

    p = []
    if not near(close, r"follow_up\.py", r"title", r"(no|without)[^.]{0,30}(pull request )?numbers"):
        p.append("close.md does not say follow_up.py finds the pieces' pull requests by title, without numbers remembered")
    if not near(close, r"follow_up\.py", r"without --save|first[^.]{0,30}--save", r"unida|merged", r"entregada|delivered"):
        p.append("close.md does not say it first runs without --save and saves only if a piece the session moved is merged or delivered")
    if not near(close, r"follow_up\.py", r"read(ing)?[^.]{0,40}(enough|suffices)", r"(no|not|never)[^.]{0,30}write"):
        p.append("close.md does not say reading the repository is enough, with no write access")
    rep.escenario("Cómo lo sabe", p)

    p = []
    if not re.search(OPEN_LINE, close):
        p.append("close.md does not carry word for word «El PR #<n> sigue abierto; cuando lo unas, di \"seguimiento\"»")
    if not near(close, r"revert\w*", r"merged", r"counts?( as merged)?|as merged"):
        p.append("close.md does not say a merged revert counts as merged")
    if not near(close, r"closed without (being )?merg\w*", r"(runs nothing|nothing (is )?run|does not run)"):
        p.append("close.md does not say a pull request closed without merging runs nothing")
    rep.escenario("Sin unir, la línea con el número", p)


if __name__ == "__main__":
    flow.principal("P119", scenarios)
