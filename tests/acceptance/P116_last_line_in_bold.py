#!/usr/bin/env python3
"""P116 · El título y la línea final se ven · scenarios 2 and 3.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Adelante con los escenarios»), in
decisionbits-product/plugin/taller/escenarios-F21.md:

2. La línea final resaltada (esencial). Dada una apertura completa, entonces la RESPONSE de `open.py` imprime la línea en
   negrita entera, «**Sesión abierta en decisionbits-product/plugin · con su diseño, su plan, sus decisiones y su último
   seguimiento**», y la sesión la pone como último bloque de la apertura, en su propio párrafo, antes del trabajo pedido
   si lo hay. Al abrir un segundo proyecto en la misma conversación, sale su línea con la misma forma.
3. Lo de antes, igual. Fuera de los hilos, la línea «Decisionbits · trayendo el contexto…» antes de la primera llamada y
   la línea final con la misma forma. Con `--directa` y en la tarea programada, igual que P115 (escenario 7).

How: open.py as P115_project_left_open.py runs it, over P87's sample root: ventas/portal's RESPONSE carries the line
wrapped whole in «**», and ventas/campana (the second project) the same form; the minimal opening carries none.
session/SKILL.md says the line goes as the opening's last block, in its own paragraph, before the work asked for.
Scenario 3's «as P115» is P115's own tests, which stay active.

Usage, from the repository root: python3 -I tests/acceptance/P116_last_line_in_bold.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P87_opening_reads_less as O  # noqa: E402
import P115_project_left_open as L  # noqa: E402
import P115_card_from_the_first_call as C  # noqa: E402
import P102_direct_opening as D  # noqa: E402


def bold(p, what, root, project, line):
    rc, out = L.run(root, project, "--cuenta", O.ANA)
    if rc != 0:
        p.append(f"{what}: open.py exited with {rc}: {out.strip()[-200:]}")
        return
    resp = O.response(out)
    if f"**{line}**" not in resp:
        got = [l.strip() for l in resp.splitlines() if L.LINE in l]
        p.append(f"{what}: RESPONSE does not carry «**{line}**» (it has {got or 'no such line'})")


def scenarios(rep):
    p = []
    root = O.write_root()
    bold(p, "ventas/portal", root, "ventas/portal",
         "Sesión abierta en ventas/portal · con su diseño, su plan, sus decisiones y su último seguimiento")
    bold(p, "ventas/campana, the second project", root, "ventas/campana",
         "Sesión abierta en ventas/campana · con sus decisiones y sus sesiones")
    sk = C.skill()
    if not D.near(sk, r"Sesión abierta", r"bold", r"last block", r"(own|its own) paragraph", r"before the work"):
        p.append("session/SKILL.md does not say the line goes in bold as the opening's last block, in its own paragraph, "
                 "before the work asked for")
    rep.escenario("La línea final resaltada (esencial)", p)

    p = []
    rc, out = L.run(root, "--minima", "--cuenta", O.ANA)
    if rc != 0:
        p.append(f"the minimal opening: open.py exited with {rc}: {out.strip()[-200:]}")
    elif L.LINE in O.response(out):
        p.append("the minimal opening carries a «Sesión abierta en» line")
    if f"«{C.OUTSIDE_LINE}»" not in C.notice():
        p.append(f"the notice no longer carries «{C.OUTSIDE_LINE}»")
    rep.escenario("Lo de antes, igual", p)


if __name__ == "__main__":
    flow.principal("P116", scenarios)
