#!/usr/bin/env python3
"""P88 · The short close (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05, in
decisionbits-product/plugin/taller/escenarios-F15-P87-P89.md; decision decisionbits-product/plugin#2026-12-05-5).

- S1 · One call. Given a session that registered no decision and a cambios.json without «decisiones», When the close
  runs, Then one close.py call, without --comprobar and without --listado, writes sesiones.md and proyecto.md and returns
  the entry as it was written («entrada»).
- S2 · No listing. Given that close, Then session/close.md says the short close is one close.py call, with no listing
  before it.
- S3 · An unnamed document, said after. Given a document this session returned (mirror.py hecho) that «Escribió:» does
  not name, When the short close writes, Then «sin_nombrar» carries it and «respuesta» says it after writing; a document
  this session did not return is not in it.
- S4 · With decisions, two calls. Then session/close.md keeps --comprobar first for a close with decisions.
- S5 · The board's mark stays. Given a short close, Then «respuesta» carries the board's mark.
- S6 · The date guard protects. Then session/close.md still sends a file back for mtime-drift as «Back to the folder» says.

Through close.py on P66_who_else_works.py's sample root, which is also the container's copy.
Usage, from the repository root: python3 -I tests/acceptance/P88_short_close.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P66_who_else_works as p66  # noqa: E402

CLOSE_MD = p66.SESSION / "close.md"


def short_close(root, wrote=None, status=False):
    t, _ = p66.opened()
    changes = p66.changes_json(root, wrote)
    if status:   # the Estatus too, as a close leaves it
        c = json.loads(changes.read_text(encoding="utf-8"))
        today = c["sesion"].splitlines()[0][3:13]
        c["proyecto"] = {"estatus": f"{today} · **El plan está escrito.**\n- **Siguiente:** lanzarla."}
        changes.write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
    args = [p66.CLOSE, root, p66.PROJECT, changes, "--cuenta", p66.ANA, "--cualquier-fecha",
            "--sin-fechas", "--abierto", t]
    rc, out = p66.run(*args)
    return rc, out, p66.last_json(out)


def scenarios(rep):
    try:
        root = p66.new_root()
    except p66.SetupFailed as ex:
        raise flow.Montaje(str(ex))
    text = CLOSE_MD.read_text(encoding="utf-8") if CLOSE_MD.is_file() else ""

    # S1 · one call
    p = []
    rc, out, j = short_close(root, status=True)
    if rc != 0:
        p.append(f"close.py exited with {rc}: {out.strip()[-300:]}")
    else:
        for f in ("sesiones.md", "proyecto.md"):
            if f"{p66.PROJECT}/{f}" not in (j.get("escritos") or []):
                p.append(f"the short close did not write {f}: escritos = {j.get('escritos')}")
        e = j.get("entrada")
        if not isinstance(e, str) or not e.startswith("## "):
            p.append(f"the short close does not return the entry as written («entrada»): {str(e)[:120]}")
        elif e.splitlines()[0] not in (root / p66.PROJECT / "sesiones.md").read_text(encoding="utf-8"):
            p.append("«entrada» is not what sesiones.md carries")
    rep.escenario("S1 · One call", p)

    # S2 · no listing before a short close
    p = []
    m = re.search(r"short close", text, re.I)
    if not m:
        p.append("session/close.md does not name the short close")
    else:
        w = text[max(0, m.start() - 800): m.end() + 1200]
        if not re.search(r"one `?close\.py`? call", w):
            p.append("session/close.md does not say the short close is one close.py call")
        if not re.search(r"(no|without( a)?) (recursive )?listing", w):
            p.append("session/close.md does not say the short close takes no listing")
    rep.escenario("S2 · No listing", p)

    # S3 · an unnamed document, said after
    p = []
    try:
        root3 = p66.new_root()
        p66.returned(root3, "taller/nota.md")
    except p66.SetupFailed as ex:
        raise flow.Montaje(str(ex))
    for rel in ("taller/nota.md", "taller/otra.md"):
        (root3 / p66.PROJECT / rel).touch()
    rc, out, j = short_close(root3)
    if rc != 0:
        p.append(f"close.py exited with {rc}: {out.strip()[-300:]}")
    else:
        sn = j.get("sin_nombrar") or []
        if not any(str(x).endswith("taller/nota.md") for x in sn):
            p.append(f"«sin_nombrar» does not carry taller/nota.md, returned by this session: {sn}")
        if any(str(x).endswith("taller/otra.md") for x in sn):
            p.append(f"«sin_nombrar» carries taller/otra.md, which this session did not return: {sn}")
        said = json.dumps(j.get("respuesta"), ensure_ascii=False)
        if "nota.md" not in said:
            p.append("«respuesta» does not say taller/nota.md")
        elif "no lo escribió esta sesión" in said:   # review of 2.1.0: it was said as someone else's change
            p.append("«respuesta» says taller/nota.md was not written by this session, which returned it")
    rep.escenario("S3 · An unnamed document, said after", p)

    # S4 · with decisions, --comprobar first
    p = []
    if not re.search(r"with decisions.{0,400}--comprobar|--comprobar.{0,400}with decisions", text, re.S | re.I):
        p.append("session/close.md does not keep --comprobar first for a close with decisions")
    rep.escenario("S4 · With decisions, two calls", p)

    # S5 · the board's mark
    p = []
    rc, out, j = short_close(p66.new_root())
    if rc != 0:
        p.append(f"close.py exited with {rc}")
    elif "board's mark" not in json.dumps(j.get("respuesta"), ensure_ascii=False):
        p.append("the short close's «respuesta» does not carry the board's mark")
    rep.escenario("S5 · The board's mark stays", p)

    # S6 · the date guard
    p = []
    if "mtime-drift" not in text or "Back to the folder" not in text:
        p.append("session/close.md no longer sends a file back for mtime-drift in «Back to the folder»")
    rep.escenario("S6 · The date guard protects", p)


if __name__ == "__main__":
    flow.principal("P88", scenarios)
