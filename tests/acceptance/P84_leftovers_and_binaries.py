#!/usr/bin/env python3
"""P84 · What is left over and the binaries nobody names, in the maintenance · scenarios 1 (esencial), 2, 3 (esencial),
6 and 11.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 (decisionbits-product/plugin#2026-12-10), for version 2.3.7 (F23), in
decisionbits-product/plugin/taller/escenarios-F23.md, with its definitions of «Leftover», «Binary», «Named» and «Output»:

1. (esencial) Given a project `clientes/defrut` with `entregables/.~lock.propuesta.docx#`, when the maintenance runs,
   then LEFTOVERS lists `clientes/defrut/entregables/.~lock.propuesta.docx#` with the project's owner, and nothing is
   deleted.
2. Given `~$plan.xlsx` in `taller/` and `.~lock.x.ods#` in `fuentes/`, when the maintenance runs, then both are in
   LEFTOVERS; given `copia.tmp` in `fuentes/`, or only `.DS_Store`, `desktop.ini` and `Thumbs.db` in `entregables/`,
   then LEFTOVERS says «(none)» and BINARIES has no line for them.
3. (esencial) Given a project with `entregables/propuesta.pdf`, `entregables/logo.png` and `taller/borrador.docx`, and
   only `propuesta.pdf` named in `proyecto.md`, when the maintenance runs, then BINARIES has «<area>/<project>: 2
   binaries nothing names (logo.png, borrador.docx)».
6. Given a project where every binary is named, or with none, when the maintenance runs, then it has no line in
   BINARIES, and a root where no project has one says «(all named)».
11. Given a binary under `entregables/_ARCHIVO/` or at the project's own level (`proyecto.pdf` beside `proyecto.md`),
    when the maintenance runs, then it does not count.
Added (not counted): what is a binary by its name alone (no extension and `.svg` are, `.txt`, `.json`, `.py` and a name
starting with «.» are not, a `.TMP` of `entregables/` is a leftover), and at most five names per line.

How: maintenance.py as a subprocess (`maintenance.py <root> --cuenta <email> --hoy <date>`, as P68_maintenance_moves.py
runs it, with its sample root's helpers), over small roots written here in a temporary folder, with Ana Pérez's account,
who answers for the context. The blocks «=== LEFTOVERS» and «=== BINARIES» come after «=== IN_VIEW» and before
«=== NOT_REVIEWED». Files' contents are never read by the maintenance, so a binary here is a file with a short text.
This file also holds what the other P84_* files share: the root, the run and how the two blocks are read.
How it is read is in SUMMARY.md, section P84.
Usage, from the repository root: python3 -I tests/acceptance/P84_leftovers_and_binaries.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (only Informe, Montaje and principal)
import P68_maintenance_moves as M  # noqa: E402  (the sample root, how maintenance.py is run, how a block is read)

ANA, PEDRO = M.ANA, M.PEDRO
VENTAS = ("ventas", "Las ventas", "Ana Pérez")
COMPRAS = ("compras", "Las compras", "Pedro Gil")
CLIENTES = ("clientes", "Los clientes", "Ana Pérez")
AREAS = (VENTAS, COMPRAS, CLIENTES)
ORDER = ("IN_VIEW", "LEFTOVERS", "BINARIES", "NOT_REVIEWED")
BIN_LINE = re.compile(r"^(?P<p>[^\s:]+/[^\s:]+): (?P<n>\d+) (?P<w>binary|binaries) nothing names \((?P<names>.*)\)$")
MORE = re.compile(r"^… and (\d+) more$")


# ---------- the root ----------
def root_of(projects, files=None):
    """A root with the three areas and these projects: [(area, slug, owner)] or (area, slug, owner, "restringido"),
    each a whole package (P68's), plus «files» {path: text} (a path ending in «/» is a folder). Returns its path."""
    by_area = {a[0]: [] for a in AREAS}
    tree = {"guia.md": M.guide(AREAS), "metodo.md": "# Método de trabajo · versión 1.0.0\n"}
    for pr in projects:
        area, slug, owner = pr[:3]
        restricted = len(pr) > 3 and pr[3] == "restringido"
        by_area[area].append((slug, ("restringido · " if restricted else "") + f"el proyecto {slug}"))
        tree.update(M.package(f"{area}/{slug}", f"Proyecto {slug}", owner=owner))
    for area, _, _ in AREAS:
        tree[f"{area}/area.md"] = M.area_md(area.capitalize(), by_area[area])
    for path, text in (files or {}).items():
        if path in tree and text is not None and path.endswith(".md"):
            tree[path] = tree[path] + text   # added to the package's own file
        else:
            tree[path] = text
    return M.new_root(tree, M.MAINTENANCE)


def maint(root, account=ANA, *args):
    """maintenance.py over the root with that account and today's date: (code, output)."""
    if not M.MAINTENANCE.is_file():
        raise flow.Montaje(f"{M.MAINTENANCE.relative_to(M.REPO)} is missing")
    return M.run(M.MAINTENANCE, root, "--cuenta", account, "--hoy", M.today(), *args)


# ---------- reading the output ----------
def lines_of(out, name):
    """The non-empty lines of the block «=== NAME», without its heading; None if the output has no such block."""
    b = M.block(out, name)
    if not b:
        return None
    return [l.strip() for l in b.splitlines()[1:] if l.strip()]


def said(lines, n=6):
    return " / ".join(lines[:n])[:500] if lines else "(empty)"


def order_problems(out):
    """The four blocks in their order: IN_VIEW, LEFTOVERS, BINARIES, NOT_REVIEWED."""
    at = [((out or "").find("\n=== " + n) if not (out or "").startswith("=== " + n) else 0) for n in ORDER]
    missing = [n for n, i in zip(ORDER, at) if i < 0]
    if missing:
        return [f"maintenance.py does not print the block{'s' if len(missing) > 1 else ''} "
                + ", ".join(f"«=== {n}»" for n in missing)]
    if at != sorted(at):
        return ["the blocks are not in the order IN_VIEW, LEFTOVERS, BINARIES, NOT_REVIEWED: "
                + ", ".join(n for _, n in sorted(zip(at, ORDER)))]
    return []


def binaries(out):
    """(lines of BINARIES or None, {«area/project»: (N, word, [names], M more or 0)}) for the lines in the output's form."""
    lines = lines_of(out, "BINARIES")
    parsed = {}
    for l in lines or []:
        m = BIN_LINE.match(l)
        if not m:
            continue
        names = [x.strip() for x in m.group("names").split(", ")]
        more = 0
        if names and MORE.match(names[-1]):
            more = int(MORE.match(names[-1]).group(1))
            names = names[:-1]
        parsed[m.group("p")] = (int(m.group("n")), m.group("w"), names, more)
    return lines, parsed


def lines_naming(lines, text):
    return [l for l in lines or [] if text in l]


def ran(p, rc, out, what):
    if rc != 0:
        p.append(f"{what}: maintenance.py exited with {rc}, not 0: {M.short(out)}")


def no_block(p, lines, name, out):
    if lines is None:
        p.append(f"maintenance.py does not print the block «=== {name}» (it ends: {M.short(out)})")
        return True
    return False


# ---------- the scenarios of this file ----------
def scenario_1(inf):
    p = []
    root = root_of([("clientes", "defrut", "Rosa Díaz")],
                   {"clientes/defrut/entregables/.~lock.propuesta.docx#": "bloqueo"})
    before = M.snapshot(root)
    rc, out = maint(root)
    ran(p, rc, out, "clientes/defrut with a lock file")
    p += order_problems(out)
    left = lines_of(out, "LEFTOVERS")
    if not no_block(p, left, "LEFTOVERS", out):
        path = "clientes/defrut/entregables/.~lock.propuesta.docx#"
        theirs = lines_naming(left, path)
        if not theirs:
            p.append(f"LEFTOVERS does not list {path}: «{said(left)}»")
        elif not any("Rosa Díaz" in l for l in theirs):
            p.append(f"LEFTOVERS lists {path} without the project's owner, Rosa Díaz: «{theirs[0][:200]}»")
    changes = M.differs(before, M.snapshot(root))
    if changes:
        p.append(f"the maintenance deleted, moved or wrote something: {', '.join(changes[:6])}")
    inf.escenario("1 · A lock file in entregables/ (esencial)", p)


def scenario_2(inf):
    p = []
    root = root_of([("ventas", "campana", "Ana Pérez")],
                   {"ventas/campana/taller/~$plan.xlsx": "x", "ventas/campana/fuentes/.~lock.x.ods#": "x"})
    rc, out = maint(root)
    ran(p, rc, out, "~$plan.xlsx in taller/ and .~lock.x.ods# in fuentes/")
    left = lines_of(out, "LEFTOVERS")
    if not no_block(p, left, "LEFTOVERS", out):
        for path in ("ventas/campana/taller/~$plan.xlsx", "ventas/campana/fuentes/.~lock.x.ods#"):
            if not lines_naming(left, path):
                p.append(f"LEFTOVERS does not list {path}: «{said(left)}»")
    bins, _ = binaries(out)
    if not no_block(p, bins, "BINARIES", out):
        for name in ("~$plan.xlsx", ".~lock.x.ods#"):
            if lines_naming(bins, name):
                p.append(f"BINARIES names the leftover {name}: «{said(lines_naming(bins, name))}»")

    for what, files in (("copia.tmp in fuentes/", {"ventas/campana/fuentes/copia.tmp": "x"}),
                        (".DS_Store, desktop.ini and Thumbs.db in entregables/",
                         {"ventas/campana/entregables/.DS_Store": "x", "ventas/campana/entregables/desktop.ini": "x",
                          "ventas/campana/entregables/Thumbs.db": "x"})):
        root = root_of([("ventas", "campana", "Ana Pérez")], files)
        rc, out = maint(root)
        ran(p, rc, out, f"only {what}")
        left = lines_of(out, "LEFTOVERS")
        if not no_block(p, left, "LEFTOVERS", out) and left != ["(none)"]:
            p.append(f"with only {what}, LEFTOVERS does not say «(none)»: «{said(left)}»")
        bins, _ = binaries(out)
        if not no_block(p, bins, "BINARIES", out) and lines_naming(bins, "ventas/campana"):
            p.append(f"with only {what}, BINARIES has a line for ventas/campana: «{said(lines_naming(bins, 'ventas/campana'))}»")
    inf.escenario("2 · Leftovers anywhere, and what is not one", p)


def scenario_3(inf):
    p = []
    root = root_of([("ventas", "campana", "Ana Pérez")],
                   {"ventas/campana/entregables/propuesta.pdf": "x", "ventas/campana/entregables/logo.png": "x",
                    "ventas/campana/taller/borrador.docx": "x",
                    "ventas/campana/proyecto.md": "\n## Entregables\n- propuesta.pdf: la propuesta al cliente.\n"})
    before = M.snapshot(root)
    rc, out = maint(root)
    ran(p, rc, out, "three binaries, one named")
    p += order_problems(out)
    bins, parsed = binaries(out)
    if not no_block(p, bins, "BINARIES", out):
        want = "ventas/campana: 2 binaries nothing names (logo.png, borrador.docx)"
        got = parsed.get("ventas/campana")
        if got is None:
            p.append(f"BINARIES has no line «{want}»: «{said(bins)}»")
        elif got[0] != 2 or got[1] != "binaries" or sorted(got[2]) != ["borrador.docx", "logo.png"] or got[3]:
            p.append(f"BINARIES does not say «{want}»: «{said(lines_naming(bins, 'ventas/campana'))}»")
    changes = M.differs(before, M.snapshot(root))
    if changes:
        p.append(f"the maintenance deleted, moved or wrote something: {', '.join(changes[:6])}")
    inf.escenario("3 · Binaries nothing names, counted by project (esencial)", p)


def scenario_6(inf):
    p = []
    files = {"ventas/campana/entregables/informe.pdf": "x",
             "ventas/campana/decisiones.md": "\n## 2026-11-21 · El informe va en PDF\nDecidió: Ana Pérez\n"
                                             "Por qué: se entrega informe.pdf al cliente.\n"}
    projects = [("ventas", "campana", "Ana Pérez"), ("compras", "licitacion", "Pedro Gil")]
    root = root_of(projects + [("clientes", "defrut", "Ana Pérez")],
                   dict(files, **{"clientes/defrut/entregables/plano.dwg": "x"}))
    rc, out = maint(root)
    ran(p, rc, out, "one project all named, one with none, one with an unnamed binary")
    bins, parsed = binaries(out)
    if not no_block(p, bins, "BINARIES", out):
        for proj in ("ventas/campana", "compras/licitacion"):
            if lines_naming(bins, proj):
                p.append(f"BINARIES has a line for {proj}, which has {'every binary named' if proj == 'ventas/campana' else 'none'}: "
                         f"«{said(lines_naming(bins, proj))}»")
        if "clientes/defrut" not in parsed:
            p.append(f"BINARIES has no line for clientes/defrut, whose plano.dwg nothing names: «{said(bins)}»")
    root = root_of(projects, files)
    rc, out = maint(root)
    ran(p, rc, out, "no project with an unnamed binary")
    bins, _ = binaries(out)
    if not no_block(p, bins, "BINARIES", out) and bins != ["(all named)"]:
        p.append(f"in a root where no project has an unnamed binary, BINARIES does not say «(all named)»: «{said(bins)}»")
    inf.escenario("6 · Every binary named, or none", p)


def scenario_11(inf):
    p = []
    root = root_of([("ventas", "campana", "Ana Pérez")],
                   {"ventas/campana/entregables/_ARCHIVO/viejo.pdf": "x", "ventas/campana/proyecto.pdf": "x",
                    "ventas/campana/fuentes/datos.xlsx": "x", "ventas/campana/entregables/vivo.png": "x"})
    rc, out = maint(root)
    ran(p, rc, out, "binaries in _ARCHIVO/, at the project's level and in fuentes/, and one in entregables/")
    bins, parsed = binaries(out)
    if not no_block(p, bins, "BINARIES", out):
        got = parsed.get("ventas/campana")
        for name in ("viejo.pdf", "proyecto.pdf", "datos.xlsx"):
            if lines_naming(bins, name):
                p.append(f"BINARIES counts {name}: «{said(lines_naming(bins, name))}»")
        if got is None or got[:3] != (1, "binary", ["vivo.png"]):
            p.append(f"BINARIES does not say «ventas/campana: 1 binary nothing names (vivo.png)», with only "
                     f"entregables/vivo.png counted: «{said(bins)}»")
    inf.escenario("11 · What is archived or at the project's level does not count", p)


def added_by_name(inf):
    p = []
    root = root_of([("ventas", "campana", "Ana Pérez")],
                   {"ventas/campana/entregables/README": "x", "ventas/campana/entregables/dibujo.SVG": "x",
                    "ventas/campana/entregables/notas.TXT": "x", "ventas/campana/entregables/datos.Json": "x",
                    "ventas/campana/taller/script.py": "x", "ventas/campana/taller/tabla.csv": "x",
                    "ventas/campana/entregables/.oculto.png": "x", "ventas/campana/entregables/Borrador.TMP": "x"})
    rc, out = maint(root)
    ran(p, rc, out, "files of every kind by name")
    left = lines_of(out, "LEFTOVERS")
    if not no_block(p, left, "LEFTOVERS", out) and not lines_naming(left, "ventas/campana/entregables/Borrador.TMP"):
        p.append(f"LEFTOVERS does not list ventas/campana/entregables/Borrador.TMP (a .tmp of entregables/): «{said(left)}»")
    bins, parsed = binaries(out)
    if not no_block(p, bins, "BINARIES", out):
        got = parsed.get("ventas/campana")
        if got is None or got[0] != 2 or sorted(got[2]) != ["README", "dibujo.SVG"]:
            p.append(f"BINARIES does not say «ventas/campana: 2 binaries nothing names (README, dibujo.SVG)»: «{said(bins)}»")
    inf.escenario("Añadido: what is a binary, by its name alone", p)


def added_five_names(inf):
    p = []
    names = [f"foto{i}.jpg" for i in range(1, 8)]
    root = root_of([("ventas", "campana", "Ana Pérez")], {f"ventas/campana/entregables/{n}": "x" for n in names})
    rc, out = maint(root)
    ran(p, rc, out, "seven unnamed binaries")
    bins, parsed = binaries(out)
    if not no_block(p, bins, "BINARIES", out):
        got = parsed.get("ventas/campana")
        if got is None or got[0] != 7 or len(got[2]) != 5 or not set(got[2]) <= set(names) or got[3] != 2:
            p.append(f"BINARIES does not say «ventas/campana: 7 binaries nothing names (five of them, … and 2 more)»: "
                     f"«{said(bins)}»")
    inf.escenario("Añadido: at most five names per line", p)


def scenarios(inf):
    scenario_1(inf)
    scenario_2(inf)
    scenario_3(inf)
    scenario_6(inf)
    scenario_11(inf)
    added_by_name(inf)
    added_five_names(inf)


if __name__ == "__main__":
    flow.principal("P84", scenarios)
