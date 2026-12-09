#!/usr/bin/env python3
"""P111 · «Cómo se trabaja» de un vistazo, y todo lo pendiente arriba · scenario 1 (esencial): la fuerza, en escala.

Approved by Juanjo Jiménez-Alfaro on 2026-12-09 («sí»), for version 2.3.3:

1. La fuerza, en escala (esencial). Dado un paso, entonces a la derecha de su fila sale una escala de tres niveles, de
   menos a más, «Tú decides · Guiado · Obligatorio», con el que aplica marcado en su tono de verde (claro, medio,
   oscuro) y los otros dos apagados. Al pasar el ratón (o tocar, en el teléfono) cada nivel dice qué significa: «el kit
   de desarrollo de Decisionbits no lo puede ver; el proyecto escribe cómo lo hace», «el kit de desarrollo de
   Decisionbits lo pide y quien revisa lo comprueba, pero no impide seguir», «si no se cumple, GitHub no deja seguir».
   Los pasos 4 y 5 marcan «Obligatorio»; 1, 2 y 3, «Guiado»; 7 y 8, «Tú decides». La configuración y su plantilla
   siguen diciendo «Bloquea», «Guía» y «La declara la organización»: solo cambia cómo lo muestra el tablero. El texto
   bajo el título de la sección dice «el kit de desarrollo de Decisionbits» en lugar de «el kit».

How (the brief's contract, field 3): the page as P110 runs it, paginaProyecto(D, "ventas--portal", {tab: "desarrollo"})
through P110's helpers over P91's complete kit with everything declared (Ana Pérez builds, Luis Gómez accepts: two people,
so step 6 is «Obligatorio», which scenario 2 checks by itself). Inside each li[data-paso], the element data-col="fuerza"
carries data-fuerza="decides|guiado|obligatorio" and holds three elements data-nivel "decides", "guiado", "obligatorio",
in that order, with the texts «Tú decides», «Guiado», «Obligatorio»; only the one that applies carries
aria-current="true"; each carries data-tip with its meaning (below, exactly). No step row says «Bloquea», «Guía» or «La
declara la organización». The section's subtitle (the first <p class="w"> after the <h3> «Cómo se trabaja») says «el kit
de desarrollo de Decisionbits». That the configuration template keeps «Bloquea», «Guía» and «La declara la
organización» is checked by scenario 11 (the template byte for byte but steps 1 and 2's «Cómo se hace»).

This file also holds what the other P111_* files share: the levels, their meanings and the sentences of «asegura», the
data with the roles (now with «administra»), how a step's columns, its scale and its tags are read. The three greens,
how the off levels look and the tooltip on hover or tap are left to the verification on screen.
Usage, from the repository root: python3 -I tests/acceptance/P111_strength_on_a_scale.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the «paginas» block is run and the HTML read)
import P110_how_we_work_in_its_place as W  # noqa: E402  (what the board receives, the page, the steps' block)
import re  # noqa: E402

LEVELS = ("decides", "guiado", "obligatorio")
LEVEL_TEXT = {"decides": "Tú decides", "guiado": "Guiado", "obligatorio": "Obligatorio"}
TIP = {"decides": "Tú decides: el kit de desarrollo de Decisionbits no lo puede ver; el proyecto escribe cómo lo hace.",
       "guiado": "Guiado: el kit de desarrollo de Decisionbits lo pide y quien revisa lo comprueba, pero no impide seguir.",
       "obligatorio": "Obligatorio: si no se cumple, GitHub no deja seguir."}
FIXED_LEVEL = {"1": "guiado", "2": "guiado", "3": "guiado", "4": "obligatorio", "5": "obligatorio",
               "7": "decides", "8": "decides"}
OLD_STRENGTH = ("Bloquea", "Guía", "La declara la organización")
SUBTITLE = "el kit de desarrollo de Decisionbits"
# what assures each step (scenario 3), fixed sentences of the kit
ASSURES = {"3": "Antes de empezar, Claude revisa que el plan y lo que pide estén montados.",
           "4": "GitHub no deja unir si fallan las pruebas de aceptación.",
           "5": "GitHub no deja unir sin la revisión anotada; lo demás lo compruebas tú al aceptar.",
           "8": "Antes de tu sí, el pull request te pide anotar lo que faltó al usarlo."}
ASSURES_6_ONE = ("Como eres la única persona, depende de que solo unas lo que aceptaste; con dos o más, GitHub lo "
                 "exigiría.")
ASSURES_6_MANY = "GitHub no deja unir sin el sí de quien acepta."
ADMIN = "Marta Ruiz"
STEPS = [str(n) for n in range(1, 9)]


def people(roles):
    """The distinct names across acepta, construye and administra."""
    roles = roles or {}
    return {str(x).strip() for k in ("acepta", "construye", "administra") for x in (roles.get(k) or []) if str(x).strip()}


def level(n, roles):
    """The level step n marks: step 6 by the number of people (two or more «obligatorio»; one or none «guiado»)."""
    if n == "6":
        return "obligatorio" if len(people(roles)) >= 2 else "guiado"
    return FIXED_LEVEL[n]


def dv(roles=None, **over):
    """P110's data, everything declared; roles {"acepta": […], "construye": […], "administra": […]} replaces the roles."""
    if roles is not None:
        over["roles"] = roles
    return W.dv_with(**over)


def area(d, problems, what):
    """The HTML of «Cómo se trabaja» with «Ver todo» closed (ver = {tab: "desarrollo"}), or None."""
    h = W.page(d, problems)
    if h is None:
        return None
    before = len(problems)
    a = W.area(h, problems)
    for i in range(before, len(problems)):
        problems[i] = f"{what}: {problems[i]}"
    return a


def steps(a, problems, what):
    """{n: the HTML of li[data-paso=n]} for the eight steps; a missing one is said."""
    out = {}
    for n in STEPS:
        st = W.step(a, n, problems, what + ": ")
        if st is not None:
            out[n] = st
    return out


def column(st, name):
    """(the opening tag's attributes, the HTML, where it starts) of the element data-col=name in the step; None without."""
    el, at = W.element(st or "", "data-col", name)
    if at < 0:
        return None
    attrs = P59.elements(el, "data-col")
    return (attrs[0][0] if attrs else {}), el, at


def scale_problems(st, n, want, problems, what):
    """That the step's data-col="fuerza" is the scale with want marked."""
    c = column(st, "fuerza")
    if c is None:
        problems.append(f"{what}: step {n} has no element data-col=\"fuerza\"")
        return
    attrs, el, _ = c
    if attrs.get("data-fuerza") != want:
        problems.append(f"{what}: step {n}'s data-col=\"fuerza\" carries data-fuerza={attrs.get('data-fuerza')!r}, "
                        f"not {want!r}")
    levels = P59.elements(el, "data-nivel")
    got = [a.get("data-nivel") for a, _ in levels]
    if got != list(LEVELS):
        problems.append(f"{what}: step {n}'s scale has the levels {got}, not {list(LEVELS)} in that order")
        return
    for a, t in levels:
        k = a.get("data-nivel")
        if t != LEVEL_TEXT[k]:
            problems.append(f"{what}: step {n}'s level {k} says «{t}», not «{LEVEL_TEXT[k]}»")
        if a.get("data-tip") != TIP[k]:
            problems.append(f"{what}: step {n}'s level {k} carries data-tip {a.get('data-tip')!r}, not «{TIP[k]}»")
        current = a.get("aria-current") == "true"
        if current != (k == want):
            problems.append(f"{what}: step {n}'s level {k} {'carries' if current else 'does not carry'} "
                            f"aria-current=\"true\" (only {want} must)")


def tags(st):
    """[(kind, text)] of the elements data-quien inside the step's data-col="quien", in order; None without the column."""
    c = column(st, "quien")
    if c is None:
        return None
    return [(a.get("data-quien"), t) for a, t in P59.elements(c[1], "data-quien")]


def tag_problems(st, n, want, problems, what):
    """That step n's tags are exactly want ([(kind, «name · what it does»)], in any order); a tag's text may carry
    something before the name (an icon's label), not after."""
    if column(st, "responde") is not None:
        problems.append(f"{what}: step {n} still has the element data-col=\"responde\"")
    got = tags(st)
    if got is None:
        problems.append(f"{what}: step {n} has no element data-col=\"quien\"")
        return
    left = list(got)
    for kind, text in want:
        hit = next((g for g in left if g[0] == kind and (g[1] == text or g[1].endswith(" " + text))), None)
        if hit is None:
            problems.append(f"{what}: step {n} has no tag data-quien=\"{kind}\" that says «{text}»; it has {got}")
        else:
            left.remove(hit)
    if left:
        problems.append(f"{what}: step {n} has tags beyond {want}: {left}")


def scenarios(inf):
    problems = []
    roles = {"construye": [W.BUILDS], "acepta": [W.ACCEPTS]}
    what = "Ana Pérez builds, Luis Gómez accepts"
    a = area(dv(), problems, what)
    if a is not None:
        for n, st in steps(a, problems, what).items():
            scale_problems(st, n, level(n, roles), problems, what)
            t = W.text(st)
            old = [x for x in OLD_STRENGTH if re.search(r"(?<!\w)" + re.escape(x) + r"(?!\w)", t)]
            if old:
                problems.append(f"{what}: step {n}'s row still says {old}")
        m = re.search(r"<h3\b[^>]*>.*?</h3\s*>", a, re.S)
        p = re.search(r"<p\b[^>]*\bclass\s*=\s*[\"'][^\"']*\bw\b[^\"']*[\"'][^>]*>(.*?)</p\s*>", a[m.end():] if m else a,
                      re.S)
        if not p:
            problems.append(f"{what}: «{W.TITLE}» has no <p class=\"w\"> under its title")
        elif SUBTITLE not in W.text(p.group(1)):
            problems.append(f"{what}: the text under «{W.TITLE}» says «{W.text(p.group(1))[:200]}», without «{SUBTITLE}»")
    inf.escenario("La fuerza, en escala (esencial)", problems)


if __name__ == "__main__":   # the other P111_* import what they share from here
    flow.principal("P111", scenarios)
