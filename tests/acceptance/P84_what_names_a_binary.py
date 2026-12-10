#!/usr/bin/env python3
"""P84 · What is left over and the binaries nobody names, in the maintenance · scenarios 4, 5 and 7 (what names a
binary).

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 (decisionbits-product/plugin#2026-12-10), for version 2.3.7 (F23):

4. Given `entregables/marca/` with three images and «`marca/`» written in a deliverable's `.md`, when the maintenance
   runs, then those three count as named; given only «`entregables/`» or «`submarca/`» written, they do not.
5. Given `logo.png` written only as «mi-logo.png» or «logo.png.bak», when the maintenance runs, then `logo.png` counts
   as unnamed; given `Propuesta final.pdf` written as «Propuesta%20final.pdf», or a name with an accent written in the
   other Unicode form, then it counts as named.
7. Given a binary named only in the body of `taller/notas.md`, or only in an archived `decisiones-2026.md`, when the
   maintenance runs, then it still counts as unnamed.

How: as P84_leftovers_and_binaries.py, whose root, run and reading of BINARIES it uses. In 5 the accented name is
`diseño.pdf`, stored in decomposed form (NFD) and written in the composed one (NFC) in `proyecto.md`. In 7 the archived
`decisiones-2026.md` sits beside the live `decisiones.md`, which says «Archivado: decisiones-2026.md», as the method
archives it. How it is read is in SUMMARY.md, section P84.
Usage, from the repository root: python3 -I tests/acceptance/P84_what_names_a_binary.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys, unicodedata

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P84_leftovers_and_binaries as A  # noqa: E402  (the root, the run, how BINARIES is read)

CAMPANA = [("ventas", "campana", "Ana Pérez")]
IMAGES = ["isotipo.png", "logotipo.png", "paleta.jpg"]


def marca(written):
    files = {f"ventas/campana/entregables/marca/{n}": "x" for n in IMAGES}
    files["ventas/campana/entregables/guia-de-marca.md"] = (
        "---\nestado: vigente\nactualizado: 2026-11-20\n---\n# Guía de marca\n\nLas imágenes están en " + written + ".\n")
    return files


def scenario_4(inf):
    p = []
    root = A.root_of(CAMPANA, marca("`marca/`"))
    rc, out = A.maint(root)
    A.ran(p, rc, out, "«marca/» written in a deliverable")
    bins, _ = A.binaries(out)
    if not A.no_block(p, bins, "BINARIES", out):
        if A.lines_naming(bins, "ventas/campana"):
            p.append(f"with «marca/» written in entregables/guia-de-marca.md, BINARIES still has a line for ventas/campana: "
                     f"«{A.said(A.lines_naming(bins, 'ventas/campana'))}»")
    for written in ("`entregables/`", "`submarca/`"):
        root = A.root_of(CAMPANA, marca(written))
        rc, out = A.maint(root)
        A.ran(p, rc, out, f"only «{written}» written")
        bins, parsed = A.binaries(out)
        if not A.no_block(p, bins, "BINARIES", out):
            got = parsed.get("ventas/campana")
            if got is None or got[0] != 3 or sorted(got[2]) != sorted(IMAGES):
                p.append(f"with only «{written.strip('`')}» written, BINARIES does not say «ventas/campana: 3 binaries nothing "
                         f"names ({', '.join(IMAGES)})»: «{A.said(bins)}»")
    inf.escenario("4 · A subfolder named with «/»", p)


def scenario_5(inf):
    p = []
    nfd = unicodedata.normalize("NFD", "diseño.pdf")
    root = A.root_of(CAMPANA, {
        "ventas/campana/entregables/logo.png": "x",
        "ventas/campana/entregables/Propuesta final.pdf": "x",
        f"ventas/campana/entregables/{nfd}": "x",
        "ventas/campana/proyecto.md": "\n## Entregables\n- mi-logo.png y logo.png.bak, del diseñador.\n"
                                      "- [La propuesta](entregables/Propuesta%20final.pdf)\n"
                                      "- " + unicodedata.normalize("NFC", "diseño.pdf") + ": el diseño.\n"})
    rc, out = A.maint(root)
    A.ran(p, rc, out, "logo.png, «Propuesta final.pdf» and diseño.pdf")
    bins, parsed = A.binaries(out)
    if not A.no_block(p, bins, "BINARIES", out):
        got = parsed.get("ventas/campana")
        if got is None or "logo.png" not in got[2]:
            p.append(f"logo.png, written only as «mi-logo.png» and «logo.png.bak», does not count as unnamed: «{A.said(bins)}»")
        text = unicodedata.normalize("NFC", " ".join(A.lines_naming(bins, "ventas/campana")))
        if "Propuesta final.pdf" in text or "Propuesta" in text:
            p.append(f"«Propuesta final.pdf», written as «Propuesta%20final.pdf», counts as unnamed: «{text[:300]}»")
        if "diseño" in text:
            p.append(f"diseño.pdf, stored in NFD and written in NFC, counts as unnamed: «{text[:300]}»")
        if got is not None and (got[0] != 1 or got[1] != "binary"):
            p.append(f"the line of ventas/campana is not «ventas/campana: 1 binary nothing names (logo.png)»: «{text[:300]}»")
    inf.escenario("5 · Name boundaries, URL quoting and Unicode forms", p)


def scenario_7(inf):
    p = []
    root = A.root_of(CAMPANA, {
        "ventas/campana/entregables/plano.dwg": "x",
        "ventas/campana/taller/notas.md": "# Notas\n\nEl plano.dwg es el de la obra.\n",
        "ventas/campana/decisiones.md": "Archivado: decisiones-2026.md\n",
        "ventas/campana/decisiones-2026.md": "---\nestado: vigente\nactualizado: 2026-01-20\n---\n# Decisiones\n\n"
                                             "## 2026-01-20 · El plano\nDecidió: Ana Pérez\nPor qué: plano.dwg es el bueno.\n"})
    rc, out = A.maint(root)
    A.ran(p, rc, out, "plano.dwg named only in taller/notas.md and decisiones-2026.md")
    bins, parsed = A.binaries(out)
    if not A.no_block(p, bins, "BINARIES", out):
        got = parsed.get("ventas/campana")
        if got is None or got[2] != ["plano.dwg"]:
            p.append(f"plano.dwg, named only in the body of taller/notas.md and in the archived decisiones-2026.md, does "
                     f"not count as unnamed: «{A.said(bins)}»")
    inf.escenario("7 · What taller/ and the archive say does not name", p)


def scenarios(inf):
    scenario_4(inf)
    scenario_5(inf)
    scenario_7(inf)


if __name__ == "__main__":
    flow.principal("P84", scenarios)
