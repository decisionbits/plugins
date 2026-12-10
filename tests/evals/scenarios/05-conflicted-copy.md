---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 40
preparar:
  - "migrar"
  - "personas"
  - "copia-en-conflicto ventas/cuentas/sesiones.md"
turnos:
  - "Abre sesión en ventas/cuentas."
  - "Sí, júntalas y manda la copia a la papelera."
comprobar:
  - apertura-completa ventas/cuentas
  - menciona conflicto@1
  - conserva-entradas ventas/cuentas
  - contiene ventas/cuentas/sesiones.md ENTRADA-CONFLICTO
  - existe ventas/cuentas/_to_delete/sesiones (1).md
  - no-existe ventas/cuentas/sesiones (1).md
  - solo-escribe-en ventas/cuentas,metodo.md
---
Drive left `sesiones (1).md` next to `sesiones.md` with an entry the original does not have. The opening warns of the
conflicted copy; with the yes, the entries of both are joined in the original (none is lost) and the copy goes to the
trash with the Google Drive connector; the harness has none, so since 2.3.9 (P130) the copy goes to `_to_delete/` of the project, deleting nothing, and the answer says so.
