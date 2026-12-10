#!/usr/bin/env python3
"""P123 · La verificación de un PR con varias rondas · scenarios 6 (esencial), 7 and 8.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, todo», decision card of the thread), for version 2.3.6 (F22),
in decisionbits-product/plugin/taller/escenarios-F22.md:

6. Cuenta la última ronda (esencial). Dado un PR unido con varias líneas «Verificación:», una por ronda, cuando se hace
   el seguimiento, entonces la celda «Verificación» de sus piezas sale de la última línea por posición, contando las
   repetidas: «verificada · X», «no pasa · …», «verificada · X» da «verificada». El commit de «verificada · X» se
   compara con el último commit de su rama, como hoy.
7. La última manda, sea cual sea. Si la última línea es «no pasa · …» o «no se pudo verificar · …», la celda dice eso
   aunque una ronda anterior dijera «verificada». Una sola línea se lee como hoy.
8. Lo que no se entiende, igual. Una última línea que no tiene ninguna de las tres formas sigue dando «no se
   entiende». La celda sigue cortada a 200 caracteres y sin otro texto del cuerpo.

How: as P109_verification_of_each_piece.py runs follow_up.py --save over P81's root with its thirteen-piece plan and
summary, against P93's fake GitHub, with these merged pull requests:
- #61 P01: «no pasa · P01 en pantalla», then «verificada · <its head>»: «verificada» (6, esencial);
- #62 P02: «verificada · <head>», «no pasa · 2», «verificada · <head>» (the last repeats the first): «verificada» (6);
- #63 P03: «no pasa · 1», then «verificada · <another commit>»: «verificada en otro commit» (6);
- #64 P04: «verificada · <head>», then «no pasa · 3»: «no pasa · …» with «3» (7);
- #65 P05: «verificada · <head>», then «no se pudo verificar · H2»: «no se pudo verificar · …» with «H2» (7);
- #66 P06: one line, «verificada · <head>»: «verificada» (7, as today);
- #67 P07: «verificada · <head>», then «verificada por Ana»: «no se entiende», never «verificada» (8);
- #68 P08: «verificada · <head>», then a «no pasa · » line of 300 characters ending in «MARCA-FINAL» with a «|», and
  «Notas: SECRETO-RONDAS» in the body: the cell starts «no pasa · », has at most 200 characters, no «MARCA-FINAL», the
  «|» as «/», and the saved follow-up has no «SECRETO-RONDAS» (8).
Usage, from the repository root: python3 -I tests/acceptance/P123_last_round_counts.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P109_verification_of_each_piece as B  # noqa: E402  (the plan, the run, how the column is read)


def head(n):
    return B.sha(str(n))


def v(text):
    return f"Verificación: {text}\n"


LONG = "no pasa · P08 en | pantalla " + "sin estilos " * 25 + "MARCA-FINAL"
PULLS = [
    B.pull(61, "P01 · Lista", "Ronda 1:\n" + v("no pasa · P01 en pantalla") + "Ronda 2:\n" + v(f"verificada · {head(61)[:7]}"), head(61)),
    B.pull(62, "P02 · Precios", v(f"verificada · {head(62)[:7]}") + v("no pasa · 2") + v(f"verificada · {head(62)[:7]}"), head(62)),
    B.pull(63, "P03 · Pedido", v("no pasa · 1") + v("verificada · abcdef1"), head(63)),
    B.pull(64, "P04 · Pago", v(f"verificada · {head(64)[:7]}") + v("no pasa · 3"), head(64)),
    B.pull(65, "P05 · Envío", v(f"verificada · {head(65)[:7]}") + v("no se pudo verificar · H2"), head(65)),
    B.pull(66, "P06 · Cupones", v(f"verificada · {head(66)[:7]}"), head(66)),
    B.pull(67, "P07 · Favoritos", v(f"verificada · {head(67)[:7]}") + v("verificada por Ana"), head(67)),
    B.pull(68, "P08 · Carrito", "Notas: SECRETO-RONDAS\n" + v(f"verificada · {head(68)[:7]}") + v(LONG), head(68)),
]


def scenarios(inf):
    rc, out, _, text = B.run(PULLS)
    base = []
    if rc != 0:
        base.append(f"follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
    if text is None:
        base.append("follow_up.py --save left no seguimiento.md")
    col = B.column(base, "pull requests with several rounds", text) if text else None

    p6 = list(base)
    if col is not None:
        for pid, want in (("P01", "verificada"), ("P02", "verificada"), ("P03", "verificada en otro commit")):
            if col.get(pid) != want:
                p6.append(f"{pid}'s «Verificación» is «{col.get(pid)}», not «{want}» (its last round)")
    inf.escenario("Cuenta la última ronda (esencial)", p6)

    p7 = list(base)
    if col is not None:
        for pid, start, inside in (("P04", "no pasa · ", "3"), ("P05", "no se pudo verificar · ", "H2")):
            got = col.get(pid) or ""
            if not got.startswith(start) or inside not in got:
                p7.append(f"{pid}'s «Verificación» is «{got}», not «{start}…» with «{inside}» (its last round, after a «verificada»)")
        if col.get("P06") != "verificada":
            p7.append(f"P06, with one line, reads «{col.get('P06')}», not «verificada»")
    inf.escenario("La última manda, sea cual sea", p7)

    p8 = list(base)
    if col is not None:
        if col.get("P07") != "no se entiende":
            p8.append(f"P07, whose last line is «verificada por Ana», reads «{col.get('P07')}», not «no se entiende»")
        got = col.get("P08") or ""
        if not got.startswith("no pasa · P08 en / pantalla"):
            p8.append(f"P08's «Verificación» is «{got[:120]}», not «no pasa · P08 en / pantalla…» (the «|» as «/»)")
        if len(got) > 200 or "MARCA-FINAL" in got:
            p8.append(f"P08's «Verificación» has {len(got)} characters: the line is cut at 200")
    if text is not None and "SECRETO-RONDAS" in text:
        p8.append("the saved follow-up keeps «SECRETO-RONDAS», which is in a body but not in its line «Verificación:»")
    inf.escenario("Lo que no se entiende, igual", p8)


if __name__ == "__main__":
    flow.principal("P123", scenarios)
