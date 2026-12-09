#!/usr/bin/env python3
"""P115 · Apertura visible y más corta · scenario 4: `rutas` dice cuál es la última ronda.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («Sí, constrúyela»):

4. `rutas` dice cuál es la última ronda. Dado que lo que falta copiar cabe en la ronda que imprime, entonces
   `mirror.py rutas` escribe «ÚLTIMA» debajo de la lista y la apertura pasa a `open.py` sin pedir otra vez `rutas`. Si
   la copia rechaza un archivo que no existe, se anota con `falta` y se vuelve a pedir `rutas`, igual que hoy.

How: the copy's rounds as P94 runs them (`P94_absolute_paths.py`: its sample root, with 55 more projects in `compras` so
that a round asks for more than 50 paths, and an empty copy), round by round: `rutas` is asked, what it prints is
copied (what does not exist is noted with `falta`), and `rutas` is asked again. «ÚLTIMA» goes on its own line on
stderr, so that stdout keeps P94's form (only JSON lists, or relative paths, or COMPLETE). Read:
- a round that says «ÚLTIMA», once all of it was copied, is followed by COMPLETE;
- the round before COMPLETE says «ÚLTIMA», in each way the session asks: with `--origen` and the project's
  `--listado` (P87, P94), without `--origen`, and without a project (rounds up to the areas);
- no round says «ÚLTIMA» when another round follows it;
- with one live project's decisiones.md missing on the computer, noted with `falta`, the rounds still end in COMPLETE,
  and «ÚLTIMA» never comes before a round that asks for something that exists.
The session's text (session/SKILL.md) says to go to `open.py` after a round that says «ÚLTIMA».

Usage, from the repository root: python3 -I tests/acceptance/P115_last_round_said.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P94_absolute_paths as R  # noqa: E402  (the sample root, the copy, rutas, bring, listings)
import P115_card_from_the_first_call as C  # noqa: E402
import P102_direct_opening as D  # noqa: E402

LAST = "ÚLTIMA"


def walk(root, what, active=R.ACTIVE, origin=None, listing=True, limit=8):
    """The session's rounds: [(paths asked, whether it said ÚLTIMA)], and the problems."""
    copy, rounds, p = R.new_copy(), [], []
    project_listing = None
    if listing and active:
        noted = R.note_listings(root, copy, [active, active + "/entregables"])
        project_listing = noted.get(active)
    for _ in range(limit):
        rc, out, err = R.rutas(copy, active, origin=origin, listing=project_listing)
        if rc != 0:
            p.append(f"{what}: mirror.py rutas exited with {rc}: {(out + err).strip()[:200]}")
            return rounds, p
        ls = R.lines(out)
        said = LAST in R.lines(err)
        if LAST in ls:
            p.append(f"{what}: «{LAST}» went to stdout, which keeps only the paths")
            ls = [l for l in ls if l != LAST]
        if ls == ["COMPLETE"]:
            if said:
                p.append(f"{what}: COMPLETE came with «{LAST}»")
            return rounds, p
        if origin:
            lists, bad = R.json_lists("\n".join(ls))
            if bad is not None:
                p.append(f"{what}: a line of stdout is not a JSON list: {bad[:120]}")
                return rounds, p
            rels = [x[len(origin.rstrip('/')) + 1:] for l_ in lists for x in l_]
        else:
            rels = ls
        rounds.append((rels, said))
        R.bring(root, copy, rels)
    p.append(f"{what}: mirror.py rutas did not say COMPLETE in {limit} rounds")
    return rounds, p


def judge(rounds, what, root):
    p = []
    if not rounds:
        return [f"{what}: no round was asked"]
    for i, (rels, said) in enumerate(rounds):
        last = i == len(rounds) - 1
        if last and not said:
            p.append(f"{what}: the round before COMPLETE ({len(rels)} paths, {rels[:3]}) did not say «{LAST}»")
        if said and not last:
            nxt = rounds[i + 1][0]
            if any((root / r).is_file() for r in nxt):
                p.append(f"{what}: round {i + 1} said «{LAST}» and the next one asked for {nxt[:4]}")
    return p


def scenarios(rep):
    if not R.MIRROR.is_file():
        raise flow.Montaje(f"mirror.py is not at {R.MIRROR}")
    p = []
    root = R.write_root(R.sample(more=55))
    for what, kw in (("with --origen and the project's listing", dict(origin=R.ORIGIN)),
                     ("without --origen", dict()),
                     ("without a project", dict(active=None, origin=R.ORIGIN))):
        rounds, q = walk(root, what, **kw)
        p += q + judge(rounds, what, root)
    files = R.sample(more=3)
    del files["compras/proveedores/decisiones.md"]
    missing_root = R.write_root(files)
    what = "with compras/proveedores/decisiones.md missing on the computer"
    rounds, q = walk(missing_root, what, origin=R.ORIGIN)
    p += q
    for i, (rels, said) in enumerate(rounds[:-1]):
        nxt = rounds[i + 1][0]
        if said and any((missing_root / r).is_file() for r in nxt):
            p.append(f"{what}: round {i + 1} said «{LAST}» and the next one asked for {nxt[:4]}")
    if not D.near(C.skill(), LAST, r"open\.py", r"rutas"):
        p.append(f"session/SKILL.md does not say to go to open.py after a round that says «{LAST}»")
    rep.escenario("rutas dice cuál es la última ronda", p)


if __name__ == "__main__":
    flow.principal("P115", scenarios)
