#!/usr/bin/env python3
"""P98 · The hours of a phase in progress (scenario 7 of P98, approved by Juanjo Jiménez-Alfaro on 2026-12-07, with
«estimadas» so they are not taken for P86's real hours).

7. A phase in progress shows a thin bar filled by the estimated hours of its delivered pieces, with a small text beside
   it, «12 de 20 h estimadas», and on hover «12 h estimadas entregadas, faltan 8 h».

Over P98_what_folds.py's page: F4 in progress with horas_total 20 and horas_faltan 8. Its phase element carries one
element data-horas-barra whose filled part has style width:60%; its text says «12 de 20 h estimadas»; an element of it
carries «12 h estimadas entregadas, faltan 8 h» in data-tip or title; the line no longer says «faltan 8 h de 20 h». A
phase in progress without horas_faltan (F5, horas_total 6) says «6 h estimadas» and has no bar.
Usage, from the repository root: python3 -I tests/acceptance/P98_hours_bar.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P98_what_folds as W  # noqa: E402


def phase_block(f, pid):
    """The HTML of the phase element that holds data-fase="pid" (from its <div class="fase…"> to the next one)."""
    i = f.find(f'data-fase="{pid}"')
    if i < 0:
        return None
    start = f.rfind('<div class="fase', 0, i)
    end = f.find('<div class="fase', i)
    return f[start if start >= 0 else i:end if end >= 0 else len(f)]


def scenarios(inf):
    problems = []
    plan = [dict(W.phase("F4", "Pedidos", "en curso", ["P04", "P05"]), horas_total=20, horas_faltan=8),
            dict(W.phase("F5", "Envíos", "pendiente", ["P06"]), horas_total=6)]
    f = W.plan_of(W.dev(plan, {"P04": "unida", "P05": "en curso", "P06": None}), problems)
    if f is not None:
        b = phase_block(f, "F4")
        if b is None:
            problems.append("«Plan» has no F4")
        else:
            t = re.sub(r"\s+", " ", P59.text_of(b))
            bar = re.search(r'data-horas-barra[^>]*>', b)
            if not bar:
                problems.append("F4 has no element data-horas-barra")
            elif not re.search(r'width:\s*60(\.0+)?%', b):
                problems.append(f"F4's bar is not filled to 60%: «{b[bar.start():bar.start() + 300]}»")
            if "12 de 20 h estimadas" not in t:
                problems.append(f"F4 does not say «12 de 20 h estimadas»: «{t[:200]}»")
            if not re.search(r'(data-tip|title)="12 h estimadas entregadas, faltan 8 h"', b):
                problems.append("F4 has no hover text «12 h estimadas entregadas, faltan 8 h»")
            if "faltan 8 h de 20 h" in t:
                problems.append("F4's line still says «faltan 8 h de 20 h»")
        b = phase_block(f, "F5")
        if b is not None:
            t = re.sub(r"\s+", " ", P59.text_of(b))
            if "6 h estimadas" not in t or "data-horas-barra" in b:
                problems.append(f"F5, without hours left, should say «6 h estimadas» and have no bar: «{t[:200]}»")
    inf.escenario("The hours of a phase in progress", problems)


if __name__ == "__main__":
    flow.principal("P98", scenarios)
