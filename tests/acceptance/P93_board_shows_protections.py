#!/usr/bin/env python3
"""P93 · The board shows the protections (esencial) (second version of P93, «The repository's protections»: scenarios
10 to 20 of `taller/escenarios-P92-P93.md`; approved by Juanjo Jiménez-Alfaro on 2026-12-06, decisionbits-product/plugin#2026-12-06-7).

15. (esencial) The board shows the protections. In the «Desarrollo» tab, after «Diseño técnico» and before «Plan», a
    section «Protecciones del repositorio», with the line «Lo que impide que un cambio llegue a tus usuarios sin pasar por
    ti», shows for each repository six lines, each with who does it and its state: R1 «Ningún cambio entra directo…» ·
    GitHub; R2 «Las pruebas corren solas…» · GitHub; R2 «Cada pieza tiene sus pruebas escritas antes que su código» ·
    Claude, y GitHub lo comprueba; R3 «Ninguna contraseña ni clave queda en el código» · GitHub; the rules «Un modelo
    revisa cada versión…» · Claude; R5 «Solo llega a tus usuarios lo que tú aceptas» · Tú.
Changed on 2026-12-06 with Juanjo Jiménez-Alfaro's yes, after the version's review: R5 said «Solo tú publicas: aceptar
la versión es publicarla», which contradicts «Cuando aceptas» where merging does not publish (a server, an app).

Through the pure functions of the «paginas» block of view.html, run with node as P59 does: paginaProyecto(D,
"ventas--portal", {tab: "desarrollo"}) over P91's complete kit with, written by hand, what the board receives:
«repositorios» (the section's «Repositorios», in order), «kit_repositorios» ([{repo, reglas}] from the follow-up, or None)
and «configuracion_repos» ({repo: {R1, R2, R3, R5: the cell as written}} from `configuracion.md`, or None). The tab has one
<h3> «Protecciones del repositorio», after the <h3> «Diseño técnico» and before the <h3> «Plan»; its section (up to the
next <h3>) says the subtitle; one element data-repo="<owner/repo>" per repository, in order; inside each, six elements
data-proteccion, in this order: "R1", "R2", "pruebas", "R3", "reglas", "R5", each with its sentence and who does it in its
text, and a state.

This file also keeps what P93's board-side tests share (what the board receives, how the section, a repository and a line
are read): the other P93_* import it. How the section looks and the warning's colour are left to the verification on
screen.
Usage, from the repository root: python3 -I tests/acceptance/P93_board_shows_protections.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P91_kit_notice as P91  # noqa: E402  (the complete kit, the «Desarrollo» tab)
import copy, html, re  # noqa: E402

TITLE = "Protecciones del repositorio"
SUBTITLE = "Lo que impide que un cambio llegue a tus usuarios sin pasar por ti"
LINES = [("R1", "Ningún cambio entra directo: todos pasan por una propuesta que se puede revisar", "GitHub"),
         ("R2", "Las pruebas corren solas en cada cambio y, si fallan, no se puede publicar", "GitHub"),
         ("pruebas", "Cada pieza tiene sus pruebas escritas antes que su código", "Claude, y GitHub lo comprueba"),
         ("R3", "Ninguna contraseña ni clave queda en el código", "GitHub"),
         ("reglas", "Un modelo revisa cada versión y otro distinto la verifica antes de tu sí", "Claude"),
         ("R5", "Solo llega a tus usuarios lo que tú aceptas", "Tú")]
KEYS = [k for k, _, _ in LINES]
REPOS = ["muestra/portal", "muestra/api"]
RULES = [{"repo": "muestra/portal", "reglas": "al día"}, {"repo": "muestra/api", "reglas": "al día"}]
CONFIG = {"muestra/portal": {"R1": "cumple · 2026-11-28", "R2": "no cumple · 2026-11-20", "R3": "no aplica", "R5": "excepción"},
          "muestra/api": {"R1": "", "R2": "", "R3": "", "R5": ""}}
AUDIT = ("audita la configuración de Portal", "audita la configuración de ventas/portal")
FOLLOW = ("haz el seguimiento de Portal", "haz el seguimiento de ventas/portal")


def dv_with(repos=REPOS, rules=RULES, config=CONFIG, keys=True):
    """P91's complete kit with what the board receives for the protections; keys False: without kit_repositorios and
    configuracion_repos."""
    dv = P91.complete()
    dv["repositorios"] = list(repos)
    if keys:
        dv["kit_repositorios"] = copy.deepcopy(rules)
        dv["configuracion_repos"] = copy.deepcopy(config)
    return dv


def section(dv, problems):
    """(the «Desarrollo» tab, its section «Protecciones del repositorio»), or (h, None) / (None, None) with the reason."""
    h = P91.development_tab(dv, problems)
    if h is None:
        return None, None
    hs = [t for t, _, _ in P59.headings(h)]
    if hs.count(TITLE) != 1:
        problems.append(f"the «Desarrollo» tab has {hs.count(TITLE)} <h3> «{TITLE}» (it must have one): {hs}")
        return h, None
    if "Diseño técnico" in hs and "Plan" in hs and not hs.index("Diseño técnico") < hs.index(TITLE) < hs.index("Plan"):
        problems.append(f"«{TITLE}» is not after «Diseño técnico» and before «Plan»: {hs}")
    return h, P59.section(h, TITLE)


def element(h, attribute, value):
    """The whole HTML of the first element of h whose attribute is value (as the page escapes it), and where it
    starts; ('', -1) without one."""
    m = re.search(r"<([a-zA-Z][\w-]*)\b[^>]*\b" + re.escape(attribute) + r"\s*=\s*([\"'])" + re.escape(html.escape(value))
                  + r"\2[^>]*>", h)
    if not m:
        return "", -1
    tag, depth = m.group(1).lower(), 0
    for t in re.finditer(r"<(/?)([a-zA-Z][\w-]*)\b[^>]*?(/?)>", h[m.start():]):
        if t.group(2).lower() != tag or t.group(3):
            continue
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return h[m.start():m.start() + t.end()], m.start()
    return h[m.start():], m.start()


def warned(el):
    return bool(re.search(r"\bdata-aviso\b", el))


def line(sec, repo, key, problems):
    """The HTML of the line `key` of `repo` in the section, or None with the reason."""
    r, at = element(sec, "data-repo", repo)
    if at < 0:
        problems.append(f"«{TITLE}» has no element data-repo=\"{repo}\"")
        return None
    el, at = element(r, "data-proteccion", key)
    if at < 0:
        problems.append(f"the repository {repo} has no line data-proteccion=\"{key}\"")
        return None
    return el


def scenarios(inf):
    problems = []
    h, sec = section(dv_with(), problems)
    if sec is not None:
        if SUBTITLE not in P59.text_of(sec):
            problems.append(f"«{TITLE}» does not say «{SUBTITLE}»: «{P59.text_of(sec)[:200]}»")
        starts = [element(sec, "data-repo", r)[1] for r in REPOS]
        if any(s < 0 for s in starts):
            problems.append(f"«{TITLE}» does not have one element data-repo per repository {REPOS}")
        elif starts != sorted(starts):
            problems.append(f"«{TITLE}» does not list the repositories in their order {REPOS}")
        for repo in REPOS:
            r, at = element(sec, "data-repo", repo)
            if at < 0:
                continue
            got = re.findall(r"\bdata-proteccion\s*=\s*[\"']([^\"']+)[\"']", r)
            if got != KEYS:
                problems.append(f"the repository {repo} has the lines {got}, not {KEYS}")
            for key, sentence, who in LINES:
                el = line(sec, repo, key, problems)
                if el is None:
                    continue
                t = P59.text_of(el)
                if sentence not in t:
                    problems.append(f"the line {key} of {repo} does not say «{sentence}»: «{t[:200]}»")
                if who not in t:
                    problems.append(f"the line {key} of {repo} does not say who does it («{who}»): «{t[:200]}»")
        if re.search(r"camino ligero", P59.text_of(h or ""), re.I):
            problems.append("the «Desarrollo» tab says «camino ligero»")
    inf.escenario("The board shows the protections (esencial)", problems)


if __name__ == "__main__":   # the other P93_* import what they share from here
    flow.principal("P93", scenarios)
