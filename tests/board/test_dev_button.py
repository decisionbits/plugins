#!/usr/bin/env python3
"""The «Actualizar desarrollo» button says how the run goes (2.2.1), like the sync button: it spins and cannot be pressed
while its run is launched or running, cannot be pressed while another update of the board runs, and after 20 minutes
without the board renewing it can be pressed again, with a line saying where to look. Runs botonDesarrollo(x) of the
page's «paginas» block with node, as the acceptance tests of P59 and P81 do.

Usage: python3 tests/board/test_dev_button.py (needs node)
"""
import pathlib, sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "acceptance"))
import P59_home_without_tabs as P59  # noqa: E402  (how the «paginas» block is run with node)

failures = 0
def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1

def b(**x):
    problems = []
    r = P59.run_js("botonDesarrollo", [{"proyecto": "ventas/portal", "falta": "", "error": "", **x}], problems)
    if problems or not isinstance(r, dict):
        print("  FALLA " + "; ".join(problems)); sys.exit(1)
    return r

print("The «Actualizar desarrollo» button while it runs")
r = b()
ok(r["etiqueta"] == "Actualizar desarrollo" and not r["ocupado"] and not r["gira"] and r["linea"] == "", "at rest it can be pressed, without a line")
for estado, etiqueta in (("lanzando", "Lanzando…"), ("corriendo", "Actualizando desarrollo…")):
    r = b(estado=estado)
    ok(r["etiqueta"] == etiqueta and r["ocupado"] and r["gira"], f"«{estado}»: it says «{etiqueta}», spins and cannot be pressed")
r = b(estado="corriendo")
ok("minutos" in r["linea"], "while it runs, the line says it takes minutes")
r = b(estado="ocupado")
ok(r["etiqueta"] == "Actualizar desarrollo" and r["ocupado"] and not r["gira"] and "Espera" in r["linea"], "while another update runs it cannot be pressed and says to wait")
r = b(estado="vencida")
ok(r["etiqueta"] == "Actualizar desarrollo" and not r["ocupado"] and "20 minutos" in r["linea"] and "teléfono" in r["linea"], "after 20 minutes it can be pressed again and says where to look")
r = b(estado="corriendo", error="la tarea del tablero no se pudo lanzar")
ok(r["etiqueta"] == "Copiar la frase" and not r["ocupado"], "an error wins over the state: «Copiar la frase»")

def js(fn, *args):
    problems = []
    r = P59.run_js(fn, list(args), problems)
    if problems:
        print("  FALLA " + "; ".join(problems)); sys.exit(1)
    return r

print("How the run moves (pasoDev, estadoDevDe)")
T0 = 1_000_000_000_000
run = {"proyecto": "ventas/portal", "fase": "corriendo", "en": T0, "desde": "2026-12-06T08:46-06:00", "hayNuevo": False}
same = {"sincronizado": "2026-12-06T08:46-06:00", "hayNuevo": False, "ahora": T0 + 60000}
ok(js("pasoDev", run, same) == run, "while the board has not renewed, it keeps running")
ok(js("pasoDev", run, {**same, "sincronizado": "2026-12-06T09:01-06:00"}) is None, "a new «sincronizado» ends it")
ok(js("pasoDev", run, {**same, "hayNuevo": True}) is None, "a new page published ends it")
v = js("pasoDev", run, {**same, "ahora": T0 + 20 * 60000 + 1})
ok(v and v["fase"] == "vencida", "after 20 minutes without renewing it is «vencida»")
ok(js("pasoDev", v, {**same, "sincronizado": "2026-12-06T09:30-06:00"}) is None, "a «vencida» one ends too when the board renews")
lan = {**run, "fase": "lanzando"}
ok(js("pasoDev", lan, {**same, "ahora": T0 + 30 * 60000}) == lan, "while it is being launched nothing moves it")
ok(js("estadoDevDe", run, "ventas/portal", None) == "corriendo", "its own project shows it running")
ok(js("estadoDevDe", run, "ventas/otro", None) == "ocupado", "another project waits while it runs")
ok(js("estadoDevDe", None, "ventas/portal", "lanzada") == "ocupado", "a sync running locks the button")
ok(js("estadoDevDe", v, "ventas/portal", "lanzada") == "ocupado", "a «vencida» one gives way to a sync running")
ok(js("estadoDevDe", v, "ventas/portal", None) == "vencida", "otherwise a «vencida» one says so on its project")
ok(js("devActivo", run) is True and js("devActivo", v) is False, "only a launched or running one blocks the sync button")

print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
