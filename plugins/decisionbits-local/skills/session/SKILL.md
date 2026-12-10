---
name: session
description: "Opens and closes work sessions on a project. Use it when they say 'abre sesion', 'retomamos X', 'en que quedamos con...', 'cierra la sesion', 'cierra el hilo', 'termina el hilo', 'resuelve el hilo', 'guarda lo de hoy', 'terminamos' or 'cierra el proyecto', and when a project's responsible asks about theirs: '¿como va X?', '¿en que estatus esta X?', '¿que falta en X?', and for an area: '¿como va el area X?', 'actualiza el estatus del area'. Also the shared folder's permissions: 'revisa los permisos', 'aplica los permisos', '¿quien puede escribir donde?'; and the folder's maintenance: 'haz el mantenimiento de la carpeta', 'programa el mantenimiento'."
---

# Session

Open and close a work session on a project. This file is what opening needs, and opening only reads. The rest lives in annexes beside this file, read when due:

- `minimal.md`: the minimal opening. The start notice injects it into every conversation, without loading this skill.
- `close.md`: registering a decision as soon as it is confirmed, proposing so that one yes registers it, and closing the session.
- `close-raro.md`: the close's rare cases, which `close.md` says when to load: closing or reopening the project, rotation, moves to `_ARCHIVO`, copies in conflict and the area's `Estatus` (2.3.5, P117).
- `no-folder.md`: opening or consulting with no folder connected, reading the root in Drive.
- `permissions.md`: the one check of Drive's permissions against what the root declares («revisa los permisos»), and how changes are applied with the Google Drive connector and the yes of whoever administers.
- `maintenance.md`: the folder's maintenance in seven topics, fixing what is one's own with the yes and scheduling it («haz el mantenimiento de la carpeta», «programa el mantenimiento»), with the trail of its fixes in each project's log.

Opening only reads. Before writing anything in the folder, load the annex `writing.md` of `conventions`, even for one line; to save a document, move something or create, the whole of `conventions`.

**With the device tools, in the container** (shared-memory/plugin-memoria#2026-12-01-14, narrowed by decisionbits-product/plugin#2026-12-07-6). The full opening and the close work like the minimal opening: the files they read are staged into the container with `device_stage_files`, `open.py` and `close.py` run there with Bash from the installed plugin, and what is written goes back to the folder with `device_commit_files` and its mtime guard. Nothing is downloaded or run on the person's computer for them, with or without a console, while the session has those tools; without them, the next paragraph. How a file is staged, registered and returned: the annex `no-console.md` of `conventions`.

**Over the root itself, without the device tools** (decisionbits-product/plugin#2026-12-07-6, P102, 2.2.7). A session without `device_list_dir`, `device_stage_files` and `device_commit_files` whose own shell reaches the root (a Remote Control session or Claude Code on the computer; the start notice's ROOT line, or the working folder) runs the installed plugin's `open.py` directly over the root, with `--directa` instead of `--sin-fechas`, `--listado` and `--origen`: nothing staged and nothing downloaded, the same box, warnings and sections, and whether a path exists is answered by the root, so what it lacks is missing, not unchecked. The close runs `close.py` with `--directa` the same way (`close.md`). When the request is work of the memory, without the device tools and without a root the shell can read, the answer says in one line that it cannot open the memory and asks to connect the folder; it does not work on a project nor write in the folder.

**A folder connected mid-conversation** (P102). When the memory's folder is connected in the middle of a conversation or thread that started without it, the minimal opening, and the full one if the work is of a project, run at that moment, before reading or writing anything else in it; no file of the root is read directly before opening.

## When

**Open**: «abre sesión en compras», «retomamos X», «¿en qué quedamos con X?», or any work on an existing project even if it is not named («guíame en el paso 4», «cambia el plugin para que…», «a un usuario le sale este error…», something for a client that has its project). It opens before answering, without asking. The answer starts with what was asked, and the opening takes a few lines, only what changes what is going to be done. Also when the responsible of a project asks about it («¿cómo va X?», «¿qué falta en X?»): responsible is whoever is the area's Responsable in the table of `guia.md` or `Responsable` in its `proyecto.md`; anyone else asking is `ask`. An area's status («¿cómo va el área X?») is answered from the `Estatus` of its `area.md`, **which is rewritten only when its responsible asks** («actualiza el estatus del área»), with step 5 of `close.md`. If they only asked, there is nothing to close.

**During the session, a decision**: when the person takes something as decided and it passes the four cases of «What is registered as a decision» of `close.md` (it changes the scope, is hard to reverse, affects another project or person, or replaces an earlier one), it does not wait for the close: load `close.md` and `writing.md`, show it quoted as it will be written, and with the yes `close.py` writes it without closing the session. Several together, one yes. A yes to options Claude proposed decides too when it chooses between alternatives and commits what will be built (`close.md`, «When proposing»). The rest of what is chosen goes in «Avances» at closing.

**In a thread** of a Claude project with a coordinator (2.1.0, P89; 2.2.5, P99), the thread is one session. Every thread with the folder's tools that is for work of a project opens its full session once, when it starts, even if nobody gave it the project or the root: if it does not know which project, it asks which project before working. Every thread for work of the root (the board, a new area, a question to the memory, permissions, maintenance) or a scheduled task asks for no project and opens no session. Before it is resolved it proposes its close and waits for the yes (`close.md`); «cierra el hilo», «termina el hilo» or «resuelve el hilo» count as «cierra la sesión». **The card** (2.3.4, P115): a thread's opening shows itself from its first call with the progress card «Decisionbits · <organización> · abriendo <área>/<proyecto>» («Decisionbits · abriendo la memoria» while the organization or the project is not known), with three steps, «Listando la carpeta», «Trayendo guía, área y proyecto» and «Leyendo decisiones y sesiones»: the first goes with the listings, the second with the stage, the third with `open.py`, each marked in the same message as those calls, and the card ends in «Listo» before the answer. **The title, as the first step** (2.3.5, P116): the app does not show the card's header, so the title also goes as the card's first step, already marked done, before the three steps; the header keeps the same text. «Decisionbits · abriendo la memoria» as the first step changes to the organization and the project as soon as they are known. The day the app shows the header, the first step is removed. The version is not on the card: the box carries it. Outside threads, the start notice's line «Decisionbits · trayendo el contexto…» goes before the first call instead.

**Questions to the coordinator** (2.2.9, P104). A coordinator, a session without the folder's tools and without a ROOT line, asked something whose answer is in the memory («¿cómo va…?», «¿qué tengo…?», «¿en qué quedamos…?», «¿qué se decidió…?»), opens a thread with the root, and the project if it knows it, and answers with what the thread finds. It never answers with the Claude project's own memory, nor says there is nothing, unless the folder said so. When the question does not say which project, the thread is of the root: it consults the memory with `ask` without opening a session. A general question, with nothing of the organization, is answered by the coordinator without opening a thread.

**The root** is the connected folder with `guia.md` and `metodo.md` at its first level, by the path `get_device_info` gives, or, without the device tools, by the notice's ROOT line or the session's working folder. Never say there is no folder without having listed them; with none, `no-folder.md`. With more than one root, ask which one is worked in, and the session stays in it. If the project is not clear, ask; never assume the last one used.

## Minimal opening

The conversation does it with what the start notice brings, without this skill: it lists the root, stages a copy of what it reads and runs `open.py --minima` in the container. It is followed here when the notice was the short one or brought no PLUGIN: read `minimal.md`, beside this file, with `<directory of this skill>/../..` as PLUGIN and the first line of its `metodo.md` as METHOD; what the RESPONSE section of `open.py` says is what is done. Never in a scheduled task.

## Open the session

### What I read, and in how many calls

Without the device tools, over the root itself («Over the root itself, without the device tools»), steps 1 to 3 are one Bash: `python3 "<PLUGIN>/skills/session/open.py" "<root>" <area>/<proyecto> --cuenta <account> --plugin "<the METHOD line without «METHOD »>" --directa`, with no listing, no staging and no `mirror.py`; the rest of this section is the same.

`open.py`, beside this file, reads at once what section 12 of `conventions` says and writes nothing. It never opens the body of `taller/` or `fuentes/`, nor `restringido/`; of other projects it looks only at the lines `Afecta a:`, and what is restricted does not come out unless the active project is inside.

1. **The copy, by rounds.** Before the first round, `device_list_dir`, not recursive, of the project's folder and its `entregables/` and, when the thread did not do the minimal opening, of the root and its «Claude outputs», all in the same message (2.3.4, P115); each saved as it is in a file of the container with the Write tool, all the Writes in the same message (never a heredoc or a redirection in a Bash that carries the plugin's path: the app asks for permission), and noted with one call, `python3 <PLUGIN>/mirror.py listado "<the copy>" <folder> <file> [<folder> <file> …]`, with several pairs (each folder relative to the root, «.» for the root; 2.1.0, P87: the whole tree is not listed). Then, in the same Bash, `python3 <PLUGIN>/mirror.py rutas "<the copy>" <area>/<proyecto> --listado <the project's file> --origen "<root path of get_device_info>"` prints what to stage as JSON lists of at most 50 absolute paths, one per line, or COMPLETE (2.2.3, P94); each list goes as it is to one `device_stage_files`, until it says COMPLETE. When a round is the last one, `rutas` also writes «ÚLTIMA» below it (on stderr): once that round is staged, go to `open.py` without asking `rutas` again; if the stage refused a file of it, note it with `falta` and ask `rutas` again, as before. If the call is refused because a file does not exist, note it with `python3 <PLUGIN>/mirror.py falta "<the copy>" <the path as the refusal names it>` and repeat the call without it. A project whose line in its area's «Proyectos» block says «cerrado:» is not asked for, and INVENTORY names it. If the copy has no `guia.md` yet (a thread that did not do the minimal opening), steps 2 and 3 of `minimal.md` go first: then `rutas` needs one round. It does not read an archived area, a closed project or another project's archives (P87). The copy is `/mnt/user-data/uploads/<folder>`, its exact name from the first `stagedPath`; it is reused in the same conversation, and what was staged more than ten minutes ago is staged again. A closed project is in `<area>/_ARCHIVO/<proyecto>/` (2.0.0, P68): if the project being opened is not in its place, list it there, and note the listing with that folder; every script takes the project by its usual name, `<area>/<proyecto>`, and finds it. A `.md` in that listing with « (1)» or «[Conflict]» in its name beside its original is a copy in conflict and goes first (`close.md`).
   **Whether a path exists is answered by the folder's listing, never by what was copied.** `open.py`, `close.py` and the follow-up's `follow_up.py` ask the noted listings: a path no listing covers is said as not checked, never as missing. Over the root itself, with `--directa`, the root answers, and what it does not have is missing. The development skill lists and stages what its follow-up needs.
2. **The project by its name.** The project goes by its folder, `<area>/<proyecto>`. If the request names it with other words (the board's title, such as «Platform», or the folder alone) and the list of the minimal opening does not show which it is, stage the `proyecto.md` of each project of the list and pass the name as it is: `open.py` finds it by that title or that folder. Without a project (it prints `guia.md` and the list) only when it is truly unknown.
3. **The script.** One Bash only with `python3 <directory of this skill>/open.py "<the copy>" <area>/<proyecto> --cuenta <account> --plugin "<the METHOD line without «METHOD »>" --sin-fechas --listado <that file> --origen "<root path of get_device_info>" --outputs <file>`, with `--outputs` the `device_list_dir` of «Claude outputs» saved the same way (the minimal opening's, if it is already in the container). With `--listado`, RECORDS gives each record's last write from the listing: under an hour, «hace N minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto», said in one line when the last write was not this account's (P66). Then `mirror.py instantanea "<the copy>"`. Its RESPONSE section says what to do with the method, the structure and «Claude outputs»; what the minimal opening already did or asked in this conversation is not repeated.
4. **The repositories** are not connected at the opening (2.1.0, P87): the session connects them when the work touches code, as the development skill says («The repositories, when the work touches code»). Code is built in the cloud by default, and on the person's computer only when the work needs something that lives only there, as the development skill says (decisionbits-product/method#2026-12-08).

What the minimal opening did not load goes in one ToolSearch at the start: `device_list_dir`, `device_stage_files` and `device_commit_files`. The opening reads nothing from the board: since 2.0.0 the board only marks a task done or a new date, and its sync writes both (P59).

**What is read after the opening.** The INVENTORY and DELIVERABLES sections of `open.py` say what the opening did not print and how much it weighs, and Claude reads what each question needs, staging it first. The copy does not bring `taller/` or `fuentes/`: `device_list_dir` of the project's taller gives their names and sizes, and if it was not looked at, the answer says the taller could not be counted, never that nothing in it bears on the question. **On a complex question the session considers other areas and projects, and says what it did not read.**

## What I answer

The opening is a few calls in a row, with no messages between them, and the answer comes whole at the end. With the tool that sends the reply to the person, everything before a questions tool goes with it.

**The box.** The first time in the conversation, the answer starts with the box the RESPONSE section of `open.py` brings, as it is: a one-column Markdown table headed «Decisionbits · <organización> · v<versión>» and only the rows that ask for something. If it already came out, it is not repeated, nor a question already asked. Every table of the memory follows the same rule: never a code block or a drawn box, and its cells without line breaks or «|» (changed to «·»).

Then these blocks, in this order and without long headings.

**Where everything stands.** Four or five lines: the objective in one sentence, what was done in the last session and what follows. If SESSIONS brings fixes of the maintenance since your last session here, one plain sentence: what it fixed and when. If the session opened on a question of status, this block is the answer and starts with the `Estatus`, saying whether there were sessions after its date.

**What comes from the memory goes in boxes**, to tell it from what Claude writes: one table per block headed «Decisionbits · <qué es>», with no count: the rows under it already say how many (the close's box keeps its number of files), one row per item with what it says and where it comes from. What Claude says goes below, in plain text. Only those with something: the warnings.

**Warnings**: box «Decisionbits · avisos», one row per line of the WARNINGS section of `open.py`, in its order and in plain words. A copy in conflict is merged before going on (`close.md`); work without a session is asked about and proposed for today's entry, with who did it in «Sesión de:»; «Decisiones sin sesión» are already registered: not written again, and today's entry says they were taken in a session that was not closed. In a development project, the lines «Desarrollo: …» say which piece of the kit is missing, in plain words. The opening never reads GitHub. Without warnings, it is not said that there are none.

**The method and the structure** are settled by the RESPONSE, without comparing by hand. With «ROOT BEHIND», whoever opens, the plugin's `metodo.md` is written without asking or saying it, as the RESPONSE says: from a copy made in the container, with `device_commit_files`; if that copy does not come out, it is not brought up to date in this conversation and nothing is said. With `--directa`, with the `cp` the RESPONSE gives, the same way.

**The line of the project left open** (2.3.4, P115; 2.3.5, P116). The RESPONSE of `open.py` gives «**Sesión abierta en <área>/<proyecto> · con …**» in bold: it goes as the opening's last block, in its own paragraph and in bold, before the work asked for if there is any, so it stands out. A second project opened in the same conversation gets its own line in the same form; the box is not repeated.

**The invitation to register** (2.0.0, P77). When the RESPONSE asks for it, it goes after the answer, in a paragraph of its own, as it comes and once in the conversation; it asks nothing and is not mentioned again. The close of that session records it in `guia.md` (`close.md`).

**The opening proposes no focus** (shared-memory/plugin-memoria#2026-12-01-4). It answers what was asked, says where things stand and what waits on someone, and stops there: no list of options for today and no question of where to start. If the person asked only to resume, the answer ends with where things stand and the first task of «Siguientes pasos», as a fact, not a proposal.

**When a deep analysis is asked for.** If the person asks to stop and analyse in depth to decide herself («analiza a fondo», «frena», «quiero decidir con todo a la vista»), or the topic reopens a design, a plan or several decisions at once, the answer does not conclude: it does not recommend, propose a plan or next steps, ask for decisions, or change the project's documents with what was analysed. It gives what it found, separating facts from its own reading, and says what was left unread. It ends asking how to go on: go deeper into one part, put it in a document, or cut it short and ask for a recommendation. Claude recommends when the person asks or when the matter is simple.

## What I never do at opening

- Touch `proyecto.md`, `sesiones.md`, `decisiones.md` or `area.md` by hand during the session (`sed`, `Write`, `Edit`): `close.py` writes there, over the copy or, with `--directa`, over the root itself; a decision as soon as the person confirms it, the rest at closing or earlier if the person wants to see it written (`close.md`).
- Download anything on the person's computer to open or close, or run anything there other than the installed plugin's `open.py` and `close.py` with `--directa` in a session without the device tools.
- Give someone as a warning a decision read in a restricted folder their project does not belong to.
- Infer what is in a folder that cannot be read: say what it is and whose, and stop there.
- Write anything in a root whose «Versión mínima del plugin» is newer than this plugin (row «Solo lectura» of the box): it is read and consulted, and what would be written is prepared in the conversation until the person updates.

## Example of an opening

Claude's answer goes here as it is written.

**Usuario:** retomamos automatización de órdenes

| Decisionbits · Acme · v1.24.8 |
|---|

El proyecto busca quitar aprobaciones manuales en compras de bajo monto. La última sesión, el 14 de agosto, terminaste las entrevistas con Ana y con Finanzas y quedó pendiente decidir el criterio de corte.

| Decisionbits · avisos |
|---|
| Finanzas registró el 20 de agosto que el cierre pasa al día 3 y marca este proyecto como afectado · decidió Luis Romero. |
| El mapa de proceso lleva 41 días en borrador, esperando a Ana. |

Lo siguiente en «Siguientes pasos» es cerrar el criterio de corte por monto, que espera Finanzas.
