[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ Roadmap**
---
---
# Roadmap: From Specification to a Running Railroad

The documents in this repository describe what Codeline is. This roadmap describes the order in which it gets built, what is taken from earlier work, and what is still undecided.

**Status:** draft for review. Milestones M0–M3 are planned in detail; later work is listed but not sequenced.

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
| **Authoring today** | KiCad schematics, compiled by the Subdivision importer. The importer is one producer of the project file among several future ones (JMRI, CATS, C/MRI import); Codeline code never depends on KiCad. |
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
| **FieldUnit-Subdivision** | Schema v3.4 and reference tables; `spcoast.layout.json` as a fixture; `codeline.py`; the plant host's switch-motor model and self-test pattern | The KiCad importer chain (stays there as a tool); the older per-plant JSON formats; empty `runtime/*` placeholders |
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
| `schema/layout-model/v3.7.0.json`, `v3.7.0-migration.md` | `schemas/layout-model/` (at 3.6.0) | The schema. 3.7.0 is Codeline's own step ([issue 11](https://github.com/plocher/Codeline/issues/11)): a mast's signal is a name, and digits are required only under a lever machine. Only this version's schema is kept; `v3.6.0-migration.md` stays as the record of what 3.6.0 changed (encoders, a part device's identity). |
| `schema/layout-model/reference/` | same | The reference data tables and their schemas. |
| `schema/layout-model/rules/` | same | `diagnostics.json` (the rule checks' registry) and `features/`: the model rules as 22 behave features, 258 scenarios that run (8 more are `@pending`). |
| `tests/layout_model/` | `tests/` | The donor's unittest tests that need no KiCad: `test_derive`, `test_routes`, `test_layout_model_file`, `test_reference_data`, `test_reference_capacity`, `test_expression`, and the model halves of `test_rule_features` and `test_diagnostic_registries` (with `raised_codes.py`). |
| `tests/layout_model/fixtures/spcoast.layout.json` | `schemas/layout-model/examples/spcoast.layout.json` | A frozen fixture, built from the Railroad drawing at the commit `spcoast.corpus.json` beside it names. It is **not** Codeline's layout file; that is `tools/spcoast.layout.json`, built from the live drawing. |

Left behind: the KiCad importer (`tools/layout_compiler`, `tools/kicad_services`, `tools/contract`), its features,
registry and tests; the schemas before 3.6.0; the examples' builder `make_spcoast_layout.py`; the ADRs; everything about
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

### What the First Studio Taught

- Geometry and topology were stored as one thing, and the canvas paid for it in special cases.
- The model was kept twice, in two languages, with logic on both sides.
- The console was polished before data drove it.
- Scope covered four workspaces before the vocabulary was stable.

M3 is shaped to avoid each of these.

---

## 6. Open Questions

This is the one list of open items that are not yet GitHub issues. An item stays here only until the problem can be stated well enough for an issue; then the issue holds it and the item goes. Issues: [`plocher/Codeline`](https://github.com/plocher/Codeline/issues) and, for the importer and the drawings, [`plocher/FieldUnit-Subdivision`](https://github.com/plocher/FieldUnit-Subdivision/issues).

1. **Stale `derived` data.** How does a consumer know the cache matches the source — a deriver version stamp, a content hash, or both? Runtimes should refuse a stale file.
2. **Where derivation lives.** It is Python in Subdivision today. Studio needs it on every edit. Port, embed, or call out?
3. **Layout model review.** An outside design review of schema v3.4, limited at first to what M2 and M3 read.
4. **Engine reuse.** Answered by M1c.
5. **Panel technology.** Simplest candidate: a static web page speaking MQTT over WebSockets to the broker. To be confirmed at M3.
6. **Meaning of `provenance`.** It pins a KiCad commit today. What does it record once Studio is the editor?
7. **Code line topic scheme.** Three exist in the donors; M1b picks one.
8. **Switch reliability.** The field unit repeats a command up to three times for points that are not at the demand, and each time the points arrive the count starts again. A switch that needs one or two repeats to seat, half the time, therefore never gives up and is never reported, and it **is** a maintenance problem. Not built, by the owner's decision (2026-12-04), and not to be lost: count repeats per switch over time and surface a switch that stutters to the maintainer. The same pattern holds for any appliance that succeeds only on a retry.
9. **Not built in the engine:** the crew's part of a `dual` switch; the `spring` and `automatic` cycles (driven as `power`); reachable routes as such.
10. **Real drivers.** The crew's lever and the other non-turnout appliances have only simulated drivers.

Now issues, listed here because Codeline waits for them:

- [FieldUnit-Subdivision 159](https://github.com/plocher/FieldUnit-Subdivision/issues/159): a PCA9685 states its board in `Kind` (`SERVO` | `PWM`). The layout file carries it and `tools/station_file.py` reads it; the check for the GPIO pair (`PIXEL` | `DIGITAL`) is not built.
- [FieldUnit-Subdivision 160](https://github.com/plocher/FieldUnit-Subdivision/issues/160): encoders are imported (schema 3.6.0, PR 163, not merged), and the layout file has them. Nothing in Codeline reads them yet: a mast's heads are not bound to pins ([Codeline 6](https://github.com/plocher/Codeline/issues/6), its last step).
- [FieldUnit-Subdivision 162](https://github.com/plocher/FieldUnit-Subdivision/issues/162): the switch taxonomy in the drawings (`Authorization`, `Operation`). Until then the stopgap `switch.taxonomy` reads `Style`. The same dated edit of `plocher/Railroad` adds `Kind` for issue 159.
- [Codeline 1](https://github.com/plocher/Codeline/issues/1): a broker outage must have a deterministic and benign effect.
- [Codeline 2](https://github.com/plocher/Codeline/issues/2): a turnout restarts in its last commanded position (built; the open points are in the issue).
- [Codeline 3](https://github.com/plocher/Codeline/issues/3): Watsonville derives and runs: the field has every switch and both signals. Its lever machine cannot work the yard yet: the selector's twelve ladder switches and signal `840` have no lever, so the page lists them as unplaced and never asks for them (NX / yard-entry authority).
- [Codeline 4](https://github.com/plocher/Codeline/issues/4): a servo turnout's two positions are the factory defaults.
