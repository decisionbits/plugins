#!/usr/bin/env python3
"""P94 · Paths ready to stage, closed projects skipped (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»;
decision decisionbits-product/plugin#2026-12-06-3).

8. Restricted lines stay. A line starting «restringido: responsable …» keeps its form; a closed restricted project's
   line carries both, `restringido: … · cerrado:`, in the order the board reads.

How: P68_close_moves.py's sample root with a restricted project in `ventas`, `secreto`, line
`- `secreto/` — restringido: responsable Ana Pérez. El proyecto secreto.`, closed through close.py by its responsible
with «Proyecto terminado el …» and that same line in «area.linea» (and, added, with no «area.linea»). After the close
the line's text after the dash still makes `starts_restricted` (lib/context_core/rules.py, the rule the board and the
opening read) true, and carries `restringido:` first and `cerrado:` after it, joined by « · ». A close of a session that
does not close it leaves the line as it was, without the marker. And `rutas`, run for `ventas/campana` over an empty
copy of the root as the close left it (or, if close.py did not write the marker, with the line in the form the brief
gives, `restringido: responsable Ana Pérez. · cerrado: el proyecto secreto`, since the exact form is the code's), does
not ask for `secreto`'s decisiones.md, in its place or in _ARCHIVO.

Usage, from the repository root: python3 -I tests/acceptance/P94_restricted_lines_stay.py (0 passes, 1 fails, 2 not set
up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P68_close_moves as P68  # noqa: E402  (the sample root and the close's conventions)
import P94_absolute_paths as A  # noqa: E402  (the copy's rounds)

LINE = "- `secreto/` — restringido: responsable Ana Pérez. El proyecto secreto."
BRIEF_FORM = "- `secreto/` — restringido: responsable Ana Pérez. · cerrado: el proyecto secreto"


def sample():
    a = P68.sample()
    a["ventas/area.md"] = P68.area_md("Ventas", [("campana", "la campaña de fin de año"),
                                                 ("secreto", "restringido: responsable Ana Pérez. El proyecto secreto.")])
    a["base/contexto.md"] = P68.HEADER + "# Contexto\n"
    a.update(P68.package("ventas/secreto", "Secreto"))
    return a


def line_of(root):
    t = (root / "ventas" / "area.md").read_text(encoding="utf-8")
    ls = [l for l in t.split("\n") if l.startswith("- `secreto/`")]
    return ls[0] if len(ls) == 1 else None


def starts_restricted(line):
    """The rule of lib/context_core/rules.py, called here so that it is the one the plugin carries."""
    lib = str(A.PLUGIN / "lib")
    if lib not in sys.path:
        sys.path.insert(0, lib)
    from context_core.rules import starts_restricted as sr
    desc = re.sub(r"^\s*[-*+]\s+`[^`]+`\s*[—–:-]?\s*", "", line)
    return sr(desc)


def scenarios(rep):
    h = P68.today()
    p = []
    # a session that does not close: the line keeps its form
    root = P68.new_root(sample(), P68.CLOSE)
    rc, out, j = P68.close(root, "ventas/secreto", {"sesion": P68.session_entry(h, "avance del secreto"), "area": {"linea": LINE}})
    l = line_of(root)
    if rc != 0:
        p.append(f"a close that does not close exited with {rc}: {P68.short(out)}")
    elif l != LINE:
        p.append(f"a close that does not close changed the restricted line: «{l}»")
    elif not starts_restricted(l):
        raise flow.Montaje(f"starts_restricted does not read «{LINE}» as restricted: the sample is not one")
    # closing it
    closed_root = None
    for what, changes in (("closed with its line in «area.linea»", dict(P68.closing_changes(h), area={"linea": LINE})),
                          ("(added) closed with no «area.linea»", P68.closing_changes(h))):
        root = P68.new_root(sample(), P68.CLOSE)
        rc, out, j = P68.close(root, "ventas/secreto", changes)
        l = line_of(root)
        if rc != 0:
            p.append(f"{what}: close.py exited with {rc}: {P68.short(out)}")
            continue
        if l is None:
            p.append(f"{what}: ventas/area.md does not have one line of secreto")
            continue
        if not starts_restricted(l):
            p.append(f"{what}: starts_restricted no longer reads the line as restricted: «{l}»")
        if not re.search(r"—\s*restringid[oa]:.*·\s*cerrado:", l):
            p.append(f"{what}: the line does not carry «restringido: … · cerrado:» in that order: «{l}»")
        elif closed_root is None:
            closed_root = root
    if closed_root is None:
        # the exact form is the code's; without it, rutas is checked on the brief's form
        closed_root = P68.new_root(sample(), P68.CLOSE)
        a = closed_root / "ventas" / "area.md"
        a.write_text(a.read_text(encoding="utf-8").replace(LINE, BRIEF_FORM), encoding="utf-8")
    if not starts_restricted(line_of(closed_root)):
        p.append(f"starts_restricted does not read «{line_of(closed_root)}» as restricted")
    rounds, asked, problems = A.relative_rounds(closed_root, A.new_copy(), active="ventas/campana")
    p += problems
    for r in ("ventas/secreto/decisiones.md", "ventas/_ARCHIVO/secreto/decisiones.md"):
        if r in asked:
            p.append(f"rutas asks for {r}, of a closed restricted project (line «{line_of(closed_root)}»)")
    rep.escenario("Restricted lines stay", p)


if __name__ == "__main__":
    flow.principal("P94", scenarios)
