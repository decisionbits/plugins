#!/usr/bin/env python3
"""P124 · Los escenarios agrupados por fase · scenarios 9 (esencial), 10 and 11.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, todo», decision card of the thread), for version 2.3.6 (F22),
in decisionbits-product/plugin/taller/escenarios-F22.md:

9. Bajo una fase, una fila que nombra su pieza cuenta para ella (esencial). Dado un `SUMMARY.md` con un título que
   empieza por una fase del plan («## F21 · … (P116 to P120)», con las fases leídas de la tabla «Fases» del plan) y
   filas cuyo título empieza por una pieza del plan («P116 · El título, como primer paso (esencial)»), cuando se cuentan
   los escenarios, entonces cada fila cuenta para la pieza que nombra, con su marca de esencial. Con #201 (título «P116
   + P117 + P118 + P119 + P120 · 2.3.5», último commit 3c745d7, «Verificación: verificada · 3c745d7»), P116 a P120
   salen con su número de escenarios y «verificada».
10. Lo de antes, igual. Bajo un título de pieza («## P115 · …») se cuenta como hoy, para esa pieza, aunque la fila
    empiece por otra. Bajo una fase, una fila que no empieza por una pieza del plan cuenta en el total y para ninguna
    pieza. Bajo un título que no es pieza ni fase del plan («F14B»), no cuenta para ninguna, como hoy.
11. El total no cambia de forma. La línea «N escenarios en M piezas, E esenciales» sigue igual, y cada fila cuenta una
    vez en el total.

How: as P109_verification_of_each_piece.py runs follow_up.py --save over P81's root against P93's fake GitHub, with a
plan of three phases (F1 · Tienda with P01 to P05, F2 · Ofertas with P06 to P10, F3 · Avisos with P11 to P13) and this
summary:
- «## F1 · Tienda (P01 to P05)»: «P01 · Se ve la lista (esencial)», «P01 · Una lista vacía», «P02 · Cada precio
  (esencial)», «Lo de antes sigue» (no piece), «**Added:** Con dos listas» (a control case);
- «## P06 · Cupones»: «Se aplica un cupón (esencial)», «P07 · Un cupón vencido» (it names another piece);
- «## F14B · Extras»: «P08 · Un extra» (a heading the plan does not have).
Merged pull request #71 «P01 + P02 · 2.3.6», «Verificación: verificada · <its head>».
- 9 (esencial): P01 has «2» scenarios and P02 «1»; their «Verificación» is «verificada»;
- 10: P06 has «2» (the row that names P07 stays with P06); P07 and P08 have «—»;
- 11: the line of «Escenarios aprobados» says «6 escenarios en 3 piezas, 3 esenciales» (the unprefixed row under F1
  counts in the total; the control case and the row under F14B do not).
Usage, from the repository root: python3 -I tests/acceptance/P124_rows_under_a_phase.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402  (how the pieces' table is read)
import P93_follow_up_reads_rules as K  # noqa: E402
import P97_finds_the_summary as S  # noqa: E402  (a summary table, the newest entry)
import P109_verification_of_each_piece as B  # noqa: E402  (the pull requests, the routes, the column)

NONE = "—"
PHASE_OF = {p: ("F1" if i < 5 else "F2" if i < 10 else "F3") for i, p in enumerate(B.PIECES)}
PLAN = ("---\nestado: vigente\nactualizado: 2026-11-20\n---\n\n# Plan\n\n## Fases\n"
        "| Fase | Qué podrá hacer quién | Versión | Listo cuando |\n|---|---|---|---|\n"
        "| F1 · Tienda | comprar | 2.3.5 | se compra |\n| F2 · Ofertas | ahorrar | 2.3.6 | se ahorra |\n"
        "| F3 · Avisos | enterarse | 2.3.7 | se entera |\n\n## Piezas\n| Pieza | Fase | Qué entrega |\n|---|---|---|\n"
        + "".join(f"| {p} · {n} | {PHASE_OF[p]} | {n.lower()} |\n" for p, n in zip(B.PIECES, B.NAMES)))
HEAD = "| Título | Situación | Qué pasa |"
SUMMARY = ("# Pruebas de aceptación\n\n## F1 · Tienda (P01 to P05)\n\n"
           + S.table(["P01 · Se ve la lista (esencial)", "P01 · Una lista vacía", "P02 · Cada precio (esencial)",
                      "Lo de antes sigue", "**Added:** Con dos listas"], HEAD)
           + "\n## P06 · Cupones\n\n" + S.table(["Se aplica un cupón (esencial)", "P07 · Un cupón vencido"], HEAD)
           + "\n## F14B · Extras\n\n" + S.table(["P08 · Un extra"], HEAD) + "\n")
PULLS = [B.pull(71, "P01 + P02 · 2.3.6", f"Verificación: verificada · {B.sha('71')[:7]}\n", B.sha("71"))]
LINE = "6 escenarios en 3 piezas, 3 esenciales"


def run():
    gh = K.KitGitHub(B.routes(PULLS, SUMMARY))
    root = G.follow_up_root(None, extra={"ventas/portal/entregables/plan.md": PLAN})
    if not G.FOLLOW_UP.is_file():
        raise flow.Montaje(f"follow_up.py is not at {G.FOLLOW_UP.relative_to(G.REPO)}")
    rc, out, err, ran, asked = G.run([G.FOLLOW_UP, root, G.PORTAL, "--asked-by", "Ana Pérez", "--save"], api=gh.url)
    f = root / G.FOLLOW_UP_PATH
    return rc, out + err, (f.read_text(encoding="utf-8") if f.is_file() else None)


def scenarios(inf):
    rc, out, text = run()
    base = []
    if rc != 0:
        base.append(f"follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
    if text is None:
        base.append("follow_up.py --save left no seguimiento.md")
    head, by_id, _ = V.pieces_table(text) if text else (None, {}, [])
    if text and head is None:
        base.append(f"the entry has no table «| Pieza | …»: {G.short(text, 300)}")
    cell = lambda pid, i: (by_id.get(pid) or [None] * 6)[i] if head else None   # noqa: E731
    sc, ve = (head.index("Escenarios"), head.index("Verificación")) if head and "Verificación" in head else (4, 5)

    p9 = list(base)
    if head:
        for pid, n in (("P01", "2"), ("P02", "1")):
            if cell(pid, sc) != n:
                p9.append(f"{pid}, named by its rows under «## F1 · Tienda (P01 to P05)», has «{cell(pid, sc)}» scenarios, not «{n}»")
            if cell(pid, ve) != "verificada":
                p9.append(f"{pid}'s «Verificación» is «{cell(pid, ve)}», not «verificada» (#71 is verified on its head)")
    inf.escenario("Bajo una fase, una fila que nombra su pieza cuenta para ella (esencial)", p9)

    p10 = list(base)
    if head:
        if cell("P06", sc) != "2":
            p10.append(f"P06 has «{cell('P06', sc)}» scenarios, not «2»: under «## P06 · Cupones» its rows stay with it, even "
                       "one that starts with P07")
        for pid in ("P07", "P08"):
            if cell(pid, sc) != NONE:
                p10.append(f"{pid} has «{cell(pid, sc)}» scenarios, not «{NONE}» (a row under another piece, or under F14B)")
    inf.escenario("Lo de antes, igual", p10)

    p11 = list(base)
    if text is not None:
        entry = S.newest(text)
        if LINE not in entry:
            got = [l for l in entry.split("\n") if "escenario" in l and "pieza" in l]
            p11.append(f"the line of «Escenarios aprobados» does not say «{LINE}»: {got}")
    inf.escenario("El total no cambia de forma", p11)


if __name__ == "__main__":
    flow.principal("P124", scenarios)
