#!/usr/bin/env python3
"""P110 · La pestaña «Desarrollo» por pasos · scenario 3: una fila por paso.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, todo»):

3. Una fila por paso. Dada la sección, entonces hay una fila por paso con su número, su nombre llano, quién responde,
   su fuerza y su estado. En «Responde», solo «Acepta» y «Construye» se cambian por el nombre de la persona; «Un
   revisor y un modelo que no construyó», «La organización» y «Administra» salen como están. El estado sale como lo
   escribe el proyecto («declarado · fecha», «no aplica · motivo») o «sin declarar». Las filas «sin declarar» van
   primero y en el color del aviso. No salen códigos R ni PL, nombres de archivo, nombres de ISO ni minutos de CI.

How, from two places:
- the page, as P110_how_we_work_in_its_place.py runs it, with Ana Pérez building and Luis Gómez accepting, and «Cómo se
  trabaja» declared but for step 2 («no aplica · sin prototipos, es una API»), step 3 (both cells still in brackets,
  "") and step 7 («Cómo se hace» written, «Estado» ""); the verification rows and the repository's mechanisms all in
  order, so no other warning is due. Inside «Cómo se trabaja», «Ver todo» closed:
  - eight elements data-paso, 1 to 8, each with six children data-col numero, nombre, responde, fuerza, como and estado;
  - «numero» is the step's number; «nombre» and «fuerza» have the kit's texts; «responde» has, for each step, the kit's
    cell with «Acepta» as «Luis Gómez» and «Construye» as «Ana Pérez» («Luis Gómez», «Ana Pérez; aprueba Luis Gómez»,
    «Ana Pérez», «Un revisor y un modelo que no construyó», «Luis Gómez; despliega Administra», «La organización») and no
    longer the word «Acepta» or «Construye»;
  - «estado» has «declarado» and its date (as written or as the page writes dates), «no aplica · sin prototipos, es una
    API», or «sin declarar» for 3 and 7;
  - the order is 3, 7, 1, 2, 4, 5, 6, 8, and only 3 and 7 carry data-aviso;
  - the block's text has no code R… or PL…, no file name (….md, .py, .yml, .yaml, .json, .html, .txt), no «ISO» and no
    «minuto(s)».
- the reader, context_core.dev_view.configuration_steps(text) over the kit's template with step 1 filled («Cómo se
  hace» and «declarado · 2026-11-20») and the rest as the template leaves them: {"seccion": true, "pasos": {"1": {…},
  …}} with step 1's five cells as written and step 3's «como» and «estado» "" (still in brackets).
Added, beyond the scenario: what the project writes in a step is data: a «<script>» in «Cómo se hace» comes out escaped.
Changed in 2.3.3 (P111, scenarios 1, 2 and 4, approved by Juanjo Jiménez-Alfaro on 2026-12-09): «responde» is «quien»,
tags of persons, Claude and the organization, and «fuerza» is a scale. Each step still has its six columns; «fuerza» is
checked by the level its scale marks (W.LEVEL) instead of the kit's text, and «quien» by the persons' names in place of
the roles, as «responde» was; what each tag says is P111's.
Usage, from the repository root: python3 -I tests/acceptance/P110_one_row_per_step.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import json, re  # noqa: E402

NOT_APPLY = "no aplica · sin prototipos, es una API"
RESPONDS = {"1": "Luis Gómez", "2": "Luis Gómez", "3": "Ana Pérez; aprueba Luis Gómez", "4": "Ana Pérez",
            "5": "Un revisor y un modelo que no construyó", "6": "Luis Gómez; despliega Administra",
            "7": "La organización", "8": "Luis Gómez"}
REPLACED = {"1", "2", "3", "4", "6", "8"}
FORBIDDEN = ((r"\b(?:R|PL)\d+\b", "a code R… or PL…"),
             (r"\b[\w-]+\.(?:md|py|ya?ml|json|html|txt)\b", "a file name"),
             (r"\bISO\b", "the name of an ISO"), (r"\bminutos?\b", "CI minutes"))


def dv_three():
    return W.dv_with(como_se_trabaja={"seccion": True, "pasos": W.declared_steps(
        s2=(W.HOW_IT_IS_DONE["2"], NOT_APPLY), s3=("", ""), s7=(W.HOW_IT_IS_DONE["7"], ""))})


def rows(problems):
    h = W.page(dv_three(), problems)
    a = W.area(h, problems) if h is not None else None
    if a is None:
        return
    kit = W.kit_steps()
    order = W.steps_order(a)
    if sorted(order) != [str(n) for n in range(1, 9)]:
        problems.append(f"«{W.TITLE}» has the steps {order}, not one element data-paso per step 1 to 8")
    elif order != ["3", "7", "1", "2", "4", "5", "6", "8"]:
        problems.append(f"the steps come in the order {order}, not «sin declarar» first (3, 7) and then the rest by number")
    for n in [str(x) for x in range(1, 9)]:
        st = W.step(a, n, problems)
        if st is None:
            continue
        got = {c: W.col(st, c) for c in W.COLUMNS}
        missing = [c for c, v in got.items() if v is None]
        if missing:
            problems.append(f"step {n} has no data-col {missing}")
        if got["numero"] is not None and got["numero"] != n:
            problems.append(f"step {n}'s «numero» is «{got['numero']}»")
        if got["nombre"] is not None and kit[n]["nombre"] not in got["nombre"]:
            problems.append(f"step {n}'s «nombre» is «{got['nombre']}», without the kit's «{kit[n]['nombre']}»")
        # 2.3.3 (P111): the strength is the scale's level, no longer the kit's text
        if W.level(st) != W.LEVEL[n]:
            problems.append(f"step {n}'s scale marks «{W.level(st)}», not «{W.LEVEL[n]}»")
        r = got["quien"]
        if r is not None and n in REPLACED:
            for who in re.findall(r"Luis Gómez|Ana Pérez", RESPONDS[n]):
                if who not in r:
                    problems.append(f"step {n}'s «quien» is «{r}», without «{who}»")
            if re.search(r"\b(Acepta|Construye)\b", r):
                problems.append(f"step {n}'s «quien» still says the role («{r}»), not the person's name")
        e = got["estado"]
        if e is not None:
            if n in ("3", "7"):
                if W.NOT_DECLARED not in e:
                    problems.append(f"step {n}'s «estado» is «{e}», not «{W.NOT_DECLARED}»")
            elif n == "2":
                if NOT_APPLY not in e:
                    problems.append(f"step 2's «estado» is «{e}», not «{NOT_APPLY}» as written")
            elif "declarado" not in e or not W.has_date(st, "2026-11-20") or W.NOT_DECLARED in e:
                problems.append(f"step {n}'s «estado» is «{e}», not «declarado · 2026-11-20»")
        if W.warned(st) != (n in ("3", "7")):
            problems.append(f"step {n} {'has no' if n in ('3', '7') else 'has a'} data-aviso"
                            f"{' (it is «sin declarar»)' if n in ('3', '7') else ' (it is declared and in order)'}")
    t = W.text(a)
    for rx, what in FORBIDDEN:
        m = re.search(rx, t)
        if m:
            problems.append(f"«{W.TITLE}» shows {what}: «{m.group(0)}»")


def reader(problems):
    t = W.fill_rows(W.template_text(), W.TITLE, {"1": {4: W.HOW_IT_IS_DONE["1"], 5: W.DECLARED}})
    got = W.read("configuration_steps", [t], problems, "configuration_steps(the template with step 1 filled)")
    if got is None:
        return
    if not isinstance(got, dict) or got.get("seccion") is not True or not isinstance(got.get("pasos"), dict):
        problems.append(f"configuration_steps gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, not "
                        "{\"seccion\": true, \"pasos\": {…}}")
        return
    pasos = {str(k): v for k, v in got["pasos"].items()}
    kit = W.kit_steps()
    want1 = {"nombre": kit["1"]["nombre"], "responde": kit["1"]["responde"], "fuerza": kit["1"]["fuerza"],
             "como": W.HOW_IT_IS_DONE["1"], "estado": W.DECLARED}
    if {k: (pasos.get("1") or {}).get(k) for k in want1} != want1:
        problems.append(f"configuration_steps gives step 1 {json.dumps(pasos.get('1'), ensure_ascii=False)}, not "
                        f"{json.dumps(want1, ensure_ascii=False)}")
    s3 = pasos.get("3") or {}
    if s3.get("como") != "" or s3.get("estado") != "":
        problems.append(f"configuration_steps gives step 3, still in brackets, {json.dumps(s3, ensure_ascii=False)[:200]}, "
                        "not «como» and «estado» \"\"")


def escaped(problems):
    dv = W.dv_with(como_se_trabaja={"seccion": True, "pasos": W.declared_steps(s7=("<script>alert(1)</script>", W.DECLARED))})
    h = W.page(dv, problems)
    a = W.area(h, problems) if h is not None else None
    if a is not None and "<script" in a:
        problems.append(f"«{W.TITLE}» carries a <script> from «Cómo se hace», not escaped")


def scenarios(inf):
    problems = []
    rows(problems)
    reader(problems)
    inf.escenario("Una fila por paso", problems)
    problems = []
    escaped(problems)
    inf.escenario("Añadido: lo que escribe el proyecto en un paso se escapa", problems)


if __name__ == "__main__":
    flow.principal("P110", scenarios)
