#!/usr/bin/env python3
"""P106 · Los ocho pasos declarados · scenario 10: un hueco con nombre de fila no confunde a nadie.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí»):

10. Un hueco con nombre de fila no confunde a nadie. Dada una fila de «Huecos aceptados» cuya primera celda dice «R5» por
    error, cuando corren `audit.py` y el tablero, entonces no la toman por la fila R5 de su repositorio, y la auditoría
    dice que el identificador del hueco no es válido.

How: P07's sample root and P07's `configuracion.md` (R5 «cumple · 2026-10-28» in the column of muestra/portal) with,
appended, a section «## Huecos aceptados» with the approved header (scenario 5) and one row whose first cell is «R5» and
whose last is «Juanjo Jiménez-Alfaro»; the audit's data from P07's fake GitHub, as in P106_filled_configuration_same.py.
- `audit.py <raíz> ventas/portal --datos <json>` (the proposal in text, as whoever accepts reads it) exits with 0 or 3,
  and a line of what it prints (stdout or stderr) carries both «identificador» (any case) and «R5»: that is the check of
  «dice que el identificador del hueco no es válido»;
- `audit.py … --json --escribir`: its «filas» are those of the same run without the section, with no «R5» among them,
  and the file after the write is the one written without the section followed by the section byte for byte (the R5 of
  «Repositorios» and the gap's row unchanged);
- the board: `context_core.dev_view.configuration_states(text, ["muestra/portal"])` gives the same as without the
  section, with R5 «cumple · 2026-10-28» (never the gap's cells).
Usage, from the repository root: python3 -I tests/acceptance/P106_gap_named_like_a_row.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P07_audit as A  # noqa: E402  (the sample root's configuration)
import P106_filled_configuration_same as F  # noqa: E402  (the audit's runs and the board's reading)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)

GAPS = ("\n## Huecos aceptados\n\n| # | Hueco | Qué lo cubre | Vence | Lo aceptó |\n|---|---|---|---|---|\n"
        "| R5 | Solo Juanjo puede desplegar a Prod | Juanjo despliega a mano y lo anota | 2027-01-31 | Juanjo Jiménez-Alfaro |\n")
R5 = "cumple · 2026-10-28"


def scenarios(rep):
    problems = []
    if f"| R5 | A Prod solo despliega quien administra | Quién tiene permiso de desplegar en Prod | {R5} |" not in A.CONFIGURATION:
        raise flow.Montaje("P07's configuracion.md has no longer R5 «cumple · 2026-10-28»")
    path = F.collect(problems)
    if path is not None:
        base, text = A.CONFIGURATION, A.CONFIGURATION + GAPS
        rc, said, _, _ = F.audit(problems, path, text, as_json=False)
        if rc in (0, 3) and not any("identificador" in l.lower() and "R5" in l for l in said.splitlines()):
            problems.append("audit.py does not say that the gap's identifier «R5» is not valid (no line with "
                            f"«identificador» and «R5»): {A.last_lines(said, 6)}")
        _, _, j0, after0 = F.audit(problems, path, base, write=True)
        _, _, j, after = F.audit(problems, path, text, write=True)
        if j is not None and j0 is not None:
            rows, rows0 = j.get("filas") or {}, j0.get("filas") or {}
            if any(k == "R5" or k.startswith("R5 ") for k in rows):
                problems.append(f"audit.py proposes R5 from the gap: {F.dumps({k: v for k, v in rows.items() if k.startswith('R5')})[:240]}")
            if F.dumps(rows) != F.dumps(rows0):
                problems.append(f"with the gap «R5», audit.py's «filas» are {F.dumps(rows)[:300]}, and without it {F.dumps(rows0)[:300]}")
        if after0 is not None and after != after0 + GAPS:
            problems.append("with the gap «R5», the file after audit.py --escribir is not the one written without it "
                            "followed by «Huecos aceptados» byte for byte")
        s = V.reader("configuration_states", problems)
        if s is not None:
            got = V.call(s, [text, [F.REPO_]], problems, "configuration_states(with the gap «R5»)")
            got0 = V.call(s, [base, [F.REPO_]], problems, "configuration_states(without the gap)")
            if got is not None and got0 is not None:
                if F.dumps(got) != F.dumps(got0):
                    problems.append(f"with the gap «R5», the board reads {F.dumps(got)[:240]}, and without it {F.dumps(got0)[:240]}")
                if ((got or {}).get(F.REPO_) or {}).get("R5") != R5:
                    problems.append(f"the board reads R5 of {F.REPO_} as {F.dumps(((got or {}).get(F.REPO_) or {}).get('R5'))}, not «{R5}»")
    rep.escenario("Un hueco con nombre de fila no confunde a nadie", problems)


if __name__ == "__main__":
    flow.principal("P106", scenarios)
