#!/usr/bin/env python3
"""P93 · What is missing (scenarios 21 to 23 of `taller/escenarios-P92-P93.md`, with the row «Al unir» of the kit's
template, approved by Juanjo Jiménez-Alfaro on 2026-12-06 after consulting Fable (decisionbits-product/plugin#2026-12-06-8)).

22. What is missing. If the file, the table or the row is missing, or the cell still has the template's text (between
    brackets), the line says «Sin escribir: falta «Al unir» en la configuración del proyecto» (or «Dónde corre»),
    marked as a warning.

From two places:
- the reader: configuration_verification(text) gives "" for a row that is missing, for a cell that starts with «[» and
  ends with «]», and for both when the file has no «Verificación» (or is empty);
- the page, as P93_board_shows_protections.py runs it: with «verificacion» None (no file), without the key, and with
  both values "", each line (data-linea «prueba» and «al-unir») says «Sin escribir: falta «Dónde corre» en la
  configuración del proyecto» or «… «Al unir» …», with data-aviso.
Changed in 2.3.0 (P110, approved by Juanjo Jiménez-Alfaro on 2026-12-08 with the table of changes to P93): before, each
line said «Sin escribir: falta …», with data-aviso; after, the step it belongs to (5 for «Dónde corre», 6 for «Al unir»)
comes out «sin declarar» in its «Estado» (data-col="estado"), with data-aviso on its row. The reader is checked as before.
The other six steps are declared in these cases, and with both rows written steps 5 and 6 are not «sin declarar», so the
missing row is what makes them so (the version's review found the check passing with no step declared at all).
Usage, from the repository root: python3 -I tests/acceptance/P93_verification_missing.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)
import P93_board_reads_configuration as C  # noqa: E402  (the configuration made from the template)
import P93_board_shows_protections as S  # noqa: E402  (the section, a warning)
import P93_verification_lines as L  # noqa: E402  (the rows filled in, the two lines)
import P110_how_we_work_in_its_place as W  # noqa: E402  (the eight steps declared, as the board receives them)
import json, re  # noqa: E402

EMPTY = {"donde_corre": "", "al_unir": ""}
SAYS = {"prueba": "Sin escribir: falta «Dónde corre» en la configuración del proyecto",
        "al-unir": "Sin escribir: falta «Al unir» en la configuración del proyecto"}


def scenarios(inf):
    problems = []
    filled = L.with_rows(C.configuration())
    no_row = "\n".join(l for l in filled.split("\n") if not l.startswith("| Al unir |"))
    placeholder = L.with_rows(C.configuration(), where="[Release; sin Release, la aplicación levantada]",
                              on_merge="[Qué pasa cuando quien acepta une]")
    no_table = filled.split("## Verificación")[0]
    f = V.reader("configuration_verification", problems)
    if f is not None:
        for what, t, want in (("without the row «Al unir»", no_row, {"donde_corre": L.WHERE, "al_unir": ""}),
                              ("with the template's text in brackets", placeholder, EMPTY),
                              ("without «Verificación»", no_table, EMPTY), ("empty", "", EMPTY)):
            got = V.call(f, [t], problems, f"configuration_verification({what})")
            if got is not None and got != want:
                problems.append(f"configuration_verification({what}) gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, not {json.dumps(want, ensure_ascii=False)}")
    for what, v in (("with verificacion None", None), ("without verificacion", "drop"), ("with both empty", dict(EMPTY)),
                    ("with both rows", "full")):
        dv = L.dv_with_verification({"donde_corre": L.WHERE, "al_unir": L.ON_MERGE} if v == "full" else v)
        dv["como_se_trabaja"] = {"seccion": True, "pasos": W.declared_steps()}
        if v == "drop":
            del dv["verificacion"]
        h, sec = S.section(dv, problems)
        if sec is None:
            continue
        for key, n in L.STEP_OF.items():
            row, at = S.element(sec, "data-paso", n)
            if at < 0:
                problems.append(f"{what}: «{S.STEPS}» has no row data-paso=\"{n}\"")
                continue
            st, _ = S.element(row, "data-col", "estado")
            if v == "full":
                if "sin declarar" in P59.text_of(st) or re.match(r"<[^>]*\bdata-aviso\b", row):
                    problems.append(f"{what}, step {n} ({key}) says «sin declarar» or warns although both rows are there")
                continue
            if "sin declarar" not in P59.text_of(st):
                problems.append(f"{what}, step {n} ({key}) does not say «sin declarar»: «{P59.text_of(st)[:120]}»")
            if not re.match(r"<[^>]*\bdata-aviso\b", row):
                problems.append(f"{what}, step {n} ({key}) is not marked as a warning (data-aviso)")
    inf.escenario("What is missing", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
