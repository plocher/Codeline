# D2 — What Codeline demands of a layout description

Checkpoint, 2026-12-04. The aspirational context: what any source of a layout, KiCad or
CATS/JMRI, has to supply for Codeline to operate it. Sources: Codeline's `README.md`,
`docs/Codeline.md`, `SmartAppliances.md`, `Studio.md`, `Roadmap.md`, `Background.md`,
`docs/issues/switch-taxonomy.md` and `docs/research/cats-ctc-research.md`. Not yet read in
depth: the cluster, appliance and code-line references.

## 1. One file, three kinds of content

The project file is one JSON file. `given` and `relations` are the source; `derived` is a
cache that vital logic consumes (Roadmap §2). An importer supplies the source and nothing
else. Codeline code never depends on the tool the file came from.

## 2. The railroad, the office and the hardware are three separate descriptions

| Description | Holds | Codeline's rule |
|---|---|---|
| The railroad | track, track circuits, switches, masts, regime | above the Smart Appliance Interface nothing knows a pin, an address or a lamp colour |
| The office | levers and lamps | the code chart is derived from it; the office never knows how many masts a control point has |
| The hardware | which appliance, which driver, which bus address | lives below the Smart Appliance Interface |

A source that fuses these must be taken apart on the way in.

## 3. What must be stated about the railroad

**Track and detection**
- Track adjacency, cut by insulated joints into track circuits.
- Which track circuit is the OS circuit of each switch.

**Switches: two properties, stored at the source**

| Property | Question | Values |
|---|---|---|
| `Authorization` | who may ask for the points to move | `controlled`, `dual`, `locked`, `uncontrolled` |
| `Operation` | how the points move | `power`, `spring`, `automatic`, `variable`, `manual` |

- The field unit drives every switch that has a motor. The office is only one source of the
  demand; a crew's lever is another. The lever asks; it does not drive.
- A gang (`815` and `815A`, `827` and `827D`) is one switch to everyone but the field unit:
  one demand, and proven only when every member is proven.
- An electric lock is released by the dispatcher and worked by the crew.

**Signals**
- A mast states its signal number, its heads, the way it faces and its kind.
- Aspects are not written per mast. The mast's rulebook and head model turn a functional
  indication (`STOP`, `RESTRICTING`, `APPROACH`, `DIVERGING_CLEAR`, `CLEAR`) into lamps.
- A route whose best aspect the mast cannot show is not a route.

**Regime**
- Each stretch of track has an operating regime: CTC, current of traffic, ABS or APB, yard
  limits, DTC or TWC.

**Names carry meaning**
- The reference layout names things by milepost and role: switches odd, signal groups even,
  `830WAB` for signal 830, westward, heads A and B, `829T1` for a switch's OS circuit.

## 4. What must be stated about the hardware

- Each appliance reports honest physical state through a closed loop. A turnout says
  normal, reverse, or in transit. Vital logic trusts confirmed state, never its own command.
- So the description must say what feedback exists. Where there is none, a proxy appliance
  may synthesise it (`turnout.feedback_bits = 0`), and that is a stated choice.
- Existing layouts arrive as Proxy Appliances over `C/MRI`, `LocoNet` or `LCC`. The docs
  name JMRI, CATS and C/MRI import as the way to create them "without re-entering hardware
  addresses" (Studio §4, BuildingAppliances §1.3).

## 5. What Codeline does itself, and so must not be imported

- Interlocking logic: detector, route, approach and time locking; sectional release.
- Routes and signal indications, derived from track.
- Fail-safe substitution when an appliance is offline, faulted or silent.
- Debounce and gap bridging, which live below the seam in `Cluster:HOLDOFF`.
- Timers, with layout defaults: switch travel 2 000 ms, time locking 15 000 ms.

## 6. Process demands

- Correct before anything else. A first version may be ugly and slow.
- One thin slice before any breadth.
- JSON, JSON Schema, plain Python. No YAML, no tooling that needs its own project.
- All new code lands in Codeline. The donors are donors.
- The model is open to change. Where a second source shows the model to be KiCad-shaped,
  the model may move.

## 7. What Codeline already knows about CATS

`cats-ctc-research.md` studies CATS as a product, from its manuals and source. Its main
findings, which D3 tests against a real layout:

- In CATS the panel is the model: one tile grid is both the picture and the topology.
- Whether a signal is controlled or intermediate is decided by a "show on panel" checkbox.
- Vital logic runs in the same desktop process as the panel, and the panel does the route
  safety check.
- Crew control of switches is mediated by the central computer, or by hardware outside it.
- Regime (CATS: discipline) is set per block: `CTC`, `APB`, `ABS`, `DTC`, undefined.
