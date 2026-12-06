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
print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
