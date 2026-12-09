#!/usr/bin/env python3
"""P115 · Apertura visible y más corta · scenario 5: los listados, de una vez.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

5. Los listados, de una vez. Dado un hilo que ya sabe su proyecto, entonces la raíz, «Claude outputs», el proyecto y su
   `entregables/` se listan en el mismo mensaje, sus Write van en el mismo mensaje, y `mirror.py listado` anota varios
   listados en una sola llamada (`listado <copia> <carpeta> <archivo> [<carpeta> <archivo> …]`), seguida de `rutas` en
   el mismo Bash.

How: over P94's sample root and two empty copies, the root («.»), `ventas/portal` and its `entregables/` listed as
P94 lists them: one `mirror.py listado` call with the three pairs leaves in the copy's state (`<copia>.estado.json`,
«listados») the same as three calls of one pair each, apart from when each was noted; it prints one line per folder
and exits with 0. An odd number of arguments after the copy exits with something other than 0 and notes nothing. And
the session skill (SKILL.md) says the root, «Claude outputs», the project and its entregables/ are listed in the same
message, their Write in the same message, and one `listado` with several pairs followed by `rutas` in the same Bash.

Usage, from the repository root: python3 -I tests/acceptance/P115_listings_at_once.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P94_absolute_paths as R  # noqa: E402
import P115_card_from_the_first_call as C  # noqa: E402
import P102_direct_opening as D  # noqa: E402

FOLDERS = (".", "ventas/portal", "ventas/portal/entregables")


def state(copy):
    f = pathlib.Path(str(copy) + ".estado.json")
    try:
        e = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: {kk: vv for kk, vv in v.items() if kk != "cuando"} for k, v in (e.get("listados") or {}).items()}


def scenarios(rep):
    if not R.MIRROR.is_file():
        raise flow.Montaje(f"mirror.py is not at {R.MIRROR}")
    p = []
    root = R.write_root(R.sample())
    files = {f: R.listing(root, "" if f == "." else f) for f in FOLDERS}
    one_by_one = R.new_copy()
    for f in FOLDERS:
        rc, out, err = R.run(R.MIRROR, "listado", one_by_one, f, files[f])
        if rc != 0:
            raise flow.Montaje(f"mirror.py listado {f} exited with {rc}: {(out + err).strip()[:200]}")
    at_once = R.new_copy()
    args = [x for f in FOLDERS for x in (f, files[f])]
    rc, out, err = R.run(R.MIRROR, "listado", at_once, *args)
    if rc != 0:
        p.append(f"one listado with three pairs exited with {rc}: {(out + err).strip()[:200]}")
    else:
        if state(at_once) != state(one_by_one):
            p.append(f"one listado with three pairs noted {sorted(state(at_once))}, not what three calls note {sorted(state(one_by_one))}")
        if len(R.lines(out)) != len(FOLDERS):
            p.append(f"one listado with three pairs printed {R.lines(out)}, not one line per folder")
    odd = R.new_copy()
    rc, out, err = R.run(R.MIRROR, "listado", odd, FOLDERS[1], files[FOLDERS[1]], FOLDERS[2])
    if rc == 0:
        p.append("listado with an odd number of arguments exited with 0")
    if state(odd):
        p.append(f"listado with an odd number of arguments noted {sorted(state(odd))}")
    sk = C.skill()
    if not D.near(sk, r"same message", r"Claude outputs", r"entregables", r"root"):
        p.append("session/SKILL.md does not say the root, «Claude outputs», the project and entregables/ are listed in the same message")
    if not D.near(sk, r"listado", r"(several|more than one) (pairs|listings)|one call", r"rutas", r"same Bash"):
        p.append("session/SKILL.md does not say one listado with several pairs, followed by rutas in the same Bash")
    rep.escenario("Los listados, de una vez", p)


if __name__ == "__main__":
    flow.principal("P115", scenarios)
