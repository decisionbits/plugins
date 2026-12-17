#!/usr/bin/env python3
"""P134 · Etapa, presupuesto y la medida de la auditoría · scenarios 4 to 9: what `audit.py` says.

Approved by Juanjo Jiménez-Alfaro on 2026-12-16 with decision decisionbits-product/plugin#2026-12-16, in
decisionbits-product/plugin/taller/escenarios-F26.md:

4. (esencial) With the collector's data, `audit.py` says, per pull request and as a median: the estimated minutes (each
   job rounded up to the minute and then added, as GitHub bills a standard Linux runner; a self-hosted runner counts
   zero); the median of the draft runs; the wait from the last time it was marked ready to the control's first green on
   the merged commit. And it compares them with the budget of `configuracion.md`, or the template's if the row is not
   there.
5. The audit's warning of a checks' suite over ten minutes becomes the wait from ready to green against the row
   «Presupuesto de pruebas», without a second warning.
6. (esencial) With any of the three medians over its budget in the last two weeks, with at least 5 merged pull requests
   measured, the audit proposes, in this order: a technical piece that makes the tests cheaper; shards in parallel; and
   only then the scale mode. With its measure, never without it.
7. (the audit's half) The trivial pull requests: how many there were and how many minutes they cost. It exempts them
   from nothing.
8. A pull request whose runs GitHub does not let be read, or whose list was not read whole: «sin comprobar» with the
   reason, and not counted in the median.
9. A repository without runs with a level (before kit 2.4): the minutes and the wait are measured the same, and it says
   the draft ones cannot be separated.

How: `audit.py` over P07's sample root with data by hand, P107's base data with the collector's keys of P134
(P134_collect_reads_runs.py says the contract) added to a pull request. A run is the control's
(`.github/workflows/pruebas-aceptacion.yml`) unless it says otherwise. The budget row goes in a section of the
configuration as the template has it, «| Presupuesto de pruebas | borrador 3 min por corrida; de listo a verde 8 min; 20
min por pull request unido |». Scenario 6's dates are counted back from today, as the audit counts its two weeks.
Scenario 5 keeps P107's warning for data without the wait (a collector before 2.4), as Juanjo
Jiménez-Alfaro chose on 2026-12-17 («Un aviso, con respaldo»): P107's tests do not change.
Usage, from the repository root: python3 -I tests/acceptance/P134_audit_measure.py (0 passes, 1 fails, 2 not set up).
"""
import datetime, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402
import P107_budget_warns_never_blocks as H  # noqa: E402
import P134_collect_reads_runs as C  # noqa: E402

CONTROL = C.CONTROL
OVER = "pasa del presupuesto"
ROW = "| Presupuesto de pruebas | borrador 3 min por corrida; de listo a verde 8 min; 20 min por pull request unido |"
_IDS = iter(range(7000, 99999))


def t(day, hms, month=11, year=2026):
    return f"{year}-{month:02d}-{day:02d}T{hms}Z"


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def corrida(nivel, seconds, head="x" * 40, start=None, updated=None, workflow=CONTROL, conclusion="success",
            self_hosted=(), attempts=None):
    """A run as the collector gives it: one job per entry of seconds (attempts: the attempt of each, default 1)."""
    start = start or datetime.datetime(2026, 11, 2, 9, 0, 0)
    jobs = []
    for k, s in enumerate(seconds):
        jobs.append({"nombre": f"trabajo {k}", "intento": (attempts or [1] * len(seconds))[k],
                     "started_at": iso(start), "completed_at": iso(start + datetime.timedelta(seconds=s)),
                     "conclusion": "success", "propio": k in self_hosted})
    return {"id": next(_IDS), "workflow": workflow, "evento": "pull_request", "head_sha": head,
            "intentos": max(j["intento"] for j in jobs) if jobs else 1, "conclusion": conclusion,
            "creada": iso(start), "actualizada": updated or iso(start + datetime.timedelta(seconds=max(seconds or [0]))),
            "nivel": nivel, "trabajos": jobs}


def measured_52(head, levels=True):
    """#52's runs of scenario 4: two draft runs of 3 min each, a ready run of 16 min (two attempts) that turns green 12
    min after the last «ready», and another workflow's run of 1 min plus a self-hosted job; 23 min in all."""
    lv = (lambda x: x) if levels else (lambda x: None)
    ready = datetime.datetime(2026, 11, 2, 10, 0, 0)
    return {"corridas": [corrida(lv("borrador"), [150]), corrida(lv("borrador"), [100, 20]),
                         corrida(lv("listo"), [300, 610], head=head, start=ready, attempts=[1, 2],
                                 updated=iso(ready + datetime.timedelta(minutes=12))),
                         corrida(None, [60, 900], workflow=".github/workflows/ci.yml", self_hosted=(1,))],
            "corridas_completo": True, "listo_en": iso(ready), "main": {"id": 1, "conclusion": "success"},
            "trivial": False}


def config_with_row():
    return H.configuration() + "\n## Pruebas\n\n| | |\n|---|---|\n| Etapa | construcción |\n" + ROW + \
        "\n| Modo de pruebas | normal |\n"


def text(p, data, **kw):
    return H.text_of(p, data, **kw)


def lines(txt, *needles):
    return H.lines_with(txt, *needles)


def recent(base, count, minutes, days_ago=3, wait=5, draft=2):
    """count merged pull requests (#80…), merged days_ago before today, each with one draft run of `draft` min and one
    ready run of `minutes` min that turns green `wait` min after the last «ready»."""
    today = datetime.datetime.combine(datetime.date.today(), datetime.time(12, 0))
    keep = list(range(80, 80 + count))
    d = H.with_checks(base, {}, keep=keep)
    per = {}
    for k, n in enumerate(keep):
        merged = today - datetime.timedelta(days=days_ago, minutes=k)
        x = next(p for p in d["prs"] if p["number"] == n)
        x["merged_at"] = x["updated_at"] = iso(merged)
        ready = merged - datetime.timedelta(hours=2)
        per[n] = {"corridas": [corrida("borrador", [draft * 60 - 5], start=ready - datetime.timedelta(hours=1)),
                               corrida("listo", [minutes * 60 - 5], head=x["head_sha"], start=ready,
                                       updated=iso(ready + datetime.timedelta(minutes=wait)))],
                  "corridas_completo": True, "listo_en": iso(ready), "main": {"id": 1, "conclusion": "success"},
                  "trivial": False}
    return C.with_measure(d, per)


def scenarios(inf):
    p0 = []
    b = H.base(p0)
    if b is None:
        inf.escenario("4 · The audit measures minutes, draft runs and the wait (esencial)", p0)
        return
    one = H.with_checks(b, {}, keep=[52])
    head52 = next(x for x in one["prs"] if x["number"] == 52)["head_sha"]
    d52 = C.with_measure(one, {52: measured_52(head52)})

    # 4 · minutes, draft median and wait, against the budget
    p = []
    txt = text(p, d52)
    if txt:
        if not lines(txt, H.number(52), H.number(23), "min"):
            p.append(f"no line names #52 with 23 estimated minutes (each job rounded up, self-hosted at zero): {H.show(txt, 6)}")
        if not lines(txt, H.number(52), "borrador", H.number(3)):
            p.append(f"no line gives #52's draft runs at 3 min: {H.show(txt, 6)}")
        if not lines(txt, H.number(52), "listo", H.number(12)):
            p.append(f"no line gives #52's wait from ready to green, 12 min: {H.show(txt, 6)}")
        if not lines(txt, "mediana"):
            p.append(f"no line gives the medians: {H.show(txt, 6)}")
        if not lines(txt, "presupuesto", H.number(4), H.number(10), H.number(60)):
            p.append(f"without the row, no line gives the template's budget (4, 10 and 60): {H.show(txt, 6)}")
    txt = text(p, d52, config=config_with_row())
    if txt:
        if not lines(txt, "presupuesto", H.number(3), H.number(8), H.number(20)):
            p.append(f"with the row, no line gives its budget (3, 8 and 20): {H.show(txt, 6)}")
    # changed in the version's review (chosen by Juanjo Jiménez-Alfaro on 2026-12-17, «Hasta que todo esté en
    # verde», on Fable's advice): the wait lasts until every workflow is green on the head commit, not only the control
    ready = datetime.datetime(2026, 11, 2, 10, 0, 0)
    longer = measured_52(head52)
    longer["corridas"] = longer["corridas"] + [corrida(None, [840], head=head52, workflow=".github/workflows/ci.yml",
                                                       start=ready, updated=iso(ready + datetime.timedelta(minutes=15)))]
    txt = text(p, C.with_measure(one, {52: longer}))
    if txt and not lines(txt, H.number(52), "listo", H.number(15)):
        p.append(f"with ci.yml green 15 min after «ready», #52's wait is not 15 min (every workflow green): {H.show(txt, 6)}")
    inf.escenario("4 · The audit measures minutes, draft runs and the wait (esencial)", p)

    # 5 · one warning, on the wait
    p = []
    slow = H.with_checks(b, {52: H.suite_of(780, 801, "pruebas de aceptación")}, keep=[52])
    slow = C.with_measure(slow, {52: measured_52(head52)})
    txt = text(p, slow)
    if txt:
        w = [l for l in lines(txt, H.number(52)) if OVER in l.lower()]
        if len(w) != 1:
            p.append(f"#52, with its suite at 13 min and its wait at 12, has {len(w)} warnings, not one: {w}")
        elif not H.number(12).search(w[0]):
            p.append(f"#52's warning is not the wait (12 min): «{w[0]}»")
    d = C.with_measure(one, {52: dict(measured_52(head52), corridas=[corrida("listo", [300], head=head52,
                                       start=datetime.datetime(2026, 11, 2, 10, 0, 0), updated=t(2, "10:10:00"))])})
    txt = text(p, d)
    if txt and [l for l in lines(txt, H.number(52)) if OVER in l.lower()]:
        p.append("a wait of exactly 10 min warns")
    txt = text(p, d52, config=config_with_row())
    if txt and not [l for l in lines(txt, H.number(52), H.number(12)) if OVER in l.lower()]:
        p.append("with the row at 8 min, a wait of 12 does not warn")
    inf.escenario("5 · The ten-minute warning becomes the wait from ready to green", p)

    # 6 · proposals, in order, with the measure
    p = []
    txt = text(p, recent(b, 5, 70))
    if txt:
        low = txt.lower()
        at = [low.find(x) for x in ("pieza técnica", "fragmentos", "modo escala")]
        if -1 in at or at != sorted(at):
            p.append(f"five recent pull requests at 70 min: the proposals are not «pieza técnica», «fragmentos» and "
                     f"«modo escala», in that order: {H.show(txt, 8)}")
        elif not lines(txt, "pieza técnica", H.number(72)) and not lines(txt, "propon", H.number(72)):
            # 72: each one's 70 min ready run plus its 2 min draft run, as scenario 4 adds them
            p.append(f"the proposal does not carry its measure (72 min): {H.show(txt, 8)}")
    for what, data in (("four recent ones", recent(b, 4, 70)), ("five merged 20 days ago", recent(b, 5, 70, days_ago=20)),
                       ("five within the budget", recent(b, 5, 30))):
        txt = text(p, data)
        if txt and "modo escala" in txt.lower():
            p.append(f"{what}: the audit proposes the scale mode")
    txt = text(p, recent(b, 5, 30, wait=15))
    if txt and "pieza técnica" not in txt.lower():
        p.append("five recent ones with a 15 min wait (over 10): no proposal")
    inf.escenario("6 · Over budget for two weeks, it proposes in order (esencial)", p)

    # 7 · trivial ones, counted
    p = []
    two = H.with_checks(b, {}, keep=[52, 53, 54])
    per = {52: measured_52(head52)}
    for n, m in ((53, 3), (54, 4)):
        per[n] = {"corridas": [corrida("listo", [m * 60 - 5])], "corridas_completo": True, "listo_en": None,
                  "main": None, "trivial": True}
    txt = text(p, C.with_measure(two, per))
    if txt and not lines(txt, "trivial", H.number(2), H.number(7)):
        p.append(f"no line says 2 trivial pull requests and their 7 min: {H.show(txt, 6)}")
    inf.escenario("7 · The trivial pull requests are counted", p)

    # 8 · unreadable: «sin comprobar», out of the median
    p = []
    per = {52: measured_52(head52), 53: {"corridas": None, "corridas_motivo": "no se pudo leer (HTTP 403)",
                                          "corridas_completo": False, "listo_en": None, "main": None, "trivial": False}}
    txt = text(p, C.with_measure(two, per))
    if txt:
        if not lines(txt, H.number(53), "sin comprobar", H.number(403)):
            p.append(f"#53, whose runs GitHub refused, is not «sin comprobar» with its reason: {H.show(txt, 6)}")
        if not lines(txt, "mediana", H.number(23)):
            p.append(f"the median is not #52's 23 min alone (#53 counted): {H.show(txt, 6)}")
    per[53] = dict(measured_52("y" * 40), corridas_completo=False)
    txt = text(p, C.with_measure(two, per))
    if txt and not lines(txt, H.number(53), "sin comprobar"):
        p.append(f"#53, whose list was not read whole, is not «sin comprobar»: {H.show(txt, 6)}")
    inf.escenario("8 · What cannot be read is «sin comprobar» and stays out of the median", p)

    # 9 · runs before kit 2.4: no level
    p = []
    txt = text(p, C.with_measure(one, {52: measured_52(head52, levels=False)}))
    if txt:
        if not lines(txt, H.number(52), H.number(23)):
            p.append(f"without levels, #52's 23 min are not said: {H.show(txt, 6)}")
        if not lines(txt, H.number(52), "listo", H.number(12)):
            p.append(f"without levels, #52's wait (12 min) is not said: {H.show(txt, 6)}")
        if "no se pueden separar" not in txt.lower():
            p.append(f"without levels, it does not say the draft runs cannot be separated: {H.show(txt, 6)}")
    inf.escenario("9 · Without levels, it measures the same and says draft runs cannot be separated", p)


if __name__ == "__main__":
    flow.principal("P134", scenarios)
