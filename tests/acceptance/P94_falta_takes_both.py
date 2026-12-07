#!/usr/bin/env python3
"""P94 · Paths ready to stage, closed projects skipped (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»;
decision decisionbits-product/plugin#2026-12-06-3).

3. `falta` takes both. Given `device_stage_files` refuses an absolute path, when `mirror.py falta` gets that path, then
   it notes it as if it were given relative, and the next `rutas` does not ask for it again.

How: P94_absolute_paths.py's sample root without `compras/proveedores/decisiones.md` (the path the computer refuses).
The session's rounds over an empty copy: each round asks `rutas` with `--origen` (as the session does, so the copy knows
the root's path) and, to know the round whatever the form of that output, also without it; what exists is copied, and
the missing one is noted with `mirror.py falta <copy> "<origen>/compras/proveedores/decisiones.md"`, the absolute path
exactly as it was refused. Then neither `rutas` asks for it again, and the rounds end in COMPLETE. Once with a macOS
path and once with a Windows one (`G:\\Mi unidad\\Raiz\\compras\\proveedores\\decisiones.md`). Relative, as today, it
keeps working (the other files P94 notes missing are relative).

Usage, from the repository root: python3 -I tests/acceptance/P94_falta_takes_both.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P94_absolute_paths as A  # noqa: E402  (the sample root and the rounds)

REFUSED = "compras/proveedores/decisiones.md"


def case(root, origin, sep):
    copy, p, noted = A.new_copy(), [], False
    for i in range(1, 9):
        rc_abs, out_abs, err_abs = A.rutas(copy, origin=origin)   # the session's call: the copy learns the root's path
        rc, out, err = A.rutas(copy)
        if rc != 0:
            raise flow.Montaje(f"mirror.py rutas exited with {rc}: {(out + err).strip()[:200]}")
        rel = A.lines(out)
        if rel == ["COMPLETE"]:
            break
        if REFUSED in rel and noted:
            p.append(f"round {i}: after «mirror.py falta» got {A.absolute(origin, REFUSED, sep)}, rutas asks for {REFUSED} again")
            break
        if noted and A.absolute(origin, REFUSED, sep) in out_abs:
            p.append(f"round {i}: after «mirror.py falta», «rutas --origen» asks for {A.absolute(origin, REFUSED, sep)} again")
            break
        A.bring(root, copy, [r for r in rel if r != REFUSED])
        if REFUSED in rel:
            rc_f, out_f, err_f = A.run(A.MIRROR, "falta", copy, A.absolute(origin, REFUSED, sep))
            if rc_f != 0:
                p.append(f"«mirror.py falta» with the absolute path exited with {rc_f}: {(out_f + err_f).strip()[:200]}")
                break
            noted = True
    else:
        p.append("the rounds did not end in COMPLETE in eight")
    if not noted and not p:
        raise flow.Montaje(f"rutas never asked for {REFUSED}: the sample does not test «falta»")
    return p


def scenarios(rep):
    files = A.sample()
    del files[REFUSED]
    root = A.write_root(files)
    p = []
    for origin, sep in ((A.ORIGIN, "/"), ("G:\\Mi unidad\\Raiz", "\\")):
        p += [f"with «{origin}»: {x}" for x in case(root, origin, sep)]
    rep.escenario("falta takes both", p)


if __name__ == "__main__":
    flow.principal("P94", scenarios)
