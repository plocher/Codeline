# AGENTS.md

Orientation for a coding agent that arrives cold. Read all of it; it is short.
Where this file and the repository disagree, the repository is right: fix this file.

## 1. What Codeline is

Codeline operates a model railroad the way a prototype CTC installation does. A
dispatcher's **office** sends control packets over a **code line** to a **field unit**,
whose **vital logic** (detector, route, approach, time and switch locking; route and
signal evaluation) drives **Smart Appliances** (turnouts, sensors, signal masts,
controls, lamps) over a typed interface, in process or over MQTT. The code is C++17,
header-only under `src/`, with one linked program, the station host. Today everything
runs on a host computer with simulated drivers; no microcontroller code is here yet.
The reference layout is SPCoast (Gilroy to Watsonville), and the worked example is
CP Corporal.

## 2. Repository map

| Path | What lives there |
| :--- | :--- |
| `src/codeline/core/` | Small shared pieces: the tick clock, attributes, text. |
| `src/codeline/appliance/` | The appliance interfaces (`ITurnout`, `ISensor`, ...) and their reference cores (`TurnoutCore`, `MastCore`, ...), with the maintenance core and driver ports. |
| `src/codeline/drivers/` | Real drivers below a core: `BitTurnoutDriver`, `ServoTurnoutDriver`. |
| `src/codeline/io/` | What a driver is given: bit points, an I/O chip as a bit bank, a C/MRI node image, a servo position channel. |
| `src/codeline/sim/` | Simulated drivers and the simulated machines behind real drivers' pins. |
| `src/codeline/mqtt/` | The MQTT binding: codecs, adapters (appliance side), proxies (engine side), an in-memory broker for scenarios, the mosquitto client. |
| `src/codeline/engine/` | The vital logic: `Plant`, `Switch`, `SwitchLever`, `ElectricLock`, `Route`, `SignalLever`, `SignalMast`, `TrackCircuit`. Hardware-agnostic. |
| `src/codeline/model/` | The Functional Data Model as code, beside the engine and to replace it: one object for each entry of `docs/DataModelObjects.md`, whose operating state is its terms and whose equations run once in each tick. Built so far: the primitives (`Term`, the timers `TON` and `TOF`), `TrackCircuit`, `Switch`, `Signal`, `Route` (data, written by hand) and `Interlocking` (the tick's order as one function). Their scenarios are `scenarios/model_*.cpp`; CP Corporal built from them by hand is `testing/CorporalModel.h`. A gang is built, from the switch that a follower states. Not built: the code line, the office, automatic block signals inside an interlocking, and anything that computes the routes from the layout file. It reads the appliance layer and nothing of the engine. |
| `src/codeline/station/` | One station on a host: station file reader, appliance factory, `StationHost`, code line binding, debug channel, simulation clock. |
| `src/codeline/testing/` | Rigs and stand-ins for scenarios, and the hand-written reference plants: `CorporalPlant.h` for the engine, `CorporalModel.h` for `model/`. |
| `src/codeline/generated/` | C++ tables generated from `schema/` by `tools/gen_appliance_tables.py`. Checked in; do not edit by hand. |
| `src/codeline_host.cpp` | The station host's `main`, the only program linked with libmosquitto. |
| `schema/` | JSON definitions of clusters, appliances, bindings and rulebooks (the source of `generated/`). |
| `schema/layout-model/` | The Layout Data Model File: its schema (`v0.0.1.json`, the only version; see section 4), its reference data tables, and `rules/` (the rule checks' registry and the model rules as behave features). Harvested from FieldUnit-Subdivision; see `docs/Roadmap.md` section 5. |
| `scenarios/` | Functional scenarios: `*.cpp` (each its own `main`, harness in `scenario.h`), `*.py`, and the wire script `corporal_walkthrough.script`. |
| `tools/` | Python: the chart deriver, `station_file.py`, `panel_file.py`, the launcher `run_layout.py`, the PDF builder, and the layout file `spcoast.layout.json`. |
| `tools/derive_model.py`, `tools/expand_layout.py`, `tools/coast.design.json`, `tools/spcoast.design.json` | The new chain of milestone M4 (`docs/Roadmap.md` section 4). The deriver, which writes the derived part of a design file (`derive_model.py FILE -o FILE`; commit `tools/coast.design.json` and `docs/examples/corporal.design.json` with any change to them or to the program); the expander, which prints every appliance of the file. They read nothing of the as-built chain. Work goes into `tools/coast.design.json`, the design: the prototype's Coast line of 1992 as a layout could model it, at levels 0 to 3 from Delmas to Castroville. `docs/examples/corporal.design.json` is the documents' example, parked since 2026-12-30: it changes only with the documents and scenarios that pin it. `tools/spcoast.design.json` is the SPCoast KiCad drawing converted once, a reference: its stated part is the fixture of scenario cases about things the example lacks, and nothing is tuned to make it come out right (`docs/Roadmap.md` M4, "The sources"). |
| `tools/studio.py`, `web/studio.js` | The Studio trial (`docs/Studio.md` section 8). `tools/studio.py` is a local server on 127.0.0.1 (`uv run python tools/studio.py`, then the address it prints): it serves the repository root for `web/viewer.html`, applies a change of fields to a design file, runs `tools/derive_model.py` on the result and keeps it as a working copy under `build/studio/`. It writes the design file that was opened only on the page's button for that. `web/studio.js` is the page's side: a click selects a thing and shows its record, its links and its findings, a field with a closed list of values can be changed, and a palette builds a place: new things, their joins, and deleting them. Its tables `FIELDS`, `ENDS` and `MEETS` follow the tables of `docs/FileForm.md` sections 3 and 4.2: a change there changes them. |
| `prototypes/fileform2/` | Throwaway: `convert.py`, which brought the two design files from the earlier form of `docs/FileForm.md` (commit 057c71f) into the present one and left the speed bands of the Coast to level 2 (`docs/Roadmap.md` section 6, item 26), `edges.py`, which made each bumper of them an edge, `tracknames.py`, which put the ID of each main track on its sections, `east.py`, `aromas.py`, `east2.py`, `east3.py` and `east4.py`, which took the example file east from Sargent to Castroville, `opaque.py`, which gave the named things of the example file IDs that say nothing, `fold.py`, which put the example's places into `tools/coast.design.json` and signalled the Coast's own track from Delmas to Carnadero by the patterns of `docs/Studio.md` section 7, `gilroy.py`, `gilroy2.py`, `gilroy3.py`, `gilroy4.py` and `gilroy5.py`, which made Gilroy three interlockings there, put them on the line, named them and numbered the yard's levers odd, `shark.py`, which made each crossover of Shark, Alameda and Bird one lever and numbered the levers odd, `shark2.py`, which added the two industry stubs at the west end of Shark, `yardsignals.py`, `yardorder.py` and `yardlever.py`, which signalled the four tracks of Gilroy Caltrain Yard, numbered its levers along the ladder and gave each switch its own, `sides.py`, `sanjose.py` and `platforms.py`, which stated the side of each platform and put the platforms where the owner has them, `abs.py` and `abs2.py`, which put the Coast's intermediate signals on its four long stretches of single track, each with an optical detector at its joint, and left one block between Corporal and Sargent, and `corporal.py`, which prints the example file `docs/examples/corporal.design.json` into File Form 2.3 and writes the file in the lines of File Form 6.1. Outside the gate. |
| `prototypes/playtest59/` | Throwaway: the converter that made `tools/spcoast.design.json` from the as-built file once, and the first playtest. Outside the gate. |
| `tools/layout_model/`, `tools/railroad/` | The layout model derivation (`derive.py`: `given` and `relations` to `derived`) and the domain libraries over a derived file, imported as `tools.layout_model` and `tools.railroad` with the repository root on `sys.path` (a script under `tools/` adds it, as `derive_layout.py` does; a flat `import layout_model` fails, because the package imports `tools.railroad`). `tools/derive_layout.py IN -o OUT` runs it. Harvested from FieldUnit-Subdivision. |
| `tools/layout_compiler/`, `tools/kicad_services/` | The KiCad importer: a KiCad project to a layout file's `given` and `relations` (`source`, `seams`, `trackplan`, `geometry`, `emit`), reading netlists, sheets and symbol libraries through `kicad_services` (jBOM and sexpdata below it). It calls `tools/layout_model/derive.py` for `derived`. Imported as `tools.layout_compiler` and `tools.kicad_services`. `tools/import_kicad.py PROJECT.kicad_sch -o OUT` runs it and needs `kicad-cli`. Its own diagnostics are registered in `tools/layout_compiler/diagnostics.json`; its behave features are under `tools/layout_compiler/features`. Harvested from FieldUnit-Subdivision; developed here. |
| `tests/layout_compiler/` | Unit tests of the importer's implementation details (geometry transform, readers, the netlist snapshot check) and the gate of its diagnostic registry. |
| `tests/layout_model/` | Unit tests of the derivation's implementation details (unittest, harvested), against the frozen fixture `fixtures/spcoast.layout.json` (not Codeline's layout file). |
| `web/` | The on-screen panel: office view, field view, model board. Plain JavaScript, no build step. `web/viewer.html` is the layout file viewer of the new chain. It draws a design file of `docs/FileForm.md` from the file alone, through any HTTP server at the repository root (`?file=` names the file, from the root; without it, it opens `tools/coast.design.json`). Built, in three tabs: the timetable (a row for each station and place, the main track down the page); the track plan of every place by the lanes and units of `docs/DataModel.md` 3.4, with its bands, annotations and place boxes; and the machine, the same plan with each dispatcher's switch over its 2 inch column of levers and lamps, after the US&S pattern. Also the givens and the findings, and a panel with the record of the thing that is clicked (`web/studio.js`). Not built: detection, crossings, a reversing loop, a main track pushed around a station where it has no switch inside the station, and room in a yard as dense as Watsonville's. |
| `docs/` | The specification and guides (section 6). `docs/research/` is the owner's research; leave it alone unless asked. |
| `docs/AREMA/` | Working notes on the AREMA and AAR relay circuits (`aar-relay-logic.md`): what was read, the owner's rulings on it, and the circuits as Structured Text. Add to it as the manuals are read further. The PDFs themselves are the owner's copies and are not in the repository. |
| `build/` | Generated: scenario programs, `codeline_host`, `<Station>.station`, `<Station>.panel.json`, `panels.json`. Never edit; never commit. |

## 3. Build, verify, run

```bash
make check
```

This is the gate. It writes the station and panel files from the layout file, builds
every `scenarios/*.cpp` and the host with `-Wall -Wextra -Werror -fno-exceptions
-fno-rtti`, runs every C++ scenario, then runs every `scenarios/*.py` through `uv`,
then the layout model's two harvested suites: the behave features under
`schema/layout-model/rules/features` and the unittest tests in `tests/layout_model`,
then the KiCad importer's two: the behave features under `tools/layout_compiler/features`
and the unittest tests in `tests/layout_compiler`. The importer's `corpus/` feature imports
the SPCoast drawing at a pinned commit; it needs `kicad-cli` and the Railroad repository
(`~/Dropbox/KiCad/Railroad`) and is skipped without them.
It ends with `ALL SCENARIOS PASSED` or `SCENARIOS FAILED`. Nothing is done until it
passes.

```bash
uv run python tools/run_layout.py
```

This starts a local mosquitto, one station host per station and an HTTP server, all
on 127.0.0.1, and prints the page address (by default `http://127.0.0.1:8080/web/`).
A station whose station file does not derive is reported and skipped. Ctrl-C stops
everything. Options are in the script's header.

- Python always goes through `uv` (`uv run python ...`). Dependencies are in
  `pyproject.toml`; behave is a dev dependency. Python is 3.14 (`.python-version`): the
  harvested derivation needs 3.12 or later.
- One layout file derived by hand:
  `uv run python tools/derive_layout.py IN.layout.json -o OUT.layout.json`.
- One KiCad project imported by hand:
  `uv run python tools/import_kicad.py PROJECT.kicad_sch -o OUT.layout.json`.
- The host needs libmosquitto and the launcher needs the `mosquitto` broker (Homebrew
  paths by default; see the Makefile).
- One station file by hand:
  `uv run python tools/station_file.py tools/spcoast.layout.json --station Corporal`.
- The broker is anonymous: anyone who reaches it can operate the layout. Keep it on
  localhost.

## 4. The owner's standing rules

These are decisions of the owner (John Plocher). They are not all written elsewhere
in the repository.

- **Correct before anything else.** A first version may be ugly and slow. It must be
  correct.
- **YAGNI.** Build what the current step needs. Say what is not built, where a reader
  will look for it.
- **No YAML. No tooling hell.** One `make check`, plain files, no frameworks except
  the one chosen for functional tests, behave (below).
- **Functional scenarios through the simulator.** A scenario's name states the
  behaviour in a sentence. Behave features are the form for functional tests of the
  layout model and of the KiCad importer (owner, 2026-12-04: "behave is the right choice
  for functional tests in Codeline"); they are under `schema/layout-model/rules/features`
  and `tools/layout_compiler/features`.
- **Unit tests and functional tests do not overlap** (owner, 2026-12-04). A unit test
  validates an implementation detail, never functional behaviour. A scenario or a behave
  feature states functional behaviour and the public, committed API that exposes it,
  never an implementation detail. A change of behaviour is shown by a scenario or a
  feature; `tests/` holds only unit tests.
- **Work on the checked-out branch.** The data model and everything built on it is on
  `claude/appliance-model-33ad9c`, pull request 35, which the repository folder has
  checked out (owner, 2026-12-14 and 2026-12-17). It replaces `main` when it works: the
  bar is milestone M4 in `docs/Roadmap.md` section 4; the firmware below the Smart
  Appliance seam is M5, beside it.
  `main` keeps working meanwhile and takes only fixes that do not depend on the new
  shape. Commit each semantic step, unasked, once `make check` passes; a commit that
  changes only documents needs no gate. The commit body is conversational: what changed
  in meaning, why, the point the owner raised, and what is still open. **Push when a
  milestone is reached**, unasked (owner, 2026-12-18).
- **Do not use `git add -A` blindly.** Untracked files of the owner's may be in the
  tree (for example under `docs/research/`).
- **Codeline holds all new code.** The `FieldUnit*` and KiCad repositories are
  donors: harvest from them, do not develop in them. Where they and the Codeline docs
  conflict, the Codeline docs win. The KiCad importer is Codeline's since its harvest
  (2026-12-06): fix it here, never in FieldUnit-Subdivision.
- **Outward-facing actions only on the owner's word**, one step at a time: filing
  GitHub issues, editing another repository, anything in Cloudflare or DNS, opening
  ports. Filing an issue is the exception (next rule).
- **Bugs and open tasks are GitHub issues**, not text files in the repository (owner,
  2026-12-04). Codeline's own go to `plocher/Codeline`, and the KiCad importer's with
  them since its harvest (the owner: importer bugs met while importing into Codeline are
  Codeline's). The importer's open issues were moved to `plocher/Codeline` on 2026-12-06; the
  drawings' and the symbol library's stay in `plocher/FieldUnit-Subdivision`. Three labels
  order the work: `blocker` (something is stopped on it now), `needs-ruling` (it waits on
  the owner) and `ready` (it can be fixed from the issue alone). File tech debt when you find it, with
  as much as is known; you need not ask first, and backlog grooming refines it. Tell the
  owner what you filed. A doc links an issue; it does not repeat its text.
- **The schema has one user, Codeline** (owner, 2026-12-06). It is not meant to be
  compatible with the donors' schemas, its number promises nothing to anyone outside this
  repository, and it needs no migration notes. That is reasoning, not a policy on numbers:
  today it is `layout-model/v0.0.1`. A small breaking change is made in place, together
  with every reader and every stamped file. A large one may take a new number so that the
  gate passes at each step, and the old number is removed when its last reader has moved.
- **One list of open items**: section 6 of `docs/Roadmap.md`. An item stays there only
  until the problem can be stated well enough for an issue; then the issue holds it.
  Do not keep a second list here or in another doc.
- **Discussion is prose, one topic at a time.** Give reasons. Mark your own
  interpretations as yours and ask for confirmation.
- **Docs state what is.** They are authoritative: define the thing, its values and its
  rules. Leave out defensiveness (what a document does not cover, answers to imagined
  criticism) and rationalization (arguments for why a choice is reasonable). Use a negative
  only where it is the rule itself, such as an error case.
- **Docs are part of the change.** A change of behaviour updates the doc that
  describes it, in the same commit.

## 5. Vocabulary you must not get wrong

- **Switch and turnout.** "Switch" is the railroad's word: drawings, code line,
  `engine::Switch`. "Turnout" is the appliance's word: catalog, MQTT role, cores,
  drivers. One declared switch is two objects: the switch and its turnout appliance.
- **The field unit drives every switch that has a motor.** The office and the code
  line are only one source of the demand; a crew's lever is another. Never write "the
  office controls it" to mean "the field unit drives it".
- **`Authorization`** says who may ask for the points: `controlled`, `dual`, `locked`,
  `uncontrolled`. **`Operation`** says how they move: `power`, `spring`, `automatic`,
  `variable`, `manual`. Anything but `manual` has a motor. Controlled or dual with
  `manual` is refused. See `engine/Types.h` and "Kinds of Switches" in
  `docs/Codeline.md`. These are the code's words. The documents say `DISPATCHER`, `DUAL`,
  `LOCKED` and `CREW` (and `POWER` and the rest in capitals); the code follows in
  issue 39.
- **Gang, leader, followers.** A follower states the switch it follows
  (`relations.switch`); that switch is the leader (`815` leads `815A`, `827` leads its
  derail `827D`). The logic reads that relation and never a name. What the as-built chain
  still reads from names is issue 13. One demand, each member its own motor and its own
  N/R feedback, and the leader is proven at an end only when every member is proven
  there. A derail that follows no switch is simply a switch.
- **Plant.** A field unit's plant is everything associated with its processor, inside
  or outside its interlocking limits. That is why appliances in the layout file carry
  a `CP Name`. A switch is in the plant because the field unit drives or reads it,
  not because a signal protects a route over it.
- **Two kinds of route.** A *reachable route* follows the track from a point to its
  end. A *signal-protected route* is the subset from a governing signal mast to the
  next governing signal or change of regime. `engine::Route` and the station file's
  `route` records are the signal-protected kind.
- **NORMAL and REVERSE** are the only switch positions the operating API has. On the
  wire a packet lists every token of a group, asserted bare and unasserted in
  parentheses: `NORMAL (REVERSE)` is normal, `(NORMAL) REVERSE` is reverse,
  `(NORMAL) (REVERSE)` is in transit or out of correspondence. Code line packets use
  the same notation (`829NWS (829RWS) ...`).
- **No 1 or 0 in the functional model.** A switch is commanded NORMAL or REVERSE. A bit, a
  level (high, low) and "asserted" are how one driver on one board carries that, and they
  differ from board to board (the owner's I/O expanders invert their outputs). They belong
  below the driver port. The layout file's meaning, the station file and the engine never
  state one, and never ask how a board behaves at power-on (owner, 2026-12-04). The layout
  drawing is not an electrical circuit: do not read levels from its pin names.
- **Vital logic trusts `/state`, never its own `/cmd`.** A switch is proven only by
  what its appliance reports. An unhealthy appliance reads as its restrictive state.
- **Points that are not at the demand are a fault.** A motor-driven machine does not
  move by itself. The engine repeats its command three times with a doubling wait,
  only while nothing locks the points, and then gives up until the next demand; the
  maintainer's fault is the appliance's. Never add an endless retry. The numbers are
  not yet confirmed by the owner; read the head of `engine/Switch.h`.
- **STOPGAP.** `tools/station_file.py` holds a table `STOPGAPS`: every value the
  engine needs that the layout file does not yet state, each with its reason. Each is
  written into the station file as a `# STOPGAP` comment. Add to the table; never
  hide such a value in code.

## 6. Where to read more

| Path | Read it for |
| :--- | :--- |
| `README.md` | The three actors and the documentation guide. |
| `docs/Codeline.md` | The vital logic in prose: locking, kinds of switches, routes, deployment. The reference for section 5. |
| `docs/codeline/README.CodeLine.md` | The code line interface: packets, transactions, rules. |
| `docs/SmartAppliances.md`, `docs/appliances/README.Appliances.md`, `docs/clusters/README.Clusters.md` | The appliance model, catalog and clusters. They state the design; where it is ahead of the code, a "Not built yet" note links the issue. |
| `docs/DataModel.md`, `docs/DataModelObjects.md`, `docs/Glossary.md` | The Functional Data Model on paper: the railroad objects and their relationships in four levels, the catalog of objects and clusters with their terms and equations, and the words. `src/codeline/model/` builds it object by object, beside the engine; issue 44 collects what the engine lacks against it. |
| `docs/TrackPlanMethod.md` | How a view lays out a track plan from a design file: the order of work that `web/viewer.html` follows, its gaps (issue 72) and what is not built. A change to `trackPlan` changes this document in the same commit. |
| `docs/bindings/Cpp.md`, `docs/bindings/MQTT.md`, `docs/bindings/CodeLineMQTT.md` | The C++ and MQTT bindings. |
| `docs/BuildingAppliances.md` | Cores, drivers, pin bindings, the factory. |
| `docs/Simulation.md` | The launcher, the simulation channel, electric locks and crew levers, the debug channel. |
| `docs/Walkthrough.md` | CP Corporal end to end; `scenarios/corporal_walkthrough.script` replays it on the wire. |
| `docs/Roadmap.md` | Ground rules, decisions, milestones, the harvest map, open questions. |
| `docs/Background.md` | The SPCoast setting and the US&S / AREMA nomenclature. |
| `tools/station_file.py` (header) | The station file's records and how each is derived. |

`docs/pdfs/Codeline-Complete.pdf` is the same documents as one book, built by
`tools/build_docs_pdf.py`. It is rebuilt on request, not on every change.

## 7. Open work

- GitHub issues: `gh issue list --repo plocher/Codeline` and
  `gh issue list --repo plocher/FieldUnit-Subdivision`.
- What is not yet an issue: section 6 of `docs/Roadmap.md`.
- What is not built in a given area: the "Not built yet" notes in `docs/Codeline.md` and
  `docs/BuildingAppliances.md`.
