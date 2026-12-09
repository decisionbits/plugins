#!/usr/bin/env python3
"""P109 · El seguimiento lee la verificación · scenario 11: la cuenta de cada hueco.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»):

11. La cuenta de cada hueco. Dados los huecos de «Huecos aceptados», entonces la entrada gana el bloque «**Huecos
    aceptados:**», una línea por hueco con lo que lo cubre, su vencimiento y cuántos pull requests unidos se apoyaron
    en él; uno vencido a la fecha del seguimiento dice «vencido»; una cita unida cuando el hueco ya había vencido dice
    «citado ya vencido: #n»; uno citado que no está en la configuración, «no está en la configuración». Una línea
    final, «sin hueco que lo cubra: #n», nombra los «no se pudo verificar · <motivo>» que se unieron. Sin sección y sin
    citas, no hay bloque. Si la lista de pull requests no se leyó entera, lo dice. El código de salida no cambia.

How: as P109_verification_of_each_piece.py runs follow_up.py (--save), with `ventas/portal/entregables/
configuracion.md` made from the kit's template with «Huecos aceptados» filled (P108_the_cited_gap_is_checked.py): H1
(covered by «La verificación en local», vence in a year), H2 («Las capturas de la vista previa», vence 2026-11-30) and
H3 («Una revisión a mano», vence 2026-11-20). Merged pull requests: #40 and #41 cite H1, #42 cites H1 but is open, #43
cites H2 (merged 2026-11-22), #44 cites H3 (merged 2026-11-25, after it expired), #45 cites H9, which the configuration
does not have, and #46 says «no se pudo verificar · el entorno de prueba no arrancó».
- exit 0, and the saved entry has the block, read up to the next «**…**» heading;
- the line of H1 (the one that names H1 as a word) has its cover, its date and the number 2 (#42 is open), and not
  «vencido»; H2's, its cover, 2026-11-30, the number 1 and «vencido»; H3's, «citado ya vencido: #44»; a line with H9
  and «no está en la configuración»;
- the block's last line has «sin hueco que lo cubra:» and names #46, and not #40 nor #41;
- without configuracion.md and with pull requests that cite nothing (only «verificada»), no block;
- the exit code is the same with and without the configuration: 0 with the whole list; and with `--pages 1` and the
  list of 100 pull requests (the cited ones and closed ones to fill it), which follow_up.py cannot read whole, the
  same code with and without it, and the block (in its standard output, since nothing is saved) has a line that says
  the list was not read whole («entera», «complet…», «cortad…», «sin leer», or «pasa de N páginas»).
A number is read as a whole number on its own (not inside a date, «#44» or «H1»).
Usage, from the repository root: python3 -I tests/acceptance/P109_count_of_each_gap.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P108_the_cited_gap_is_checked as C  # noqa: E402  (the configuration with «Huecos aceptados», the dates)
import P109_verification_of_each_piece as B  # noqa: E402  (the pull requests, the run, how the entry is read)

BLOCK = "**Huecos aceptados:**"
COVERS = {"H1": "La verificación en local", "H2": "Las capturas de la vista previa", "H3": "Una revisión a mano"}
WHOLE = re.compile(r"entera|complet|cortad|sin leer|pasa de \d+ p[aá]gina", re.I)


def gaps():
    return [("H1", "El pago real", COVERS["H1"], C.day(365), "Ana Pérez"),
            ("H2", "Las capturas de la tienda", COVERS["H2"], "2026-11-30", "Ana Pérez"),
            ("H3", "El correo", COVERS["H3"], "2026-11-20", "decisión ventas/portal#2026-11-01-1")]


def cites(why):
    return f"Review: un revisor\nVerificación: no se pudo verificar · {why}\n"


PULLS = [B.pull(40, "P01 · Lista", cites("H1"), B.sha("40"), "2026-11-24T10:00:00Z"),
         B.pull(41, "P02 · Precios", cites("H1"), B.sha("41"), "2026-11-25T10:00:00Z"),
         B.pull(42, "P03 · Pedido", cites("H1"), B.sha("42"), state="open"),
         B.pull(43, "P04 · Pago", cites("H2"), B.sha("43"), "2026-11-22T10:00:00Z"),
         B.pull(44, "P05 · Envío", cites("H3"), B.sha("44"), "2026-11-25T11:00:00Z"),
         B.pull(45, "P06 · Cupones", cites("H9"), B.sha("45"), "2026-11-26T10:00:00Z"),
         B.pull(46, "P07 · Favoritos", cites("el entorno de prueba no arrancó"), B.sha("46"), "2026-11-27T10:00:00Z")]


def number(n):
    return re.compile(rf"(?<![0-9A-Za-z#/-]){n}(?![0-9A-Za-z/-])")


def gap_line(lines, gap):
    return [l for l in lines if re.search(rf"(?<![A-Za-z0-9]){gap}(?![0-9])", l)]


def scenarios(inf):
    problems = []
    config = C.configuration(gaps())
    rc, out, _, text = B.run(PULLS, config=config)
    if rc != 0:
        problems.append(f"follow_up.py --save exited with {rc}, not 0: {G.short(out, 300)}")
    lines = B.block(text, BLOCK) if text else None
    if not lines:
        problems.append(f"the saved entry has no block «{BLOCK}» (or it is empty): {G.short(S_newest(text), 300)}")
    else:
        h1, h2, h3, h9 = (gap_line(lines, g) for g in ("H1", "H2", "H3", "H9"))
        for gap, got, date, n in (("H1", h1, C.day(365), 2), ("H2", h2, "2026-11-30", 1)):
            if not any(COVERS[gap] in l and date in l and number(n).search(l) for l in got):
                problems.append(f"no line of the block has {gap} with its cover «{COVERS[gap]}», {date} and {n} pull "
                                f"request{'s' if n > 1 else ''}: {got}")
        if any("vencido" in l for l in h1):
            problems.append(f"H1, valid for a year, says «vencido»: {h1}")
        if not any("vencido" in l for l in h2):
            problems.append(f"H2, which expired on 2026-11-30, does not say «vencido»: {h2}")
        if not any("citado ya vencido: #44" in l for l in h3):
            problems.append(f"H3, cited by #44 when it had already expired, does not say «citado ya vencido: #44»: {h3}")
        if not any("no está en la configuración" in l for l in h9):
            problems.append(f"H9, cited by #45 and not in the configuration, has no line with «no está en la configuración»: {h9}")
        last = lines[-1]
        if "sin hueco que lo cubra:" not in last or not re.search(r"#46(?![0-9])", last):
            problems.append(f"the block's last line is «{last}», not «sin hueco que lo cubra: #46»")
        elif re.search(r"#4[01](?![0-9])", last):
            problems.append(f"«sin hueco que lo cubra» names a pull request covered by H1: «{last}»")
    rc2, out2, _, text2 = B.run(PULLS)
    if rc2 != rc:
        problems.append(f"follow_up.py exits with {rc} with the configuration's gaps and {rc2} without it")
    quiet = [B.pull(50, "P01 · Lista", "Verificación: verificada · 5050505\n", B.sha("50"))]
    _, out3, _, text3 = B.run(quiet)
    if text3 is not None and BLOCK in S_newest(text3):
        problems.append(f"without configuracion.md and without citations, the entry has the block «{BLOCK}»")
    fill = [B.pull(n, f"Cambio de prueba {n}", "", B.sha(str(n)), None) for n in range(100, 200 - len(PULLS))]   # closed
    rc4, out4, _, _ = B.run(PULLS + fill, config=config, args=["--pages", "1"])
    rc5, _, _, _ = B.run(PULLS + fill, args=["--pages", "1"])
    if rc4 != rc5:
        problems.append(f"with the list not read whole, follow_up.py exits with {rc4} with the gaps and {rc5} without them")
    lines = B.block(out4, BLOCK)
    if not lines:
        problems.append(f"with the list not read whole, the entry printed has no block «{BLOCK}»: {G.short(out4, 300)}")
    elif not any(WHOLE.search(l) for l in lines):
        problems.append(f"with the list not read whole, the block «{BLOCK}» does not say it: {lines}")
    inf.escenario("La cuenta de cada hueco", problems)


def S_newest(text):
    return B.S.newest(text or "")


if __name__ == "__main__":
    flow.principal("P109", scenarios)
