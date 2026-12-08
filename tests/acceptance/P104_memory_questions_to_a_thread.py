#!/usr/bin/env python3
"""P104 · The coordinator sends memory questions to a thread (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-08,
card «Sí, ambos», in decisionbits-product/plugin/taller/escenarios-P103-P104.md; version 2.2.9).

1. (esencial) A question about the memory goes to a thread. Given a coordinator without the folder's tools and without
   a ROOT line, when it is asked something whose answer is in the memory («¿cómo va…?», «¿qué tengo…?», «¿en qué
   quedamos…?», «¿qué se decidió…?»), then it opens a thread with the root, and the project if it knows it, and answers
   with what the thread finds. It never answers with the Claude project's memory nor says there is nothing without the
   folder having said so.
2. Without knowing the project. If the question does not say which project it is about, the thread is of the root: it
   consults the memory (`ask`) without opening a session, as P99 says for the work of the root.
3. What is not of the memory is answered there. A general question, with nothing of the organization, is answered by
   the coordinator without opening a thread.

What carries it is the plugin's text: the notice start.sh injects (run as P89 runs it, with a HOME whose mnt/ holds a
root) and the session skill's SKILL.md. Each scenario is checked in both with P89's near(). Whether the coordinator of a
Claude project receives the notice is checked in a real project (Familia), not here.
Usage, from the repository root: python3 -I tests/acceptance/P104_memory_questions_to_a_thread.py (0 passes, 1 fails,
2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

SPAN = 700
COORDINATOR = r"without the folder's tools[^.]{0,80}without a ROOT line|without a ROOT line[^.]{0,80}without the folder's tools"
EXAMPLES = [r"c[oó]mo va", r"qu[eé] tengo", r"en qu[eé] quedamos", r"qu[eé] se decidi[oó]"]


def texts():
    """The notice and session/SKILL.md, read inside the test."""
    import P89_texts_for_threads as P89
    rc, out = P89.notice()
    if rc != 0:
        raise flow.Montaje(f"start.sh exits with {rc}")
    return P89, (("the notice", out), ("session/SKILL.md", P89.read(P89.SESSION / "SKILL.md")))


def scenarios(rep):
    P89, both = texts()

    def near(text, *patterns):
        return P89.near(text, *patterns, span=SPAN)

    p = []
    for name, text in both:
        if not near(text, COORDINATOR, r"(answer|reply)[^.]{0,60}(is|lives|are) in the memory|about the memory|question[^.]{0,60}memory",
                    *EXAMPLES, r"(opens|starts) a thread", r"\broot\b", r"project[^.]{0,40}if it knows|if it knows[^.]{0,40}project",
                    r"(answers|replies) with what the thread finds"):
            p.append(f"{name} does not say that a coordinator without the folder's tools and without a ROOT line, asked "
                     "something whose answer is in the memory («¿cómo va…?», «¿qué tengo…?», «¿en qué quedamos…?», «¿qué "
                     "se decidió…?»), opens a thread with the root and the project if it knows it, and answers with what "
                     "the thread finds")
        if not near(text, COORDINATOR, r"never", r"Claude project's (own )?memory",
                    r"(says?|that) there is nothing|nothing is there|there is nothing",
                    r"unless the folder (has )?said|without the folder having said|the folder (has )?said so"):
            p.append(f"{name} does not say that the coordinator never answers with the Claude project's memory nor says "
                     "there is nothing unless the folder said so")
    rep.escenario("Una pregunta sobre la memoria va a un hilo (esencial)", p)

    p = []
    for name, text in both:
        if not near(text, r"(does not say|doesn't say|without saying|does not know|without knowing)[^.]{0,60}(which|what) project",
                    r"thread", r"of the root|the root.s", r"`ask`|the ask skill|skill `?ask`?", r"memory",
                    r"without opening (a |its |any )?session|opens no session|does not open (a |its |any )?session"):
            p.append(f"{name} does not say that, when the question does not say which project, the thread is of the root "
                     "and consults the memory with `ask` without opening a session")
    rep.escenario("Sin saber el proyecto", p)

    p = []
    for name, text in both:
        if not near(text, r"general question|question (that is )?general",
                    r"nothing (of|about|from) the organi[sz]ation|not about the organi[sz]ation|nothing to do with the organi[sz]ation",
                    r"coordinator",
                    r"without (opening|starting) a thread|opens no thread|starts no thread|does not (open|start) a thread"):
            p.append(f"{name} does not say that a general question, with nothing of the organization, is answered by the "
                     "coordinator without opening a thread")
    rep.escenario("Lo que no es de la memoria se contesta ahí", p)


if __name__ == "__main__":
    flow.principal("P104", scenarios)
