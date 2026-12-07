#!/usr/bin/env python3
"""P99 · A thread always opens and closes its session (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-07, «Sí»,
in decisionbits-product/plugin/taller/escenarios-P99.md; version 2.2.5).

1. (esencial) A thread with the folder connected opens its session. A thread for work of a project, even if nobody
   gives it the project, opens the full session when it starts; if it does not know which project, it asks before
   working. A thread for work of the root (the board, a new area, a question to the memory, permissions, maintenance)
   or a scheduled task asks for no project and opens no session.
   (Narrowed on 2026-12-07 with Juanjo's choice «Solo hilos de trabajo de un proyecto», after the review: before, every
   thread opened and asked which project, even for work of no project.)
2. (esencial) «Cierra el hilo» closes the session. «Cierra», «termina» or «resuelve el hilo» count as «cierra la
   sesión»: it proposes the close, with the yes writes it and then resolves the thread; with the no, the thread stays
   open.
3. On delivering, it proposes the close. When it delivers what it was asked and nothing is left pending of it, it
   proposes the close in that same reply, without waiting to be asked.

The plugin's texts are what carries this: the notice start.sh injects (run as P89 runs it, with a HOME whose mnt/ holds
a root), the session skill's SKILL.md and its annex close.md. Each scenario is checked in the notice and in the skill.
Usage, from the repository root: python3 -I tests/acceptance/P99_thread_sessions.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
import P89_texts_for_threads as P89  # noqa: E402


def scenarios(rep):
    rc, out = P89.notice()
    if rc != 0:
        raise flow.Montaje(f"start.sh exits with {rc}")
    skill, close = P89.read(P89.SESSION / "SKILL.md"), P89.read(P89.SESSION / "close.md")
    near = P89.near

    p = []
    for name, text in (("the notice", out), ("session/SKILL.md", skill)):
        if not near(text, r"(every|any) thread", r"work of a project", r"folder", r"opens? (its|the) full session",
                    r"(even if|though) (nobody|no one|it was not|the coordinator did not)[^.]{0,60}(project|root)",
                    r"(does not|doesn't) know which project[^.]{0,60}ask|ask[^.]{0,40}which project"):
            p.append(f"{name} does not say that every thread with the folder opens its full session even without the "
                     "project, and asks which project before working when it does not know")
    for name, text in (("the notice", out), ("session/SKILL.md", skill)):
        if not near(text, r"(every|any) thread", r"work of (a|the) root|root-level work|work of no project",
                    r"board", r"(new area|area)", r"scheduled task", r"(asks for no project|does not ask which project|asks no project)"):
            p.append(f"{name} does not say that a thread for work of the root (the board, a new area, a question, "
                     "permissions, maintenance) or a scheduled task asks for no project and opens no session")
    rep.escenario("A thread with the folder connected opens its session (esencial)", p)

    p = []
    for name, text in (("the notice", out), ("session/close.md", close), ("session/SKILL.md", skill)):
        if not near(text, r"«cierra el hilo»", r"«termina el hilo»", r"«resuelve el hilo»", r"«cierra la sesión»"):
            p.append(f"{name} does not say that «cierra», «termina» or «resuelve el hilo» count as «cierra la sesión»")
    if not near(close, r"«cierra el hilo»", r"propos", r"(yes|sí)", r"then resolves|resolves the thread",
                r"(with the no|without the yes)[^.]{0,80}(stays|remains) open"):
        p.append("session/close.md does not say: it proposes the close, with the yes writes it and then resolves the "
                 "thread, and with the no the thread stays open")
    rep.escenario("«Cierra el hilo» closes the session (esencial)", p)

    p = []
    for name, text in (("the notice", out), ("session/close.md", close)):
        if not near(text, r"deliver", r"nothing (is )?(left )?pending", r"propos", r"same reply", r"without waiting"):
            p.append(f"{name} does not say that a thread which delivers what it was asked, with nothing pending, "
                     "proposes the close in that same reply without waiting to be asked")
    rep.escenario("On delivering, it proposes the close", p)


if __name__ == "__main__":
    flow.principal("P99", scenarios)
