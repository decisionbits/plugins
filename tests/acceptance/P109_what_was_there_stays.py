#!/usr/bin/env python3
"""P109 · El seguimiento lee la verificación · scenario 12: lo de antes sigue igual.

Approved by Juanjo Jiménez-Alfaro on 2026-12-08 («Sí, con las tres»):

12. Lo de antes sigue igual. Dada una entrada nueva, entonces el lector del tablero de hoy (`dev_view`) lee igual sus
    estados, pull requests, versiones, reglas y escenarios; y dada una entrada anterior, `follow_up.py` no la reescribe.

How:
- a new entry: the one follow_up.py --save writes with scenario 11's configuration and pull requests (as
  P109_count_of_each_gap.py runs it), which must carry the column «Verificación» and the block «**Huecos
  aceptados:**» (without them it is not P109's entry); the same entry without that last column and without that
  block is the entry as today's follow-up writes it. context_core.dev_view's readers, imported inside the test as P92
  and P97 do (read_follow_up, follow_up_pulls with «muestra/portal», follow_up_versions, follow_up_rules and
  follow_up_scenarios), give the same for both, and something: the states are not empty and the rules and scenarios
  are not None;
- an older entry (today's five columns, the rules' and scenarios' blocks): follow_up.py without --save leaves
  seguimiento.md byte for byte; and over a seguimiento.md with two older entries, --save moves them to
  `taller/seguimiento-anterior.md` with every line of their tables as it was (no column added to them).
Usage, from the repository root: python3 -I tests/acceptance/P109_what_was_there_stays.py (0 passes, 1 fails, 2 could
not be set up).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P81_never_gh as G  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)
import P108_the_cited_gap_is_checked as C  # noqa: E402  (the configuration with «Huecos aceptados»)
import P109_count_of_each_gap as H  # noqa: E402  (scenario 11's pull requests and gaps)
import P109_verification_of_each_piece as B  # noqa: E402  (the run and how the entry is read)

READERS = (("read_follow_up", False), ("follow_up_pulls", True), ("follow_up_versions", False),
           ("follow_up_rules", False), ("follow_up_scenarios", False))
OLD_ROWS = ("| P01 · Lista | entregada | muestra/portal#12 | 2.2.0 | 2 |", "| P02 · Precios | en curso | muestra/portal#13 | — | 1 |")


def without_new(text):
    """The entry without the last column of the pieces' table and without the block «**Huecos aceptados:**»."""
    out, in_table, in_block = [], False, False
    for l in text.split("\n"):
        if l.startswith("| Pieza |"):
            in_table = True
        if in_table and l.startswith("|"):
            l = "|".join(l.rstrip().rstrip("|").split("|")[:-1]) + "|"
        elif in_table:
            in_table = False
        if l.startswith(H.BLOCK):
            in_block = True
            continue
        if in_block:
            if l.startswith("**") or l.startswith("## "):
                in_block = False
            else:
                continue
        out.append(l)
    return "\n".join(out)


def old_entry(date):
    return (f"## {date}\nPidió: Ana Pérez · desde: 2026-11-01\n\n| Pieza | Estado | Pull request | Versión | Escenarios |\n"
            "|---|---|---|---|---|\n" + "\n".join(OLD_ROWS) + "\n\n**Las reglas de cada repositorio:**\n"
            "- `muestra/portal` — reglas: al día\n\n**Escenarios aprobados:**\n"
            "- `muestra/portal` — 3 escenarios en 2 piezas, 2 esenciales · tests/acceptance/SUMMARY.md\n\n"
            "**Publicado por quien no acepta:**\n- nada\n\n**Unido fuera del plan:**\n- nada\n")


HEAD = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n\n# Seguimiento\n\n"


def scenarios(inf):
    problems = []
    rc, out, _, text = B.run(H.PULLS, config=C.configuration(H.gaps()))
    head = B.V.pieces_table(text)[0] if text else None
    if text is None or rc != 0:
        problems.append(f"follow_up.py --save exited with {rc} and saved {'nothing' if text is None else 'its entry'}: {G.short(out, 200)}")
    elif head != B.HEADER or H.BLOCK not in text:
        problems.append(f"the saved entry is not P109's: its table's header is {head} and it has "
                        f"{'a' if H.BLOCK in text else 'no'} block «{H.BLOCK}»")
    else:
        plain = without_new(text)
        for name, repos in READERS:
            f = V.reader(name, problems)
            if f is None:
                continue
            args = [[G.REPOSITORY]] if repos else []
            new = V.call(f, [text] + args, problems, f"{name}(the new entry)")
            old = V.call(f, [plain] + args, problems, f"{name}(the entry without the new)")
            if json.dumps(new, sort_keys=True, default=str, ensure_ascii=False) != json.dumps(old, sort_keys=True, default=str, ensure_ascii=False):
                problems.append(f"{name} reads the new entry as {json.dumps(new, default=str, ensure_ascii=False)[:200]} and "
                                f"without the column and the block as {json.dumps(old, default=str, ensure_ascii=False)[:200]}")
            if name == "read_follow_up" and not (isinstance(old, tuple) and len(old) == 2 and old[1]):
                problems.append(f"read_follow_up gives no states for the entry: {json.dumps(old, default=str)[:200]}")
            if name in ("follow_up_rules", "follow_up_scenarios") and old is None:
                problems.append(f"{name} gives None for the entry, which has its block")
    previous = HEAD + old_entry("2026-11-20")
    rc, out, root, now = B.run(H.PULLS, config=C.configuration(H.gaps()), previous=previous, save=False)
    if now != previous:
        problems.append(f"follow_up.py without --save (exit {rc}) changed an older seguimiento.md")
    previous = HEAD + old_entry("2026-11-20") + "\n" + old_entry("2026-11-10")
    rc, out, root, now = B.run(H.PULLS, config=C.configuration(H.gaps()), previous=previous)
    archive = root / "ventas/portal/taller/seguimiento-anterior.md"
    kept = archive.read_text(encoding="utf-8") if archive.is_file() else None
    if kept is None:
        problems.append(f"over two older entries, follow_up.py --save (exit {rc}) left no taller/seguimiento-anterior.md")
    else:
        for row in OLD_ROWS + ("| Pieza | Estado | Pull request | Versión | Escenarios |",):
            if kept.count(row + "\n") != 2:
                problems.append(f"taller/seguimiento-anterior.md does not keep «{row}» as it was in both older entries")
    inf.escenario("Lo de antes sigue igual", problems)


if __name__ == "__main__":
    flow.principal("P109", scenarios)
