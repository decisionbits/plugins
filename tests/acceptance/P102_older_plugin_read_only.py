#!/usr/bin/env python3
"""P102 · A session on the computer, without the device tools, opens and closes over the root itself (scenarios
approved: Juanjo Jiménez-Alfaro, 2026-12-08, decision card «Sí, apruébalos y construye»; version 2.2.7).

6. An older plugin on the computer is read-only. If the plugin installed on the computer is older than the root's
   «Versión mínima del plugin», the opening says «Solo lectura» as today and the close writes nothing.

How: P102_direct_opening.py's sample root with the section «## Versión mínima del plugin» of its guia.md one major
version above open.py's ESTE_PLUGIN.
- `open.py <root> ventas/cuentas --directa --cuenta … --plugin …` opens the project (its PROJECT section), exits with 0
  and its box carries «Solo lectura», as the copy path's does.
- `close.py <root> ventas/cuentas <cambios.json> --directa` with a log entry, a decision, the Estatus and the area's line
  exits with 6 and «solo_lectura», as over a copy, and sesiones.md, decisiones.md, proyecto.md and area.md are
  byte-identical after it (the whole root is).

Usage, from the repository root: python3 -I tests/acceptance/P102_older_plugin_read_only.py (0 passes, 1 fails, 2 not
set up).
"""
import datetime, pathlib, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P102_direct_opening as W  # noqa: E402  (the sample root and running open.py and close.py)
import P102_direct_close as C  # noqa: E402  (the changes of a close)


def scenarios(rep):
    p = []
    minimum = f"{int(W.este_plugin().split('.')[0]) + 1}.0.0"
    args = ["--cuenta", W.ANA, "--plugin", W.plugin_line()]
    root_c = W.sample_root(minimum=minimum)
    rc, out = W.run_open(root_c, W.PROJECT, "--sin-fechas", *args)
    if rc != 0 or "Solo lectura" not in W.block(out, "RESPONSE"):
        raise flow.Montaje(f"the copy path does not say «Solo lectura» with the root's minimum {minimum}: {W.said(rc, out)}")

    root = W.sample_root(minimum=minimum)
    rc, out = W.run_open(root, W.PROJECT, "--directa", *args)
    if rc != 0:
        p.append(f"open.py --directa {W.said(rc, out)}")
    else:
        if f"PROJECT {W.PROJECT}/proyecto.md" not in W.headings(out):
            p.append(f"open.py --directa does not open {W.PROJECT}")
        if "Solo lectura" not in W.block(out, "RESPONSE"):
            p.append(f"the box of open.py --directa does not say «Solo lectura» with the root's minimum {minimum}")

    before = W.snapshot(root)
    opened = (datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0) - datetime.timedelta(hours=1)).isoformat()
    rc, out, data = C.close_direct(root, opened)
    if rc != 6 or not data.get("solo_lectura"):
        p.append(f"close.py --directa with the root's minimum {minimum} does not exit with 6 and «solo_lectura»: {W.said(rc, out)}")
    after = W.snapshot(root)
    four = (f"{W.PROJECT}/sesiones.md", f"{W.PROJECT}/decisiones.md", f"{W.PROJECT}/proyecto.md", "ventas/area.md")
    for rel in four:
        if before.get(rel) != after.get(rel):
            p.append(f"close.py --directa wrote {rel} with a plugin older than the root's minimum")
    others = sorted(k for k in set(before) | set(after) if k not in four and before.get(k) != after.get(k))
    if others:
        p.append(f"close.py --directa changed {', '.join(others)} with a plugin older than the root's minimum")
    rep.escenario("An older plugin on the computer is read-only", p)


if __name__ == "__main__":
    flow.principal("P102", scenarios)
