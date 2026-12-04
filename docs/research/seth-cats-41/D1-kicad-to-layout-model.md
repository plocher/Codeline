# D1 — How a KiCad design becomes a layout data model

Checkpoint, 2026-12-04. What the donor repos teach about turning a layout design into the
JSON project file. Sources: `FieldUnit-Subdivision` (AGENTS.md, README, ADRs 0008 to 0017,
the compiled `spcoast.layout.json`), `FieldUnit` (AGENTS.md, GLOSSARY, `PlantSerializer`),
and Codeline's copy at `tools/spcoast.layout.json`. Claims from the ADRs were gathered by a
research sub-agent and are cited by ADR number; the file observations are first-hand.

Status of the donors: they are spikes that hit complexity walls. Codeline supersedes them.
Version numbers on the schema (v3.4.0 today) are not yet meaningful.

## 1. The pipeline has two halves

```text
KiCad drawing ──► importer (transient) ──► given + relations ──► derivation (lasting) ──► derived
                  reads sheets, netlist      what was stated       pure function of the file
```

- **The importer** reads the drawing and writes two maps on every entity: `given` (each field
  the person stated, as a string) and `relations` (each connection the person made, as the
  qualified name it reaches, such as `Corporal:829.N`).
- **The derivation** is a pure function from those two maps to `derived`. It needs the file
  and nothing else: no netlist, no KiCad (ADR 0011).
- **Domain libraries** (`codeline.py`, `routes.py`, `ladders.py`) read a derived file and
  compute code charts, routes and ladders on demand. They write nothing into it (ADR 0012).

A second importer therefore replaces the first half only. It inherits the derivation, the
rule checks and the domain libraries.

## 2. Two generations of data, and which one matters

| | Older: `PlantSerializer` JSON (FieldUnit) | Newer: Layout Data Model File |
|---|---|---|
| Scope | one interlocking | the whole layout |
| Routes | **given**, fully written | **derived** from track adjacency |
| Hardware | in sketch code | in the file (processors, drivers, bindings) |
| Office | in sketch code | in the file (`officeUnits`) |

The older form is a flat control table. The newer form states topology and lets rules work
out the rest. CATS also holds topology and works routes out at run time, so CATS maps onto
the newer form.

## 3. What the file holds

- `layout`: the railroad stated once (`Railroad`, `Region`, `Era`, `Rulebook`), plus shared
  tables: `processors` with their `drivers`, `transports` (a C/MRI transport has `nodes` by
  address and `bits` as `IB.n` / `OB.n`), `codelines`, `stations`, `glyphs`.
- `interlockings`, each with:
  - `houses`: the control points.
  - `appliances`, by railroad name: switches and derails, masts, track circuits, lamps.
  - `track`: rows for `pieces`, `joints`, `ends`, `links`, `policies`.
  - `devices`: heads, levers, lamps and other rows that serve an appliance.
  - `geometry`: where things are drawn. It never carries connectivity (ADR 0010).
- `officeUnits`: columns and their devices.
- `provenance`: who wrote the file, from what, with which rules and reference tables.

How track is stated, from Corporal:

- A switch states what each leg reaches: `C`, `N`, `R`.
- A joint states what is on its two sides: `A` and `B` for a plain insulated joint,
  `approach` and `governed` for a signal joint.
- A track circuit states the track it covers (`TC`).
- Unnamed plain track is identified by an opaque id. Today that id is a KiCad UUID.

## 4. Rules every writer must obey

- **State, do not infer.** A relation is stated or it is missing. There are no fallbacks
  (ADR 0012 §4).
- **Incomplete is not an error.** The file is written; what cannot be derived is absent and
  reported as `missing`. Facts that contradict each other are an error (ADR 0011 §6).
- **Never write** `derived`, code-line tokens, reference data, or anything that belongs to
  the source tool: sheets and nets for KiCad (ADR 0008).
- **State name atoms.** A mast gives `signal`, `heads` and `facing` separately; nobody
  parses `830NAB` (ADR 0009 §3.7).
- **Names** are qualified (`Scope:Key`), case-preserved, compared case-folded, unique per
  interlocking (ADR 0008 §4.5).

## 5. What may be left out

Hardware bindings, processors, the office, and mileposts can all be absent and the file is
still valid (ADR 0008 §4.7). A track-only import is a legitimate first slice.

## 6. Regime

- Regime is **stated**, as a `policies` row attached to track, with GCOR rule kinds: CTC
  (`GCOR_RULE_10`), TWC, DTC, yard limits (`_6_13`), other than main track (`_6_28`).
  Current of traffic (`GCOR_RULE_9_14` with a direction) is a separate statement.
- Its **extent is derived** by inheritance across joints.
- ABS and APB are **never stated**. They are derived from mast `Kind` (`CONTROLLED`,
  `ABSOLUTE`, `PERMISSIVE`) and current of traffic (ADR 0013 §4).
- "Dark" is not a kind of track.

## 7. Where the model is still KiCad-shaped

These are assumptions a non-KiCad writer will meet.

1. `given` keys and values are the symbol library's vocabulary: `CP Name`, `TC`, `Style`,
   pin names `C` / `N` / `R`, `approach` / `governed`.
2. Track row ids default to KiCad UUIDs.
3. Hardware binding assumes drawn hardware: processor, address, pin. The legacy shapes are
   a C/MRI node with bits and an encoded JMRI driver key.
4. `provenance.sourceType` is the constant `KiCad`, and `provenance.source` is a KiCad
   project path.
5. Geometry is keyed to KiCad symbol glyphs, in millimetres, one sheet per interlocking.
6. The regime vocabulary is GCOR-prefixed only.
7. No ADR mentions a JMRI, CATS or C/MRI importer. Only Codeline's own docs do.

## 8. In flight

- Switch `Style` (one word, seven values) is being replaced by `Authorization` and
  `Operation`. Codeline's `tools/station_file.py` already reads the two properties out of
  `Style` through a table; the file itself still says `Style`.
- The earlier legacy import (`tools/legacy_import/`) went from ArduinoPoint XML to KiCad
  scaffolding, not to the model. It brought no topology or signals, and was archived as
  "evidence and inventory, not authority".

## 9. Vocabulary note

The FieldUnit glossary retires some words (station alone, plant alone, territory, detection
block, command, demand). Codeline's docs use "demand" freely and Codeline wins a conflict.
In these files a term from another system is marked, for example "block (CATS)".
