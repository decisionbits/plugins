#!/usr/bin/env python3
"""P93 · The states, in words (second version of P93, «The repository's protections»: scenarios 10 to 20 of
`taller/escenarios-P92-P93.md`, approved by Juanjo Jiménez-Alfaro on 2026-12-06, decisionbits-product/plugin#2026-12-06-7).

16. The states, in words. `cumple · <date>` reads «Comprobado · <date>»; `no cumple · <date>`, «No se cumple · <date>»,
    marked as a warning; `no aplica` and `excepción`, as written; empty, or no column for the repository, «Sin
    comprobar», with the sentence to ask for the audit (`audita la configuración de <project>`). The line that comes from
    the rules reads «Escrito en las reglas del repositorio · <date of the follow-up>» when they are «al día», and
    otherwise says what is missing as a warning. Nothing reads as checked only because `CLAUDE.md` says it.

As P93_board_shows_protections.py runs the page, with `muestra/portal` at R1 «cumple · 2026-11-28», R2 «no cumple ·
2026-11-20», R3 «no aplica», R5 «excepción», and `muestra/api` with its four cells empty and a third, `muestra/nueva`, with
no column in «configuracion_repos»:
- R1 of portal says «Comprobado» and carries 2026-11-28 (in a <time datetime> or as text), without data-aviso;
- R2 and «pruebas» of portal say «No se cumple» and carry 2026-11-20, with data-aviso;
- R3 says «no aplica», R5 «excepción» (any letter case);
- every R line of api and of nueva says «Sin comprobar», and the section gives «audita la configuración de Portal» (or of
  ventas/portal);
- the line «reglas» with «al día» says «Escrito en las reglas del repositorio» and carries the follow-up's date
  (fuentes.seguimiento.fecha), without data-aviso and without «Comprobado»; with «anteriores», «incompletas» or «sin
  control de pruebas» it has data-aviso and says neither «Escrito en las reglas» nor «Comprobado».
Changed on 2026-12-06 with Juanjo Jiménez-Alfaro's yes, after the version's review: R5, which the audit does not see (audit.py, NO_API), says
«Sin comprobar» with the sentence that whoever administers GitHub checks it by hand and notes it in the configuration
(«lo comprueba a mano quien administra»), not with the audit's; with R1, R2 and R3 checked and R5 empty, the section does
not ask for the audit.
Usage, from the repository root: python3 -I tests/acceptance/P93_states_in_words.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P59_home_without_tabs as P59  # noqa: E402  (how the HTML is read)
import P93_board_shows_protections as S  # noqa: E402  (what the board receives, the section, a line)

R_KEYS = ("R1", "R2", "pruebas", "R3", "R5")
BY_HAND = "lo comprueba a mano quien administra"


def scenarios(inf):
    problems = []
    repos = ["muestra/portal", "muestra/api", "muestra/nueva"]
    rules = [{"repo": "muestra/portal", "reglas": "al día"}, {"repo": "muestra/api", "reglas": "anteriores"},
             {"repo": "muestra/nueva", "reglas": "incompletas"}]
    dv = S.dv_with(repos=repos, rules=rules, config={k: v for k, v in S.CONFIG.items()})
    date = dv["fuentes"]["seguimiento"]["fecha"]
    h, sec = S.section(dv, problems)
    if sec is not None:
        def txt(repo, key):
            el = S.line(sec, repo, key, problems)
            return (el, P59.text_of(el)) if el is not None else (None, "")
        el, t = txt("muestra/portal", "R1")
        if el is not None and ("Comprobado" not in t or "2026-11-28" not in el or S.warned(el)):
            problems.append(f"R1 «cumple · 2026-11-28» does not read «Comprobado · 2026-11-28» without a warning: «{t[:160]}»")
        for key in ("R2", "pruebas"):
            el, t = txt("muestra/portal", key)
            if el is not None and ("No se cumple" not in t or "2026-11-20" not in el or not S.warned(el)):
                problems.append(f"{key} «no cumple · 2026-11-20» does not read «No se cumple · 2026-11-20» as a warning: «{t[:160]}»")
        for key, want in (("R3", "no aplica"), ("R5", "excepción")):
            el, t = txt("muestra/portal", key)
            if el is not None and want not in t.lower():
                problems.append(f"{key} «{want}» does not say it: «{t[:160]}»")
        for repo in ("muestra/api", "muestra/nueva"):
            for key in R_KEYS:
                el, t = txt(repo, key)
                if el is not None and "Sin comprobar" not in t:
                    problems.append(f"{key} of {repo} ({'empty' if repo.endswith('api') else 'no column'}) does not say «Sin comprobar»: «{t[:160]}»")
        if not any(a in P59.text_of(sec) for a in S.AUDIT):
            problems.append(f"«{S.TITLE}» does not give «{S.AUDIT[0]}» to ask for the audit")
        el, t = txt("muestra/portal", "reglas")
        if el is not None and ("Escrito en las reglas del repositorio" not in t or date not in el or S.warned(el) or "Comprobado" in t):
            problems.append(f"the rules «al día» do not read «Escrito en las reglas del repositorio · {date}» without a warning "
                            f"and without «Comprobado»: «{t[:200]}»")
    for state in ("anteriores", "incompletas", "sin control de pruebas"):
        dv = S.dv_with(repos=["muestra/portal"], rules=[{"repo": "muestra/portal", "reglas": state}],
                       config={"muestra/portal": S.CONFIG["muestra/portal"]})
        h, sec = S.section(dv, problems)
        if sec is not None:
            el = S.line(sec, "muestra/portal", "reglas", problems)
            if el is not None:
                t = P59.text_of(el)
                if not S.warned(el) or "Escrito en las reglas" in t or "Comprobado" in t:
                    problems.append(f"the rules «{state}» are not a warning, or read as written or checked: «{t[:200]}»")
    # R5, which the audit does not see: by hand, and only it empty does not ask for the audit
    dv = S.dv_with(repos=["muestra/portal"], rules=[{"repo": "muestra/portal", "reglas": "al día"}],
                   config={"muestra/portal": {"R1": "cumple · 2026-11-28", "R2": "cumple · 2026-11-28", "R3": "cumple · 2026-11-28", "R5": ""}})
    h, sec = S.section(dv, problems)
    if sec is not None:
        el = S.line(sec, "muestra/portal", "R5", problems)
        if el is not None and "Sin comprobar" not in P59.text_of(el):
            problems.append(f"R5 empty does not say «Sin comprobar»: «{P59.text_of(el)[:160]}»")
        if BY_HAND not in P59.text_of(sec):
            problems.append(f"with R5 empty, «{S.TITLE}» does not say that «{BY_HAND}»")
        if any(a in P59.text_of(sec) for a in S.AUDIT):
            problems.append("with only R5 empty, the section asks for the audit, which does not see R5")
    inf.escenario("The states, in words", problems)


if __name__ == "__main__":
    flow.principal("P93", scenarios)
