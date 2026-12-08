#!/usr/bin/env python3
"""P102 · A session on the computer, without the device tools, opens and closes over the root itself (scenarios
approved: Juanjo Jiménez-Alfaro, 2026-12-08, decision card «Sí, apruébalos y construye»; version 2.2.7).

2. (esencial) The close writes over the root itself. In that session `close.py` writes `decisiones.md`, `sesiones.md`,
   `proyecto.md` and `area.md` directly in the root, with the same checks it makes over a copy (a file in conflict, a
   record changed since the opening, the root's minimum version), and no `device_commit_files`.

How: `close.py <root> ventas/cuentas <cambios.json> --directa --abierto <ISO> --cuenta ana@ejemplo.test` over
P102_direct_opening.py's sample root, with a log entry, a decision, the project's Estatus and its line in area.md.
- It writes the four files in the root itself: each one carries its new text and comes in «escritos»; exit 0.
- A file in conflict: with «sesiones (1).md» beside sesiones.md (the name Drive gives a copy in conflict), the output
  names it. Read so: the brief's «reported as today over a copy» is the warning open.py gives today («Copia en
  conflicto…»), since close.py over a copy says nothing of it today.
- A record changed since the opening: decisiones.md written by someone else after --abierto (its date on disk, no
  listing) comes out in «ajenos».
- The root's minimum version: P102_older_plugin_read_only.py (scenario 6) checks it.
- Its output never asks for device_commit_files or `mirror.py devolver`.
The text: session/close.md says close.py runs with --directa over the root, with no device_commit_files.

Usage, from the repository root: python3 -I tests/acceptance/P102_direct_close.py (0 passes, 1 fails, 2 not set up).
"""
import datetime, os, pathlib, re, sys, time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P102_direct_opening as W  # noqa: E402  (the sample root and running close.py)

ASKS_RETURN = r"device_commit_files|mirror\.py devolver|mirror\.py hecho"


def today():
    """The organization's day (guia.md has no «Zona horaria»: Mexico City, as open.py and close.py take it), and the
    option close.py needs if that zone cannot be read here."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("America/Mexico_City")).date().isoformat(), []
    except Exception:
        return datetime.date.today().isoformat(), ["--cualquier-fecha"]


def changes(day):
    return {"sesion": f"## {day}\nTema: SESION-P102 el cierre sobre la raíz misma.\nAvances: probamos el cierre directo.\n"
                      "Sesión de: Ana Prueba · plugin 2.2.7",
            "decisiones": [f"## {day} · DECISION-P102 la propuesta de Cliente Dos va en una sola fase\nDecidió: Ana Prueba\n"
                           "Por qué: es una cuenta pequeña y una fase basta."],
            "proyecto": {"estatus": f"{day} · **ESTATUS-P102 cerramos sobre la raíz misma.**\n- Siguiente: llamar a Cliente Uno."},
            "area": {"linea": "- `cuentas/` — AREA-P102 las cuentas grandes; el contrato marco está restringido"}}


MARKS = {"sesiones.md": "SESION-P102", "decisiones.md": "DECISION-P102", "proyecto.md": "ESTATUS-P102"}


def close_direct(root, opened, extra_args=()):
    day, extra = today()
    return W.run_close(root, W.PROJECT, changes(day), "--directa", "--abierto", opened, "--cuenta", W.ANA, *extra, *extra_args)


def scenarios(rep):
    p = []
    opened = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0) - datetime.timedelta(hours=1)
    opened_iso = opened.isoformat()

    root = W.sample_root()
    pd = root / W.PROJECT
    rc, out, data = close_direct(root, opened_iso)
    if rc != 0:
        p.append(f"close.py --directa {W.said(rc, out)}")
    else:
        written = data.get("escritos") or []
        for name, mark in MARKS.items():
            if mark not in W.read(pd / name):
                p.append(f"close.py --directa did not write {W.PROJECT}/{name} in the root itself")
            if f"{W.PROJECT}/{name}" not in written:
                p.append(f"{W.PROJECT}/{name} is not in «escritos»: {written}")
        if "AREA-P102" not in W.read(root / "ventas" / "area.md"):
            p.append("close.py --directa did not write ventas/area.md in the root itself")
        if "ventas/area.md" not in written:
            p.append(f"ventas/area.md is not in «escritos»: {written}")
        for m in sorted(set(re.findall(ASKS_RETURN, out))):
            p.append(f"the output of close.py --directa asks for {m}")

    # a file in conflict beside a record
    root = W.sample_root()
    pd = root / W.PROJECT
    (pd / "sesiones (1).md").write_bytes((pd / "sesiones.md").read_bytes())
    rc, out, data = close_direct(root, opened_iso)
    if rc not in (0, 1):
        p.append(f"close.py --directa with «sesiones (1).md» beside sesiones.md {W.said(rc, out)}")
    elif "sesiones (1).md" not in out:
        p.append("close.py --directa does not report «sesiones (1).md», the copy in conflict beside sesiones.md")

    # a record changed since the opening, by its own date on disk
    root = W.sample_root()
    pd = root / W.PROJECT
    dec = pd / "decisiones.md"
    dec.write_text(W.read(dec).rstrip("\n") + "\n\nUna línea que escribió Beto mientras tanto.\n", encoding="utf-8")
    later = time.time() - 1800
    os.utime(dec, (later, later))
    rc, out, data = close_direct(root, opened_iso)
    if rc != 0:
        p.append(f"close.py --directa over a record changed since the opening {W.said(rc, out)}")
    elif not any(a.get("ruta") == f"{W.PROJECT}/decisiones.md" for a in data.get("ajenos") or [] if isinstance(a, dict)):
        p.append(f"decisiones.md, changed on disk after --abierto, is not in «ajenos»: {data.get('ajenos')}")

    if not W.near(W.read(W.SESSION / "close.md"), r"--directa", r"close\.py", r"root",
                  r"(no|without|never)[^.]{0,60}device_commit_files"):
        p.append("session/close.md does not say that close.py runs with --directa over the root, with no device_commit_files")
    rep.escenario("The close writes over the root itself (esencial)", p)


if __name__ == "__main__":
    flow.principal("P102", scenarios)
