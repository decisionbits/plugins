#!/usr/bin/env python3
"""P93 · The board reads the configuration (second version of P93, «The repository's protections»: scenarios 10 to 20 of
`taller/escenarios-P92-P93.md`, approved by Juanjo Jiménez-Alfaro on 2026-12-06, decisionbits-product/plugin#2026-12-06-7).

14. The board reads the configuration. The board reads, from the project's `configuracion.md`, the state of R1, R2, R3
    and R5 in the column of each repository (the column whose heading is the repository's name): `cumple · <date>`,
    `no cumple · <date>`, `no aplica`, `excepción`, or empty. It reads only that column of those four rows.

From two places:
- the reader, pure Python: context_core.dev_view.configuration_states(text, repos) over a configuracion.md made from the
  kit's template (its «Plataforma» table, whose «Estado» column is not a repository's, and its «Repositorios» table with
  the columns `muestra/portal` and `muestra/otro`) gives, for ["muestra/portal", "muestra/api"], {"muestra/portal":
  {"R1": "cumple · 2026-11-28", "R2": "no cumple · 2026-11-20", "R3": "no aplica", "R5": ""}} (the cells as written, a
  row without a state an empty string) and nothing for `muestra/api`, which has no column (no key, or an empty dict);
  R4, R6 and R7 are not in it, nor `muestra/otro`;
- the board's generator over P61's sample root, with «Configuración de repositorios» pointing at that file: in
  desarrollo/ventas--portal.json, «configuracion_repos» carries the same for `muestra/portal`, and «repositorios» is
  ["muestra/portal"] (the section's «Repositorios»).
Changed on 2026-12-06 with Juanjo Jiménez-Alfaro's yes, after the version's review: with one repository, a table whose
repository column still has the template's heading (`[organización/repositorio]`) or another that is not a repository's
name is read in its last column, where the audit writes (audit.py, column()): configuration_states gives that column for
the one repository.
Usage, from the repository root: python3 -I tests/acceptance/P93_board_reads_configuration.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P05_readers as P05  # noqa: E402  (the sample root's paths)
import P61_page_top_to_bottom as P61  # noqa: E402  (the sample root in a folder and the generator over it)
import P92_follow_up_writes_version as V  # noqa: E402  (dev_view inside the test)
import json  # noqa: E402

CONFIG_PATH = "ventas/portal/entregables/configuracion.md"
TEMPLATE = P05.REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "templates" / "configuration.md"
WANT = {"R1": "cumple · 2026-11-28", "R2": "no cumple · 2026-11-20", "R3": "no aplica", "R5": ""}
OTHER = {"R1": "excepción", "R2": "cumple · 2026-11-01", "R3": "cumple · 2026-11-01", "R5": "cumple · 2026-11-01"}


def configuration(states=WANT, other=OTHER):
    """The kit's configuration template with its «Plataforma» states filled in and its «Repositorios» table with two
    columns, `muestra/portal` (states) and `muestra/otro` (other); R4, R6 and R7 with states too, which are not read."""
    if not TEMPLATE.is_file():
        raise flow.Montaje(f"the configuration template is not at {TEMPLATE}")
    out = []
    for l in TEMPLATE.read_text(encoding="utf-8").replace("AAAA-MM-DD", "2026-11-28").split("\n"):
        if l.startswith("| # | Qué se cumple | Cómo se comprueba | [organización/repositorio] |"):
            l = "| # | Qué se cumple | Cómo se comprueba | muestra/portal | muestra/otro |"
        elif l.startswith("|---|---|---|---|") and out and "muestra/portal" in out[-1]:
            l = "|---|---|---|---|---|"
        elif l.startswith("| PL"):
            l = l.rstrip().rstrip("|").rstrip() + " cumple · 2026-11-28 |"
            l = l.replace("|  cumple", "| cumple")
        elif l.startswith("| R"):
            key = l.split("|")[1].strip()
            cells = l.rstrip().rstrip("|").rstrip().rsplit("|", 1)[0] + "|"
            a = states.get(key, "cumple · 2026-11-28")
            b = other.get(key, "no aplica")
            l = f"{cells} {a} | {b} |"
        out.append(l)
    return "\n".join(out)


def scenarios(inf):
    problems = []
    text = configuration()
    if "| muestra/portal | muestra/otro |" not in text:
        raise flow.Montaje("the configuration template's «Repositorios» heading could not be filled in")
    f = V.reader("configuration_states", problems)
    if f is not None:
        got = V.call(f, [text, ["muestra/portal", "muestra/api"]], problems, "configuration_states(the file, two repositories)")
        if got is not None:
            if not isinstance(got, dict):
                problems.append(f"configuration_states gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, not a dict")
            else:
                if got.get("muestra/portal") != WANT:
                    problems.append(f"configuration_states gives muestra/portal {json.dumps(got.get('muestra/portal'), ensure_ascii=False)}, not {json.dumps(WANT, ensure_ascii=False)}")
                if got.get("muestra/api"):
                    problems.append(f"configuration_states gives muestra/api, which has no column, {json.dumps(got.get('muestra/api'), ensure_ascii=False)}")
                if "muestra/otro" in got:
                    problems.append("configuration_states gives muestra/otro, which is not in «Repositorios»")
        # one repository, the heading as the template leaves it, or another: the last column, as the audit writes it
        one = configuration(other={})
        one = "\n".join(l.rsplit("|", 2)[0] + "|" if l.startswith("| R") else l for l in one.split("\n"))
        for heading in ("[organización/repositorio]", "Estado"):
            t = one.replace("| # | Qué se cumple | Cómo se comprueba | muestra/portal | muestra/otro |",
                            f"| # | Qué se cumple | Cómo se comprueba | {heading} |").replace("|---|---|---|---|---|", "|---|---|---|---|")
            got = V.call(f, [t, ["muestra/portal"]], problems, f"configuration_states(one repository under «{heading}»)")
            if got is not None and (not isinstance(got, dict) or got.get("muestra/portal") != WANT):
                problems.append(f"with one repository under «{heading}», configuration_states gives {json.dumps(got, ensure_ascii=False, default=str)[:200]}, not the last column {json.dumps(WANT, ensure_ascii=False)}")
    r = P61.root([(P05.PROYECTO_MD, "Configuración de repositorios: por crear", f"Configuración de repositorios: {CONFIG_PATH}")],
                 files={CONFIG_PATH: text})
    d = P61.development_data(*P61.generate_in(r), problems)
    if d is not None:
        c = d.get("configuracion_repos")
        if not isinstance(c, dict) or c.get("muestra/portal") != WANT:
            problems.append(f"the generator's configuracion_repos is {json.dumps(c, ensure_ascii=False)[:240]}, not muestra/portal {json.dumps(WANT, ensure_ascii=False)}")
        if d.get("repositorios") != ["muestra/portal"]:
            problems.append(f"the generator's repositorios is {json.dumps(d.get('repositorios'), ensure_ascii=False)}, not [\"muestra/portal\"]")
    inf.escenario("The board reads the configuration", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
