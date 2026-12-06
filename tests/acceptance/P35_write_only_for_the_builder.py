#!/usr/bin/env python3
"""P35 · Repositories connected only for whoever builds (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-27, in the plan;
all changed by P87 with his yes of 2026-12-05: the opening connects nothing, and the development skill says who connects how).

- Whoever builds gets write access. Dado a development project whose «Construye» names the account that opens it,
  Cuando the session opens, Entonces the opening asks to connect each repository with write access, as today.
- Anyone else gets nothing at opening. Dado an account named only in «Acepta» or «Audita», or in no role, Cuando the
  session opens, Entonces the opening connects no repository, and says that if what is asked needs the code it connects
  it read-only. Changed by P69: whoever accepts or audits is told to connect with write for a follow-up or an audit,
  only when asked and saying that it only reads; nothing is still connected at opening.
- Several builders. Dado «Construye» with two people, Cuando either of them opens the session, Entonces that account
  gets write access.
- A builder without an account is found by name. Dado «Construye» with a name and no account, and that name with its
  account in «Quién es quién» of `guia.md`, Cuando that account opens the session, Entonces it gets write access; if the
  name is not in «Quién es quién», no account gets it and the opening says why.

Through the session opening (plugins/decisionbits-local/skills/session/open.py) with --cuenta, on P05_readers.py's
sample root written in a temporary folder, as P23, and what it prints in its «=== RESPONSE» section. That the session
really connects the repositories, and with which permission, is left to the verification: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P35_write_only_for_the_builder.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from P05_readers import flow  # noqa: E402  (flow: Informe, principal and Montaje)

PORTAL = "ventas/portal"
PROYECTO_MD, GUIA = "ventas/portal/proyecto.md", "guia.md"
REPOSITORY = "muestra/portal"
WRITE, READ = "with write access", "only to read"

ANA, MARTA, PABLO, LUIS = "ana@muestra.mx", "marta@muestra.mx", "pablo@muestra.mx", "luis@muestra.mx"
OTHER = "otra@muestra.mx"   # in nobody's «Quién es quién» and in no role

# «Quién es quién» with four people with an account (Luis, who has none in the sample, gets one)
WHO = ("- Ana Pérez · ana@muestra.mx\n- Luis Gómez · sin cuenta\n",
       "- Ana Pérez · ana@muestra.mx\n- Luis Gómez · luis@muestra.mx\n- Marta Ruiz · marta@muestra.mx\n"
       "- Pablo Díaz · pablo@muestra.mx\n")
# The roles: Marta accepts, Pablo audits, Ana builds and administers
ROLES = [(PROYECTO_MD, "Acepta: Ana Pérez (ana@muestra.mx)\n", "Acepta: Marta Ruiz (marta@muestra.mx)\n"),
         (PROYECTO_MD, "Audita: Ana Pérez (ana@muestra.mx)\n", "Audita: Pablo Díaz (pablo@muestra.mx)\n")]
BASE = [(GUIA,) + WHO] + ROLES
BUILDS = "Construye: Ana Pérez (ana@muestra.mx)\n"


def builds(line):
    """The change that puts another «Construye:» line."""
    return (PROYECTO_MD, BUILDS, f"Construye: {line}\n")


def scenarios(inf):
    # Changed by P87 (2.1.0) with Juanjo Jiménez-Alfaro's yes of 2026-12-05 (decisionbits-product/plugin#2026-12-05-5):
    # the opening connects no repository, for any account; who connects with write and who only to read is said in the
    # development skill's section on the repositories, for the session that connects them when the work touches code.
    # Each scenario checks that section and that the opening, with each account, names no repository.
    from repositories_moved import moved_problems, root_with

    def moved(phrases, changes, accounts):
        problems = []
        files = root_with(changes)
        for account in accounts:
            problems += [f"with {account}: {x}" for x in moved_problems(phrases, files, PORTAL, account, [REPOSITORY])]
        return sorted(set(problems), key=problems.index)

    # 1 · Whoever builds gets write access: the section gives it only to the account of «Construye»
    inf.escenario("Whoever builds gets write access",
                  moved([WRITE, "only if the account is of whoever is in «Construye»"], BASE, (ANA, MARTA)))

    # 2 · Anyone else gets nothing at opening: Marta (only «Acepta»), Pablo (only «Audita») and an account in no role
    for account, what in ((MARTA, "only in Acepta"), (PABLO, "only in Audita"), (OTHER, "in no role")):
        inf.escenario(f"Anyone else gets nothing at opening ({what})",
                      moved(["Any other account connects only to read"], BASE, (account,)))

    # 3 · Several builders: «Construye» with Ana and Marta, separated by « · »
    two = BASE + [builds("Ana Pérez (ana@muestra.mx) · Marta Ruiz (marta@muestra.mx)")]
    inf.escenario("Several builders", moved(["whoever is in «Construye»"], two, (ANA, MARTA)))

    # 4 · A builder without an account is found by name: «Construye: Luis Gómez», Luis in «Quién es quién»
    by_name = BASE + [builds("Luis Gómez")]
    inf.escenario("A builder without an account is found by name",
                  moved(["their name in «Quién es quién»"], by_name, (LUIS, ANA)))

    #     … and if the name is not in «Quién es quién» («Construye: Rosa Vidal»), every account only reads
    outside = BASE + [builds("Rosa Vidal")]
    inf.escenario("A builder without an account is found by name (the name is not in «Quién es quién»)",
                  moved(["their name in «Quién es quién»", READ], outside, (ANA, MARTA, LUIS, OTHER)))


flow.principal("P35", scenarios)
