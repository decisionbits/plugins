#!/usr/bin/env python3
"""P84 · What is left over and the binaries nobody names, in the maintenance · scenarios 8 and 10 (reach and cap).

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 (decisionbits-product/plugin#2026-12-10), for version 2.3.7 (F23):

8. Given an account that is not the context owner, when the maintenance runs, then LEFTOVERS and BINARIES cover only
   its areas, and a restricted project it does not lead appears in neither, not even by its count.
10. Given more lines than `--tope`, when it runs with the default cap, then the block ends in «… and N more (the whole
    topic: --tema SOBRANTES)», and `--tema SOBRANTES` and `--tema BINARIOS` print each whole.

How: as P84_leftovers_and_binaries.py, whose root, run and reading of the blocks it uses. In 8 the account is Pedro
Gil's, owner of `compras` and not the context owner; `ventas/campana` (Ana Pérez's area), `compras/licitacion` (his) and
`compras/reservado` (restricted, led by Rosa Díaz) each have a leftover and an unnamed binary. In 10 the default cap is
10 and there are twelve leftovers and twelve projects with an unnamed binary; the BINARIES block ends the same way with
«--tema BINARIOS». How it is read is in SUMMARY.md, section P84.
Usage, from the repository root: python3 -I tests/acceptance/P84_reach_and_cap.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P84_leftovers_and_binaries as A  # noqa: E402  (the root, the run, how the blocks are read)


def scenario_8(inf):
    p = []
    projects = [("ventas", "campana", "Ana Pérez"), ("compras", "licitacion", "Pedro Gil"),
                ("compras", "reservado", "Rosa Díaz", "restringido")]
    files = {}
    for area, slug, *_ in projects:
        files[f"{area}/{slug}/entregables/.~lock.oferta-{slug}.docx#"] = "x"
        files[f"{area}/{slug}/entregables/plano-{slug}.png"] = "x"
    root = A.root_of(projects, files)
    rc, out = A.maint(root, A.PEDRO)
    A.ran(p, rc, out, "Pedro Gil's account")
    left = A.lines_of(out, "LEFTOVERS")
    bins, parsed = A.binaries(out)
    if not A.no_block(p, left, "LEFTOVERS", out):
        if not A.lines_naming(left, "compras/licitacion/entregables/.~lock.oferta-licitacion.docx#"):
            p.append(f"LEFTOVERS does not list compras/licitacion's lock file, of Pedro's area: «{A.said(left)}»")
    if not A.no_block(p, bins, "BINARIES", out):
        if "compras/licitacion" not in parsed:
            p.append(f"BINARIES has no line for compras/licitacion, of Pedro's area: «{A.said(bins)}»")
    for name, lines in (("LEFTOVERS", left), ("BINARIES", bins)):
        for other in ("ventas", "reservado", "restric"):
            if A.lines_naming(lines, other):
                p.append(f"for Pedro's account, {name} says «{other}»: «{A.said(A.lines_naming(lines, other))}»")
    inf.escenario("8 · Another account sees only its areas", p)


def scenario_10(inf):
    p = []
    projects = [("ventas", f"p{i:02d}", "Ana Pérez") for i in range(1, 13)]
    files = {f"ventas/p01/entregables/.~lock.d{i:02d}.docx#": "x" for i in range(1, 13)}
    files.update({f"ventas/p{i:02d}/entregables/imagen{i:02d}.png": "x" for i in range(1, 13)})
    root = A.root_of(projects, files)
    rc, out = A.maint(root)
    A.ran(p, rc, out, "twelve leftovers and twelve projects with a binary")
    for name, topic in (("LEFTOVERS", "SOBRANTES"), ("BINARIES", "BINARIOS")):
        lines = A.lines_of(out, name)
        if A.no_block(p, lines, name, out):
            continue
        want = f"… and 2 more (the whole topic: --tema {topic})"
        if not lines or lines[-1] != want or len(lines) != 11:
            p.append(f"with the default cap, {name} does not show ten lines and end in «{want}»: "
                     f"{len(lines)} lines, the last «{lines[-1] if lines else ''}»")
        rc, out_t = A.maint(root, A.ANA, "--tema", topic)
        A.ran(p, rc, out_t, f"--tema {topic}")
        whole = A.lines_of(out_t, name)
        if A.no_block(p, whole, name, out_t):
            continue
        if len(whole) != 12 or any(l.startswith("… and") for l in whole):
            p.append(f"--tema {topic} does not print {name} whole (twelve lines, no «… and N more»): "
                     f"{len(whole)} lines, the last «{whole[-1] if whole else ''}»")
    inf.escenario("10 · The cap, and each topic whole", p)


def scenarios(inf):
    scenario_8(inf)
    scenario_10(inf)


if __name__ == "__main__":
    flow.principal("P84", scenarios)
