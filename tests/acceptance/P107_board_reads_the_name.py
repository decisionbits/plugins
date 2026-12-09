#!/usr/bin/env python3
"""P107 · La auditoría comprueba lo que bloquea · scenario 9: el tablero lee el nombre.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, los diez»):

9. El tablero lee el nombre. Dada una celda de la configuración `cumple · AAAA-MM-DD · Nombre Apellido` (o `no cumple ·
   …`), cuando el tablero la lee, entonces la muestra como hoy muestra `cumple · AAAA-MM-DD` (o `no cumple · …`), con su
   fecha; una celda sin nombre sale como hoy.

How: as P93's board tests do. The reader, context_core.dev_view.configuration_states over P93's configuracion.md (the
kit's template filled in) with named cells, gives each cell as written. The page, run with node as
P93_board_shows_protections.py runs it («Protecciones del repositorio» of the «Desarrollo» tab), with
«configuracion_repos» of `muestra/portal`: R1 «cumple · 2026-11-28 · Ana Pérez», R2 «no cumple · 2026-11-20 · Ana
Pérez», R3 «cumple · 2026-11-28» (no name) and R5 «cumple · 2026-11-28 · Luis Gómez»:
- R1, R3 and R5 say «Comprobado» and carry 2026-11-28 (in a <time datetime> or as text), without data-aviso;
- R2 and «pruebas» say «No se cumple» and carry 2026-11-20, with data-aviso;
- none of them says «Sin comprobar».
How the line looks beyond its text is left to the verification on screen.
Usage, from the repository root: python3 -I tests/acceptance/P107_board_reads_the_name.py (0 passes, 1 fails, 2 could
not be set up).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)
import P93_board_reads_configuration as R  # noqa: E402  (the configuration from the template)
import P93_board_shows_protections as S  # noqa: E402  (what the board receives, the section, a line)

NAMED = {"R1": "cumple · 2026-11-28 · Ana Pérez", "R2": "no cumple · 2026-11-20 · Ana Pérez",
         "R3": "cumple · 2026-11-28", "R5": "cumple · 2026-11-28 · Luis Gómez"}


def scenarios(rep):
    problems = []
    f = V.reader("configuration_states", problems)
    if f is not None:
        got = V.call(f, [R.configuration(states=NAMED), ["muestra/portal"]], problems, "configuration_states(named cells)")
        if got is not None and (not isinstance(got, dict) or got.get("muestra/portal") != NAMED):
            problems.append(f"configuration_states gives {json.dumps(got, ensure_ascii=False, default=str)[:240]}, not the "
                            f"cells as written {json.dumps(NAMED, ensure_ascii=False)}")
    dv = S.dv_with(repos=["muestra/portal"], rules=[{"repo": "muestra/portal", "reglas": "al día"}],
                   config={"muestra/portal": dict(NAMED)})
    _, sec = S.section(dv, problems)
    if sec is not None:
        for key, word, date, warned in (("R1", "Comprobado", "2026-11-28", False), ("R3", "Comprobado", "2026-11-28", False),
                                        ("R5", "Comprobado", "2026-11-28", False), ("R2", "No se cumple", "2026-11-20", True),
                                        ("pruebas", "No se cumple", "2026-11-20", True)):
            el = S.line(sec, "muestra/portal", key, problems)
            if el is None:
                continue
            t = P59.text_of(el)
            cell = NAMED["R2" if key == "pruebas" else key]
            if word not in t or date not in el or S.warned(el) != warned or "Sin comprobar" in t:
                problems.append(f"the line {key} with the cell «{cell}» does not read «{word} · {date}»"
                                f"{' as a warning' if warned else ' without a warning'}: «{t[:160]}»")
    rep.escenario("El tablero lee el nombre", problems)


if __name__ == "__main__":
    flow.principal("P107", scenarios)
