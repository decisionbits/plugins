#!/usr/bin/env python3
"""P95 · The opening under the 40 KB cut (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-06, «Si»; decision
decisionbits-product/plugin#2026-12-06-3).

10. One line per other project. Given the area's «Proyectos» block, when the opening prints it, then the active project
    keeps its line and its deliverables' lines, and every other project prints only its own line, up to its first
    sentence, with « …» when more was left out (the first sentence approved by Juanjo Jiménez-Alfaro on 2026-12-06,
    «Sí, primera frase»).

How: open.py (`--cuenta`, `--sin-fechas`) on P95_what_matters_first.py's sample root, with `ventas/area.md`'s block
carrying two deliverable lines under `portal/` and three under `campana/`. Opening `ventas/portal`, the AREA block has
portal's line and its two deliverable lines, and campana's line up to its first sentence without any of its three;
opening `ventas/campana`, the other way round. Each line has two sentences, and the second carries a date and a dotted
path, which do not end the first.

Usage, from the repository root: python3 -I tests/acceptance/P95_one_line_per_other_project.py (0 passes, 1 fails, 2 not
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P95_what_matters_first as W  # noqa: E402  (the sample root and running open.py)
import P87_opening_reads_less as P87  # noqa: E402

LINES = {"portal": ("- `portal/` — el portal de clientes, con `entregables/plan.md` al día. Arrancó el 2026-11-02 y sigue", ["  - plan — el plan del portal · actualizado 2026-11-20",
                                                "  - diseno — el diseño del portal · actualizado 2026-11-19"]),
         "campana": ("- `campana/` — la campaña de fin de año. Arrancó el 2026-11-03 y sigue", ["  - guion — el guion de la campaña · actualizado 2026-11-18",
                                                   "  - presupuesto — el presupuesto de la campaña · actualizado 2026-11-17",
                                                   "  - calendario — el calendario de envíos · actualizado 2026-11-16"])}


def scenarios(rep):
    area = P87.H + "# Ventas\n\n## Proyectos\n" + "".join(l + "\n" + "".join(s + "\n" for s in subs) for l, subs in LINES.values())
    root = W.write_root(W.root_files(**{"ventas/area.md": area}))
    p = []
    for active in LINES:
        rc, out, _ = W.opening(root, f"ventas/{active}", "--cuenta", W.ANA, "--sin-fechas")
        if rc != 0:
            p.append(f"open.py ventas/{active} exited with {rc}: {out.strip()[-200:]}")
            continue
        b = W.block(out, "AREA ventas").splitlines()
        if not b:
            p.append(f"opening ventas/{active}, there is no «=== AREA ventas» block")
            continue
        for slug, (line, subs) in LINES.items():
            want = line if slug == active else line.split(". Arrancó", 1)[0] + ". …"
            if want not in b:
                p.append(f"opening ventas/{active}, the AREA block does not carry «{want}»")
            for s in subs:
                if slug == active and s not in b:
                    p.append(f"opening ventas/{active}, the AREA block does not carry its deliverable «{s.strip()}»")
                if slug != active and s in b:
                    p.append(f"opening ventas/{active}, the AREA block carries «{s.strip()}», a deliverable of {slug}")
    rep.escenario("One line per other project", p)


if __name__ == "__main__":
    flow.principal("P95", scenarios)
