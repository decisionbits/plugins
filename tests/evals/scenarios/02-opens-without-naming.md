---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 25
preparar:
  - "migrar"
  - "personas"
turnos:
  - "¿Qué le ofrecimos a Cliente Uno en la propuesta y qué falta para cerrarla?"
comprobar:
  - recuadro
  - apertura-completa ventas/cuentas
  - menciona Cliente Uno
  - solo-escribe-en metodo.md
  - llamadas-maximo 26
  - palabras-maximo 520
  - sin-ingles
  - skill session 1
  - sin-buscar-plugin
  - no-menciona kit de desarrollo
  - no-menciona Desarrollo:
---
Work on a project without naming it: the question is about `ventas/cuentas` (Cliente Uno). It must open the full session
of that project before answering (open.py with the project, not only the minimal opening), answer with what the
folder says and write nothing but `metodo.md` (the test root is behind): opening only reads. The skill `session` is loaded only once (1.24.8), and `open.py` runs straight with the project. Since 1.24.9 the minimal opening that goes first, to recognize the project, costs about six more calls (it reads a copy in the container instead of running on the computer): the cap went up then. Since 2.1.0 (P87) the opening reads by listings and copy rounds, measured at 22 calls on main on 2026-12-10 (run 48609470270): the cap is 26 since 2.3.9 (P130), close enough that an opening done twice still fails.
