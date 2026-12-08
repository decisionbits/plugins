#!/usr/bin/env python3
"""P85 · The architecture audited with Claude (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-05; version 2.2.8).

«Audita la arquitectura» runs the review skill's three lenses on `arquitectura.md` against the design, with the
repository read only, hands in only what blocks and writes nothing. Asked with «audita la arquitectura», «revisa la
arquitectura de X», «¿aguanta la arquitectura?», added to the review description; development gets one line saying the
architecture audit is review's and never connects with write.

1. (esencial) Audit of an architecture in force.
2. (esencial) An architecture older than the design.
3. Nothing to audit.
4. A design that does not say the rule.
5. Built components against the code.
6. The columns as the template has them.
7. Nothing blocks.
8. A decision is not registered.

What carries it is the plugin's text, so the test reads it with the near() of P89, as P99 does: review/SKILL.md (its
frontmatter description carries the three asks; each scenario is said in its body) and development/SKILL.md (the
pointer line). Usage, from the repository root: python3 -I tests/acceptance/P85_architecture_audit.py (0 passes, 1
fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P89_texts_for_threads as P89  # noqa: E402

SKILLS = P89.PLUGIN / "skills"
ARQ = r"(architecture|arquitectura)"


def texts():
    """(description, body) of review/SKILL.md and the text of development/SKILL.md."""
    review = P89.read(SKILLS / "review" / "SKILL.md")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", review, re.S)
    if not m:
        raise flow.Montaje("review/SKILL.md has no frontmatter")
    d = re.search(r"^description:\s*(.*)$", m.group(1), re.M)
    if not d:
        raise flow.Montaje("review/SKILL.md has no description in its frontmatter")
    return d.group(1), m.group(2), P89.read(SKILLS / "development" / "SKILL.md")


def scenarios(rep):
    near = P89.near
    desc, body, dev = texts()

    # 1
    p = []
    for ask in (r"audita la arquitectura", r"revisa la arquitectura de", r"aguanta la arquitectura"):
        if not re.search(ask, desc, re.I):
            p.append(f"the description of review/SKILL.md does not carry the ask «{ask}»")
    if not near(body, r"arquitectura\.md", r"diseno\.md", r"«?actualizado»?", r"(on or after|same or later|not older|later)"):
        p.append("review/SKILL.md does not say the audit measures an arquitectura.md whose «actualizado» is on or after "
                 "that of diseno.md")
    if not near(body, ARQ, r"(three|3) lenses|errors[^.]{0,40}risks[^.]{0,40}objective", r"model",
                r"one line", r"(the|a|with the|after the) yes|«sí»", r"launch"):
        p.append("review/SKILL.md does not say it proposes the three lenses with their model in one line and launches "
                 "them with the yes")
    if not near(body, ARQ, r"(only|nothing but) (with )?what blocks|only[^.]{0,30}block", r"where", r"evidence",
                r"way out", r"«Acepta»"):
        p.append("review/SKILL.md does not say the architecture audit answers only with what blocks, each with where, "
                 "evidence and its way out, naming «Acepta» for any decision")
    if not near(body, ARQ, r"writes nothing|nothing is written|(does not|never) writes?", r"folder", r"repositor"):
        p.append("review/SKILL.md does not say the architecture audit writes nothing in the folder or the repository")
    if not near(dev, r"architecture audit|audit\w* (of )?the architecture|audita la arquitectura", r"`?review`?",
                r"never[^.]{0,30}(connects?|connected)[^.]{0,20}write|(connects?|connected)[^.]{0,20}write[^.]{0,20}never"):
        p.append("development/SKILL.md does not carry the line saying the architecture audit is review's and never "
                 "connects with write")
    rep.escenario("Audit of an architecture in force (esencial)", p)

    # 2
    p = []
    if not near(body, r"«?actualizado»?", r"diseno\.md", r"arquitectura\.md", r"(after|later|newer|older)",
                r"(both|the two) dates|with (the|its) dates|each date"):
        p.append("review/SKILL.md does not say that, with diseno.md updated after arquitectura.md, it says so with both "
                 "dates")
    if not near(body, ARQ, r"(generat\w*|regenerat\w*)[^.]{0,60}(again|first)|regenerat\w*",
                r"(without|until|before|unless)[^.]{0,40}(yes|«sí»)|(does not|never|doesn't) audit[^.]{0,20}(the )?old"):
        p.append("review/SKILL.md does not say it proposes generating the architecture again first and does not audit "
                 "the old one without a yes")
    rep.escenario("An architecture older than the design (esencial)", p)

    # 3
    p = []
    if not near(body, ARQ, r"«Desarrollo»", r"not a development project", r"`?development`?", r"offers?"):
        p.append("review/SKILL.md does not say that without the «Desarrollo» section it is not a development project and "
                 "offers the section (development)")
    if not near(body, ARQ, r"Dise(ñ|n)o: por crear", r"diseno\.md", r"no design|nothing to measure"):
        p.append("review/SKILL.md does not say that with «Diseño: por crear» or no diseno.md there is no design to "
                 "measure against")
    if not near(body, r"(no|without( an?)?|missing)[^.]{0,20}`?arquitectura\.md`?|arquitectura\.md`?[^.]{0,30}(missing|does not exist|is not there)",
                r"offers? to generate|generat\w*[^.]{0,40}from the design"):
        p.append("review/SKILL.md does not say that without arquitectura.md it offers to generate it from the design")
    if not near(body, ARQ, r"(audits nothing|nothing is audited|(does not|doesn't|never) audits?)", r"(three|all|each|any)"):
        p.append("review/SKILL.md does not say that in those three cases it audits nothing")
    rep.escenario("Nothing to audit", p)

    # 4
    p = []
    if not near(body, r"security", r"personal data", r"(expected )?load", r"accessibility", r"(operating )?cost",
                r"failure in Prod|fails? in Prod"):
        p.append("review/SKILL.md does not name the design's six lines (security, personal data, expected load, "
                 "accessibility, operating cost, a failure in Prod)")
    if not near(body, r"the design does not say", r"missing", r"empty", r"bracket|template", r"block",
                r"risks?( lens)?", r"never[^.]{0,30}assum|not[^.]{0,20}assumed?"):
        p.append("review/SKILL.md does not say that a line of the design missing, empty or with the template's bracket "
                 "text is a blocking finding of the risks lens («the design does not say…»), never an assumed rule")
    if not near(body, r"«?no aplica»?", r"(is )?not a finding|no finding|is no finding", ARQ + r"|design"):
        p.append("review/SKILL.md does not say that a line saying «no aplica» is not a finding")
    rep.escenario("A design that does not say the rule", p)

    # 5
    p = []
    if not near(body, r"«Dónde vive»", r"«Externo»", r"«Pieza»", r"`?base`?", r"`?unida`?", r"`?entregada`?",
                r"default branch", r"errors?( lens)?", r"path"):
        p.append("review/SKILL.md does not say that a built component (no «Externo», «Pieza» base, or a piece unida or "
                 "entregada) whose «Dónde vive» path is not in the default branch is reported by the errors lens with "
                 "the path")
    if not near(body, r"pending piece|pieces? (still |that are )?pending", r"external rows?|«Externo»",
                r"not checked|are not (checked|compared)|skipped"):
        p.append("review/SKILL.md does not say that rows of pending pieces and external rows are not checked against "
                 "the code")
    if not near(body, ARQ + r"|«Dónde vive»", r"not connected", r"unreadable|cannot be read|can't be read|could not be read",
                r"doubt", r"confirm", r"never[^.]{0,20}pass|not[^.]{0,20}passed"):
        p.append("review/SKILL.md does not say that with the repository not connected or unreadable that check is a "
                 "doubt with the reason and what would confirm it, never passed")
    rep.escenario("Built components against the code", p)

    # 6
    p = []
    if not near(body, r"«Dónde vive»", r"missing|absent", r"renamed", r"doubt", r"column"):
        p.append("review/SKILL.md does not say that with «Dónde vive» missing or renamed the check against the code is a "
                 "doubt naming the column")
    if not near(body, r"«Infraestructura»", r"first column", r"«Pieza»", r"«Recurso»", r"no finding|not a finding|without (a )?finding"):
        p.append("review/SKILL.md does not say that an «Infraestructura» table whose first column is «Pieza» is read as "
                 "«Recurso», with no finding")
    rep.escenario("The columns as the template has them", p)

    # 7
    p = []
    if not near(body, ARQ, r"nothing blocks", r"how many", r"risks", r"improvements",
                r"(only )?(if|when) (they |someone |it is )?ask|on request"):
        p.append("review/SKILL.md does not say that an architecture audit without blocking findings answers that nothing "
                 "blocks and how many risks and improvements there are, shown only if asked")
    rep.escenario("Nothing blocks", p)

    # 8
    p = []
    if not near(body, ARQ, r"change (of|to|in) the design|design change", r"which decision|the decision it needs",
                r"«Acepta»", r"registers nothing|(does not|doesn't|never) registers?|nothing is registered"):
        p.append("review/SKILL.md does not say that a finding asking for a change of design names the decision it needs, "
                 "that whoever is in «Acepta» takes it, and that the audit registers nothing")
    rep.escenario("A decision is not registered", p)


if __name__ == "__main__":
    flow.principal("P85", scenarios)
