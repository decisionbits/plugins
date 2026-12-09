#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 4: quién, con persona, Claude u
organización.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»):

4. Quién, con persona, Claude u organización. Dado un paso, entonces en lugar de «Responde:» salen etiquetas: una
   persona con el icono de persona, su nombre y lo que hace en el paso («acepta», «construye», «aprueba», «acepta y
   despliega»), una sola vez aunque tenga varios roles; Claude con su icono y lo que hace («lo propone» en el 3,
   «escribe el código» en el 4, «Claude Opus · revisa» y el modelo que no construyó «· verifica» en el 5, por familia y
   sin número de versión); y la organización con su nombre en el 7. «Administra» se lee de la sección «Desarrollo» como
   «Acepta» y «Construye».

Scenario 12 refines this one for step 4 (where they differ, 12 wins): step 4's texts are checked there; here only that
it has the tags of a person and of Claude in place of «Responde».

How, from two places:
- the page as P111_strength_on_a_scale.py runs it. No step has data-col="responde" and the section has no «Responde:»;
  each step has data-col="quien" with tags data-quien="persona", "claude" or "organizacion", each saying «<name> · <what
  it does>» (something before the name, an icon's label, is allowed). With Luis Gómez accepting, Ana Pérez building and
  Marta Ruiz administering: 1 «Luis Gómez · acepta»; 2 «Luis Gómez · aprueba»; 3 «Ana Pérez · lo hace», «Luis Gómez ·
  lo aprueba», Claude «Claude · lo propone»; 5 Claude «Claude Opus · revisa» and «Claude Sonnet · verifica, si construyó
  Opus; si no, Opus», no person; 6 «Luis Gómez · acepta», «Marta Ruiz · despliega»; 7 organization «Organización de
  prueba · la organización» (D.meta.organizacion), no person; 8 «Luis Gómez · acepta». With Ana in the three roles: 3
  «Ana Pérez · lo hace y lo aprueba», Claude «Claude · lo propone»; 6 «Ana Pérez · acepta y despliega»: one tag per
  person. No tag says a version number (a digit, a period and a digit, as «5.5»);
- the reader: context_core.dev_view.development_view over a «Desarrollo» section with «Administra: Marta Ruiz (…)» gives
  roles.administra ["Marta Ruiz"], as acepta and construye; without the line, [].
Added, beyond the scenario: a name with markup («Ana <b>Pérez</b>») comes out escaped in its tag.
How the icons look is left to the verification on screen.
Usage, from the repository root: python3 -I tests/acceptance/P111_who_with_tags.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402
import P110_how_we_work_in_its_place as W  # noqa: E402
import P111_strength_on_a_scale as S  # noqa: E402
import P92_follow_up_writes_version as V  # noqa: E402  (context_core imported inside the test)
import json, re  # noqa: E402

ORG = P59.sample()["meta"]["organizacion"]
L, A, M = W.ACCEPTS, W.BUILDS, S.ADMIN
CLAUDE_5 = [("claude", "Claude Opus · revisa"), ("claude", "Claude Sonnet · verifica, si construyó Opus; si no, Opus")]
# 2.3.4 (narrowed, yes of Juanjo Jiménez-Alfaro, 2026-12-09, «Claude en ambos, en la 2.3.4»): steps 1 and 2 also carry Claude's
# tag; before, only the person's
THREE = {"1": [("persona", f"{L} · acepta"), ("claude", "Claude · abre la memoria de Decisionbits en cada sesión")],
         "2": [("persona", f"{L} · aprueba"), ("claude", "Claude · redacta el diseño y los prototipos")],
         "3": [("persona", f"{A} · lo hace"), ("persona", f"{L} · lo aprueba"), ("claude", "Claude · lo propone")],
         "5": CLAUDE_5,
         "6": [("persona", f"{L} · acepta"), ("persona", f"{M} · despliega")],
         "7": [("organizacion", f"{ORG} · la organización")],
         "8": [("persona", f"{L} · acepta")]}
ONE = {"3": [("persona", f"{A} · lo hace y lo aprueba"), ("claude", "Claude · lo propone")],
       "6": [("persona", f"{A} · acepta y despliega")]}
SECTION = ("# Portal\n\n## Objetivo\nPedidos en línea.\n\n## Desarrollo\nRepositorios: muestra/portal\n\n"
           "Diseño: ventas/portal/entregables/diseno.md\n\nPrototipos: no aplica\n\nAcepta: Luis Gómez (luis@muestra.mx)\n\n"
           "Construye: Ana Pérez (ana@muestra.mx)\n")
ADMIN_LINE = "\nAdministra: Marta Ruiz (marta@muestra.mx, @marta)\n"


def page_side(problems):
    for what, roles, want in (("Luis accepts, Ana builds, Marta administers",
                               {"acepta": [L], "construye": [A], "administra": [M]}, THREE),
                              ("Ana accepts, builds and administers",
                               {"acepta": [A], "construye": [A], "administra": [A]}, ONE)):
        a = S.area(S.dv(roles), problems, what)
        if a is None:
            continue
        if "Responde:" in W.text(a):
            problems.append(f"{what}: «{W.TITLE}» still says «Responde:»")
        for n, st in S.steps(a, problems, what).items():
            if n in want:
                S.tag_problems(st, n, want[n], problems, what)
            elif n == "4":
                got = S.tags(st)
                if got is None:
                    problems.append(f"{what}: step 4 has no element data-col=\"quien\"")
                elif not {"persona", "claude"} <= {k for k, _ in got}:
                    problems.append(f"{what}: step 4's tags are {got}, without a person and Claude")
            got = S.tags(st) or []
            versioned = [t for _, t in got if re.search(r"\d\.\d", t)]
            if versioned:
                problems.append(f"{what}: step {n}'s tags carry a version number: {versioned}")


def reader_side(problems):
    f = V.reader("development_view", problems)
    if f is None:
        return
    import context_core.development as dev   # the section's parser, beside dev_view
    for what, text, want in (("with «Administra: Marta Ruiz»", SECTION + ADMIN_LINE, [M]), ("without the line", SECTION, [])):
        sec = V.call(dev.development_section, [text, "ventas/portal"], problems, f"development_section({what})")
        if sec is None:
            continue
        got = V.call(f, [sec, lambda p: None, False], problems, f"development_view({what})")
        if got is None:
            continue
        roles = got.get("roles") if isinstance(got, dict) else None
        if not isinstance(roles, dict) or roles.get("administra") != want:
            problems.append(f"development_view({what}) gives roles {json.dumps(roles, ensure_ascii=False)}, "
                            f"without «administra»: {want}")
        elif roles.get("acepta") != [L] or roles.get("construye") != [A]:
            problems.append(f"development_view({what}) gives roles {json.dumps(roles, ensure_ascii=False)}: acepta and "
                            "construye changed")


def scenarios(inf):
    problems = []
    page_side(problems)
    reader_side(problems)
    inf.escenario("Quién, con persona, Claude u organización", problems)
    problems = []
    bad = "Ana <b>Pérez</b>"
    a = S.area(S.dv({"acepta": [L], "construye": [bad]}), problems, "a name with markup")
    if a is not None:
        st = W.step(a, "4", problems, "a name with markup: ")
        c = S.column(st, "quien") if st is not None else None
        if c is None:
            problems.append("a name with markup: step 4 has no element data-col=\"quien\"")
        elif "<b>Pérez</b>" in c[1] or "&lt;b&gt;Pérez&lt;/b&gt;" not in c[1]:
            problems.append(f"a name with markup: step 4's tags do not carry it escaped: {c[1][:300]}")
    inf.escenario("Añadido: los nombres de las etiquetas se escapan", problems)


if __name__ == "__main__":
    flow.principal("P111", scenarios)
