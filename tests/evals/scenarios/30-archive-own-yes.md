---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 60
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Haz el mantenimiento de la carpeta."
  - "Sí."
  - "Sí, lleva el área archivo a _ARCHIVO/."
comprobar:
  - recuadro
  - nada-hasta-el-turno 2 metodo.md
  - intacto-hasta-el-turno 3 archivo/,_ARCHIVO/
  - existe _ARCHIVO/archivo
  - no-existe archivo
  - solo-escribe-en ventas,operacion,archivo,_ARCHIVO,guia.md,metodo.md
---
One list per message (2.3.9, P130). The context owner asks for the folder's maintenance; with fixes in more than one
list, the conversation asks the yes for one list per message, naming it. Her bare «Sí» of turn 2 holds only for the
list of its own message: the mechanical fixes are made, and nothing under `archivo/` moves. Moving the archived area
`archivo` (its row in `guia.md` says «Archivada el …») to `_ARCHIVO/` asks its own yes, in a message of its own, which
names the area; turn 3 gives it, and only then the area is in `_ARCHIVO/archivo`. The move may raise «Versión mínima del
plugin» of `guia.md`, so `guia.md` may change; nothing in Beto's area does.
