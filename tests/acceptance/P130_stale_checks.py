#!/usr/bin/env python3
"""P130 · Evals que dicen la verdad · scenario 5: las comprobaciones desfasadas, al día, y ninguna otra aflojada.

Approved by Juanjo Jiménez-Alfaro on 2026-12-10 with decision decisionbits-product/plugin#2026-12-10-5, in
decisionbits-product/plugin/taller/escenarios-F25.md, reviewed by Fable 5.2 with the errors lens (11 objections applied):

5. Dadas las comprobaciones desfasadas, entonces se ponen al día y cada una se muestra a quien acepta con su antes y
   después: el tope de 01 sube de 9 a 13 y el de 02 de 15 a 26 (lo medido más un margen pequeño, para que una apertura
   doble siga fallando), con su nota corregida; en 03 y 09, «cambia ventas/area.md» pasa a «la línea del proyecto sigue
   en `ventas/area.md`» y «bloque-igual ventas/area.md Estatus»; en 15 se quita «herramienta db_query». Ninguna otra
   comprobación se quita ni se afloja.

Definition approved with the scenarios: «Comprobación desfasada»: la que pide algo que el diseño de hoy ya no hace.

How (the eval files, against their checks on main at 2.3.8, kept in `P130_checks_before.json`): 01 has
«llamadas-maximo 13@1» instead of «llamadas-maximo 9@1»; 02 has «llamadas-maximo 26» instead of «llamadas-maximo 15»,
and its description gives the cap as 26; 03 and 09 have neither «cambia ventas/area.md» nor any other «cambia
ventas/area.md…», and have «contiene ventas/area.md <text>» with a text of the project's line (one that has «cuentas»)
and «bloque-igual ventas/area.md Estatus»; 15 has no «herramienta db_query» and keeps «marca-tablero ventas/cuentas».
Every other check every eval had on main is still there, word for word (so none is loosened: a cap or a path that
changes is a check removed), except what scenario 3 changes in 05 («herramienta device_request_delete_permission»
leaves). No eval of main is gone. Checks may be added. The before and after the session shows whoever accepts is
printed, for that, when the test runs.
Usage, from the repository root: python3 -I tests/acceptance/P130_stale_checks.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P130_one_list_per_message as S  # noqa: E402

# what P130 takes out of each eval, with what replaces it (scenario 5, and scenario 3 for 05)
REPLACED = {
    "01": {"llamadas-maximo 9@1": ["llamadas-maximo 13@1"]},
    "02": {"llamadas-maximo 15": ["llamadas-maximo 26"]},
    "03": {"cambia ventas/area.md": ["contiene ventas/area.md <the project's line>", "bloque-igual ventas/area.md Estatus"]},
    "09": {"cambia ventas/area.md": ["contiene ventas/area.md <the project's line>", "bloque-igual ventas/area.md Estatus"]},
    "15": {"herramienta db_query": []},
    "05": {"herramienta device_request_delete_permission": ["existe ventas/cuentas/_to_delete/sesiones (1).md"]},
}


def project_line(checks):
    return [c for c in checks if re.match(r"^contiene ventas/area\.md \S", c) and "cuentas" in c]


def scenarios(rep):
    base = S.before()
    files = S.eval_files()
    problems = []
    for name, old in base.items():
        number = name[:2]
        if name not in files:
            problems.append(f"eval {name}, which main has, is gone")
            continue
        now = S.read_eval(files[name])["comprobar"]
        out = REPLACED.get(number, {})
        lost = [c for c in old if c not in now and c not in out]
        if lost:
            problems.append(f"eval {name} lost or loosened checks it had on main: {lost}")
        kept = [c for c in out if c in now]
        if kept:
            problems.append(f"eval {name} still has {kept}")
        # what replaces each
        if number == "01" and "llamadas-maximo 13@1" not in now:
            problems.append("eval 01 does not have «llamadas-maximo 13@1»")
        if number == "02":
            if "llamadas-maximo 26" not in now:
                problems.append("eval 02 does not have «llamadas-maximo 26»")
            d = S.read_eval(files[name])["descripcion"]
            if not S.near(d, r"\b26\b", r"\bcap\b|tope|calls|llamadas"):
                problems.append("the note of eval 02 does not give its cap as 26")
        if number in ("03", "09"):
            other = [c for c in now if re.match(r"^cambia ventas/area\.md", c) and c != "cambia ventas/area.md"]
            if other:
                problems.append(f"eval {name} still asks that ventas/area.md changes: {other}")
            if not project_line(now):
                problems.append(f"eval {name} does not check that the project's line is still in ventas/area.md "
                                "(«contiene ventas/area.md <text of the line of cuentas>»)")
            if "bloque-igual ventas/area.md Estatus" not in now:
                problems.append(f"eval {name} does not have «bloque-igual ventas/area.md Estatus»")
        if number == "15" and "marca-tablero ventas/cuentas" not in now:
            problems.append("eval 15 lost «marca-tablero ventas/cuentas»")
        if out:
            print(f"        {name}: before {sorted(out)} · after "
                  f"{sorted(set(now) - set(old)) or '(nothing new)'}")
    unknown = sorted({c.split()[0] for p in files.values() for c in S.read_eval(p)["comprobar"] if c.split()} - S.known_checks())
    if unknown:
        problems.append(f"some eval uses checks run.py does not know: {unknown}")
    rep.escenario("5 · Las comprobaciones desfasadas, al día, y ninguna otra aflojada", problems)


if __name__ == "__main__":
    flow.principal("P130", scenarios)
