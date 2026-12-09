#!/usr/bin/env python3
"""P107 · La auditoría comprueba lo que bloquea · scenario 8 (esencial): R5, R10 y R11, a mano.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, los diez»):

8. R5, R10 y R11, a mano (esencial). Dadas las celdas de R5, R10 y R11 de cada repositorio, entonces la auditoría las
   enseña como «comprobado a mano · <fecha> · <quién>» cuando la celda dice `cumple · AAAA-MM-DD · Nombre Apellido`; con
   `no cumple · AAAA-MM-DD · Nombre Apellido`, lo mismo seguido de «: no cumple»; «· sin decir quién» cuando no lleva
   nombre, y entonces dice que se añade «· Nombre Apellido» a la celda; tal cual cuando empieza por «no aplica» o
   «excepción»; y «sin comprobar» cuando está vacía, sin fecha válida, o no hay fila o columna de ese repositorio. Nunca
   las escribe, y siguen en la lista de lo que la API no ve.

How: by hand, over the base data, with P07's configuracion.md and the template's rows R8 to R11 added after R7 (and
«Cómo se trabaja» filled in). What the audit shows of a row is read in its text output after the row's name, up to the
next row's name on that line (P107_budget_warns_never_blocks.after_row):
- R5 «cumple · 2026-12-01 · Ana Pérez», R10 «no cumple · 2026-12-02 · Luis Gómez», R11 «cumple · 2026-12-03»:
  «comprobado a mano · 2026-12-01 · Ana Pérez»; «comprobado a mano · 2026-12-02 · Luis Gómez: no cumple»; «comprobado a
  mano · 2026-12-03 · sin decir quién», and the output says «· Nombre Apellido»;
- R5 «excepción · ver la nota», R10 «no aplica · una sola persona», R11 empty: the first two as written, R11 «sin
  comprobar»;
- R5 «cumple · 2026-02-30 · Ana Pérez», R10 «cumple · ayer · Luis Gómez», and no R11 row: «sin comprobar» for the three;
- two repositories («Repositorios: muestra/portal, muestra/api», data of both) and the table with only the column of
  muestra/portal: on a line that names muestra/api, «sin comprobar» after R5, R10 and R11;
- with --json --escribir over the first, the file keeps the three cells byte for byte and «sin_api» still lists R5, R10
  and R11.
Usage, from the repository root: python3 -I tests/acceptance/P107_by_hand_rows.py (0 passes, 1 fails, 2 could not be
set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P07_audit as A  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402  (the data, the configuration, the audit's runs)
import P107_bounded_sample as B  # noqa: E402  (two repositories)

R7 = "| R7 | El `CLAUDE.md` existe y tiene las reglas de la plantilla del kit | El archivo | cumple · 2026-10-28 |\n"
ROWS = {"R8": "| R8 | Las alertas de dependencias están encendidas | En GitHub, el repositorio → Settings → Advanced Security: Dependabot alerts | {} |\n",
        "R9": "| R9 | El escaneo de secretos con protección al subir está encendido, donde el plan de GitHub lo da | En el mismo sitio | {} |\n",
        "R10": "| R10 | Con dos o más personas, Claude trabaja con una credencial propia que no puede unir, aprobar ni cambiar reglas | Los permisos de esa credencial | {} |\n",
        "R11": "| R11 | Con dos o más personas, los secretos de Prod viven en un entorno que solo usa la rama principal | En GitHub, el repositorio → Settings → Environments | {} |\n"}
R5 = "| R5 | A Prod solo despliega quien administra | Quién tiene permiso de desplegar en Prod | cumple · 2026-10-28 |\n"


def config(r5, r10, r11):
    """P07's configuracion.md with R5's cell, R8 to R11 after R7 (r11 None: without the R11 row), and «Cómo se trabaja»."""
    text = A.CONFIGURATION
    if text.count(R7) != 1 or text.count(R5) != 1:
        raise flow.Montaje("P07's configuracion.md no longer has its rows R5 and R7 as this test expects them")
    extra = ROWS["R8"].format("cumple · 2026-10-28") + ROWS["R9"].format("no aplica") + ROWS["R10"].format(r10)
    extra += ROWS["R11"].format(r11) if r11 is not None else ""
    text = text.replace(R7, R7 + extra).replace(R5, R5.replace("cumple · 2026-10-28", r5))
    return H.configuration(base_text=text)


def shows(problems, what, text, row, want, repo=None):
    segs = H.after_row(text, row)
    if repo is not None:
        segs = [s for l in H.lines_with(text, repo) for s in H.after_row(l, row)]
    if not any(want.lower() in s.lower() for s in segs):
        problems.append(f"{what}, the audit does not show {row}{' of ' + repo if repo else ''} as «{want}»: "
                        f"{[s.strip()[:80] for s in segs][:4]}")


def cells(text):
    out = {}
    for l in text.splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")] if l.strip().startswith("|") else []
        if c and re.fullmatch(r"R(5|10|11)", c[0]):
            out[c[0]] = c[-1]
    return out


def scenarios(rep):
    problems = []
    b = H.base(problems)
    if b is not None:
        d = H.with_checks(b, {})
        named = config("cumple · 2026-12-01 · Ana Pérez", "no cumple · 2026-12-02 · Luis Gómez", "cumple · 2026-12-03")
        text = H.text_of(problems, d, config=named)
        if text:
            what = "with named cells"
            shows(problems, what, text, "R5", "comprobado a mano · 2026-12-01 · Ana Pérez")
            shows(problems, what, text, "R10", "comprobado a mano · 2026-12-02 · Luis Gómez: no cumple")
            shows(problems, what, text, "R11", "comprobado a mano · 2026-12-03 · sin decir quién")
            if "· nombre apellido" not in text.lower():
                problems.append("with R11 «cumple · 2026-12-03», without a name, the audit does not say that "
                                "«· Nombre Apellido» is added to the cell")
        text = H.text_of(problems, d, config=config("excepción · ver la nota", "no aplica · una sola persona", ""))
        if text:
            what = "with «excepción», «no aplica» and an empty cell"
            shows(problems, what, text, "R5", "excepción · ver la nota")
            shows(problems, what, text, "R10", "no aplica · una sola persona")
            shows(problems, what, text, "R11", "sin comprobar")
        text = H.text_of(problems, d, config=config("cumple · 2026-02-30 · Ana Pérez", "cumple · ayer · Luis Gómez", None))
        if text:
            what = "with dates that are not valid and no R11 row"
            for row in ("R5", "R10", "R11"):
                shows(problems, what, text, row, "sin comprobar")
        api = H.with_checks(b, {})
        api["repo"] = "muestra/api"
        text = H.text_of(problems, [d, api], config=named, changes=B.TWO)
        if text:
            what = "with muestra/api without a column"
            for row in ("R5", "R10", "R11"):
                shows(problems, what, text, row, "sin comprobar", repo="muestra/api")
        rc, out, err, j, after = H.audit(problems, d, config=named, write=True, as_json=True)
        if after is not None and cells(after) != cells(named):
            problems.append(f"with --escribir, R5, R10 and R11 went from {cells(named)} to {cells(after)}")
        if j is not None:
            missing = [r for r in ("R5", "R10", "R11") if r not in (j.get("sin_api") or [])]
            if missing:
                problems.append(f"«sin_api» does not list {missing}: {json.dumps(j.get('sin_api'))}")
    rep.escenario("R5, R10 y R11, a mano (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P107", scenarios)
