#!/usr/bin/env python3
"""P95 · The opening under the 40 KB cut (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

9. What matters first (esencial). Given any opening of a project, when `open.py` prints, then RESPONSE and WARNINGS come
   right after the METHOD lines, before GUIDE, whatever path the script ends by, errors included.

How: open.py (`--cuenta`, `--sin-fechas`), as a subprocess, on P87_opening_reads_less.py's sample root with one more
area in guia.md's table, `vacia`, which has no folder nor area.md. The order of the `=== ` headings: right after
`=== METHOD` (with its lines: the method's, ROOT, TODAY, the verdict, WRITING) come RESPONSE and WARNINGS (in either
order), and no other heading before them; GUIDE, if printed, after both. Paths: the complete opening of `ventas/portal`
(both must be there); a project that does not exist (`ventas/nada`); a project of an area without area.md
(`vacia/algo`); a title no project has («Proyecto Fantasma»); and (added) the opening without a project. On the error
paths WARNINGS may be missing; RESPONSE may not.
This file also keeps the helpers of P95's other files (the sample root, running open.py, the headings and blocks).

Usage, from the repository root: python3 -I tests/acceptance/P95_what_matters_first.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, subprocess, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P87_opening_reads_less as P87  # noqa: E402  (the sample root)

REPO = HERE.parents[1]
OPEN = REPO / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"
ANA = P87.ANA


def root_files(**changes):
    files = dict(P87.ROOT)
    files["guia.md"] = files["guia.md"].replace(
        "| viejo |", "| vacia | Un área sin carpeta | Ana Pérez | — | todos | Abierta |\n| viejo |", 1)
    files.update(changes)
    return files


def write_root(files):
    root = P87.tmp("aceptacion-p95-") / "raiz"
    for k, v in files.items():
        (root / k).parent.mkdir(parents=True, exist_ok=True)
        (root / k).write_text(v, encoding="utf-8")
    return root


def opening(root, *args):
    """open.py with «python3 -I»: (exit code, stdout as text, its size in bytes)."""
    if not OPEN.is_file():
        raise flow.Montaje(f"open.py is not at {OPEN}")
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), *map(str, args)], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    out = r.stdout.decode("utf-8", errors="replace")
    if r.returncode != 0:
        out += r.stderr.decode("utf-8", errors="replace")
    return r.returncode, out, len(r.stdout)


def headings(out):
    """Each «=== » heading without what comes after « (» or « ·», in order: «METHOD», «GUIDE», «AREA ventas», …"""
    return [re.split(r" \(| ·", l[4:], maxsplit=1)[0].strip() for l in (out or "").splitlines() if l.startswith("=== ")]


def keys(out):
    """The first word of each heading: METHOD, GUIDE, RESPONSE, WARNINGS, AREA, …"""
    return [(h.split() or [""])[0] for h in headings(out)]


def block(out, name):
    m = re.search(r"^=== " + re.escape(name) + r".*?(?=^=== |\Z)", out or "", re.M | re.S)
    return m.group(0) if m else ""


def order_problems(what, rc, out, warnings_needed):
    if rc != 0:
        return [f"{what}: open.py exited with {rc}: {out.strip()[-200:]}"]
    hs = keys(out)
    p = []
    if not hs or hs[0] != "METHOD":
        return [f"{what}: the first heading is not METHOD: {hs[:4]}"]
    first = []
    for h in hs[1:]:
        if h not in ("RESPONSE", "WARNINGS"):
            break
        first.append(h)
    if "RESPONSE" not in first:
        p.append(f"{what}: RESPONSE does not come right after METHOD; the headings are {' · '.join(headings(out))}")
    if warnings_needed and "WARNINGS" not in first:
        p.append(f"{what}: WARNINGS does not come right after METHOD; the headings are {' · '.join(headings(out))}")
    if "WARNINGS" in hs and "WARNINGS" not in first:
        if not (warnings_needed and p):
            p.append(f"{what}: WARNINGS comes after other blocks; the headings are {' · '.join(headings(out))}")
    if "GUIDE" in hs:
        g = hs.index("GUIDE")
        for h in ("RESPONSE", "WARNINGS"):
            if h in hs and hs.index(h) > g and not p:
                p.append(f"{what}: {h} comes after GUIDE")
    return p


def scenarios(rep):
    root = write_root(root_files())
    p = []
    for what, args, needed in (("the complete opening of ventas/portal", ["ventas/portal"], True),
                               ("a project that does not exist (ventas/nada)", ["ventas/nada"], False),
                               ("a project of an area without area.md (vacia/algo)", ["vacia/algo"], False),
                               ("a title no project has («Proyecto Fantasma»)", ["Proyecto Fantasma"], False),
                               ("(added) the opening without a project", [], False)):
        rc, out, _ = opening(root, *args, "--cuenta", ANA, "--sin-fechas")
        p += order_problems(what, rc, out, needed)
    rep.escenario("What matters first (esencial)", p)


if __name__ == "__main__":
    flow.principal("P95", scenarios)
