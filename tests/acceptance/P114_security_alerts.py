#!/usr/bin/env python3
"""P114 · Lo que dejan los bots y las alertas, en el paso 7 · scenario 2: las alertas de seguridad.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

2. Las alertas de seguridad. Dado el mismo repositorio, entonces la línea sigue con « · alertas: 1 abierta, la más grave
   alta» o « · alertas: ninguna abierta», leídas de las alertas de Dependabot. Si GitHub no deja leerlas (sin permiso, o
   apagadas), dice « · alertas: sin comprobar (<motivo>)» y la entrada se guarda igual: no leer las alertas no impide el
   seguimiento.

How: follow_up.py --save against the fake GitHub, whose `repos/<repo>/dependabot/alerts` answers: three open alerts
(medium, high, low) → the line ends «alertas: 3 abiertas, la más grave alta»; one critical → «alertas: 1 abierta, la más
grave crítica»; [] → «alertas: ninguna abierta»; a 403 «Dependabot alerts are disabled for this repository» and a 404 →
«alertas: sin comprobar (…)», with exit 0 and the entry saved. The request for alerts asks state=open.
Usage, from the repository root: python3 -I tests/acceptance/P114_security_alerts.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P93_follow_up_reads_rules as K  # noqa: E402
import P114_follow_up_lists_them as B  # noqa: E402


def alert(sev):
    return {"number": 1, "state": "open", "security_advisory": {"severity": sev}, "security_vulnerability": {"severity": sev}}


CASES = [("three open", [alert("medium"), alert("high"), alert("low")], "alertas: 3 abiertas, la más grave alta"),
         ("one critical", [alert("critical")], "alertas: 1 abierta, la más grave crítica"),
         ("none", [], "alertas: ninguna abierta"),
         ("disabled (403)", K.Refusal(403, "Dependabot alerts are disabled for this repository."), "alertas: sin comprobar ("),
         ("no access (404)", None, "alertas: sin comprobar (")]


def scenarios(rep):
    problems = []
    for what, answer, want in CASES:
        rc, out, text, gh = B.run({"muestra/portal": B.repository("muestra/portal", [B.bot(21, "Bump", 3)], alerts=answer)})
        if not B.saved(what, rc, out, text, problems):
            continue
        line = B.block(text)[0][1]
        tail = line.split(" · ", 1)[1] if " · " in line else ""
        if not tail.startswith(want):
            problems.append(f"{what}: the line is «{line}», and after « · » it does not start «{want}»")
        if answer is not None and not isinstance(answer, K.Refusal):
            asked = [p for p, _ in gh.requests if "dependabot/alerts" in p]
            if not asked or not all("state=open" in p for p in asked):
                problems.append(f"{what}: the alerts were asked as {asked}, not with state=open")
    rep.escenario("Las alertas de seguridad", problems)


if __name__ == "__main__":
    flow.principal("P114", scenarios)
