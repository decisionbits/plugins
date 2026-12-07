#!/usr/bin/env python3
"""P98 · A complete phase's line (scenario 6 of P98, approved by Juanjo Jiménez-Alfaro on 2026-12-07 with his wording:
«no tiene sentido decir 12 de 12 entregadas, basta con 12 entregadas»).

6. A complete phase says only its pieces and its estimated total: «12 entregadas · 18 h». Never «faltan 0 h», never
   «12 de 12».

Over P98_what_folds.py's page unfolded ({fases: true}), F2 complete with two pieces and 18 estimated hours, none left
(horas_total 18, horas_faltan 0), and F1 complete with one piece and 4 hours: F2's line says «2 entregadas» and «18 h»,
F1's «1 entregada» and «4 h»; neither says «faltan» nor « de » before «entregada». Added in the 2.2.5 review: the
phase's card (tarjetaFase) says the same, «2 entregadas» and «18 h estimadas», without «faltan» nor «2 de 2».
Usage, from the repository root: python3 -I tests/acceptance/P98_complete_phase_line.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P61_page_top_to_bottom as P61  # noqa: E402
import P98_what_folds as W  # noqa: E402


def scenarios(inf):
    problems = []
    plan = [dict(W.phase("F1", "Base", "en curso", ["P01"]), horas_total=4, horas_faltan=0),
            dict(W.phase("F2", "Catálogo", "en curso", ["P02", "P03"]), horas_total=18, horas_faltan=0),
            W.phase("F3", "Pedidos", "en curso", ["P04"])]
    f = W.plan_of(W.dev(plan, {"P01": "unida", "P02": "entregada", "P03": "unida", "P04": "en curso"}), problems, {"fases": True})
    if f is not None:
        lines = {a.get("data-fase"): t for _, a, t in P61.with_tag(f, "data-fase")}
        for pid, n, hrs in (("F1", "1 entregada", "4 h"), ("F2", "2 entregadas", "18 h")):
            t = lines.get(pid)
            if t is None:
                problems.append(f"unfolded, «Plan» has no {pid}")
                continue
            if not re.search(rf"(?<![\d ]de )\b{n}\b", t) or re.search(r"\d+ de \d+ entregad", t):
                problems.append(f"{pid}'s line says «{t[:140]}», not «{n}» alone")
            if hrs not in t or "faltan" in t:
                problems.append(f"{pid}'s line says «{t[:140]}», not «{hrs}» without «faltan»")
        # added (2.2.5 review): the card that opens from the line says the same
        d = W.dev(plan, {"P01": "unida", "P02": "entregada", "P03": "unida", "P04": "en curso"})
        h = P59.html_of("tarjetaFase", [d, "F2"], problems)
        if h is not None:
            t = P59.text_of(h)
            if "2 entregadas" not in t or "18 h estimadas" not in t or "faltan" in t or re.search(r"\d+ de \d+ (piezas|entregad)", t):
                problems.append(f"F2's card says «{t[:200]}», not «2 entregadas» and «18 h estimadas» without «faltan» or «2 de 2»")
    inf.escenario("A complete phase's line", problems)


if __name__ == "__main__":
    flow.principal("P98", scenarios)
