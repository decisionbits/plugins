#!/usr/bin/env python3
"""P106 · Los ocho pasos declarados · scenario 8 (esencial): la prueba P62 admite estas líneas.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí»):

8. La prueba P62 admite estas líneas (esencial). Dada la prueba de P62 que guarda byte a byte las plantillas que llegan a
   una raíz, cuando corre sobre la 2.3.0, entonces pasa con los cambios de los escenarios 1 a 7 en la plantilla de
   configuración y en la de diseño, cada uno como una entrada nueva de sus cambios aprobados, que el pull request muestra
   antes y después. La plantilla del `CLAUDE.md` no llega a una raíz y P62 no la guarda: así sigue.

How:
- `tests/acceptance/P62_root_keeps_its_names.py` is run as P62's control runs it (`python3 -I`, from the repository
  root) and must exit with 0;
- in its source, read with `ast`, `APPROVED_CHANGES` has, for `skills/development/plantillas/configuracion.md` and for
  `skills/development/plantillas/diseno.md` (the names P62 gives those templates), more entries than in 2.2.9 (two
  each), and the text of each of those two entries (its list, with the comments between the previous entry and its
  end) mentions «P106»;
- no key of `TEMPLATES`, `SCRIPT_RENAMES` or `APPROVED_CHANGES` names the CLAUDE.md template («claude-md»,
  «claude_md» or «CLAUDE»).
Since P62 runs over the templates themselves, the run also checks that each P106 entry's new text is in the template.
Usage, from the repository root: python3 -I tests/acceptance/P106_p62_admits.py (0 passes, 1 fails, 2 could not be set up).
"""
import ast, pathlib, subprocess, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P106_old_lines_stay as T  # noqa: E402

P62 = T.HERE / "P62_root_keeps_its_names.py"
GUARDED = {"skills/development/plantillas/configuracion.md": 2,   # entries in 2.2.9 (P93's two)
           "skills/development/plantillas/diseno.md": 2}          # entries in 2.2.9 (2.2.5's two)
NOT_GUARDED = ("claude-md", "claude_md", "CLAUDE")


def dict_of(tree, name):
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets) \
                and isinstance(node.value, ast.Dict):
            return node.value
    return None


def key_text(k):
    return k.value if isinstance(k, ast.Constant) and isinstance(k.value, str) else None


def scenarios(rep):
    problems = []
    if not P62.is_file():
        raise flow.Montaje(f"there is no {P62.relative_to(T.REPO)}")
    try:
        r = subprocess.run([sys.executable, "-I", str(P62)], cwd=str(T.REPO), stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=240)
    except subprocess.TimeoutExpired:
        raise flow.Montaje("P62_root_keeps_its_names.py took over 240 seconds")
    if r.returncode != 0:
        last = [l for l in r.stdout.splitlines() if l.strip()][-6:]
        problems.append(f"P62_root_keeps_its_names.py exited with {r.returncode}, not 0: " + " | ".join(l.strip()[:200] for l in last))
    source = P62.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        raise flow.Montaje(f"P62_root_keeps_its_names.py does not parse: {e}")
    lines = source.split("\n")
    approved = dict_of(tree, "APPROVED_CHANGES")
    if approved is None:
        problems.append("P62_root_keeps_its_names.py has no dict APPROVED_CHANGES")
    else:
        keys = [key_text(k) for k in approved.keys]
        for name, before in GUARDED.items():
            if name not in keys:
                problems.append(f"APPROVED_CHANGES has no entry for {name}")
                continue
            i = keys.index(name)
            value = approved.values[i]
            if i:
                start = approved.values[i - 1].end_lineno + 1
            else:   # the first: from the comments right above «APPROVED_CHANGES = {»
                start = approved.lineno
                while start > 1 and lines[start - 2].lstrip().startswith("#"):
                    start -= 1
            text = "\n".join(lines[start - 1:value.end_lineno])
            n = len(value.elts) if isinstance(value, (ast.List, ast.Tuple)) else None
            if n is None or n <= before:
                problems.append(f"APPROVED_CHANGES[{name!r}] has {n} entries, as in 2.2.9 ({before}): none is new")
            if "P106" not in text:
                problems.append(f"the approved changes of {name} do not mention P106")
    for dname in ("TEMPLATES", "SCRIPT_RENAMES", "APPROVED_CHANGES"):
        d = dict_of(tree, dname)
        for k in (d.keys if d is not None else []):
            t = key_text(k) or ""
            if any(x in t for x in NOT_GUARDED):
                problems.append(f"P62 guards the CLAUDE.md template: {dname} has the key «{t}»")
    rep.escenario("La prueba P62 admite estas líneas (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P106", scenarios)
