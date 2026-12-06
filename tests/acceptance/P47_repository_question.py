#!/usr/bin/env python3
"""P47 · «base», titles and the repository question: scenarios 9 to 11, the question when connecting a repository
(scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-29, in the plan; the three changed by P87 with his yes of
2026-12-05: the development skill asks the question when it connects the repository).

- The permission check refuses: one question. Dado an opening that tells whoever builds to connect `TuOpinas/memoria`,
  and the permission check refuses the tool that adds repositories, Cuando the session answers, Entonces it asks in one
  line «¿Conecto el repositorio?», naming it; with a yes, it calls the tool once more, and with a no it goes on without
  it and says that building waits for it, never on the person's computer.
- Another refusal is said, without asking. Dado the tool refuses for another reason (the repository does not exist, or
  the account has no access), Cuando the session answers, Entonces it says so in one line with the reason, as today,
  and asks nothing.
- Nobody else is asked. Dado an account that is not in «Construye», Cuando the session opens, Entonces the opening
  connects nothing and asks nothing, as P35 says.

The three are tested by the instruction the opening's «=== RESPONSE» gives (plugins/decisionbits-local/skills/session/open.py)
with --cuenta, as P35, on P05_readers.py's sample root (the portal, with «Repositorios: muestra/portal» in place of
`TuOpinas/memoria`), with P35's roles: Marta accepts, Pablo audits, Ana builds and administers. What the conversation
does with that instruction (ask in one line, retry once with the yes, go on without the repository with the no) is left
to the verification, as the plan says: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P47_repository_question.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P47_titles import flow  # noqa: E402  (flow: Informe, principal and Montaje)

PORTAL, REPOSITORY = "ventas/portal", "muestra/portal"
PROYECTO_MD, GUIA = "ventas/portal/proyecto.md", "guia.md"
QUESTION = "¿Conecto el repositorio?"

ANA, MARTA, PABLO, OTHER = "ana@muestra.mx", "marta@muestra.mx", "pablo@muestra.mx", "otra@muestra.mx"
# P35's roles (P35_write_only_for_the_builder.py cannot be imported: it runs its scenarios when loaded)
WHO = ("- Ana Pérez · ana@muestra.mx\n- Luis Gómez · sin cuenta\n",
       "- Ana Pérez · ana@muestra.mx\n- Luis Gómez · luis@muestra.mx\n- Marta Ruiz · marta@muestra.mx\n"
       "- Pablo Díaz · pablo@muestra.mx\n")
BASE = [(GUIA,) + WHO,
        (PROYECTO_MD, "Acepta: Ana Pérez (ana@muestra.mx)\n", "Acepta: Marta Ruiz (marta@muestra.mx)\n"),
        (PROYECTO_MD, "Audita: Ana Pérez (ana@muestra.mx)\n", "Audita: Pablo Díaz (pablo@muestra.mx)\n")]


def scenarios(inf):
    # Changed by P87 (2.1.0) with Juanjo Jiménez-Alfaro's yes of 2026-12-05 (decisionbits-product/plugin#2026-12-05-5):
    # the opening connects no repository; the question, the retry and the refusal are said in the development skill's
    # section on the repositories, for the session that connects them when the work touches code. Each scenario checks
    # that section and that the opening, with each account, names no repository.
    from repositories_moved import moved_problems, root_with

    def moved(phrases, accounts):
        problems = []
        for account in accounts:
            problems += [f"with {account}: {x}" for x in moved_problems(phrases, root_with(BASE), PORTAL, account, [REPOSITORY])]
        return sorted(set(problems), key=problems.index)

    # 9 · The permission check refuses: one question, and with the yes once more
    inf.escenario("The permission check refuses: one question",
                  moved([QUESTION, "try once more"], (ANA,)))

    # 10 · Another refusal is said, without asking
    inf.escenario("Another refusal is said, without asking",
                  moved(["for another reason is said in one line with the reason, without asking"], (ANA,)))

    # 11 · Nobody else is asked: Marta (only «Acepta»), Pablo (only «Audita») and an account in no role only read
    inf.escenario("Nobody else is asked",
                  moved(["Any other account connects only to read"], (MARTA, PABLO, OTHER, ANA)))


flow.principal("P47", scenarios)
