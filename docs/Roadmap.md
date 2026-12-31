[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ Roadmap**
---
---
# Roadmap: From Specification to a Running Railroad

The documents in this repository describe what Codeline is. This roadmap describes the order in which it gets built, what is taken from earlier work, and what is still undecided.

**Status:** draft for review. Milestones M0–M3 are built. M4, the current work, runs a railroad from the Functional Data Model; M5, beside it, is the Smart Appliance ecosystem below the seam. Four tasks lead to the first milestone (section 4); the current one is the Smart Appliance data model. Later work is listed but not sequenced.

---

## 1. Ground Rules

1. **Correct first, in balance.** A first version must be correct; it does not have to be fast, polished, or general. Build what the current milestone needs and no more. This is not a license for carelessness: code that is hard to read is hard to prove correct. After a first version works, review it — "now, how would we have built this properly?" — and carry the answer into the next version.
2. **Test the real thing, through the simulator.** The design already includes the means to test: simulated drivers, an injected clock, and a transport loopback. Functional scenarios written against those are cheap and exercise real behavior. Until the first end-to-end version (M3) exists, do not write unit tests or build CI for their own sake.
3. **Process follows progress.** Until M3, commit to `main` with clear messages. Branches, pull requests, a changelog, and CI come after M3.
4. **All new code lands here.** Earlier repositories are *donors*: `FieldUnit` (Arduino library), `FieldUnit-Subdivision`, `FieldUnit-Studio`, and the KiCad `Railroad` project. They may be evolved in spikes to prove an idea.
5. **These docs are the requirements.** Where a donor disagrees with a document here, this repository wins. Where a donor's documentation is deeper or more correct (glossary, ADRs, primers), harvest it and bring it here.
6. **One thin slice before any breadth.** Prove every layer on one control point before scaling to seven appliances, seven interlockings, or a full authoring tool.
7. **No tooling hell.** JSON files, JSON Schema, plain Python generators, a plain host build. Nothing that needs its own project to maintain. The one test framework is behave, chosen for functional tests (the owner, 2026-12-04).

---

## 2. Decisions Already Made

| Topic | Decision |
| :--- | :--- |
| **Project file** | One JSON file is the Layout Data Model, the chosen reference data, and derived data together. It is Studio's native project file. |
| **Source vs. cache** | Within that file, `given` and `relations` are the source. `derived` is a reproducible cache, rebuilt and validated as editing happens. Vital logic consumes `derived`. |
| **Authoring today** | KiCad schematics, read by the KiCad importer (`tools/layout_compiler`, harvested from Subdivision on 2026-12-06 and developed here). The importer is one producer of the project file among several future ones (JMRI, CATS, C/MRI import); Codeline code never depends on KiCad. |
| **Layout model status** | Schema v3.4 from Subdivision is the starting point. It came from play-testing real designs and has not had an outside design review. It is open to change. |
| **Runtime configuration** | A runtime loads the project file (or a slice of it) at startup. An embedded logic editor on the field unit is not a goal. |
| **Schema format** | JSON source, checked by JSON Schema, with generators written in plain Python. Not YAML. |
| **Panel runtime** | A standalone host process runs the C++ engine. The on-screen panel talks to it over MQTT. |
| **First milestone** | A simulated CP Corporal, end to end. |

---

## 3. The Shape of the Problem

Earlier code is misaligned with this design at two seams, and nowhere else of consequence:

```text
  Office (panel, model board, test runner)
  ══ Code Line Interface ══════════   ← seam 1: no specification yet
  Vital Field Logic                   ← exists, tested, runs on a host
  ══ Smart Appliance Interface ════   ← seam 2: specified here, not built
  Smart Appliances (cores + drivers)
```

- **The middle exists.** FieldUnit's interlocking engine, control table, signal aspect policies, and scenario tests run on a host with time passed in as a parameter.
- **Seam 2 is specified but unbuilt.** FieldUnit's driver layer has two competing paths and an unresolved redesign. The Smart Appliance Interface replaces it.
- **Seam 1 is built but unspecified.** FieldUnit has working code-line transports and codecs, but three MQTT topic schemes exist across the donors, and the token order (which *is* the wire schema) is copied by hand in three places.

### The Code Line Is a Reflection of the Panel

On a US&S machine, each panel column was one code-line transaction, and the slots available (switch, signal, maintainer call, one extra) fixed its content. A digital code line removes the slot limit but keeps the connection:

- **Controls are what the dispatcher controls in the field; a lever reflects one. Indications are those, plus the lamps** on the model board.
- A station's code chart is therefore *derived* from the project file, not written beside it.
- The content is a list of functions (an appliance and a word, such as switch `829` / normal). Tokens such as `829NWS` are how one encoding spells them. The 16-step US&S 506 limit belongs to one encoding, not to the contract.
- Indications are a superset of what the levers imply: the model board shows track occupancy and other lamps that have no lever.

---

## 4. Milestones

Each milestone ends in something that can be run and shown.

### The four tasks

Codeline and its Studio reach their first milestone through four tasks (owner, 2026-12-31). M4 and M5 below state the bars.

| Task | Its parts | State |
| :--- | :--- | :--- |
| 1. The layout data model | Created, and proven by representing a large railroad. | Reached: [the Coast](../tools/coast.design.json), stated and checked at levels 0 to 3. |
| 2. The Smart Appliance data model | Created, and proven by representing its four instantiations. **2A** Simulated appliances. **2B** Stand-alone appliances, such as Dave's Smart Signal Mast. **2C** Proxied appliances over distributed I/O: CMRInet, LocoNet, LCC, JMRI over MQTT. **2D** Local appliances over directly connected I/O: sensors and actuators on a processor's pins and I2C. | Partly done. It is done when the data model represents all four, each is proven on a worked case, and the logic above the Smart Appliance seam is the same for all of them. |
| 3. A data model editor | **3A** A simple proof of concept. **3B** The importer from KiCad and the earlier model. **3C** The importer from CATS, JMRI and C/MRI. **3D** The Studio application. | 3A is partly done ([Studio](Studio.md) 8). 3B is done, with SPCoast. 3C is a spike on `main`. |
| 4. A layout simulator | An office and its field units run from a design file. | Exists on `main` for the as-built chain. It reads nothing of the new data model. |

### M0 — Minimal Process

- A source layout for the first code, and one command that builds it and runs the functional scenarios on a host.
- Commit to `main` with clear messages.

**Shown by:** a fresh checkout builds and runs with that one command.

### M1 — Prove Each Seam Alone

Three pieces that do not depend on each other.

**M1a — TURNOUT vertical slice** *(seam 2)*
- `TickClock` / `ElapsedMillis`, `ITurnout`, `ITurnoutDriver`, `TurnoutCore`, `SimulatedTurnoutDriver`.
- `MqttTurnoutProxy` → in-memory mock broker → `MqttTurnoutAdapter`.
- One set of functional scenarios, run twice: direct, and through the MQTT loopback.
- **Schema seed:** `Cluster:MAINTENANCE` and `Cluster:TURNOUT` plus `Appliance:TURNOUT` written as JSON, with a Python generator that emits the C++ enums, appliance tables, and MQTT codec tables for this slice. Extend to the other clusters only after this works.

**Shown by:** the same scenarios passing on both paths, including faults injected from the simulated driver.

**M1b — Code Line Interface specification** *(seam 1)*
- A logical contract document in the same form as the cluster reference: control and indication functions, the atomic per-station transaction, positive control, what a rejected frame means.
- An MQTT binding document: one topic scheme, retention, token encoding.
- A chart deriver: given the project file, produce each station's ordered control and indication lists. Office, field, and test tools all read this output. Start from Subdivision's `tools/railroad/codeline.py`.

**Shown by:** the generated chart for CP Corporal matching the packets in the [Walkthrough](Walkthrough.md).

**M1c — Closed-loop spike on the engine**
- Codeline requires vital logic to trust only confirmed appliance state, and to substitute fail-safe values on `OFFLINE`, `FAULT`, or link loss. FieldUnit's engine drives outputs inside its own tick.
- Spike in the donor repo: put an asynchronous appliance boundary under the engine and run its existing scenario tests.

**Shown by:** a short written finding — adapt the engine, or rewrite the part below the control table.

### M2 — Simulated CP Corporal

- `SensorCore` and `MastCore` with simulated drivers, following the TURNOUT pattern. (`CONTROL` only if the electric lock at `827` is in the slice.)
- The vital engine, harvested per the M1c finding, bound to appliances through the Smart Appliance Interface.
- A host process that loads the project file, builds CP Corporal, and connects both interfaces to an MQTT broker.
- A scripted office that replays the Walkthrough move.

**Shown by:** a functional scenario that sends the Walkthrough's control packet and observes the same appliance traffic and indications, in the same order, including the cancel-with-time-locking case.

### M3 — On-Screen Panel and Model Board

- A panel for CP Corporal's columns and a model board for its track, generated from the project file. No hardcoded plant.
- It is an office on the Code Line Interface and nothing more: it holds no model of its own and computes no logic.
- A way to place and move a simulated train (shunt simulated sensors).

**Shown by:** a person lines the Walkthrough route with on-screen levers, presses CODE, and watches lamps and signals follow.

### M4 — The Data Model Runs a Railroad

M0 to M3 are built on `main`: the engine, the station file and the on-screen panel run all seven places of the SPCoast layout from its KiCad drawing. M4 does the same from an instance of the Functional Data Model ([DataModel](DataModel.md), [File Form](FileForm.md), [Parts](Parts.md)), on the branch of pull request 35 (owner, 2026-12-29).

**The scope** is everything above the Smart Appliance seam, and the binding of each appliance to something that answers. Everything below the seam is M5.

**The bar.** From a design file in the new form:

1. The ideas of M0 to M3 are carried at levels 3 and 4 of the model, with its Smart Appliances.
2. An office and its field units run as a simulation, with the capability that `main` has for SPCoast. `main` is the measure of capability, and no record of it is reproduced.

**Done** when the CATS, JMRI and C/MRI definition of Seth's layout is converted into a design file, levels 0 to 4, and the office of that file operates his layout. His C/MRI nodes are inputs and outputs: the office and the logic of the field units run on a host and reach the nodes through a C/MRI transport below the appliances.

**The sources.**

| Source | Its part |
| :--- | :--- |
| The SPCoast KiCad drawing | The proof of concept: it shows what a real layout needs. `tools/spcoast.design.json` is that drawing converted once into the new form, kept as a reference. Its stated part is the fixture of the scenario cases about things that the example does not have yet. |
| The Caltrans schematics of the Coast line | The check against the prototype. |
| `docs/examples/corporal.design.json` | The example of the documents: [File Form](FileForm.md) 2.3 prints it, and the scenarios of the deriver pin it. Each level was worked out in it first. It is parked since 2026-12-30: it stays as it is, and the work goes on in the Coast (owner, 2026-12-30). |
| `tools/coast.design.json` | The design: the Southern Pacific's Coast line of 1992 as a layout could model it, from San Jose to Castroville. The places of the example are part of it since 2026-12-30, at levels 0 to 3. |

**The levels.**

| Level | The example | The Coast |
| :--- | :--- | :--- |
| 0 and 1: the givens, the timetable, the main track and its bands | Stated and checked | Stated and checked |
| 2: detection, signals, masts and speed bands | Stated and checked | Stated and checked from Delmas to Castroville, by the patterns of [Studio](Studio.md) 7. Shark, Alameda, Bird and the ladder of Gilroy Caltrain Yard are at level 1: each switch there has the default OS section ([`Object:SWITCH`](DataModelObjects.md#2-objectswitch)). The speed bands begin at Corporal. |
| 3 and 4: offices, field units, processors, elements and devices | Level 3 stated. Level 4 stated at Corporal and Sargent, with wiring that is made up: the example of [File Form](FileForm.md) 3.20 to 3.25 | Level 3 stated: the office `SouthCTC` and a field unit for each of its 18 interlockings. No level 4 |

**Wiring stays in its own part.** Levels 0 to 2 state the railroad and name nothing of level 4. A change of board, chip or pin changes no route, signal or name. A design is complete at level 3 (owner, 2026-12-30): every switch, mast, track circuit, lever and lamp is an appliance by derivation, and one that states nothing below it is simulated. The simulation of M4 runs from levels 0 to 3. Level 4 states what stands behind an appliance, and code made from it is M5. A missing statement of level 4 is no finding.

**What the SPCoast drawing holds.** The example carries each of these before the milestone is done, except where the list says otherwise (owner, 2026-12-29). This list is the measure of what the drawing must not lose.

| In the drawing | [File Form](FileForm.md) | In the example |
| :--- | :--- | :--- |
| A switch that the dispatcher releases to the crew, with its derail | 3.8, 3.9 | Yes |
| A spring switch at the end of double track, and crew switches | 3.8 | Yes |
| Directional double track, and a route against the current of traffic | 3.4 | Yes |
| Dwarf masts, permissive masts and an optical detector | 3.13, 3.15 | Yes |
| The lamps of the office's model board | 3.18 | Yes |
| The code line's encoding and its transport | 3.20, 3.21 | Stated; nothing runs from it |
| A crossover: two switches on one lever | 3.8 | Yes, at level 1: `905` with `905A` and `951` with `951A`, both at Aromas. Stated through level 3: detection, signals, masts and a field unit for each place. |
| A train order signal | 3.26 | Outside the Coast of 1992. It gets a small example of its own under timetable and train orders. |
| A maintainer call and an instrument house | 3.16, 3.17 | Yes: call `1MC` at house `Loader` of Corporal |
| Lamps and controls on the fascia, beside the track | 3.19, 3.22 | Yes: a lever with its lamps for each of switches 1 and 3 at the Beet Loader, which drive their motors |
| A yard ladder with one signal and a mast for each track | 3.14, 3.27 | Set aside for now |
| An entrance-exit selector over two ladders (Watsonville) | 3.27 | Set aside for now |
| Hidden staging: a reversing loop, and detection on every track | 3.13 | Set aside for now |
| A junction with a branch, and a wye | 3.12 | Yes: the wye to the Santa Cruz Branch at Watsonville Junction, switches `973`, `975` and `977`, and the Monterey Branch at Castroville, switch `1083`. Each branch is an edge off the layout. A second subdivision is not stated. |

**The seam.** A consumer reads the layout file, its stated part and its derived part, together with the Parts library. The expander prints every appliance of a place in full by the rules the documents state, and adds no fact of its own: it is a convenience. Every fact the expander has to take from somewhere else is a gap in the data model. Until those rules are a text that a tool can run ([issue 68](https://github.com/plocher/Codeline/issues/68)), a tool reads the expander's printed output, the station host included, so that the rules have one implementation.

**Shown by:** `make check` passes, the launcher runs the example and then the Coast from their design files, and [the Walkthrough](Walkthrough.md) replays on the wire.

### M5 — The Smart Appliance Ecosystem *(beside M4)*

Everything below the Smart Appliance seam: appliance cores and drivers on microcontrollers, and the generators and libraries that make firmware from level 4 of a design file. The design of the Smart Appliances decides the architecture of those generators.

- The firmware of the SPCoast CTC machine (the cpNode-Xiao sketch), made from the data model.
- The firmware of a field unit, made from the data model.
- The rules and equations as text that a tool runs ([issue 68](https://github.com/plocher/Codeline/issues/68)).

It is proven on the hardware of SPCoast. Its bar is written when the Smart Appliance design is settled.

### After M3 *(not yet sequenced)*

- A review of the M0–M3 code: what to keep, and what to rebuild properly.
- Release hygiene: feature branches and pull requests, `docs/CHANGELOG.md`, CI (link check, host build, functional scenarios).
- The remaining appliances and clusters; the full schema.
- The rest of the subdivision; APB between control points; NX / yard-entry authority (Watsonville `840` and yard selectors).
- Python reference simulators and the MicroPython binding.
- Direct hardware drivers (`cpNode-IOX`, `PCA9685`) and the physical CTC machine.
- Proxy drivers (C/MRI, LocoNet, LCC) and shared-socket node-level LWT owner (`{channel}/node/{node-id}/state` + `maintenance.node`, built when the first group-hosted appliance—quad Tortoise or C/MRI proxy—arrives).
- Studio authoring: editing `given` and `relations`, with `derived` rebuilt live.

---

## 5. Harvest Map

| Donor | Take | Leave |
| :--- | :--- | :--- |
| **FieldUnit** `src/` | `InterlockingPlant`, `ControlTable`, appliance logic, scenario tests; `AarTextCodec` grammar; `ControlTransaction` / `IndicationVector`; `cTcMachine`'s panel-hardware split *(rulebook-to-head translation from `SignalAspectPolicy` moves below the seam into `MastCore`; the engine emits `SignalIndication` only)* | Both driver paths; `MqttCodeLine` and its topics; declaration-order wire schemas; fixed `MAX_*` arrays; the `millis()` fallback |
| **FieldUnit** `docs/` | `GLOSSARY.md`, the AAR primer, accepted ADRs | — |
| **FieldUnit-Subdivision** | Schema v3.4 and reference tables; `spcoast.layout.json` as a fixture; `codeline.py`; the plant host's switch-motor model and self-test pattern | The symbol lint and manual (`tools/contract`); the older per-plant JSON formats and their proof-of-concept compilers; empty `runtime/*` placeholders. (The KiCad importer was left at first and harvested on 2026-12-06, below.) |
| **FieldUnit-Studio** | Ideas: route synthesis (conflicts, aspect ceiling), the corridor matrix, console behavior rules, lever and jewel artwork | The code |
| **KiCad `Railroad`** | Symbol libraries as the record of what appliances and bindings exist in practice | — |

### Harvested: the Layout Model Derivation (2026-12-04)

The owner, 2026-12-04: "We're ready to harvest this stuff". Taken from FieldUnit-Subdivision at commit `13aac9e`
(branch `feat/kicad-encoders`, PR 163, schema 3.6.0), not from its `main`. **Codeline's copy is now the one that is
developed**; the donor's copy is not to be changed for Codeline's sake. The package names and import paths are kept
(`tools.layout_model`, `tools.railroad`) so that a later comparison with the donor is a small diff.

| Codeline | From the donor | What it is |
| :--- | :--- | :--- |
| `tools/layout_model/` | `tools/layout_model/` | The file's reader and canonical writer, and the reference derivation `derive.py`: a pure function from `given` and `relations` to every `derived` map and the diagnostics. `grammar.py`, `reference.py`, `reference_data.py`, `expression.py`, `report.py` beside it. |
| `tools/railroad/` | `tools/railroad/` | Domain libraries over a derived file: `codeline.py`, `routes.py`, `ladders.py`. |
| `tools/derive_layout.py` | (new; the donor has only the KiCad importer's command line) | `IN -o OUT`: derive a file, check it against its schema, print the diagnostics, exit 1 on an error. |
| `schema/layout-model/v0.0.1.json` | `schemas/layout-model/` (at 3.6.0) | The schema. Codeline is its only user, so today it is `v0.0.1` (owner, 2026-12-06): not compatible with the donors' schemas, and no migration notes. A redesign of the model is chartered in [issue 33](https://github.com/plocher/Codeline/issues/33). What Codeline changed since the harvest: a mast's signal is a name ([issue 11](https://github.com/plocher/Codeline/issues/11)), a gang follower states its leader ([issue 13](https://github.com/plocher/Codeline/issues/13)), and an interlocking's `derived.functions` ([issue 14](https://github.com/plocher/Codeline/issues/14)). |
| `schema/layout-model/reference/` | same | The reference data tables and their schemas. |
| `schema/layout-model/rules/` | same | `diagnostics.json` (the rule checks' registry) and `features/`: the model rules as 22 behave features, 258 scenarios that run (8 more are `@pending`). |
| `tests/layout_model/` | `tests/` | The donor's unittest tests that need no KiCad: `test_derive`, `test_routes`, `test_layout_model_file`, `test_reference_data`, `test_reference_capacity`, `test_expression`, and the model halves of `test_rule_features` and `test_diagnostic_registries` (with `raised_codes.py`). |
| `tests/layout_model/fixtures/spcoast.layout.json` | `schemas/layout-model/examples/spcoast.layout.json` | A frozen fixture, built from the Railroad drawing at the commit `spcoast.corpus.json` beside it names. It is **not** Codeline's layout file; that is `tools/spcoast.layout.json`, built from the live drawing. |

Left behind at this harvest: the KiCad importer (`tools/layout_compiler`, `tools/kicad_services`, `tools/contract`), its
features, registry and tests (the importer came on 2026-12-06, next section); the schemas before 3.6.0; the examples' builder `make_spcoast_layout.py`; the ADRs; everything about
FieldUnit's `layoutgen`. Nothing harvested imports the importer: the cut is at `derive.derive(model)`, which the
importer calls with the facts it read.

The model rules come as behave features and run as they are from `make check`; behave is a dev dependency in
`pyproject.toml` (the owner, 2026-12-04: "behave is the right choice for functional tests in Codeline").
`tests/layout_model/` is unittest. The owner's rule for the two forms (2026-12-04): a unit test validates an
implementation detail, never functional behaviour; a behave feature states functional behaviour and the public,
committed API that exposes it, never an implementation detail. The harvested tests have not been sorted by that
rule: some of them state behaviour that a feature also states, or should.

Changed in Codeline since the harvest (each with its feature; the donor has none of them):

- Style `lock` is `locked power` (the owner, 2026-12-04: on a layout a locked switch always has a motor, worked from
  a fascia lever that the field unit locks out). The donor reads the prototype's electric lock on a hand-throw
  switch. A locked switch is therefore powered, and an automatic mast over one is `mast.powered` at warning.
- Home signals protect a switch the dispatcher controls or releases (the owner, 2026-12-04: "switches protected by
  signals ARE controlled points"): every way a train can reach a `controlled`, `dual` or `locked` switch passes a
  CONTROLLED mast first. A way in from an end of track with no signal is `switch.home` at missing; an automatic mast
  that is the last signal before the switch is `mast.powered` at warning, however far it stands. An `uncontrolled`
  switch, by hand or with a motor the crew alone works, may lie between control points under automatic masts. The
  rule asks who has authority, not whether there is a motor, and reads track and signals, not sheets.
- The donor's rule that a dispatcher's switch may not stand on a wire joining two sheets is gone. "Block track" there
  meant only that wire, a fact of the drawing: on one sheet the rule saw nothing. The word still stands in some
  harvested comments.
- A switch may state `Authorization` and `Operation` (FieldUnit-Subdivision issue 162, approved). `grammar.py` reads
  them when either is stated and the Style word otherwise; each Style word derives as one kind (`STYLE_KINDS`), and the
  fixture restated that way derives byte for byte the same. A pair that is no switch is `switch.kind` at error.
- `derived.osCircuit` only where a switch states its OS circuit in `given.TC` (FieldUnit-Subdivision issue 165, the
  owner: the derail's form is the right one). A switch that states none lies in its covering circuit in the derail's
  form, `derived.track` (the piece) and `derived.circuits.track` (its circuit). Every switch in the fixture and in
  `tools/spcoast.layout.json` states a TC, so neither changes. `tools/station_file.py` writes `os=` from
  `derived.osCircuit`, else from `derived.circuits.track` (a derail lies in its switch's OS circuit); the engine
  treats both alike, and the difference for a switch of its own is not built (plocher/Codeline issue 7).

The donor's code needs Python 3.12 or later (an f-string with nested quotes in `derive.py`) and is tested there on
3.14, so `pyproject.toml` now requires 3.14 and `.python-version` pins it, as the donor's does.

### Harvested: the KiCad Importer (2026-12-06)

Leaving the importer in the donor blocked work: its bugs could not be fixed, because nobody develops in a donor. The
owner: importer bugs met while importing into Codeline are Codeline's. It was taken from FieldUnit-Subdivision at the
same commit as the derivation, `13aac9e` (branch `feat/kicad-encoders`, PR 163), not from its `main` (`7de2390`): the
branch is what wrote `tools/spcoast.layout.json` and what the drawing sessions ran, it reads encoders and a PCA9685's
board, and the derivation it was written against is the one Codeline already holds. **Codeline's copy is now the one
that is developed.**

| Codeline | From the donor | What it is |
| :--- | :--- | :--- |
| `tools/layout_compiler/` | `tools/layout_compiler/` | The importer: `source` (symbols with fields, nets with pin names), `seams` (every relation by its wire), `trackplan`, `geometry`, `emit`. It writes `given` and `relations` and calls `tools/layout_model/derive.py` for `derived`: no second copy of the derivation. `diagnostics.json` is the registry of its own import diagnostics. |
| `tools/kicad_services/` | `tools/kicad_services/` | The readers below it: the kicad-cli netlist export, sheets, symbol libraries, KiCad's library tables, a drawing pinned at a commit, the netlist snapshot check. They need `jbom` and `sexpdata` (`pyproject.toml`; `uv.lock` holds jBOM at the donor's 7.10.2). |
| `tools/import_kicad.py` | `tools/compile_layout.py` | `PROJECT.kicad_sch -o OUT`: the donor's command line, unchanged but for its name and import paths. |
| `tools/layout_compiler/features/` | same, and `tests/test_trackplan.py`, `tests/test_layout_compiler.py`, the SPCoast gates of `tests/test_geometry.py` | The importer's functional behaviour as behave features: 47 features, 177 scenarios. |
| `tests/layout_compiler/` | `tests/test_geometry.py` (its in-memory rules), `test_snapshot.py`, `test_symbol_units.py` (the readers' half), the importer's halves of `test_diagnostic_registries.py`, `test_rule_features.py` and `raised_codes.py` | Unit tests of implementation details, 33 tests. |

Changed in the copy, and nothing else:

- The packages import each other as `tools.kicad_services` and `tools.layout_compiler`, with the repository root on
  `sys.path`. The donor put `tools/` on the path too and imported `kicad_services` flat.
- `emit.SCHEMA` is `layout_model.SCHEMA_ID`, so the file says Codeline's schema (`v0.0.1`). The donor's importer wrote 3.6.0
  ([FieldUnit-Subdivision 168](https://github.com/plocher/FieldUnit-Subdivision/issues/168)), which Codeline's schema
  gate refuses, so its file had to be stamped by hand.

**No change of behaviour, shown twice.** The live SPCoast drawing (`~/Dropbox/KiCad/Railroad`, with the owner's
uncommitted edits of that day) imported by `tools/import_kicad.py` and by the donor's `tools/compile_layout.py` at
`13aac9e` gives the same file but for the one line `"schema"`, and the same diagnostics (7 info, 8 missing). The
drawing at the pinned commit `9905c8e` imports byte for byte as `tests/layout_model/fixtures/spcoast.layout.json`,
which `make check` now proves on every run (`features/corpus/spcoast.feature`).

**The tests, sorted by the owner's rule.** The donor kept the importer's rules in two forms that overlapped. Here a
scenario is a behave feature and `tests/` holds only implementation details:

- The donor's 86 import scenarios run as they are.
- Its unittest scenarios of a drawing in memory (`test_trackplan.py`, 48 tests; `test_layout_compiler.py`, 24) are
  now 85 scenarios in 28 new feature files, with the same drawings and the same expectations, stated on the file
  the importer writes and on its diagnostics. Steps for that were added at the end of `steps/import_steps.py` (the
  file's value at a path, the diagnostics as a table, a drawing with no scaffolding) and in three small step files.
  Some of them state again, more exactly, what one of the donor's 86 scenarios states; they were not merged.
- Its 45 SPCoast gates are one feature of six scenarios: the corpus imports as the frozen fixture, which states
  every fact those gates read one by one; then what is reported, that nothing but geometry comes from a coordinate,
  that a sheet moved on the page changes nothing, that every pin lands where KiCad puts it, and the PCA9685 check.
- Left out of the conversion: `reference.track` on a switch named for another interlocking (a rule check of the
  derivation, and Codeline's no longer reports it there); the message text of `lever.faces`; that the schema refuses
  any other empty field (a fact of the schema, not of the importer); the canonical round trip of a small model
  (`tests/layout_model` has it).

Left behind: `tools/contract` (the symbol lint, the symbols manual, the netlist diff) with its tests, which the
importer does not import; `tools/kicad_library_overview.py`; the proof-of-concept compilers (`plant_graph`,
`controller_graph`, `link`, `legacy_import`) and the examples' builder. The harvested comments and feature texts
still cite the donor's ADRs and issue numbers (`#159`, `#160`): those are FieldUnit-Subdivision's.

Open after the harvest: the importer's registry names a scenario for only some of its codes (twelve more now have
one that could be tagged); two step files each have a step for a field drawn empty; and the importer issues in
FieldUnit-Subdivision are about code Codeline now holds, and have not been transferred.

### What the First Studio Taught

- Geometry and topology were stored as one thing, and the canvas paid for it in special cases.
- The model was kept twice, in two languages, with logic on both sides.
- The console was polished before data drove it.
- Scope covered four workspaces before the vocabulary was stable.

M3 is shaped to avoid each of these.

---

## 6. Open Questions

This is the one list of open items that are not yet GitHub issues. An item stays here only until the problem can be stated well enough for an issue; then the issue holds it and the item goes. Issues: [`plocher/Codeline`](https://github.com/plocher/Codeline/issues), which takes the KiCad importer's since its harvest, and [`plocher/FieldUnit-Subdivision`](https://github.com/plocher/FieldUnit-Subdivision/issues) for the drawings and for the importer issues filed before the harvest.

1. **Stale `derived` data.** How does a consumer know the cache matches the source — a deriver version stamp, a content hash, or both? Runtimes should refuse a stale file.
2. **Where derivation lives.** It is Python in Subdivision today. Studio needs it on every edit. Port, embed, or call out?
3. **Layout model review.** An outside design review of schema v3.4, limited at first to what M2 and M3 read.
4. **Engine reuse.** Answered by M1c.
5. **Panel technology.** Simplest candidate: a static web page speaking MQTT over WebSockets to the broker. To be confirmed at M3.
6. **Meaning of `provenance`.** It pins a KiCad commit today. What does it record once Studio is the editor?
7. **Code line topic scheme.** Three exist in the donors; M1b picks one.
8. **Switch reliability.** The field unit repeats a command up to three times for points that are not at the demand, and each time the points arrive the count starts again. A switch that needs one or two repeats to seat, half the time, therefore never gives up and is never reported, and it **is** a maintenance problem. Not built, by the owner's decision (2026-12-04), and not to be lost: count repeats per switch over time and surface a switch that stutters to the maintainer. The same pattern holds for any appliance that succeeds only on a retry.
9. **Not built in the engine:** the crew's part of a `dual` switch; the `spring` and `automatic` cycles (driven as `power`); reachable routes as such, which are a set between two endpoints ([Data Model](DataModel.md#paths-and-routes) 3.4).
10. **Real drivers.** The crew's lever and the other non-turnout appliances have only simulated drivers.
11. **A node or an expander that goes offline.** A C/MRI node, an I2C expander, or any bank of generated Smart Appliances, that stops answering takes every appliance on it: nothing there works or can be controlled, and the layout is broken. Each object reading its restrictive state by itself does not express that. It needs a statement at a higher level, and it is a maintainer's alert that a robust system can give: one "node 17 (Watsonville) is offline" is an actionable root cause, where a dozen appliance failures are not. Not designed (owner, 2026-12-09: to be surfaced so that thought goes into it). Related: [Codeline 1](https://github.com/plocher/Codeline/issues/1), the broker outage. See [Data Model](DataModel.md) 3.6.
12. **Dark track.** On unsignalled, undetected track, every part of the field unit's logic that depends on a track circuit or on turnout feedback must degrade gracefully. Which requirement gives way to what is not stated ([Objects](DataModelObjects.md) 9).
13. **The layout file's form.** Not fixed: how a derived route gets its name ([The Layout File](FileForm.md#64-the-derived-part) 6.4), and the form of the rest of the derived part, which has to hold everything that a reader would otherwise work out. What the form does not hold yet is item 16.
14. **How a view lays out a track plan.** A view draws the plan from the schematic alone, and the same design always gives the same picture. The lanes, and which track moves when two want one, are stated ([Data Model](DataModel.md#the-lane-of-a-track) 3.4). Not stated: which of two things is drawn further left when nothing in the design orders them, how the second track of a crossing is drawn, which way a leg goes when its switch has no hand, how track is drawn that turns a train around, such as a wye or a balloon, where track goes that is joined to nothing yet, such as a complex that was cut out and not joined again, and how far a plan may be condensed.
15. **Patterns: several copies that stay alike on purpose.** The seven staging tracks of Watsonville have one arrangement. A designer who adds two blocks to one may want them in all seven, or in some, or only there. That is the designer's intent, in a new design and in a change order alike. Not built, because copies that are independent are enough today. The form does not stand in the way: a place can be given a field that says what it was made from, the file still holds every copy in full, and a place without the field is independent, as now. To be decided when there is a need: how a thing in a copy is matched with the original where their names differ, as with the dwarf signals 840WA to 840WG.
16. **The panel, the fascia and the timetable in the layout file.** The form has an office, a field unit and a processor with its transports and its appliances, as a trial ([The Layout File](FileForm.md#318-office) 3.18 to 3.23). An office's levers, buttons and lamps follow from the interlockings that it works. These have no form yet: the column that each device of an office stands in; the colour of a lamp; the selectors of Watsonville's arrival and departure, which are part of entrance-exit working and are rotary encoders on I2C at the office's processor; an alarm that a contact at a field unit gives, such as the hot box detector at Sargent (`HBAK`, a contact on a pin of Sargent's processor); the crew's controls on the fascia of a field unit; and the scheduled trains of a timetable, which timetable and train order needs ([Background](Background.md) 5.2). See [Codeline 58](https://github.com/plocher/Codeline/issues/58).
17. **Parts.** The elements, devices, chips, boards and processor boards that a layout's electronics are built from are defined in [Parts](Parts.md), as a first draft. Not done: the parts as files, with a reader; their final names; the pins of each processor board; how a symbol of a KiCad library names its part and states the number of each pin; and the symbols that Studio draws from them. See [Codeline 57](https://github.com/plocher/Codeline/issues/57); the simulator playtest of the parts is [Codeline 59](https://github.com/plocher/Codeline/issues/59).
18. **What makes a place a control point.** The designer states it (`control point`, [The Layout File](FileForm.md#36-a-place) 3.6). The Coast design has no designer: it marks the places that the Caltrans sheet boxes, and the sheet is not consistent (Gilroy's box holds switch 769 and leaves out the siding and the yard; Carnadero has no box). The source for level 2 is the Southern Pacific's track chart of 1980 to 1982, with its notes, in FieldUnit-Subdivision under `docs/reference`. The glossary's rule is an absolute signal with the switches that it governs ([Data Model](DataModel.md) 2); whether the statement can be derived is explored once the design has signals.
19. **Over or under.** The file cannot say that Highway 101 passes over the track at Luchessa and at Corporal. A view draws every annotation under the track for now ([The Layout File](FileForm.md#35-an-annotation) 3.5).
20. **Speed limits along a line.** The bands, in the lists `passenger speed` and `freight speed` of a line, and the preference are written ([Data Model](DataModel.md#speed) 3.4). Not built: the deriver checks them and derives nothing from them, and the route's ceiling takes nothing from them. They are of level 2 ([Data Model](DataModel.md) 3.2), and neither design file holds any. Not held by the bands either: the limit of a siding, which the sheet writes beside the main track's (Tamien's siding 20 and no freight, Morgan Hill's 35).
21. **Names where control points stand close together.** The naming druther takes a switch's name from its milepost ([The Layout File](FileForm.md#31-layout-and-subdivision) 3.1). On the Coast design Delmas and Mack both have a 477, and Mack and Michael both a 481, as the sheet's mileposts give them; Gilroy Caltrain Yard's yard switches are numbered from 1. These come from reading the sheet mechanically, and a designer would name them (owner, 2026-12-21). Gilroy Caltrain Yard is a place of its own, and its designer may order its levers apart from the siding's.
22. **What a level is.** Written in the [Data Model](DataModel.md) 3.2 and 3.3. Set aside as probably too complex: a statement that hides a station, a control point or an interlocking and keeps its link to the prototype and its mileage. The file records no level: level 1 is the view of main track ([Data Model](DataModel.md) 3.3). To be refined at level 2: what the track work adds.
23. **The Coast design's guesses.** The owner accepts the mileposts of Highway 87 and the Guadalupe River, 48.0 and 48.1 in that order from San Jose, and the name Aromas for the crossover at milepost 90.64, which the sheet does not name (2026-12-31). The design has no Lonoke: the owner takes it for a location of the 1980s that became Gilroy Caltrain Yard in the 1990s (2026-12-30). The owner's (2026-12-30): Gilroy Caltrain Yard, the Caltrain yard, is a bit after 76.3, stated as 76.35; the station Gilroy is in that yard, with its platform at 77.46; and the siding Gilroy Interchange is at 77.46, one location that its two control points name. The eleven intermediate signals divide each of four stretches of single track evenly, and the owner accepts their mileposts (2026-12-30): 61.5, 63.2, 64.8 and 66.5; 72.4 and 74.6; 85.5 and 87.5; 100.1, 102.3 and 104.5. The masts and blocks are named by these mileposts. The two switches at the west end of CP Shark, which the sheet draws in grey with no name, are industry stubs with dispatcher's switches (owner, 2026-12-31): switch 1 off Main 1 to the upper side and switch 3 off Main 3 to the lower side, each at 10 mph, each to a stub of one section. San Jose's switches are numbered in each place, Shark, Alameda and Bird: a crossover is a leader and its follower on one lever, and the levers are 1, 3, 5 and on in the order of their columns (owner, 2026-12-30). At Shark the stubs have levers 1 and 3 and the crossovers 5 and 7. Gilroy Caltrain Yard's follow the same rule after switch 769: 1, 3, 5, 7, 9 and 11. Switch 7, at the east end of TK2, has its own lever: TK2 is a yard track between two switches (owner, 2026-12-31). The yard is a ladder of four tracks, TK1 to TK4, and each has a dwarf of signal 770 at its west end that lets a train leave: 770WB on TK4 to 770WE on TK1 (owner, 2026-12-30). The passenger stations are on Caltrain's track (owner, 2026-12-21); the platforms of Capitol and Blossom Hill stand on the upper side of Main 1, the upper track, as the Caltrans sheet places them: the sheet is the source (owner, 2026-12-31). The Southern Pacific owns the upper main track from San Jose to switch 599 at Coyote and the main track from switch 769 at Gilroy on, and Caltrain owns the lower main track from San Jose, the single track from Coyote to switch 769, and Gilroy Caltrain Yard. The file has no statement of who owns a track. The sheet numbers the upper main track Main 1 from San Jose to Coyote, where the two tracks have two owners and each runs both ways, and Main 2 from Luchessa to Corporal, which is the Southern Pacific's double track; the owner presumes that the numbers follow from that difference. The design states each main track with an ID, `T1` to `T9`, in its bands of `mains`. `Main 1` and `Main 2` are the names of two main tracks in each of the three stretches with more than one, and `Main 3` that of the third from Shark to Bird.
24. **Where a band of method ends, and signs.** A band of main tracks ends at a switch, an edge or a location, and a speed band at a switch, an edge, a mast or a sign ([`Object:BAND`](DataModelObjects.md#18-objectband), [`Object:SIGN`](DataModelObjects.md#41-objectsign)). A band of method can end at a location where nothing stands. The owner, 2026-12-21: "It is probably a good heuristic, maybe a rule, that these bands anchor at track appliances, preferably signal masts, and failing that, explicit signs (END DTC BLOCK, MILEPOST...). The reason is that crews need an identifiable landmark that makes the place of change unambiguous." And: "MP49 is the control signal for the crossover at CP Michael or maybe even the crossover." Open for a band of method: whether that is a heuristic that Studio offers or a rule; whether a bare milepost is then a finding; whether it can end at a sign. Open for signs: whether a block limit sign (END DTC BLOCK) and a milepost are kinds of sign; for which of several main tracks a sign stands; the fields of a sign, which are proposed. Not built: Studio's move of speed limits to masts and signs ([Studio](Studio.md) 7).
25. **Detection and the methods of operation.** The terms are written ([Data Model](DataModel.md#34-level-2-the-track-work) 3.4; [`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit); [`Object:BLOCK`](DataModelObjects.md#34-objectblock)). Open: whether only a block reads its track circuits, or routes and locking read them too; how a detector that is wired to two field units is stated, where each has a track circuit of its own and a track circuit is one detector; one OS section for a crossover, or one for each switch; whether a track circuit that covers several switches of a yard, or a block of automatic block signaling that runs through a switch, is an OS section; a tower under timetable and train order, with an interlocking and no detection; where two methods meet; what each method of operation needs at levels 2, 3 and 4; what optical detectors make where no current-sensing one stands between the same insulated joints, and whether a section that only an optical detector covers is dark.
26. **The form of the file, and what reads it.** The [Layout File](FileForm.md) is the catalog's objects in JSON ([Objects](DataModelObjects.md) 18 and 25 to 42). The two design files, `tools/coast.design.json` and `tools/spcoast.design.json`, the example file `docs/examples/corporal.design.json`, the deriver `tools/derive_model.py`, the expander `tools/expand_layout.py` and the viewer `web/viewer.html` are in this form. [Track Plan Method](TrackPlanMethod.md) describes how the viewer draws them.

    What the viewer does not do yet:
    - It does not check the fingerprint of the derived part (6.4), and shows the findings as the file has them.
    - It reads the stations and the bands of the first line only, draws no crossing, and draws a platform under its track whatever its `side`.

    What the deriver does not do yet:
    - It does not find a section that lacks the ID of its main track, such as a gap in the middle of the track. Such a section has no current of traffic. Nor does it find a section that carries the ID and lies outside the band, or on another line. It reads the ID on sections alone. Of one ID in two bands it checks neither that the bands meet nor that the track goes on from the one to the other. At this point it seems correct that the current of traffic is a fact of the track, so two bands that list one ID state one current for it, or none (owner, 2026-12-26), and a difference is a finding on each of the two. The sections with that ID then have no current, and no route onto them has `against`.
    - It reads no directions into a band whose main tracks state none, and gives no finding: double track whose directions were left out is not told from two main tracks that have none. Two tracks of one band can state the same current.
    - It compares a route with the current of traffic of the section that it leaves onto. Not determined, and written with no `against`: a route that ends where a switch, a derail, a crossing, an edge or a joint meets its last joint and no section does; and one onto a section that carries the IDs of two main tracks with opposite currents, or an ID for which two bands state different ones. It reads the first section of the track between; the sections further along, through the permissive blocks to the next absolute signal, are not compared, nor is a section inside the route.
    - It writes no `tail` where a mast stands at the beginning of dark track and faces it. Open: what a permissive or an absolute mast that faces dark track means.
    - It has no validation profiles: it runs every check that is enabled on every thing that the design states ([Data Model](DataModel.md#32-the-graph-has-four-levels) 3.2).
    - It writes indented JSON, not the lines and the order of the Layout File 6.1, and takes the fingerprint over each list as the file has it.
    - It does not derive the members of each gang or the limits of each interlocking (6.4). It writes `against` on a route that leaves against the current of traffic, which 6.4 does not have.
    - It does not make the findings of the wiring, which need [Parts](Parts.md) as data, nor these findings of [Data Model](DataModel.md) 4.3: a dark siding or crossover, a gap in the detection of main track under CTC, a track into an interlocking with no home signal, a crossing that no signal governs, a mast whose signal or grade plate does not agree with its kind, and a joint whose `method` contradicts the method beside it. Of the Layout File 5.3 it also leaves out the track circuits of one block at two field units, two code line encodings on the processor of one office, and a control served with no `in` on a processor that runs an office and a field unit. It takes a setting of an element, a device or a processor (`holdoff.dropout_ms`) as it stands, with any name and value.
    - It gives the path of an error of form, and not its line in the file (5.1).

    What the design files hold for the owner to correct or for level 2 to bring back. At this point it seems correct that "the go/nogo for this effort is the Coast line" (owner, 2026-12-26). The level 2 detail of the Coast will come from the SPCoast layout, and the stand-in, `tools/spcoast.design.json`, is kept until the Coast reproduces it and the differences are accepted. Its points help to understand the form:
    - `tools/coast.design.json` holds two speed bands, from Corporal east, which came with the example. The prototype's 34, sixteen for passenger trains and eighteen for freight trains, are in that file at commit 3dce197, with the 14 locations that only they referred to. The Coast can take them from there, now that masts stand at their limits.
    - Every track of `tools/coast.design.json` carries the tag `main track`, yard and station tracks included, because its data came from the main track of the prototype's track chart. At this point it seems correct that they stay as they are (owner, 2026-12-24). He expects such points to be "resolved as we add a level 2 set of things or can be left for Studio".
    - Band `M2` of `tools/coast.design.json` and band `M1` of `tools/spcoast.design.json` have one main track each, and more than one way leads over the track from limit to limit. None of these sections carries a main track's ID.
    - `T2`, `T3`, `T5` and `T6` of `tools/spcoast.design.json` are main track IDs that the conversion made. Bands `M2` and `M4` list them with their currents of traffic, and none of the four has a name.
    - At Watsonville Junction the edge toward Castroville is at the location of its place, 97.3, and switch 973 names the location MP 97.4. The track goes from the switch to the edge, the other way around.
    - Band `M4` of `tools/spcoast.design.json`, two main tracks with a current of traffic each way from switch 837 to switch 3 at Watsonville, is a product of the conversion. The earlier file stated a direction of running for two pieces of track there and no double track, and a direction is stated on a main track of a band.

    Three figures of the Layout File show the earlier form: [relations.svg](datamodel/relations.svg) has a block with `sections`, [corporal-file.svg](datamodel/corporal-file.svg) has no IDs for the sections and writes mileposts, and [locations.svg](datamodel/locations.svg) has a point given by a milepost.

    Open in the entries:
    - *IDs.* Whether an equation, an assignment and a DTC block have one, since each can be the item of a finding; whether the word of a tag is its ID; where the ID of a station of a code line is unique.
    - *Names.* Whether every kind of object has a template for its name; which attributes hold what a railroad's name encodes where no attribute does, such as the lever number in `829`; whether the preferences `switch names` and `signal names` are the layout's or Studio's, as they spell IDs: [`Object:LAYOUT`](DataModelObjects.md#25-objectlayout) lists both as preferences of the layout, and the Layout File keeps them and calls the question open. [Studio](Studio.md) 7 has the template `${signal}${direction}${heads}` for the name of a mast, and with `heads` a count it does not give `830WAB`.
    - *The signal mast.* `mast.rulebook` of [`Cluster:MAST`](clusters/README.Clusters.md#clustermast) has a default of its own, and the layout states a rulebook; [`Object:MAST`](DataModelObjects.md#40-objectmast) composes the clusters of its appliance, which gives the railroad's object `Cluster:MAINTENANCE`, `Cluster:APB`, `Cluster:GROUPS` and the state of the appliance, and [Data Model](DataModel.md) 2 separates the mast from `Appliance:SIGNALMAST`; no cluster holds `kind`, `signal`, `direction` or `heads`, nor the other fields that the designer states; which words `mast family` has for a colour position light and for a semaphore, since the documents use only `COLOR_LIGHT` and `POSITION_LIGHT`; whether the mast or the field unit evaluates H and D of an automatic block signal, since the appliance can compose `Cluster:APB`.
    - *A junction.* How a path goes on through the edge; which line contains the station of a junction and states whether passenger trains stop there and its platforms; how the first section of the branch is joined to the edge; what an edge says whose `leads to` is the subdivision of its own line; whether `leads to` can take the form of an object, as `{"subdivision": "Hollister"}`.
    - *The tag of a line and of a main track.* Whether they have a row in the table of tags or follow from the line and the band, as proposed; what a word says that is the ID of a line or of a main track and also a word of the designer's, `main track`, or the ID of the other; whether a derail or an edge can carry the tags of two lines; which track of a crossing is of which line, and whose main track the crossing is where it also carries `main track`; whether the tag of a line on an object that is no thing of track is a finding.
    - *The crew's lock lever.* Not written: the equations of [`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking) for a switch whose crew has none ([Codeline](Codeline.md#7-one-object-seen-from-the-office-the-code-line-and-the-field-unit) 7), among them what holds the dispatcher's lock off until the points are at normal. `tools/expand_layout.py` prints the lever for every `LOCKED` and `DUAL` switch, whether or not an element serves it. Not written either: the equation by which a crew keeps the switch until the dispatcher takes it back ([plocher/Codeline#60](https://github.com/plocher/Codeline/issues/60)).
    - *A tower in the check of assignments.* The deriver's check `station office` passes a place that states the operator `TOWER`. Not built: the operator that a place leaves out, which follows from the method. The panel of a tower is not written, and waits for the first tower of a design: whether it has a CODE button (without one, a signal lever left at clear is a stored demand), what its lamps show beyond an office's, and three cases of a tower inside CTC: its indications on the dispatcher's board, the dispatcher's check lever, and the cut-out for a closed tower.
    - *State and attributes.* They are the same thing ([Cluster Reference](clusters/README.Clusters.md)). Not checked: that every entry of a **STATE** table in the Cluster Reference is addressable as an attribute, and that the generated tables agree.
    - *Joints and track circuits in the file.* A detector on a crossing or at a joint that is not insulated has no place in the form, since only an insulated joint, a switch and a derail list track circuits, and `on` names a section. A joint is where an end of a section meets another end ([Data Model](DataModel.md) 3.4), and joint `J5` of Corporal stands between two switches with no section, since each of the track circuits `827T1` and `829T1` ends at it; whether a joint that the designer has not placed has an ID; whether a track circuit on plain track is stated at the section or at the track circuit, since a joint, a switch and a derail state their detectors and a section states nothing about detection.
    - *Layers and recipes.* Which layers there are; the fields of a layer; whether an object states one at most; whether an equation, a route or a check may read one; that the word "layer" has two senses in the documents, this one and that of the stages of a drawing and of authority ([Data Model](DataModel.md) 3.2 and 3.4, [Studio](Studio.md) 6); the fields of a recipe.
    - *Runs.* What a run is of which only a part carries the tag `main track`; whether a derail or a crossing on the way ends a run.
    - *Cut sections, held for the level 2 playtest.* What the item is of a finding on a siding that joints cut into several sections; which piece keeps the ID, the name and the length when a joint is put into a section, and where the name and the length of a siding, a house track or an industry track then stand. The figure [segment.svg](datamodel/segment.svg) draws the length on the middle section.
    The pictures `docs/images/01-subdivision-corridor.svg`, `docs/images/spcoast-full-corridor.svg` and `docs/images/spcoast-01-gcaltrain.svg` to `spcoast-07-watsonville.svg` are of the as-built chain, and still label Rule 251 as a method of operation.

    - *Tags.* The fields of a tag; whether a tag is limited to what an object belongs to or is counted among; what a word is that no row of the table defines and that is the ID of no line; the key of the table in the layout.
    - *Groups.* Which object contains the groups, and whether an object sits directly in one group at most.
    - *Bands.* What a band of method may begin and end at; whether a speed band can end at a bare location, since its limits are a switch, a mast, an edge or a speed sign (owner, 2026-12-23) and the limit of a band is a switch, an edge or a location of its line (owner, 2026-12-24); which main tracks a speed band lists where it runs past the end of a band of main tracks; whether a speed band states a limit for each track that it lists, and whether the track can be a section that is not main track, which are readings of the prototype's chart at Tamien; which of the two rows of that chart is for passenger trains and which for freight trains; the names in a main track's entry; whether two bands can give one main track two names, for which the deriver has no finding and the viewer uses the name of each band in its own stretch; and the form of a track's limit; whether a limit at another kind of thing is a finding or an error of form; whether two bands can name the same main tracks in two ways; what a band with an empty list of main tracks says beside track with no tag; and whether two main tracks of a band can have the same current of traffic, which the deriver accepts.
    - *Sidings and crossovers.* Whether the gang is what tells a crossover; how a siding and a crossover are read, now that the main tracks of a band are stated by ID.
    - *The default OS section.* What the default of a gang and of a crossover is: each switch has its own for now. A derail whose leader has the default OS section is settled for now: at this point it seems correct that it is a matter of level 2, where the insulated joints and the track circuits of the block say what is wanted (owner, 2026-12-26). Until they do, the derail has the finding `OS section`. How an element or a lamp names a default OS section, which has no record: today that is the finding `reference`.
    - *What the checks assume.* What a design tool gives new track under DTC, TWC and Yard Limits; an interlocking with no field unit, an office or a field unit with no processor, and a railroad with several families of mast are findings only in a design that states a field unit, a processor or a mast (owner, 2026-12-26). A mast in a design with no track circuit is a finding, `route detection`: at this point it seems correct that masts imply track circuits (owner, 2026-12-26). Open as well: the form of a validation profile.
    - *Findings.* What the ID of each check is, `OS section` among them; what the item is of a finding on an element, a device or a chip, which have no ID; the finding that two stations have one name ([Data Model](DataModel.md) 4.3) is about a name, and names need not be unique; what becomes of the ignores of a disabled check; whether Studio is what deletes an ignore whose finding does not arise, and a tool that only reads leaves it; whether the two lists are the layout's alone, and whether every check is enabled by default.
    - *Subdivisions.* Whether a subdivision states its `kind`, as proposed, and whether its words are a closed list.
    - The key of the preference for the unit of distance, which `Object:LAYOUT` lists and for which the Layout File has no key; which side of an equation a location is on; whether a derived attribute is a class of the catalog.
27. **The example file and the document's examples.** [The example file](examples/corporal.design.json) holds Corporal, the Beet Loader and Sargent since 2026-12-27, built in the Studio trial ([Studio](Studio.md) 8), and [File Form](FileForm.md) 2.3 prints its layout and places (`prototypes/fileform2/corporal.py`). Two things follow it: the picture of 2.3, which is Corporal alone; and the form of the text, since the Studio trial writes the file as the deriver does, indented, and the script writes the lines of File Form 6.1. Devices and wiring in the file are made up for completeness: the work is at levels 0 to 2 (owner, 2026-12-27). The example stays a file of its own while it proves levels 2 and up; when it has, its track becomes the first part of the Coast design's work at levels 2 and 3 (owner, 2026-12-27). Since 2026-12-30 its places are in the Coast design, 827 and 835 with them (`prototypes/fileform2/fold.py`), and the example is parked as the documents' example: "The user and design docs need dedicated examples, and should not depend on an evolving and complex layout that has other goals" (owner, 2026-12-30).
28. **A change that the office and the field must take together.** An office and a field unit run from one design. A change to what both hold needs every one of them to be built again together: a switch, a signal or a panel column that an office and a field unit share, the name of an appliance and what it maps to. A change to one of them alone does not. At this point it seems correct that the version of the design says which it was, as a semantic version does, and that a change of the first kind is a finding where it is made (owner, 2026-12-28). What the version is, where it is stated and what steps it are open. Nothing is built.
29. **The Gilroy siding at level 2.** The siding has two control points, a north and a south one, and each switch is its own: switch 777 with signal 778, and switch 781 with signal 782 (owner, 2026-12-28). Each has three masts: one with two heads at the common end (`778EAB`), a tall one with one head at the normal end (`778WA`) and a dwarf with one head at the reverse end (`778WB`). Signal 778 governs entering the main track and entering the siding eastward, and leaving the siding and leaving the main track westward; 782 does the same at the other end. The stand-in `tools/spcoast.design.json` has one signal 778 for both switches, which the deriver reports once the switches state distances ([Layout File](FileForm.md#314-signal) 3.14). The Coast design has the two control points since 2026-12-30, as the places Gilroy North and Gilroy South, each with its field unit and its CODE button; Gilroy Interchange is the siding's name and their location (owner, 2026-12-30). The interlocking Gilroy Caltrain Yard is switch 769 and the six switches of the Caltrain yard.
30. **What level 3 states of a plant and of the code line.** A design is complete at level 3 (M4), and three things are stated only at level 4. A field unit lists its interlockings, and a plant is everything that the field unit drives or reads: the switches and crew controls of a place with no interlocking, such as the Beet Loader, are in a plant only through the devices of a processor. The expander prints the processor in the line of each appliance (`built on`). The transport and the encoding of the code line are fields of a processor ([File Form](FileForm.md) 3.20, 3.21). `tools/coast.design.json` states no processor, so its Beet Loader is in no plant and its office has no stated way to its field units. The simulation of M4 needs the first and the third before any wiring exists. Open: what a field unit states of its plant beyond its interlockings; where the code line's transport is stated; whether an appliance's line names a processor at all. These are the first questions of the Smart Appliance design ([handoff of 2026-12-30](handoff/2026-12-30-coast-at-level-3.md)).

Now issues, listed here because Codeline waits for them:

- [FieldUnit-Subdivision 159](https://github.com/plocher/FieldUnit-Subdivision/issues/159): a PCA9685 states its board in `Kind` (`SERVO` | `PWM`). The layout file carries it and `tools/station_file.py` reads it; the check for the GPIO pair (`PIXEL` | `DIGITAL`) is not built.
- [FieldUnit-Subdivision 160](https://github.com/plocher/FieldUnit-Subdivision/issues/160): encoders are imported (schema 3.6.0, PR 163, not merged), and the layout file has them. Nothing in Codeline reads them yet: a mast's heads are not bound to pins ([Codeline 6](https://github.com/plocher/Codeline/issues/6), its last step).
- [FieldUnit-Subdivision 162](https://github.com/plocher/FieldUnit-Subdivision/issues/162): the switch taxonomy in the drawings (`Authorization`, `Operation`). Until then the stopgap `switch.taxonomy` reads `Style`. The same dated edit of `plocher/Railroad` adds `Kind` for issue 159.
- [Codeline 1](https://github.com/plocher/Codeline/issues/1): a broker outage must have a deterministic and benign effect.
- [Codeline 2](https://github.com/plocher/Codeline/issues/2): a turnout restarts in its last commanded position (built; the open points are in the issue).
- [Codeline 3](https://github.com/plocher/Codeline/issues/3): Watsonville derives and runs: the field has every switch and both signals. Its lever machine cannot work the yard yet: the selector's twelve ladder switches and signal `840` have no lever, so the page lists them as unplaced and never asks for them (NX / yard-entry authority).
- [Codeline 4](https://github.com/plocher/Codeline/issues/4): a servo turnout's two positions are the factory defaults.
