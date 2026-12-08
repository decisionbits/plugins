#!/usr/bin/env python3
"""P102 · A session on the computer, without the device tools, opens and closes over the root itself (scenarios
approved: Juanjo Jiménez-Alfaro, 2026-12-08, decision card «Sí, apruébalos y construye»; version 2.2.7).

3. Whether a file exists is answered by the root. In that session `open.py` and `close.py` read the root's own listing
   instead of the noted listings, and a path the root does not have is said as missing, not as «not checked».

How: over P102_direct_opening.py's sample root, with no listing (`--listado`) nor copy:
- `open.py <root> ventas/cuentas --directa` with one more deliverable, `entregables/resumen.md`, whose basado_en names
  `ventas/cuentas/entregables/anexo-perdido.md`, which the root does not have: a line of the output names
  `anexo-perdido.md` as missing («no existe», «falta», «does not exist», «missing», «no está», «not found»).
- `close.py <root> ventas/cuentas <cambios.json> --directa` with «escribio» naming `entregables/no-esta.md`, which the
  root does not have: its output names it as missing and nothing is written; with «escribio» naming
  `entregables/propuesta-base.md`, which the root has, the close writes.
- In neither output is there the wording the copy path uses for what it could not check (open.py, close.py and
  mirror.py of 2.2.6): «not checked», «could not be checked», «sin comprobar», «no listing covers», «its time is not
  known», «they are not counted», «do not come whole in the copy».

Usage, from the repository root: python3 -I tests/acceptance/P102_missing_is_missing.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P102_direct_opening as W  # noqa: E402  (the sample root and running open.py and close.py)
import P102_direct_close as C  # noqa: E402  (the day and the entry of a close)

MISSING = r"no existe|does not exist|missing|falta|no está|not found|no se encuentra"


def says_missing(out, name):
    return any(name in l and re.search(MISSING, l, re.I) for l in out.splitlines())


def unchecked(p, what, out):
    for u in W.UNCHECKED:
        if re.search(u, out, re.I):
            p.append(f"{what} says «{u}»: with --directa the root answers whether a path exists")


def scenarios(rep):
    p = []
    root = W.sample_root()
    pd = root / W.PROJECT
    (pd / "entregables" / "resumen.md").write_text(
        "---\nestado: vigente\nactualizado: 2026-09-01\nbasado_en:\n  - ventas/cuentas/entregables/anexo-perdido.md\n---\n\n"
        "# Resumen de la cuenta\n\nCuerpo.\n", encoding="utf-8")
    rc, out = W.run_open(root, W.PROJECT, "--directa", "--cuenta", W.ANA, "--plugin", W.plugin_line())
    if rc != 0:
        p.append(f"open.py --directa {W.said(rc, out)}")
    else:
        if f"PROJECT {W.PROJECT}/proyecto.md" not in W.headings(out):
            p.append(f"open.py --directa does not open {W.PROJECT}")
        if not says_missing(out, "anexo-perdido.md"):
            p.append("open.py --directa does not say that ventas/cuentas/entregables/anexo-perdido.md, which "
                     "entregables/resumen.md is based on, is missing from the root")
        unchecked(p, "open.py --directa", out)

    day, extra = C.today()
    session = C.changes(day)["sesion"]
    root = W.sample_root()
    before = W.snapshot(root)
    rc, out, data = W.run_close(root, W.PROJECT, {"sesion": session, "escribio": ["entregables/no-esta.md"]},
                                "--directa", "--cuenta", W.ANA, *extra)
    if "I do not understand" in out:
        p.append(f"close.py --directa {W.said(rc, out)}")
    else:
        if not says_missing(out, "no-esta.md"):
            p.append(f"close.py --directa does not say that entregables/no-esta.md of «escribio» is missing from the root: {out.strip()[-300:]}")
        if W.snapshot(root) != before:
            p.append("close.py --directa wrote with a path of «escribio» the root does not have")
        unchecked(p, "close.py --directa", out)
    root = W.sample_root()
    rc, out, data = W.run_close(root, W.PROJECT, {"sesion": session, "escribio": ["entregables/propuesta-base.md"]},
                                "--directa", "--cuenta", W.ANA, *extra)
    if rc != 0 or f"{W.PROJECT}/sesiones.md" not in (data.get("escritos") or []):
        p.append(f"close.py --directa with «escribio» naming entregables/propuesta-base.md, which the root has, did "
                 f"not write: {W.said(rc, out)}")
    else:
        unchecked(p, "close.py --directa", out)
    rep.escenario("Whether a file exists is answered by the root", p)


if __name__ == "__main__":
    flow.principal("P102", scenarios)
