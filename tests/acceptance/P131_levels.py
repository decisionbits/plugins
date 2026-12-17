#!/usr/bin/env python3
"""P131 · El control de aceptación por nivel · scenarios 1 to 5b, 9 and 15, against the control.

Approved by Juanjo Jiménez-Alfaro on 2026-12-16 with decision decisionbits-product/plugin#2026-12-16, reviewed by
Fable 5.2 (approve with changes, eleven objections applied), in decisionbits-product/plugin/taller/escenarios-F26.md.
The level is what the control runs, read from the pull request as it is when the run starts (GitHub, not the event):
«borrador» if the event and the pull request now both say draft; «listo» in any other case of a pull request; «main»
on a push to the main branch.

1. (esencial) A draft titled «P01 · …», with P01, P02 and P03 active: only P01's tests run, and the summary says «Nivel:
   borrador · corren las piezas activas del título (P01); todas corren al marcarlo listo».
2. (esencial) A draft «P04 · …» that brings P04's tests, not on the list yet: they must fail as tests, as today, and no
   other piece runs.
3. A draft whose title names no active piece («Kit · …», «Escenarios · P05» of a new piece, a title without a prefix):
   no active piece runs, and the list's checks, the «Kit · » rule (P128) and «red first» still hold.
4. (esencial) A pull request ready for review: every active piece runs, and the summary says «Nivel: listo · corren
   todas las piezas activas (N)».
5. (esencial) A pull request that was a draft when the event fired but is ready when the run starts: level «listo».
5b. (esencial) A pull request whose state cannot be read from GitHub (the API fails, or the title has a line break):
   the run fails with the reason; it never falls to «borrador».
9. (esencial) A push to the main branch: every active piece runs, with no title or list checked against a base, and the
   summary says «Nivel: main».
15. A «Kit · » that touches code, as a draft or ready, fails as in 2.3.8 (P128 holds).

How: the whole job of the template on a temporary repository (flow.comprobar), with the harness's fake `gh` answering
the pull request as it is now (`ahora`), and the push event (`evento="push"`). Each seeded test leaves its mark, so what
ran is read from the marks. The summary is what the steps wrote to $GITHUB_STEP_SUMMARY (flow.resumen).
Usage, from the repository root: python3 -I tests/acceptance/P131_levels.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

KIT_MESSAGE = "solo trae el kit"
DRAFT_P01 = "Nivel: borrador · corren las piezas activas del título (P01); todas corren al marcarlo listo"


def base_files(acc, active, failing=()):
    """P01, P02 and P03 active, each with one seeded test that passes (or fails, if named in failing)."""
    b = {active: "P01\nP02\nP03\n", f"{acc}/conftest.py": "\n"}
    for p in ("P01", "P02", "P03"):
        b[f"{acc}/{p}_alta.py"] = flow.sembrada(f"{p}_alta", "falla" if p in failing else "pasa")
    return b


def ran(read):
    """The pieces whose seeded tests left a mark, sorted."""
    return sorted({n.split("_")[0] for n, _ in read()})


def run(base, head, title, draft, **kw):
    """(rc, output, pieces that ran) of one run, with a fresh marks file."""
    extra, read = flow.marcas()
    rc, out = flow.comprobar(base, head, title, extra, borrador=draft, **kw)
    return rc, out, ran(read)


def says(out, text):
    return [] if text in flow.resumen(out) else [f"the summary does not say «{text}»: «{flow.resumen(out).strip()[:200]}»"]


def scenarios(inf):
    acc, active = flow.plantilla_activas()
    base = base_files(acc, active)
    code = {"src/app.py": "x = 1\n"}

    # 1 · a draft runs only the title's active pieces
    p = []
    rc, out, r = run(base, code, "P01 · Lista de productos", True)
    p += flow.verde(rc, out)
    if r != ["P01"]:
        p.append(f"in a draft «P01 · …», the pieces that ran are {r}, not only P01")
    p += says(out, DRAFT_P01)
    rc, out, r = run(base, code, "P01 + P03 · Dos piezas", True)
    if r != ["P01", "P03"]:
        p.append(f"in a draft «P01 + P03 · …», the pieces that ran are {r}, not P01 and P03")
    inf.escenario("1 · A draft runs only the title's active pieces (esencial)", p, out)

    # 2 · a new piece in a draft: its tests fail as tests, and no other piece runs
    p = []
    head = {f"{acc}/P04_baja.py": flow.sembrada("P04_baja", "falla"), "src/app.py": "x = 1\n"}
    rc, out, r = run(base, head, "P04 · Baja", True)
    p += flow.verde(rc, out, "the draft with P04's failing tests")
    if r != ["P04"]:
        p.append(f"in a draft «P04 · …», the pieces that ran are {r}, not only P04")
    rc, out, _ = run(base, {f"{acc}/P04_baja.py": flow.sembrada("P04_baja", "pasa")}, "P04 · Baja", True)
    if rc == 0:
        p.append("in a draft «P04 · …» whose tests pass, the control stayed green (red first no longer holds)")
    inf.escenario("2 · A new piece's tests still fail first in a draft (esencial)", p, out)

    # 3 · a draft that names no active piece: none runs, and the other checks hold
    p = []
    for title, head in (("Kit · reglas", {"CLAUDE.md": "# reglas\n"}),
                        ("Escenarios · P05", {f"{acc}/P05_alta.py": flow.sembrada("P05_alta", "falla")}),
                        ("Arregla el login", code)):
        rc, out, r = run(base, head, title, True)
        p += [f"«{title}»: {x}" for x in flow.verde(rc, out)]
        if [x for x in r if x in ("P01", "P02", "P03")]:
            p.append(f"in a draft «{title}», active pieces ran: {r}")
    rc, out, _ = run(base, {active: "P01\nP03\n"}, "Arregla el login", True)
    if rc == 0 or not any("P02" in l for l in flow.errores(out)):
        p.append("a draft that takes P02 off the list and keeps its tests no longer fails naming P02")
    rc, out, _ = run(base, {"src/app.py": "x = 2\n"}, "Kit · reglas", True)
    if rc == 0 or not any(KIT_MESSAGE in l for l in flow.errores(out)):
        p.append("a draft «Kit · » with code no longer fails with «Un «Kit · » solo trae el kit…»")
    rc, out, _ = run(base, {f"{acc}/P05_alta.py": flow.sembrada("P05_alta", "pasa")}, "Escenarios · P05", True)
    if rc == 0:
        p.append("a draft «Escenarios · P05» whose tests pass stayed green (red first no longer holds)")
    inf.escenario("3 · A draft that names no active piece runs none, and the checks hold", p)

    # 4 · ready for review: every active piece
    p = []
    rc, out, r = run(base, code, "P01 · Lista de productos", False)
    p += flow.verde(rc, out)
    if r != ["P01", "P02", "P03"]:
        p.append(f"ready for review, the pieces that ran are {r}, not P01, P02 and P03")
    p += says(out, "Nivel: listo · corren todas las piezas activas (3)")
    rc, out, _ = run(base_files(acc, active, failing=("P02",)), code, "P01 · Lista de productos", False)
    if rc == 0 or not any("P02" in l for l in flow.errores(out)):
        p.append("ready for review, a failing P02 that is not in the title does not make it red naming P02")
    inf.escenario("4 · Ready for review runs every active piece (esencial)", p, out)

    # 5 · the event said draft, the pull request is ready now: «listo»
    p = []
    title = "P01 · Lista de productos"
    rc, out, r = run(base, code, title, True, ahora={"title": title, "draft": False})
    if r != ["P01", "P02", "P03"]:
        p.append(f"with the event a draft and the pull request ready now, the pieces that ran are {r}, not all three")
    p += says(out, "Nivel: listo")
    rc, out, r = run(base, code, title, False, ahora={"title": title, "draft": True})
    if r != ["P01", "P02", "P03"]:
        p.append(f"with the event ready and the pull request a draft now, the pieces that ran are {r}, not all three "
                 "(«borrador» only when both say draft)")
    inf.escenario("5 · The state now decides: a draft turned ready runs «listo» (esencial)", p, out)

    # 5b · the state cannot be read: the run fails, never «borrador»
    p = []
    for what, now in (("the API answers 500", 500), ("the API answers 404", 404),
                      ("the title has a line break", {"title": "P01 · uno\nP02 · dos", "draft": True})):
        rc, out, r = run(base, code, "P01 · Lista de productos", True, ahora=now)
        if rc == 0:
            p.append(f"{what}: the run stayed green (it ran {r})")
        elif not flow.errores(out):
            p.append(f"{what}: the run failed without an error that says why")
        if "Nivel: borrador" in flow.resumen(out):
            p.append(f"{what}: the summary says «Nivel: borrador»")
    inf.escenario("5b · An unreadable state fails the run (esencial)", p)

    # 9 · a push to main: every active piece, no title or list against a base
    p = []
    extra, read = flow.marcas()
    rc, out = flow.comprobar(base, code, "", extra, evento="push")
    p += flow.verde(rc, out, "the run on main")
    if ran(read) != ["P01", "P02", "P03"]:
        p.append(f"on main, the pieces that ran are {ran(read)}, not P01, P02 and P03")
    p += says(out, "Nivel: main")
    extra, read = flow.marcas()
    rc, out = flow.comprobar(base, {active: "P01\nP03\n"}, "", extra, evento="push")
    p += [f"a push that changes the list: {x}" for x in flow.verde(rc, out)]
    extra, _ = flow.marcas()
    rc, out = flow.comprobar(base_files(acc, active, failing=("P02",)), code, "", extra, evento="push")
    if rc == 0 or not any("P02" in l for l in flow.errores(out)):
        p.append("on main, a failing P02 does not make the run red naming P02")
    inf.escenario("9 · A push to main runs every active piece (esencial)", p, out)

    # 15 · P128 holds
    p = []
    for draft in (True, False):
        rc, out, _ = run(base, {"src/app.py": "x = 2\n"}, "Kit · pytest", draft)
        if rc == 0 or not any(KIT_MESSAGE in l for l in flow.errores(out)):
            p.append(f"draft={draft}: a «Kit · » with code does not fail with «…{KIT_MESSAGE}…»")
    inf.escenario("15 · A «Kit · » with code fails as in 2.3.8", p)


if __name__ == "__main__":
    flow.principal("P131", scenarios)
