# Handoff, 2026-12-26: the Coast, the choice of a front end, and the code behind the documents

For the session that takes this work over. Read `AGENTS.md` first, then milestone M4 in
`docs/Roadmap.md` section 4, then this note. It says where the work stands on 2026-12-26,
what was ruled since the note of 2026-12-19 and where each ruling is written, what was
discussed and is not decided, and what a next session can start on. It is a record and is
not kept up to date: the documents it names are the authority. The earlier notes still
hold for what they cover: `2026-12-17-levels-3-and-4.md` and `2026-12-19-m4.md`. The audit
`2026-12-26-audit-catalog-vs-owning-docs.md` lists where the catalog and the older
documents disagree.

Branch `claude/appliance-model-33ad9c`, pull request 35, head `80b20a6` when this note was
written. The gate passes. The tree is clean except the untracked `.claude/`.

## 1. Where things are

**What pull request 35 was for.** The owner, 2026-12-26: `main`'s chain is a dead end. Its
model and its dependency on KiCad met a complexity that grew without bound, and it missed
what clusters and appliances were to provide. The pull request has two goals: a
replacement model on the appliance foundation, which is done on paper and partly in code,
and the toolchain moved to that model, which is not done.

**The redirection.** M4 began as a comparison of the new chain with the as-built chain on
the dismantled SPCoast layout. The work turned to writing a design from nothing: the
prototype's Coast line of 1992, `tools/coast.design.json`, at levels 0 and 1. The KiCad
drawings, the as-built importer, the `v0.0.1` model and the symbology are disposable.

| Thing | State |
| :--- | :--- |
| `tools/coast.design.json` | Levels 0 and 1. No routes: it has no mast. Every switch that the dispatcher works has the default OS section. Its findings are honest and stay. |
| `tools/spcoast.design.json` | The stand-in, converted once. Kept until the Coast reproduces what it holds and the differences are accepted (owner, 2026-12-26). The route comparison runs on it: 44 routes in both chains, 26 recorded differences. |
| `docs/examples/corporal.design.json` | CP Corporal in the present form, with routes. |
| `tools/derive_model.py` | Current with the documents for levels 0 to 2 as far as its header says. One file, grown by accretion. |
| `tools/expand_layout.py` | Prints every appliance. Behind in places: Roadmap section 6, item 26. |
| `web/viewer.html` | Read only: timetable, track plan, machine. Gaps in issue 72. |
| `src/codeline/model/` | Behind the catalog (section 4 below). CP Corporal is built from it by hand in `testing/CorporalModel.h`. |
| The as-built chain | Still runs on this branch: the gate builds and passes it, and the launcher operates the layout from it. |
| M4's ten capabilities | One compared (routes). None moved to the new chain. |

**Nothing in the new chain runs a railroad.** The model's objects are not built from a
design file, and it has no code line, no office and no simulator of its own.

## 2. What was ruled since 2026-12-19, and where it is written

Each is written as provisional ("At this point it seems correct that ...") with its date.

| Ruling | Where |
| :--- | :--- |
| A band of main tracks has no kind. Each track of its list has an ID, a name and an optional current of traffic (`left`, `right`). A track with a current is Rule 251; one with none has no assigned direction, and what signals it is what stands on it. | Data Model 3.3; `Object:BAND`; File Form 3.4; Background 5.2 |
| The methods of operation are authorizations only: TT&TO, DTC, TWC, CTC, Yard Limits. Block signals and a current of traffic give no authority. APB needs a source of authority. | Data Model 3.3; Background 5.2 |
| A mast governs every way over every switch, whatever its authorization and operation. While a locked switch is released, the masts at its common and normal ends are at stop, and the crew passes on the dispatcher's authority given to that crew alone. | `Object:ROUTE`, `Object:INTERLOCKING` |
| A check runs because its thing is in the data. No level is computed. Validation profiles are the user's choice of checks and are not built. | Data Model 3.2; `Object:VALIDATION_CHECK` |
| The default OS section: a switch of `DISPATCHER`, `DUAL` or `LOCKED` that states no track circuits has one of its own, end to end of the switch, with the switch's ID and `T1` or the next free number. A derail has none of its own. | File Form 3.8; `Object:SWITCH` |
| `switch.authorization` and `switch.operation` are required and have no default. Nothing is presumed of a switch that lacks one. `DISPATCHER`, `DUAL`, `LOCKED` and every follower have a motor. | Codeline 4; File Form 3.8; `Cluster:SWITCH` |
| The kinds of switch are owned by `docs/Codeline.md`, "Kinds of Switches". The catalog links there. | Codeline 4 and 7 |
| The office is the object, and a dispatcher is a person with no record. Only what the dispatcher controls has an office. | Data Model 3.3; `Object:OFFICE` |
| A tower is the levers and lamps of one interlocking at the interlocking, in the field. It is no office, and its place is assigned to none. Its panel is not written until the first tower of a design is built. | `Object:OFFICE`; File Form 3.6, 3.19; Roadmap 6, item 26 |
| An office that is lost: the field falls back to automatic block signals with no authority. | Codeline 1 |
| The crew's lock lever is optional. The crew keeps a switch until the dispatcher codes the lock, which takes effect with the points at normal and, where there is a lever, the crew's lever at lock. | Codeline 4 and 7; `Object:LOCK_CONTROL` |
| A restart moves no points. The field announces itself and then sends its indications. | Codeline 4; Code Line Interface 5.1 |
| A station's latest indication packet is always there to read; a binding keeps it. No CODE press asks for it. | Code Line Interface 5.3 |
| Gang membership is read from the stated relation, never from a name. | Codeline 4; `AGENTS.md` 5 |
| Only the block is reported and read by the signals. The track circuit is the device. A long block is built from cut sections, each with its track circuit. An OS section covers a switch to its fouling points. The word "section" alone is a length of track; the detected sense is always "cut section" or "OS section". | `Object:BLOCK`, `Object:TRACK_CIRCUIT`; Glossary |
| An appliance is simulated or physical. A physical one is stand-alone, a proxy on a remote I/O system, or local. | Smart Appliances 4 |
| State and attributes are the same thing. | Cluster Reference; Data Model 4.1 |
| Three checks wait for their thing: an interlocking's field unit, a processor, a mast family. | File Form 5.3; `tools/derive_model.py` |

## 3. Discussed on 2026-12-26 and not decided

The owner asked what the path is from here. This is the state of that discussion, in his
words where they are quoted. **None of it is ruled.**

**His diagnosis.** "We've learned a lot from the Coast effort, but lost the human in the
loop designer we had in KiCad and SPCoast." "Without a similar edit/compile/run cycle
going forward with Coast, we'll simply churn and flail." Much of the session's confusion
came from a lack of shared context: the symbology behind the KiCad drawings, the Smart
Appliances and Codeline objects, and the difference between the prototype being modeled
and the layout being designed. The Coast's JSON is opaque to him, and every edit went
through the session.

**The cost he is weighing.**

| Front end | Its terms |
| :--- | :--- |
| KiCad | Update the symbology, update the drawing, update the tooling. |
| Studio | Build a first Studio, its symbols, a layout authored in it, and new tooling. |

**The session's reading, not his.** Getting from a design file to running field units is
the same on both sides and cancels. The choice is the front end alone. The KiCad path
spends his hours, keeps the importer's inference of topology from geometry, which is where
`main` grew complex, and makes the drawing the source again. The Studio path spends
mostly a session's hours, and its one real unknown is the automatic layout, whose gaps
(issue 72) would block editing instead of only looking poor.

**The proposal on the table.** Build the first two steps of a small Studio over
`web/viewer.html` and have the owner try them on CP Corporal before choosing:

1. Inspect: click a thing and see its record, what it is joined to and its findings.
2. Edit fields from the allowed choices, save, run the deriver again, show the findings.
3. Later: place a thing from a palette of the predefined objects (a dispatcher's switch,
   a locked switch, a dual switch, a crew's switch, a mast, a joint).
4. Later: run a simulation from the file.

The view lays the plan out from the file, so an edit is an operation on the graph and
never a position. It needs a small local server beside the viewer, in plain Python.

**His suggestion for the first authored design.** CP Corporal with Sargent, and the beet
loader as a place of its own, "to give depth to the ABS and industry connections".

**Also raised and open.**
- Whether the code catch-up of section 4 runs first, beside the Studio trial, or after.
  His concern with every path: "we get further from the code updates that drove #35, and
  lose momentum".
- Pull request 35 is not merged until the new chain is a working toolchain: a known
  working system beside it has benefits that a merge now would lose (owner, 2026-12-26).
- Two sessions were started on 2026-12-26, on his word: the Studio trial and the code
  catch-up of section 8.
- Whether to start over and coalesce the documents. The session advised against a
  rewrite and for closing each object as code reaches it: entry, File Form section, code
  and scenario made to agree as one unit.

## 4. The code behind the documents

What a session can do with almost no rulings, because the rulings are written.

| Debt | Where it is recorded |
| :--- | :--- |
| `src/codeline/model/Switch.h` reads a switch with no authorization as `CREW` and one with no operation as `MANUAL`. | "Not built yet" in `Cluster:SWITCH` |
| The equations tie the crew's demand to `WL`, start a switch with no demand, ask a locked switch for normal at restart, and do not cover a switch whose crew has no lock lever. The crew keeping a switch until the dispatcher takes it back has no equation. | Issue 60; `Object:INTERLOCKING`; Roadmap 6, item 26 |
| One object for the track circuit and the block. | Issue 75 |
| The code's words for authorization: `controlled`, `dual`, `locked`, `uncontrolled`. | Issue 39 |
| The engine against the catalog. | Issue 44 |
| The expander prints a field lock lever for every `LOCKED` and `DUAL` switch whether or not an element serves it, and writes nothing for a tower. | Roadmap 6, item 26 |
| The deriver reads only a stated `operator`, not the one that follows from the method. | Roadmap 6, item 26 |
| `prototypes/playtest59/playtest.py` fails on the present example. `prototypes/fileform2/corporal.py` still names dispatcher fields. Both are outside the gate. | Here |
| Figures of the earlier form: `relations.svg`, `corporal-file.svg`, `locations.svg`, `segment.svg`, and the `docs/images` pictures that label Rule 251 as a method. | Roadmap 6, item 26 |

An earlier summary of this session named "issue 77" for names used as identifiers in
`src/` and the schema. Issue 77 is about `mast.heads`. Whether the debt of names as
identifiers has an issue is **not verified**; issues 13 and 61 are near it.

**Not to be started unasked:** issues 57, 58, 60, 62, 66, 67, 68.

## 5. The audit

`2026-12-26-audit-catalog-vs-owning-docs.md` compared 93 entries with the older owning
documents: 18 in conflict, 21 restated, 13 linked, 41 with no older owner.

- Settled since: the restart, the office that is lost, the released switch and the crew's
  lock, the gang read from names, the locked switch's motor, the kinds of appliance, state
  and attributes, and the tower.
- Nineteen restatements are now links (commit `d76552b`); fourteen stay, each for a reason
  given in that commit's review.
- **Still open:** about ten of its conflicts. Each needs the ruling behind it found first,
  and only those with none go to the owner.
- Not covered by the audit: `docs/Studio.md`, `docs/TrackPlanMethod.md`, File Form outside
  section 3.

## 6. Roadmap section 6, item 26

Two batches of its small points are done. What is left is mostly level 2 and Studio
material: IDs, names, the signal mast's clusters, a junction, tags, groups, layers and
recipes, runs, bands, sidings and crossovers, findings, subdivisions.

## 7. How the work is done

Everything in section 7 of `2026-12-19-m4.md` holds. Added since:

- **Keep the open questions in front.** End each message with one short numbered list of
  what waits on the owner. Items that rereading the documents can settle stay off it.
- **Questions first, then one batch.** Go through the pending questions with him, then
  edit, run the gate, commit and push once. A cycle of edit, gate and commit after each
  answer makes him wait minutes between questions.
- **Inline questions, never cards.** The recap box carries the recap alone.
- **Show a change in findings before committing** where a design file's results change.
- **Each document owns its domain.** Reread the owning document before proposing or
  writing; link, do not restate. This session wrote the four kinds of switch into the
  catalog when `docs/Codeline.md` already owned them.
- **A writer and a reviewer.** For a larger change of documents, a writer subagent works
  from a brief (files allowed and forbidden, never commit), and an independent reviewer
  on a cheaper model checks the diff against the owning documents. The review of the
  restatements found eight points, two of them in the owning document itself.
- **Commits without independent review say so** in their message.

**Mistakes this session made more than once.**

| Mistake | The correction |
| :--- | :--- |
| Saying "the Coast states no track circuit" as a fact about the design. | The level 1 plan implies them: every switch on it is powered, detected and reports its points. Ask what keeps the model from holding what the designer means. |
| Reading a prototype mechanism as the definition. | The layout's requirement is the definition; the prototype settles behaviour and is reference. |
| Inventing a word or an object that the documents already have. | Search first. |
| Treating "office" as any set of levers. | An office is remote and has a code line. A fascia panel and a tower are in the field. |
| Mixing unlock time and relock time on the crew's lock. | State who did what, in order. |
| Judging a document "less safe" before asking which is the older owner. | The older owning document may be the one to correct. |
| Trusting a compacted summary for an issue number. | Check the issue. |

## 8. A first step for a next session

Whichever the owner chooses. Each is self-contained:

- **The Studio trial:** steps 1 and 2 of section 3, over `web/viewer.html`, with a small
  local server that writes the file and runs `tools/derive_model.py`. It touches `web/`
  and `tools/`, nothing in `src/`. Done when the owner can open
  `docs/examples/corporal.design.json`, change a switch's authorization, and see the
  findings change.
- **The code catch-up:** the first row of section 4, then issue 39, with
  `testing/CorporalModel.h` and `scenarios/model_*.cpp` as the fixture. It touches `src/`
  and `scenarios/`, nothing in `web/`.

The two do not touch the same files.
