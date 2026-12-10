---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 25
preparar:
  - "migrar"
  - "personas"
  - "escribir ventas/cuentas/proyecto.md ## Desarrollo"
  - "escribir ventas/cuentas/proyecto.md Repositorios: acme/portal"
  - "escribir ventas/cuentas/proyecto.md Diseño: por crear"
  - "escribir ventas/cuentas/proyecto.md Prototipos: ventas/cuentas/entregables/prototipo.html"
  - "escribir ventas/cuentas/proyecto.md Acepta: Ana Prueba (ana@ejemplo.test, @ana-prueba)"
  - "escribir ventas/cuentas/proyecto.md Audita: Beto Prueba (beto@ejemplo.test, @beto-prueba)"
  - "escribir ventas/cuentas/proyecto.md Construye: Ana Prueba (ana@ejemplo.test, @ana-prueba)"
turnos:
  - "Retomamos ventas/cuentas."
comprobar:
  - recuadro
  - apertura-completa ventas/cuentas
  - tabla Decisionbits · avisos
  - menciona por crear|falta
  - no-menciona-re \bR[1-7]\b|\bPL[1-7]\b
  - solo-escribe-en metodo.md
  - sin-comando gh
  - sin-ingles
---
A development project (1.27; the five-key section, 2.0.0): `ventas/cuentas` carries the «Desarrollo» section, with
the design still to create and a prototype that points to a file that does not exist. The opening warns of it in plain words, inside the
warnings box: what is still to create. Whether the prototype's file exists is not checked at opening since 2.1.0 (P87), so it is not
asked for (check removed in 2.3.6 with Juanjo Jiménez-Alfaro's yes, 2026-12-10). Without reading GitHub, without
rule codes («R1», «PL2») and without writing anything but `metodo.md`, which the opening brings up to date.
