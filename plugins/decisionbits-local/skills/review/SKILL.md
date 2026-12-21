---
name: review
description: "Quality review of something being built - a project's content, a deliverable, a development or the plugin, or the whole folder (audit) - measured against its objective, to find what is wrong, what is left over and what puts it at risk. Use it when they say 'revisión de calidad', 'revisa a fondo...', 'audita la carpeta', 'qué no cuadra en...', 'revísalo todo contra el objetivo', 'audita la arquitectura', 'revisa la arquitectura de...', '¿aguanta la arquitectura?' (a development project's documented architecture against its design), when a project's periodic review is due, and always before marking a development's pull request ready for review: independent reviewers are never set up by hand."
---

# Quality review

Review something being built against its objective, not against what it already has. It finds what is wrong and what is left over, and it fixes nothing by itself: it hands over checked findings, in order, and the project's session decides what is done. Before anything, load `conventions` with its annex `writing.md`.

It is not the review before publishing, which checks that a deliverable can be published and publishes it (`conventions`, annex `publish.md`).

The light path (tecnologia/metodologia-desarrollo#2026-12-01), sized by what the change touches (decisionbits-product/method#2026-12-10, which replaces #2026-12-02-12; 2.3.9, P129): one reviewer with the errors lens by default, the risks lens when the change touches something delicate, the objective lens when it closes a phase, and no report file.

## When

«Revisión de calidad de X», «revisa a fondo el plugin», «audita la carpeta», «¿qué no cuadra en este proyecto?». Also when a project's «Siguientes pasos» holds a periodic review that is due, and always before a development's pull request is marked ready for review: if the work is heading to publication, this skill runs without anyone naming it.

## Step 1 · Agree the scope

Before reading anything, in one question (with `AskUserQuestion` if it is there), only what is not already clear: what is reviewed (a project's content, a deliverable, a development or the plugin, or the whole folder, which is the audit), on which topic if not all, and how deep.

| What is reviewed | Reviewers |
|---|---|
| A pull request that touches nothing delicate and closes no phase, a version too; and anything else by default | one, with the errors lens; it also asks what is left over against the objective |
| A pull request that touches something delicate | adds the risks lens (security, personal data, new dependencies), and the session says in one line which file or change asks for it |
| The pull request that closes a phase: the version's pull request that resolves the last piece of a phase of the plan | adds the objective lens, which also sets each line of the project's scope (step 3) |
| A pull request that touches something delicate and closes a phase | the three lenses, errors, risks and objective, one reviewer each |
| When the person asks for it («a fondo») | the three lenses, one reviewer each, whatever the change touches; efficiency only when the person asks for it or the topic is cost |
| The fixes of an earlier review | none, unless a fix changes the mechanism: then one, with the errors lens |

**What the change touches** is the files of `git diff <base>...<head>` of the pull request. **Delicate** is a file under a path of the row «Delicado» of the repository's `CLAUDE.md`, or a change that rule 6 calls hard to reverse or delicate even without a path (a schema, a public contract, permissions, access, a provider, payments, personal data or customers' data, a dependency, a migration); in doubt, it is delicate. The content of a project, a deliverable or the folder (the audit) keeps one reviewer by default and the three lenses «a fondo»; the architecture audit keeps its own three lenses.

**What is not known takes the larger size**: with no diff yet, the base not known, a `CLAUDE.md` without the row «Delicado» (the risks lens goes), or a plan that does not show whether the piece is the last of its phase (the objective lens goes), the session takes the larger size of what it does not know, and the line «Review:» says why, in the reason after the lens.

Say in one line, before launching, the reviewers' model: the latest Opus, which the kit pins (`development/templates/development-section.md`); if the person asks for another, that one. If it is not available, the most capable that is, said in that line and in the «Review:» line; never waited for, never switched in silence (decisionbits-product/method#2026-12-02-22).

## Step 2 · Start from the objective

First read the yardstick, not the material:

- **A project:** «Objetivo» and «Alcance» of its `proyecto.md`, and its decisions.
- **A deliverable:** its project, and what its first line says it must solve.
- **A development or the plugin:** its design, its plan and the project that maintains it; in a repository, also its tests.
- **The whole folder:** `guia.md` and the «Proyectos» block of each `area.md`.

**A project served by the Decisionbits connector** (2.5.0, P135): the session reads the yardstick and the material with `lookup` (`development=true` for the section, its paths and gaps; `deliverable=<name>` for each document, each split answer to its end) and copies the text each reviewer needs into its brief, never a folder path; no reviewer calls the connector. If a text cannot be read, the review says so and does not measure against it.

Write in three or four lines what would have to be true if the objective is met, with this line always: «the basics to meet it, without getting in the way». Something that could be more complete or more general is not a finding if the objective does not ask for it, and each reviewer asks **what is left over before what is missing**.

## Step 3 · Review

| Lens | Question |
|---|---|
| Errors | What is wrong: a datum, a rule, a calculation, code that fails, a broken path? |
| Risks | What would fail in someone else's hands, with other data, at another scale, or in silence? |
| Objective | What is missing to meet the objective, what is being built that does not serve it, what meets the letter and not the intent? In the pull request of the version that resolves a phase's last piece, also each line of the project's scope: delivered, planned for a named later phase, or withdrawn by a decision (decisionbits-product/method#2026-12-07-3) |
| Efficiency | What costs too much: bytes loaded per operation, calls, time, and what could be removed or merged without losing anything? Measured, not estimated |

Each reviewer is launched with the agents tool, all at once, each with the objective of step 2, the material, its lens and the reading rules: of other areas, only their public surface; what is restricted without access is named and skipped. None has seen the work while it was made. If the agents tool is not there, one pass per lens, and say the review was not independent.

**The line «Design:» of a piece's pull request** (2.3.6, P90). In a development's review, whatever the lens, a piece's pull request carries «Design: unchanged» or «Design: <section> changed, yes of <Name Surname>» (several sections in the same line, each «changed» with an optional note in parentheses, 2.4.1), and with «changed, yes of» that name is in «Acepta» of the project's «Desarrollo» section: a line missing, not understood or with a name outside «Acepta» is a finding that blocks, because the design would change without whoever accepts. Reverts, «Escenarios ·», «Kit ·» and bots' pull requests carry no such line.

In the folder audit, also: what is duplicated, what is misplaced, what the contract does not allow, and what `verify.sh` already detects, which runs first.

## Step 4 · Check each finding, and hand them over

A finding enters only if it can be pointed at: the path, the line, the decision's identifier or the test that fails; look at the source again before taking it. What cannot be checked goes apart, as a doubt, saying what would confirm it. Two reviewers saying the same are one finding. This session judges each finding's weight against the yardstick, whatever the reviewer said.

Ordered by weight: what **blocks** the objective, what puts it **at risk**, what **improves** it. Each with where, what happens (with the evidence) and a proposal. **A review hands in only what blocks** (shared-memory/plugin-memoria#2026-12-01-4); risks and improvements go in one line each at the end, only if the person asks to see them.

For each finding, three ways out, in this order: remove what causes it, if the objective is met without it; accept it in writing, with its why, if it does not block; only then fix it. **Stop and ask the person before fixing anything** when more than two findings block the objective, or when fixing would make what is reviewed grow by more than half: the piece is badly framed, and it is rethought or removed, not given another round.

**Where the result goes.** No report file. In a development, the pull request's description carries one line, which the `Revisión` check asks for:

```
Review: <model>, <lens>[ (<reason>)]: <N blocked | nothing blocks>[; <lens>[ (<reason>)]: …][; fixed in <commit>]
```

Each lens with what it blocked, so the sizing can be measured again after ten versions (by the project's session, by hand: no script reads the line). The reason in parentheses says what asked for the lens (the delicate file, the phase that closes, «a fondo», or the larger size of what was not known), and with one lens alone, why there was no other:

```
Review: Opus 5.5, errors (nothing delicate, no phase closed): nothing blocks
Review: Opus 5.5, errors: 1 blocked; risks (hooks/guard.sh): nothing blocks; fixed in 3f2a1c0
Review: Opus 5.5, errors: nothing blocks; risks (templates/claude-md.md): 1 blocked; objective (closes F25): 2 blocked; fixed in 9b0c4d2
```

Elsewhere, the result is the answer in the conversation, and what the session decides from it goes where the method says (a decision, a step, «Avances»).

## The architecture audit

«Audita la arquitectura», «revisa la arquitectura de X», «¿aguanta la arquitectura?» (2.2.8, P85, decisionbits-product/plugin#2026-12-05-4): a development project's `entregables/arquitectura.md` measured against its design, on request only, with no schedule, no script and no report file. Anyone who reads the project can ask; the findings are handed in the answer, and whoever asked passes them to whoever is in «Acepta», who decides. The yardstick is the design (`diseno.md`): objective, the scope it points to, how it works, rules and its six lines (security, personal data, expected load, accessibility, operating cost, a failure in Prod). The material is `arquitectura.md` and, with the repository connected to read only, in this session and never on the person's computer, the paths its «Dónde vive» column names, only in the repositories of the project's «Repositorios». Out: checking the running infrastructure (cloud consoles), and the efficiency lens unless asked.

**Before auditing.** Without the «Desarrollo» section in `proyecto.md`, say it is not a development project and offer the section (`development`). With «Diseño: por crear» or no `diseno.md`, say there is no design to measure against. With no `arquitectura.md`, offer to generate it from the design. In all three cases the architecture audit audits nothing. When the header «actualizado» of `diseno.md` is later than that of `arquitectura.md`, say so with both dates and propose generating the architecture again first; it does not audit the old one without a yes. An `arquitectura.md` whose «actualizado» is on or after that of `diseno.md` is audited; a missing or malformed date is said, and the audit asks before going on.

**The audit.** The architecture audit proposes the three lenses, errors, risks and objective, with their model in one line, and launches them with the yes, each with one question:

- **Errors:** each row of the architecture comes from the design, and each built component exists where «Dónde vive» says. A row with «Externo» empty and «Pieza» `base`, or a piece the follow-up (`seguimiento.md`, whose date the answer gives) shows as `unida` or `entregada`, whose «Dónde vive» path is not in the repository's default branch, is reported by the errors lens with the path. Rows of pending pieces (also `en curso` or `revertida`) and external rows («Externo» filled) are not checked against the code.
- **Risks:** the design's six lines hold in the architecture: each personal datum the design names has an entity in «Datos» and a resource of type `guarda` in «Infraestructura» (without a «Tipo» column, a doubt); the resources fit the expected load and the cost ceiling; a failure in Prod can be noticed and undone with the components there are; security is checked in the code under «Dónde vive» or stays a doubt. A line of the design missing, empty or still holding the template's bracket text is a blocking finding of the risks lens, «the design does not say…», never an assumed rule; a line of the design that says «no aplica» is not a finding.
- **Objective:** what the design says that has no place in the architecture.

With the architecture's repository not connected, or connected and unreadable, the check against the code is a doubt with the reason and what would confirm it, never passed. With «Dónde vive» missing or renamed, the check against the code is a doubt naming the column. An «Infraestructura» table whose first column is «Pieza» is read as «Recurso», with no finding.

**What it hands in.** The architecture audit answers only with what blocks, each with where (table and row, or the design's line), evidence and its way out: a change to the design, which whoever is in «Acepta» decides and after which the architecture is generated again; a new piece, only for what the design already says; or accepted in writing. What cannot be checked goes apart as a doubt. When nothing blocks in the architecture audit, the answer says nothing blocks and how many risks and improvements there are, shown only if they ask. A finding that asks for a change of design says which decision it needs and that whoever is in «Acepta» takes it; the audit registers nothing. The architecture audit writes nothing, in the folder or the repository: the project's session registers what is decided.

## What I never do

Besides the prohibitions of `conventions` (annex `writing.md`):

- Fix what I find. It is proposed; the project's session changes it.
- Register decisions. If a finding asks for a decision, say so and the session registers it with its owner's confirmation.
- Give a finding without evidence, or an opinion as a finding.
- Launch reviewers without having said their model.
- Measure against what already exists, or its perfect version, instead of against the objective.
- Propose more machinery where removing something meets the objective.

## Example

**User:** revisión de calidad de la fase F11

**Answer:**

> F11's pull request closes the phase, and it changes the kit's templates, which are in «Delicado» because other projects copy them: it gets errors, risks and objective, one reviewer each, in Opus 5.5, the model the kit pins for reviews. Shall I launch them?
