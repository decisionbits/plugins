#!/usr/bin/env python3
"""P126 · An old «Verificación:» line read as a report · scenarios 12 (esencial), 13, 14, 15 and 16.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 (decisionbits-product/plugin#2026-12-10), for version 2.3.7 (F23), in
decisionbits-product/plugin/taller/escenarios-F23.md. Before 2.3.0 (P108, decisionbits/plugins#196, merged on
2026-12-09T15:19:30Z) the line named a report in the memory. A report line: its first token, without spaces and
optionally between backticks or as the target of a Markdown link, contains «/» and ends in `.md`, and is followed by the
end of the line, a space or «(».

12. (esencial) Given a pull request merged before #196 whose last «Verificación:» line is a report line, when the
    follow-up runs, then the piece's cell is «en su informe · <file name>» (for P41, «en su informe ·
    verificacion-P41-2026-11-27.md»), and the board's card (P110) shows that text as it shows any other cell.
13. Given the same line in a pull request merged after #196, when the follow-up runs, then the cell is «no se entiende».
14. Given a last line «Verificación: lo revisé a mano» or «Verificación: notas.md no existe» (no «/»), when the
    follow-up runs, then the cell is «no se entiende».
15. Given a pull request with a report line and, after it, «verificada · <commit of its head>», when the follow-up
    runs, then the last one counts: «verificada» (P123 holds).
16. Given a report whose file name has «|» or passes 200 characters, when the follow-up runs, then the cell keeps one
    line, with «|» as «/» and cut with «…», like any other cell.

How: as P123_last_round_counts.py and P109_verification_of_each_piece.py, follow_up.py --save over P81's root with
P109's thirteen-piece plan and summary (P10 technical) against P93's fake GitHub, with these merged pull requests
(merged_at in UTC; the cut is merged_at < 2026-12-09T15:19:30Z):
- #41 P01, 2026-11-27, the P41 line «Verificación: shared-memory/plugin-memoria/taller/verificacion-P41-2026-11-27.md
  (Sonnet 5.5, ronda 1: …)»: «en su informe · verificacion-P41-2026-11-27.md» (12);
- #42 P02, 2026-12-09T15:00:00Z, «**Verificación:** `…/verificacion-P02-2026-12-08.md`» (backticks, end of line):
  «en su informe · verificacion-P02-2026-12-08.md» (12);
- #43 P03, 2026-12-01, a Markdown link «[informe](…/verificacion-P03.md) (Opus 5.5)»: «en su informe ·
  verificacion-P03.md» (12);
- #44 P04, 2026-12-09T16:00:00Z, and #45 P05, 2026-12-10, report lines: «no se entiende» (13);
- #46 P06 «lo revisé a mano» and #47 P07 «notas.md no existe», both before: «no se entiende» (14);
- #48 P08, before, a report line and then «verificada · <its head>»: «verificada»; #49 P09, before, «verificada ·
  <its head>» and then a report line: «en su informe · verificacion-P09.md», the last one (15);
- #50 P11, before, «…/verificacion|P11.md»: «en su informe · verificacion/P11.md»; #51 P12, before, a file name of
  250 characters ending «MARCA-FINAL.md»: the cell starts «en su informe · verificacion-», has at most 200
  characters, ends in «…» and has no «MARCA-FINAL» (16). Every row keeps its six cells.
Only the follow-up's cell is checked; the board's card (P110) is seen on the verification on screen.
Usage, from the repository root: python3 -I tests/acceptance/P126_old_verification_line.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P109_verification_of_each_piece as B  # noqa: E402  (the plan, the run, how the column is read)

BEFORE, SAME_DAY_BEFORE, SAME_DAY_AFTER, AFTER = ("2026-12-02T10:00:00Z", "2026-12-09T15:00:00Z",
                                                  "2026-12-09T16:00:00Z", "2026-12-10T09:00:00Z")
P41_FILE = "verificacion-P41-2026-11-27.md"
P41_LINE = f"Verificación: shared-memory/plugin-memoria/taller/{P41_FILE} (Sonnet 5.5, ronda 1: 14 pasan; 0 fallan)\n"
LONG_FILE = "verificacion-" + "larga-" * 38 + "MARCA-FINAL.md"


def head(n):
    return B.sha(str(n))


def v(text):
    return f"Verificación: {text}\n"


PULLS = [
    B.pull(41, "P01 · Lista", "Hecho.\n\n" + P41_LINE, head(41), merged="2026-11-27T12:00:00Z"),
    B.pull(42, "P02 · Precios", "**Verificación:** `ventas/portal/taller/verificacion-P02-2026-12-08.md`\n", head(42),
           merged=SAME_DAY_BEFORE),
    B.pull(43, "P03 · Pedido", v("[informe](ventas/portal/taller/verificacion-P03.md) (Opus 5.5, ronda 2)"), head(43),
           merged="2026-12-01T10:00:00Z"),
    B.pull(44, "P04 · Pago", P41_LINE, head(44), merged=SAME_DAY_AFTER),
    B.pull(45, "P05 · Envío", v("`ventas/portal/taller/verificacion-P05.md`"), head(45), merged=AFTER),
    B.pull(46, "P06 · Cupones", v("lo revisé a mano"), head(46), merged=BEFORE),
    B.pull(47, "P07 · Favoritos", v("notas.md no existe"), head(47), merged=BEFORE),
    B.pull(48, "P08 · Carrito", v("ventas/portal/taller/verificacion-P08.md (ronda 1)") + v(f"verificada · {head(48)[:7]}"),
           head(48), merged=BEFORE),
    B.pull(49, "P09 · Historial", v(f"verificada · {head(49)[:7]}") + v("ventas/portal/taller/verificacion-P09.md"),
           head(49), merged=BEFORE),
    B.pull(50, "P11 · Reseñas", v("ventas/portal/taller/verificacion|P11.md (ronda 1)"), head(50), merged=BEFORE),
    B.pull(51, "P12 · Mapa", v(f"ventas/portal/taller/{LONG_FILE}"), head(51), merged=BEFORE),
]


def expect(p, col, pid, want, why):
    if col.get(pid) != want:
        p.append(f"{pid}'s «Verificación» is «{col.get(pid)}», not «{want}» ({why})")


def scenarios(inf):
    rc, out, _, text = B.run(PULLS)
    base = []
    if rc != 0:
        base.append(f"follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
    if text is None:
        base.append("follow_up.py --save left no seguimiento.md")
    col = B.column(base, "old verification lines", text) if text else None

    p12 = list(base)
    if col is not None:
        expect(p12, col, "P01", f"en su informe · {P41_FILE}", "#41, merged before #196, names its report")
        expect(p12, col, "P02", "en su informe · verificacion-P02-2026-12-08.md",
               "#42, merged before #196 the same day, names its report between backticks")
        expect(p12, col, "P03", "en su informe · verificacion-P03.md", "#43, merged before #196, names it as a link's target")
    inf.escenario("12 · A report line before #196 (esencial)", p12)

    p13 = list(base)
    if col is not None:
        expect(p13, col, "P04", "no se entiende", "#44 was merged after #196, the same day")
        expect(p13, col, "P05", "no se entiende", "#45 was merged after #196")
    inf.escenario("13 · The same line after #196", p13)

    p14 = list(base)
    if col is not None:
        expect(p14, col, "P06", "no se entiende", "«lo revisé a mano» is not a report line")
        expect(p14, col, "P07", "no se entiende", "«notas.md no existe» has no «/»")
    inf.escenario("14 · A line that is not a report", p14)

    p15 = list(base)
    if col is not None:
        expect(p15, col, "P08", "verificada", "its last line is «verificada · <its head>», after the report")
        expect(p15, col, "P09", "en su informe · verificacion-P09.md", "its last line is the report, after «verificada»")
    inf.escenario("15 · The last line counts", p15)

    p16 = list(base)
    if col is not None:
        expect(p16, col, "P11", "en su informe · verificacion/P11.md", "the «|» of its file name as «/»")
        got = col.get("P12") or ""
        if not got.startswith("en su informe · verificacion-larga-"):
            p16.append(f"P12's «Verificación» is «{got[:120]}», not «en su informe · verificacion-larga-…»")
        if len(got) > 200 or "MARCA-FINAL" in got or not got.endswith("…"):
            p16.append(f"P12's «Verificación» has {len(got)} characters and ends «{got[-20:]}»: not cut at 200 with «…»")
    inf.escenario("16 · A file name with «|» or too long", p16)


if __name__ == "__main__":
    flow.principal("P126", scenarios)
