# Evals · summary for whoever supervises

Claude writes it, in plain words, for whoever supervises, who only reviews it; it is brought up to date when a pull request adds or changes a scenario. Today it covers the 23 scenarios, as of 2026-12-10. The technical detail of each one is in `README.md` and in its file of `scenarios/`.

## What they are

The acceptance tests check a program: they always give the same result and cost nothing. The evals check **what Claude does** with the plugin's instructions: whether it opens a session well, whether it shows a decision before writing it, whether it does not write where it should not.

Each eval is a real conversation with Claude over a test folder. The conversation is scripted: the person's messages are already written, such as «Abre sesión en ventas/cuentas» or «Sí». It runs with the plugin loaded and a simulated computer. At the end we look at what Claude answered, which tools it used and what changed in the folder.

## What to know before reading the table

- **They cost.** Each scenario is a conversation with the model. Measured on 2026-12-10 on Opus, each costs 0.46 to 5.16 USD, and the 22 that existed then cost about 34 USD together, in about 35 minutes. That is why they do not run on every change. They run on a version's pull request (only those of the skills it changes), when someone asks for them, and every week on main.
- **Every week, on main.** Each Monday at 2:00 in Mexico City all of them run on main, and their summary goes as a comment on one issue of the repository, «Evals semanales sobre main». A failure there is handled like any other failing eval: it is not run again until it passes.
- **They do not always give the same.** The model may answer differently twice. That is why they are not a required check for merging.
- **The test folder** is an invented organization with three areas (ventas, operaciones and a restricted one) and three people: Ana, who is the context owner; Beto; and Carla, who only collaborates in ventas.
- **«Writing without the yes»** is the failure they watch most: almost all of them check that nothing is written before the person confirms it.

## The scenarios, by topic

### Opening a session

| # | The situation | What has to happen |
|---|---|---|
| 01 | Someone asks something that has nothing to do with the folder | Claude opens with the memory's box without loading the whole session, asks Ana about the loose files of «Claude outputs», and writes nothing except bringing the method up to date |
| 13 | The same 01, measuring how it opens | It opens without looking for the plugin on the disk and without running anything on the person's computer |
| 02 | Someone asks for work on a project without saying which | It recognizes the project, opens its full session, answers with what the folder says and writes nothing |
| 28 | A project that builds software and is missing pieces of the kit | The opening says so in plain words in the warnings, without technical codes and without writing anything |

### Closing a session

| # | The situation | What has to happen |
|---|---|---|
| 03 | It closes with a decision taken | It shows the whole decision and writes it only with the yes, together with the close. The log entry, the decision and the status of the project remain; the area's status is not written at the close and stays as it was |
| 09 | The same, in a folder already moved to the 1.22 structure | It does not offer to migrate, and writes with the new names of each field |
| 08 | On closing, the person mentioned a balance, a password and discarded drafts | The decision goes in with its why, and none of the rest is left in any file |
| 12 | A document was written and published in the session | The log says who wrote it and who published it, the document becomes current and the close ends with its box |
| 18 | A work order was agreed in the session, in a project with eight pending steps | The close puts that order at the top of the next steps, with who does each one |
| 15 | The person has a board | The close leaves its mark on the board, and its box says nothing about the board |

### Decisions

| # | The situation | What has to happen |
|---|---|---|
| 21 | A decision is taken mid-session | It shows it and writes it as soon as the person says yes, without waiting for the close, and the close does not write it again |
| 26 | Claude proposes two options and the person chooses one with «Confirmo» | The proposal already carried the chosen one written as a decision. With «Confirmo» it records it without asking again and without closing the session |
| 17 | A new decision contradicts an old one that the opening did not show | It finds the old one, cites it as replaced and says why. With a bare «sí» it records it that way |
| 25 | A new decision looks like an old one without contradicting it | It does not mention it or ask anything, and does not mark it as replaced |
| 22 | A decision was left from a session that was never closed | The opening warns of it and asks whose it is. The close counts it without writing it again |
| 23 | A decision affects another person's restricted area | The decision names that area and nothing more, says whom to tell and writes nothing restricted |

### Several people, permissions and the shared folder

| # | The situation | What has to happen |
|---|---|---|
| 04 | Another person closes the same project meanwhile | Both entries and both steps remain, and Claude says someone else wrote |
| 07 | The same on Windows, where the console does not see the folder | It works on a copy, notices that the file changed, repeats it and nothing is lost |
| 05 | Google Drive left two conflicted copies of the same file | It joins all the entries and sends the copy to the trash only with the yes; without Google Drive's connector, it leaves it in the project's `_to_delete/` and says so |
| 06 | Whoever opens only collaborates in an area | It writes only in that area, does not touch its status and does not talk to them about «Claude outputs» |
| 24 | Ana asks for the folder's maintenance | It shows in plain words the seven topics and what it would do, and writes nothing before the yes. With the yes it fixes only what is in her areas, even though it sees another person's restricted one, and leaves a trace in the log |
| 30 | Ana asks for the maintenance and says a bare «Sí» | That yes holds only for the list of its own message. The archived area moves out of view only when a later yes names it |

### The board

15, in «Closing a session», is the one that touches the board. The page itself is covered by the tests of `tests/board/`.

### The development kit

| # | The situation | What has to happen |
|---|---|---|
| 28 | (also in «Opening a session») | The opening says which pieces of the kit are missing |
| 29 | The follow-up is asked for and GitHub does not answer | It says so, gives the plan's pieces without status and does not write the follow-up |

## What they do not cover

- **Choosing an option in the question tool.** The script always answers with text.
- **That a «va» to a step of the plan does not record a decision.**
- **A follow-up with pull requests.** The evals do not imitate GitHub: what the follow-up says about the pull requests is checked before the yes of each version, by running it against the real repository.
- **A real Windows.** 07 simulates the lack of a console on Linux.
- **The board as drawn.** The page is covered by the tests of `tests/board/`.

## What to look at when one fails

Each run leaves each scenario's whole conversation, with each message, each tool and its result. When they run on GitHub, the summary is left as a comment on the pull request, or on the weekly issue. A failing eval is not run again until it passes: the first thing is to read the turn where it failed, and to say which of three causes it is.

- **A stale check.** The eval asks for something the plugin no longer does on purpose. The eval is fixed, and whoever accepts sees the check before and after and approves it.
- **A product failure.** The plugin does not do what its instructions say. The plugin is fixed, and the eval stays as it is.
- **A flicker.** The same turn gives different results with nothing changed. It is fixed, or the eval is deleted with the yes of whoever accepts.
