# D3 — How Seth's CATS/JMRI layout fits a Codeline world

Checkpoint, 2026-12-04. Working draft: this is the file we iterate on. It reads the three
files in this folder against [D1](D1-kicad-to-layout-model.md) (how the project file is
made) and [D2](D2-codeline-demands.md) (what Codeline demands).

Everything under "What the files state" is read from the files. Readings and inferences are
marked as such. Terms from CATS or JMRI are marked, for example "block (CATS)".

Scope agreed for this exercise: C/MRI is the only hardware base. JMRI does not talk to
hardware directly, so there are no pin-level bindings to find.

## 1. The files

| File | What it is | Needed? |
|---|---|---|
| `seth-cats-41.xml` | the CATS Designer 3.0 document: a 50 × 19 tile grid | yes: topology, blocks (CATS), switches, signals, addresses |
| `StagingLogix8.xml` | a JMRI PanelPro file, included by the CATS file | yes: it is the name dictionary and the lamp wiring, plus 15 small Logix groups |
| `UserPrefscatsConfig2.xml` | JMRI window preferences | no: it holds nothing about the railroad |
| [seth-cats-41-trackplan.svg](seth-cats-41-trackplan.svg) | drawn from the grid for this study | the panel's shape, not the railroad's |

The railroad, by its place names (Niles, Hearst, Radum, Pleasanton, Altamont, Warm Springs,
NUMMI, Milpitas, Diridon) and a UP Oakland logo: Union Pacific in the East Bay. That is an
inference; the files do not say.

## 2. What the files state

| Thing | Count | Notes |
|---|---|---|
| Track segments | 301 in 299 tiles | three panel lines, joined end to end by 4 non-adjacent links; 2 more make a flyover |
| Blocks (CATS) | 48 named | 39 detected, 9 undetected |
| Discipline (CATS) | 45 `CTC`, 3 `ABS` | the 3 `ABS` blocks are undetected yard and industry track |
| Switch points | 34 | 23 dispatcher-worked, 11 `SPUR` (CATS: crew-worked) |
| Signals | 45 on the panel, 44 with a mast | all at control points; no intermediate signals |
| Signal templates | 6 | all lamps; restricting is red over flashing red |
| C/MRI addresses | 134 inputs, 60 outputs in the CATS file | nodes 0 to 4 and 20 |
| JMRI tables | 87 sensors, 190 turnouts, 63 signal heads | 140 of the turnouts are signal lamps |

The topology reads cleanly. Flood-filling the grid between block boundaries gives exactly 48
connected pieces, and each carries exactly one of the 48 block (CATS) names.

**Switches fall into four classes.**

| Class | Count | Bindings | Reading |
|---|---|---|---|
| Motor and fascia switch | 25 | command `TO.x`, request `FS.x`, same bit number | every powered switch has a fascia control; 18 dispatcher-worked, 7 `SPUR` |
| Position only | 6 | reports, no command | 3 staging (through Logix), 1 staging spur, 2 hand-thrown with point contacts (`FBK.`) |
| Nothing | 3 | none | hand-thrown, unsensed, in the `ABS` blocks |
| Crossover (within the 25) | 2 | two switch points, one command `TO.M010` | a gang |

**Names follow a scheme the owner invented.**

- Control points by line and milepost: `CP.F038`, `CP.M010`, `CP.NI020`.
- Everything at a control point shares the name: `TO.F038`, `FS.F038`, `OS.F038`,
  `SH.F038.A`, `SH.F038.B`, `SH.F038.AB`.
- Crew-worked switches are named for the place: `TO.Radum.Sand`, `TO.Pabrico`.
- Prefixes classify: `OS.` and `OD.` detectors (we assume `OD` is optical and `BK` is
  current-sensing), `FS.` fascia switch, `FBK.` point feedback, `TO.` motor, `SG.` signal
  lamp, `SH.` signal head, `DP.` repeater.

## 3. What the files omit

1. **The real railroad's shape.** No track length and no geometry is stated: only the
   panel picture exists, and nothing gives a model distance. The names do give positions
   along the prototype line, though: a milepost at each control point (`F030` to `F057`,
   `M004` to `M019`, `NI010`, `NI020`). That is an order and a rough spacing along each
   line, in prototype miles on a compressed layout. (Corrected 2026-12-05; I had written
   "no lengths, no geometry" before I laid the mileposts out, §11.2.)
2. **Mileposts as data.** They exist only inside names and labels, about one per control
   point, and not on the track between. Seth says some need adjusting (`NI023` is really
   `NI10`).
3. **Direction.** East and west are two labels on the panel, and no signal or track has
   a field that says which way it faces. The names state one all the same: along each
   line the milepost rises one way (`F` to the left, `M` to the right), so "towards the
   higher milepost" can be read from them (§11.2).
4. **Switch position feedback.** Of the 31 switch points that have any binding, 2 have real
   point contacts. One crossover reads its own command back, and the staging switches
   report what Logix last asked for.
5. **Timers.** Time lock, turnout safety, debounce and code delay are all zero.
6. **An office of levers.** CATS is a screen panel. There are no columns, levers or lamps
   to derive a code chart from.
7. **C/MRI node definitions:** node types, card layout, baud rate, port. They live in a
   JMRI connection profile that was not supplied.
8. **Whatever is outside JMRI:** how fascia switches are wired, what the lock at `F040`
   physically is, what the repeater outputs at Diridon drive.
9. **Graphic assets,** which Seth offered and we do not need.
10. **Trains, crews and jobs.** The stores hold field definitions only.

## 4. Strengths: what maps cleanly

| CATS/JMRI | Codeline | Why it is clean |
|---|---|---|
| tile-edge connections | track adjacency relations | the graph rebuilds without ambiguity |
| block (CATS) boundary | insulated joint | one to one |
| detected block (CATS) | track circuit, with a C/MRI input | one to one |
| `OS-` block around a switch | the switch's OS circuit | already named that way |
| switch with a normal leg and a points edge | switch with `C`, `N`, `R` | CATS requires the normal leg to be marked |
| signal on a block boundary, with orientation | mast at a signal joint, with `facing` | every signal here is on a boundary |
| `CP.F038` and the shared name | house (control point) and its appliances | the name atoms already exist |
| `.A`, `.B`, `.AB` and head count | `heads` | consistent across all control points |
| two switch points on one command | a gang | Codeline has the concept |
| hand-thrown switch with `FBK.` contacts | `uncontrolled`, `manual`, sensed | Codeline has the concept |
| `SPUR` or not | first cut of `Authorization` | and the place-versus-milepost naming agrees |
| three C/MRI bits per head | a C/MRI proxy mast binding | mechanical |
| "panel that grows", addresses optional | bindings optional in the file | the same idea |
| topology in, routes derived | topology in, routes derived | the same architecture |

The last row is the important one. CATS and the Layout Data Model File agree on what a
person should state and what a machine should work out.

## 5. Gaps: what Codeline needs and these files do not give

| # | Gap | Evidence | Ways to close it |
|---|---|---|---|
| G1 | No honest switch position | 2 of 34 switch points have real feedback | synthesise in the proxy (`feedback_bits = 0`), and state that choice per switch |
| G2 | `Authorization` is underdetermined | every powered switch has a fascia request, dispatcher-worked or not | see §5.1 |
| G3 | `Operation` is not stated | CATS has no such notion | default `power` where there is a command, `manual` where there is none |
| G4 | No direction on masts | names are `SH.F038.AB`, no `E` or `W` | derive from panel orientation and the East and West labels; confirm per line |
| G5 | No timers | all eight counters are zero | take Codeline's layout defaults |
| G6 | No office of levers | the CATS screen is the office | see §5.2 |
| G7 | No node definitions | the JMRI tables give node numbers and bits only | see §5.3 |
| G8 | Interlocking membership is not stated | CATS has control points, but no grouping of them | one interlocking per control point as a first rule; `M010` and the wyes need a look |
| G9 | Undetected track between detected blocks | 9 undetected blocks (CATS) | state as track with no circuit and a yard or industry regime |

### 5.1 G2: can the dispatcher cause a fascia input to be ignored?

Yes, and it is CATS's built-in behaviour, not something these files configure.

- The Designer manual (§9.5.2) says that when a Select Route Request arrives, CATS looks at
  "the lock condition of the turnout", occupancy, reservations and discipline, and moves
  the points if it is safe. Under "Software Lock" it says CATS moves the points for the
  crew "if the dispatcher has granted track authority".
- The CATS manual (§4.3.4): the dispatcher grants Track Authority on a block (CATS); the
  turnouts in it are unlocked and the protecting signals go to Stop and Proceed.
- So a fascia input on a dispatcher-worked switch is ignored until the dispatcher grants
  Track Authority on the block (CATS) that holds it. The grant is per block (CATS), not per
  switch.

What Seth's files add:
- Nothing per switch turns the gate on or off. No global option for it appears in the file.
- Only one switch (Radum Lead, `F040`) has lock lights defined, and they go to an internal
  name that Logix turns into a switching signal: flashing red when unlocked and reversed.
  Everywhere else the crew gets no indication that they hold authority.
- No Logix reads a fascia input, except the pass-through at `M019`.

Verified in the CATS source (`~/Dropbox/workspace/cats`, commit `e18ac27`, which is newer
than the 3.0 that wrote Seth's file). `SwitchPoints.requestLocalRoute` honours a request
only if `PtsEdge.isLocalControlAllowed` says so:

| Block (CATS) discipline | A fascia request is honoured when |
|---|---|
| `ABS`, `APB`, undefined | always |
| `CTC`, `DTC` | the block has the local-control lock (Track Authority or out of service; the code comments call it "track and time"), **and** no conflicting signal, time, traffic, entry, exit, warrant, fleet or preparation lock is set |

- A padlock comes first: if the switch has lock reports and reports locked, the request
  is dropped. No switch of Seth's has lock reports.
- **`SPUR` makes no difference.** The check is the same for every switch point. `SPUR`
  only stops the dispatcher from lining the switch.
- Ownership is exclusive. While the local-control lock is on, the dispatcher cannot move
  the switch (`isDispatcherControlAllowed`).
- Occupancy does not block a crew's request once authority is granted, so a crew can
  throw a switch under its own train's block.

Applied to Seth's layout: all 25 motor switches stand in `CTC` blocks (CATS), so every
fascia switch on the railroad, `SPUR` or not, is dead until the dispatcher grants Track
Authority on its block.

*Owner's notes, 2026-12-04.*
- Seth's C/MRI nodes are not autonomous. So nothing moves without CATS running, and the
  single-operator case is the operator granting authority to himself.
- This is a rulebook matter that follows from radio. A telephone-era CTC machine deals
  with one control point at a time. With radio, railroads began to think in blocks, and
  DTC and TWC are built on that. In a dispatcher-controlled world of that kind, "CTC" is
  what gives authority by signal indication, with or without a physical CTC machine. The
  code line and the field unit are still underneath. Codeline was designed around the
  telephone-era machine and needs to mature in the radio-era functions.
- CATS does more behind the scenes in its logic than Codeline does today.

CATS's Track Authority reads as the model's form of the rulebook's track and time: the
dispatcher gives a crew a stretch of controlled track for a while, and within it the crew
works the switches. (The rule number in GCOR is to be confirmed.)

Reading for Codeline:
- The mechanism is the one Codeline already has for a `locked` switch: a release from the
  dispatcher, a crew's lever that asks, and points that follow when nothing locks them.
- Three things differ. There is no crew request for the release (`WLQK`); it is asked for
  by radio. One release covers a stretch of track and every switch in it. And the release
  takes the switch away from the dispatcher until it is given back.
- So the release is not a property of a switch. It is an authority over track, granted
  and returned, which the switches in that track obey. A non-`SPUR` switch here is
  dispatcher-worked, and crew-worked under that authority. `Authorization` offers
  `controlled` or `locked`, not both, and has no notion of an authority that spans track.
- What CATS does that Codeline does not, from this one question: track authority and out
  of service as office functions; a signal aspect for a block under authority (Stop and
  Proceed); and exclusive hand-over of a switch between dispatcher and crew.

*Owner's notes on that reading, 2026-12-04.*
- **Occupancy not blocking the crew may be a deliberate relaxation of the model.** Take a
  siding that is one track circuit, switch included. A train in the siding and a train
  standing on the switch look the same to the dispatcher and to the logic. The crew on the
  ground sees the difference. So under authority the decision is left to the crew.
- **Track authority is a concept Codeline does not yet have.** The owner expects it to
  arrive as the layer that TWC and DTC support adds.
- **One release for a stretch of track means the track plan must name blocks** as part of
  what it states about regime.
- **Out of service is close to a concept Codeline has only as "to be defined"**: the field
  unit reverting to local control when the office is out of service.
- **Stop and Proceed needs more than Codeline's rulebook and mast model allow today.** On
  the Southern Pacific, Stop and Stop and Proceed were told apart by the number plate on
  the mast, so one static colour-light mast could not show both. An absolute mast (no
  plate) could show all three at different times only with a lunar unit, a permissive
  marker worked by hand or by the dispatcher, or under the late-era flashing red rules.
  The rulebook, rule and mast assumptions must grow to cover this.

How CATS itself arrives at these, lock by lock, is in `D4-cats-logic-inventory.md`.

### 5.2 G6: the office is a screen

The CATS screen is the office. It differs from a CTC machine in three ways that matter:

- The dispatcher acts on the track picture (click a signal, click a switch), not on a
  column of levers. There is one control per controlled thing, and no code button.
- Requests can span control points (entry and exit routing, stacked routes, fleeting).
- Authority grants (Track Authority, out of service) are office functions with no lever.

Codeline derives a station's code chart from the office description: controls reflect
levers, indications reflect lamps. For a screen office there are no levers to state. The
functions can come from the plant: each controlled switch implies a switch control, each
signal group a signal control, each detected circuit an indication. That makes the office
description optional for this kind of office, and makes "grant authority on this stretch"
a control function Codeline does not yet have.

### 5.3 G7: node definitions

The JMRI panel file has no node definitions. JMRI keeps them in the connection profile,
which was not supplied. What the tables do give is every bit in use, and so the node
numbers (0 to 4 and 20) and how many inputs and outputs each needs. That is enough to
state proxy bindings. It is not enough to open the bus: node type, card layout, baud rate
and port are still missing.

*Supplied 2026-12-04*, as two screenshots of JMRI's Preferences, read by me:

- Connection: C/MRI, serial, port `ttyUSB0`, prefix `C`, 9 600 bps, output interval 250 ms.

| Address | Type | IN cards | OUT cards | IN bits | OUT bits | Description | Highest bit used (in / out) |
|---|---|---|---|---|---|---|---|
| 0 | SMINI | 3 | 6 | 24 | 48 | SMINI Node 0 | 24 / 48 |
| 1 | SMINI | 3 | 6 | 24 | 48 | SMINI Node 1 | 24 / 48 |
| 2 | SMINI | 3 | 6 | 24 | 48 | SMINI Node 2 | 17 / 40 |
| 3 | SMINI | 3 | 6 | 24 | 48 | SMINI Node 3 | 24 / 44 |
| 4 | CPNODE | 3 | 9 | 24 | 72 | cpNode Node 4 | 21 / 40 |
| 20 | SMINI | 3 | 6 | 24 | 48 | 1 in 15 out for Diridon | 2 / 14 |

- The last column is from the two files: every bit they use fits its node.
- JMRI shows "bits per card" as 24 for the SMINI rows and 8 for the cpNode. The bit totals
  are the ones that matter here.
- Node 20 is defined as an SMINI but described as "1 in 15 out". The files use 2 inputs
  and 14 outputs on it.

Seth, 2026-12-04, on where and what the nodes are:

| Nodes | Where | Note |
|---|---|---|
| 0, 1, 4 | Radum, behind the work bench | node 4 was a test of converting an SMINI to a cpNode; it has worked since |
| 2, 3 | under Milpitas and NUMMI | |
| 20 | physically in Milpitas | really a cpNode with a BB-Leo, which Steve made to answer as an SMINI; it runs the Diridon control panel |

So a node's JMRI type is what it answers as on the bus, not what the hardware is. For a
C/MRI proxy the answering type is the one to state.

*Owner's clarification, 2026-12-04, on "a plant is everything associated with its
processor".* Ownership is logical, not electrical.
- On the drawing, each appliance is associated with the control point that owns it.
- The mapping of control point to field unit says only where the logic goes. That logic
  covers both the code line side (office and field unit) and the local fascia.
- Where an appliance is fronted by a proxy, the association is with the field unit logic
  that takes its data into its decisions. It says nothing about where the remote device
  handles the electrons.

So Seth's nodes, grouped by where the wiring was convenient, are no obstacle. The importer
states two separate things for each appliance: the control point that owns it, and the
C/MRI node and bit that reach it.

*Owner, 2026-12-04: which control point owns a track circuit between two of them is a
problem from before Smart Appliances.* Between Corporal and Sargent the ABS blocks are
wired two to Corporal and one to Sargent. For ABS or APB to work, the two field processors
had to talk to each other: Sargent needs Corporal's H/D for eastward trains, and Corporal
needs Sargent's for westward ones. With smart track circuits proxied on a C/MRI host, each
one's state is a topic on the broker, and any field unit can read it with no special
knowledge. The owner does not know how far this rethink has reached the code and docs.

What I found in Codeline today (read only, `tools/station_file.py`):
- A route's approach circuit is stated only "when this interlocking has it".
- The stopgap `next` says no route can read the signal beyond its exit, because that
  signal is "outside this file". Every route therefore shows no better than Approach.
- So a station file is still one interlocking's own appliances. The rethink has not
  reached it.

Reading for the importer (mine, to be confirmed):
- A sensor may have many readers. A track circuit between two control points needs no
  single owner in order to be read.
- An appliance that is commanded needs exactly one commander: a switch motor, a mast.
  Seth's railroad has no intermediate masts, so every mast is at a control point. His
  spur switches between control points are the only commanded appliances without one.
- Node 0 also has lights (`CL`) on outputs 41 to 48.

With this, G7 is closed for a C/MRI proxy: the transport, the six nodes and their sizes
can be stated.

## 6. Differences: the same thing, conceived differently

**D-1. Regime.** CATS sets a discipline per block (CATS), from `CTC`, `APB`, `ABS`, `DTC`
and undefined. Codeline states a rule on track and derives ABS and APB from the masts.
On this layout the difference is small: the main is CTC throughout with no intermediate
signals, and the three `ABS` blocks are a way of saying "the dispatcher's routes stop
here". The reading for an importer: `CTC` becomes `GCOR_RULE_10`; `ABS` on undetected
track becomes yard limits or other than main track. Which of the two is a question for
the owner of the layout. A layout with real `APB` blocks would test this harder.

*Owner's note, 2026-12-04.* CTC is not an alternative to ABS or APB. It is a layer on top:
control points and a block signal system exist first, and CTC turns their signals into
movement authority. So two questions are in play, and they are independent:

| Question | Answers |
|---|---|
| How is a train protected? | no block signals, ABS, APB |
| How does a train get authority to move? | signal indication (CTC), track warrant, DTC block, yard limits, timetable and train order |

CATS conflates the two in one `DISCIPLINE` field, and its author says so: the research
notes that to get prototype behaviour a modeller must mark OS sections `CTC` and the
blocks between them `APB`. Codeline's prose (Codeline.md §1) also lists them side by side
as regimes. The data model is nearer the layered view than the prose is: the stated
policy is the authority rule (GCOR 10, 14, 16, 6.13, 6.28), and ABS or APB is derived
from the masts (ADR 0013). Seth's layout cannot test the distinction, because it has no
signals between control points.

**D-2. Aspects.** CATS maps 30 rule slots to head colours, per template. Codeline gives a
mast a rulebook and a head model and derives the rest. Seth's six templates are one
rulebook plus per-mast limits: three variants exist to make certain masts show a less
favourable aspect for the same rule. Translating a template into "this rulebook, this
head model, this ceiling" is a judgement, not a lookup. It can be checked: derive the
aspect table from the Codeline statement and compare it with the template.

**D-3. Who drives a switch.** In CATS the fascia switch asks the computer, and the computer
throws the points if a block-wide permission allows. In Codeline the crew's lever asks the
field unit, under an electric lock or no lock at all. The shape is the same (the lever
asks, it does not drive). The permission model differs.

**D-4. The panel is the model.** CATS has one grid for picture and topology. Codeline keeps
them apart. The import direction is the easy one: take topology from the grid, and offer
the grid as a starting geometry. Nothing in the vital data should carry a grid coordinate,
except as the opaque id of an unnamed track row.

**D-5. Logic outside the model.** Seth's Logix does four jobs that CATS could not: a staging
track selector, repeater lamps for a remote panel at Diridon, a switching signal tied to
the `F040` lock, and a relay test. In Codeline these are a `CONTROL` with a ladder, `LAMP`
appliances, an electric lock, and nothing. Each is a recognisable pattern, and none can be
translated without recognising it. Where CATS reads an internal name (`IS.STAGING.2`,
`CATS.TO.M019`), the truth is in the Logix file, not the CATS file.

**D-6. Where names live.** CATS switches have no names; JMRI user names carry them. Codeline
requires a name on every appliance. The importer must join the two files on the JMRI
system name before it can name anything.

## 7. Where CATS might change Codeline

Candidates only. Each needs a decision.

1. **A source-neutral vocabulary for `given`.** Keys such as `CP Name`, `TC` and `Style` are
   KiCad field names. A second writer either imitates them or the schema names the facts
   in its own terms.
2. **Opaque track ids from any source.** A grid coordinate and edge (`36,8,RIGHT`) is as
   good an id as a UUID. The rule should be "stable and opaque", not "a UUID".
3. **A switch whose crew asks the field unit under dispatcher permission,** if Seth's answer
   shows that neither `locked` nor `dual` describes it.
4. **Synthesised feedback as a stated fact,** so that a file says plainly "this switch has
   no point contacts" and not only by the absence of a binding.
5. **Regime words that are not GCOR-prefixed.**
6. **`provenance` for more than one source type.**
7. **A rulebook assembled from an aspect table,** as the inverse of D-2, for layouts whose
   owner has already chosen their aspects.

## 8. Open questions

Seth's answers, relayed by the owner on 2026-12-04:

| Question | Seth's answer |
|---|---|
| Does a fascia switch need Track Authority? | Yes, and it is the rule of the railroad. Turnouts to controlled sidings are dual control, and the dispatcher grants authority in software. Turnouts to industry spurs are generally locked: the dispatcher must grant authority and cannot throw them. |
| `OD-` and `BK-` | `OD` is "occupancy detector"; Chuck called them `TC`, so the language is mixed. Not sure about `BK`. |
| `OS` | A detected switch, usually no longer than the switch itself, "never enough room to hide a train". |
| `NI010` or `NI023` | It is really `NI10`. The name was changed half way and never finished. |
| "MP5 at East Hearst" | A reminder of the first Tortoise replaced by an MP5 machine. The label may be changed back. |
| Name letters | By subdivision: `F` Oakland, `M` Milpitas, `N` Niles, then the milepost. `IT` is an internal turnout. `FS` is a fascia control. |
| Switch feedback | Generally none. C/MRI polling leaves no doubt that the command arrived, and failures are very rare (three Tortoises over time, one power supply once). |
| Time locking | Not implemented. Ten or twenty seconds "would be nice, just to make the DS stop and think". |
| The `ABS` blocks | Not remembered; perhaps for Diridon. (The file has them on undetected yard and industry track.) |
| Node 20 | Confirmed: mostly an intelligent repeater, so that hidden Diridon can be watched in one place. |
| Staging throat | "A model railroad thought": select a track, and if the dummy mast is better than Stop the exit shows Restricting. The rotary switch is read on two inputs (`CS` 17 and 18) in Gray code, because polling was too slow for plain binary. |
| `F040` | A switching signal. It lets the local work the long Radum spur with the main as a lead, and keeps `F039` from clearing if the local vanishes into the spur. |
| `M005` and `M009` | Two or three miles apart on the prototype, about an inch apart on the model. |

What Seth added that we did not ask:
- **The file is not generic CATS.** Steve Williams ran a script that reordered the XML
  after each change in Designer. An importer must not rely on the order of elements.
- A few power switches exist only because the turnout is hard to reach, and one or two go
  through C/MRI because they were once controlled. He names the crossover from Hearst to
  the MOW spur as possibly one, and "the NCRY switch behind P-Town is definitely funky".
  `TO.NCRY.Back` is one of the three open `dual` switch points in D4 §9.2.
- He is open to upgrading, perhaps with cpNode hardware, but wants to "test with the
  least disruption possible". "More formalized locking would ultimately be good."

What this settles:
- The classification in D4 §9.1 (`dual` for sidings, `locked` for spurs, both released by
  the dispatcher's authority) is the railroad's own rule, not only CATS's behaviour.
- An `OS` circuit here is a true OS. The non-OS case (D4 §9.1) applies to the switches
  that stand in longer blocks.
- No feedback is a deliberate choice. For Codeline that is synthesised feedback in the
  proxy, stated in the file (G1).
- Time locking has no value to import; Codeline's default would apply, and Seth would
  welcome it.

Seth later said he could not find `ASSISTANCE` or `BK`, and that neither looks like a
CATS or JMRI term. Where they are:

- `ASSISTANCE="true"` is an attribute on two `HEADSTATES` elements in
  `seth-cats-41.xml`: line 2690 (head `SH.M009.B`) and line 3241 (head `SH.M009.AB_1`).
  The other 56 `HEADSTATES` do not have it. It is a CATS term, answered from the source:
  `cats/layout/items/HeadStates.java` reads it as "software assistance", meaning CATS
  itself times the flashing of that head (it builds an `SWSignalHead` and turns on
  `FlashRate`) instead of leaving flashing to the JMRI signal head. CATS's own test file
  `CTC-Tests/Mixed-ABS.xml` uses it too. In designer it is presumably a check box on the
  signal's head; I have not confirmed its label.
- `BK-` is a prefix on two block names (CATS) in `seth-cats-41.xml`: `BK-North-San-Jose`
  (line 3555, station San Jose, detector `CS3006`) and `BK-Diridon` (line 3753, station
  Diridon, detector `IS4003`). It is Seth's naming, not a CATS or JMRI term. Its meaning
  is still unanswered; my guess is plain "block", for the two staging ends that are
  neither `OS` nor `OD`.

The connection profile has since been supplied (§5.3).

For us, settled in discussion on 2026-12-04 (details in `D4-cats-logic-inventory.md` §9):
- Track authority is not a value of `Authorization`. It is an overlay: a lasting hold over
  a named block, granted and removed by the dispatcher, on top of a stateless base rule
  for a dual-control power switch.
- Seth's motor switches with a fascia input are `dual` (sidings) or `locked` (spurs).
- A switch may be drawn without an OS circuit of its own. The circuit that covers it then
  locks office demands and not the crew's lever.
- Ownership of an appliance is logical. A sensor may have many readers; a commanded
  appliance has exactly one commander (owner confirmed).

For us, answered by the owner on 2026-12-04:

1. **Protection and authority are separate, and the docs should say so.** Protection is
   the vital logic in the field unit. Authority is the dispatcher's permission. They work
   together: the dispatcher cannot override protection, and protection alone conveys no
   authority.
2. **An interlocking is one or more control points treated as a unit.** On a US&S CTC
   machine it was one control point per switch, because of the technology. With an
   unconstrained digital code line and microprocessor field units those limits are gone,
   and the question becomes one of maintainer or control jurisdiction. CATS in effect
   treats Seth's whole layout as one CTC interlocking.
3. **"Which control point commands a spur switch" was the wrong question.** The question
   is which field unit controls it. A switch with signals protecting it is itself a
   control point. And since this layout is C/MRI based, nothing prevents all of it running
   in one process, as one field unit talking directly to the C/MRI host. (The related
   blind spot is plocher/Codeline issue 5.)
4. **The first slice falls out of the above.** My reading: the unit of import is the whole
   layout as one interlocking under one field unit, so a slice is cut by depth (track,
   then switches, then signals, then bindings) and not by control point.

For us, still open:

5. Does the importer imitate the KiCad vocabulary first and generalise later, or the
   reverse? The owner asked for my thoughts:
   - Imitate where the vocabulary describes the railroad: track pieces, joints, links,
     the pins `C`, `N`, `R`, `approach` and `governed`, masts with `signal`, `heads` and
     `facing`. That inherits the derivation and its diagnostics at once, and each misfit
     it reports is evidence of where the model is KiCad-shaped.
   - Do not imitate where the vocabulary describes KiCad: UUIDs as ids (use grid
     positions), `provenance.sourceType`, glyph geometry.
   - Write `Authorization` and `Operation` directly, not the retiring `Style`, once the
     file accepts them.
   - Leave the new concepts (named blocks for authority, a switch with no OS of its own)
     out of the file until Codeline defines them. Report them beside the file meanwhile.
   - So: imitate first, keep a list of misfits, generalise only where a misfit is real.

   *Owner's reply, 2026-12-04:* imitate where it makes sense, otherwise invent. The test
   is that the resulting JSON file is correct and self-consistent.
   - **Geometry is not to be dropped.** The KiCad track plan was designed to serve as the
     model board of an office machine. CATS's panel does the same, with other symbols and
     attributes. Both must end in a file that can draw the board. So the CATS grid becomes
     the file's geometry, in whatever form is correct.
   - **Grid positions as ids are fine**: they are just as unique as UUIDs.
   - **Authority blocks: agreed**, they wait for Codeline to define them.
   - **A switch with no OS of its own already exists on SPCoast: the derails.**

   What the SPCoast file shows for that (read only, `tools/spcoast.layout.json`, Corporal):
   switch `827` states `given.TC = 827T1` and gets `derived.osCircuit`. Its derail `827D`
   states no `TC`; it gets `derived.track = 827T1`, the circuit its track lies in, and no
   `osCircuit`. So the model can already say both things: an OS circuit is stated, and
   the covering circuit is derived. The non-OS switch needs no new vocabulary in the file.
   What the engine does with a switch that has a covering circuit and no OS circuit is the
   part to check.

   *Corrected after the first import run (§10):* that holds only for a derail. For any
   other switch that states no `TC`, the donor's derivation still writes the circuit it
   stands in as `derived.osCircuit`. So the difference is visible in `given` (a `TC` is
   stated or not) and lost in `derived`.

   *From the other session, 2026-12-04:* `tools/station_file.py` now takes
   `given.Authorization` and `given.Operation` at their word when a switch states either.
   Both must be stated, in lowercase; `controlled` or `dual` with `manual` is refused;
   `Style` is not read for such a switch. The importer writes the two properties directly.

## 9. A first sketch of the importer, for discussion

Not a plan. It only names the stages that the evidence above implies.

1. **Join** the CATS file and the JMRI file on system names. Do not rely on the order of
   elements: Seth's file was reordered by a script.
2. **Rebuild** the track graph from the grid; cut it at block (CATS) boundaries.
3. **Name** appliances from JMRI user names; group them into control points by the name
   (`TO.F038`, `OS.F038`, `SH.F038.A` belong to `CP.F038`). A track circuit between
   control points is stated once and read by whoever needs it. A commanded appliance with
   no control point in its name is reported as missing an owner.
4. **Classify** switches; find gangs.

   | In the CATS file | `Authorization` | `Operation` |
   |---|---|---|
   | motor, fascia input, no `SPUR` | `dual` | `power` |
   | motor, fascia input, `SPUR` | `locked` | `power` |
   | no motor | `uncontrolled` (to be confirmed) | `manual` |

   State for each switch whether it has an OS circuit of its own (its block is an `OS.`
   block) or stands in a longer one.
5. **Translate** signals: masts, heads, facing; templates into rulebook, head model, ceiling.
6. **State** regime on track, and name the blocks an authority can be granted over. The
   file's vocabulary for this does not exist yet.
7. **Bind** to C/MRI proxies: one serial transport, six nodes by address with the type each
   answers as (§5.3). Switch feedback is synthesised in the proxy, and stated as such.
8. **Recognise** the Logix patterns, or report them for a person.
9. **Write** `given` and `relations`; run the existing derivation; read its diagnostics.
10. **Report** what the track plan leaves open: each `dual` or `locked` switch with a leg
    that reaches undetected track before a facing signal (D4 §9.2), where an overlay is
    needed.

Stages 1 and 2 already run as a throwaway script in this study, kept here as
[cats_topo.py](cats_topo.py), and stage 10 as [cats_legs.py](cats_legs.py). The Hearst west end
(`CP.F038`) would make a good first control point: one switch, three signals, four blocks.

## 10. The first slice, run on 2026-12-04

`tools/cats_import.py` (in Codeline's `tools/`, on the owner's word) writes the track of
Seth's layout as one interlocking. Its header says what it reads and how.

```bash
uv run python tools/cats_import.py docs/research/seth-cats-41/seth-cats-41.xml docs/research/seth-cats-41/StagingLogix8.xml --name SethCATS41 -o build/SethCATS41.layout.json
```

What it wrote: 31 switches, 40 track circuits, 58 joints, 14 ends, 45 rule signs and 301
track runs as geometry. The name `SethCATS41` is a working name; the files give none.

What happened downstream:

| Check | Result |
|---|---|
| Schema `layout-model/v3.4.0` | valid, no errors |
| Donor derivation (`FieldUnit-Subdivision/tools/layout_model/derive.py`) | ran; 48 pieces of track, 45 under GCOR Rule 10, 3 with no regime |
| Errors | 71 `control_point.unreached`: one for every appliance, because none states a CP Name |
| Missing | 3 `regime.none`: the three `ABS` blocks (CATS) |
| `make check` in Codeline | passes (the importer is not yet part of it) |

What the run taught:

1. **A track-only file is not accepted cleanly.** D1 §5 says a track-only import is a
   legitimate first slice. The derivation reports every appliance without a control point
   as an error, not as missing. Either the next slice (control points) comes before
   anything else, or that rule is too strict for a second source.
2. **CATS block names are not unique.** `OS-E-Hearst` is on two separate blocks with two
   detectors, whose JMRI names are `OS.F039` and `OD.Pleasanton`. The importer therefore
   names a track circuit by the JMRI user name of its occupancy input. This also puts the
   two Radum spur switches in `OD.Pleasanton`, a longer circuit, and not in an OS.
3. **Three "switch points" are not switches.** At (9,15), (13,15) and (33,15) the file has
   a `SWITCHPOINTS` with one route. They are read as plain track. Seth's layout has 31
   switches, not 34. Earlier counts in this file and in D4 that say 34 include them.
4. **A name may not hold a slash.** `OD.Milpitas.A/D` is written as `OD.Milpitas.A-D`.
5. **The crossover `M010` is written as a gang**: `M010` and `M010A`. Which point is the
   leader is the importer's choice, and it is reported.
6. **A track end must state a Kind.** The files do not say what lies beyond an end, so
   all 14 are written as `BUMPER`, and reported.
7. **Codeline has no derivation of its own.** The importer is in Codeline, but `derived`
   can only be computed by the donor's code, which also needs a newer Python than
   Codeline's tools use. Checked here with a throwaway script, not committed.
8. **`derived.osCircuit` does not tell an OS circuit from a covering circuit** (see the
   correction in §8).

Not done in this slice: signals, control points, bindings, glyph placements, and a
scenario in `make check`. A scenario needs input files in the repository, and Seth's files
are not committed.

### 10.1 After the first run: the owner's rulings and the planning session's answers

Owner, 2026-12-04:
- The layout's name is `UP-Oakland-Sub`. If a control point name is needed, `NUMI`.
- Names come from the JMRI tables: the user name, falling back to the system name. That
  makes the JMRI tables the one source of names shared by the CATS and Codeline worlds.
- A switch with no OS circuit must not be given one: "If there is no OS TC, making the
  data model say there is is a lie."
- Seth's files may be committed. They are, and the importer has a scenario:
  `scenarios/cats_import.py`, part of `make check`.
- Open, raised by the owner: should the file carry a documentation attribute for
  provenance (where a fact came from, what the importer chose)? My view: yes, in
  `provenance` as notes tied to an entity's path, not in `given`; it needs a schema change.

From the planning session (which owns the derivation and `tools/station_file.py`):

| Question | Answer | Tracked as |
|---|---|---|
| `osCircuit` on a switch with no OS | confirmed in the code; to change so that `osCircuit` is written only when stated | FieldUnit-Subdivision issue 165; Codeline issue 7 |
| A file with no control point | with no house nothing is reached; one house and `CP Name` on the appliances works today; the intended statement is the owner's ruling | FieldUnit-Subdivision issue 166 |
| Does the derivation read `Authorization` and `Operation`? | no, only the switch word in `Style`; do not write `Style` as a workaround | FieldUnit-Subdivision issue 162 |
| Which schema to target | 3.6.0 once bindings are written, upper-case keywords; 3.4.0 is right for track only until PR 163 merges | Codeline issue 6 |
| Where the derivation lives | not decided (Roadmap open question 2); call the donor's for now, do not copy it | |
| Track end Kind, slash in a name | `BUMPER` with a report is a fair default; replacing the slash is right, since ids and MQTT topics use it | |
| A dark block loses its name | owner, 2026-12-04: a named end would be a bandage; the model must name track whatever its regime or appliances, and DTC and TWC need named blocks and tracks | Codeline issue 8 |

With `--control-point NUMI` the importer writes one house that owns every appliance. The
donor's derivation then reports no error on the file: only the three `regime.none` at
missing remain.

### 10.2 The derivation is in Codeline (2026-12-04)

The planning session harvested the derivation into Codeline and applied the owner's
rulings (commits `5fb031f`, `4dc276f`, `9f49d8c`). The owner's rulings, as relayed:

- **House** (FieldUnit-Subdivision issue 166): one explicit main house, `NUMI`. An
  appliance with no CP Name belongs to the single house of its interlocking. Tested on
  Seth's layout: the house alone reaches all 71 appliances.
- **Switch without an OS** (issue 165): the derail's form, `derived.track` and
  `derived.circuits.track`, and no `osCircuit`.
- **`Authorization` and `Operation`** (issue 162): approved; the grammar reads them.

The importer now writes schema `layout-model/v3.6.0` and only the house. The result is
derived inside Codeline:

```bash
uv run python tools/derive_layout.py build/UP-Oakland-Sub.layout.json -o build/UP-Oakland-Sub.derived.layout.json
```

| Finding | Count | Meaning |
|---|---|---|
| error, warning | 0 | |
| info `regime.limits` | 1 | which regimes the interlocking's limits lie under |
| missing `switch.lever` | 24 | a powered switch has no office lever yet |
| missing `switch.lock.local` | 24 | a powered switch has no crew's lever or lock yet |
| missing `regime.none` | 3 | the three `ABS` blocks (CATS) |

- `Radum.Lead` derives `track = OD.Pleasanton` and no `osCircuit`; `F039` derives
  `osCircuit = OS.F039`. The lie of §10 item 8 is gone.
- The 48 `switch.*` findings show the grammar now sees the `dual` and `locked` switches
  as powered. They are the list of work for the slices that add levers.
- `scenarios/cats_import.py` now also derives the file and checks these points.

Not built yet elsewhere: `tools/station_file.py` reading 3.6.0 (Codeline issue 6), so no
station file can be made from this output; the engine's part of the OS rule (Codeline
issue 7); upper-case keyword values (FieldUnit-Subdivision issue 164).

## 11. The second slice: signals (2026-12-04)

The importer now writes Seth's 45 signals as masts. All 45 stand at a block (CATS)
boundary, so each lands on a joint the first slice already wrote.

| What | Count | How it is read |
| :--- | :--- | :--- |
| Joints with one signal | 43 | Kind `IRJ_SIGNAL`, sides `governed` and `approach`, `relations.mast` |
| Joints with two signals back to back | 1 | Kind `IRJ_SIGNALS`, sides `A` and `B`, `relations.masts` (`M005.AB` and `M009.AB`) |
| Joints with no signal | 14 | Kind `IRJ`, as before |
| Masts | 45 | all `CONTROLLED`; 24 with one head, 21 with two |

How each fact is read:

- **Governed side.** A CATS signal on a section's edge governs entry into that section
  through that edge. The joint's `governed` side is the signal's own section.
- **Facing.** The way such a train moves: a signal on a `LEFT` edge faces `RIGHT`. Two
  signals (`F044.B`, `NI020.B`) are on vertical track; they face the way the track first
  turns beyond them.
- **Kind.** A signal with a panel icon is `CONTROLLED`. CATS itself makes a control point of
  exactly these (`EdgeBuilder`: an icon makes a `CPEdge`, a physical signal with no icon
  makes an `IntermediateEdge`). Seth has no intermediates.
- **Name and heads.** The CATS signal name is the mast's name; the letters after its last
  dot are the head letters (`F044.AB`: `A,B`).
- **Style.** `single` or `double`, by the number of heads. Seth's template names (`dwarf`,
  `single-low`, `dbl with low dwarf`, ...) are free text and are not read.

Reported, not hidden:

- **No `signal` number.** The model's `given.signal` is a desk lever's number, digits only.
  A CATS signal has a name (`F044`) and no lever, so no mast states one. This is the open
  question of this slice; see below.
- **`F043.A` is on two signals.** The second has heads `SH.F043.AB_0` and `_1`, so it is
  written as `F043.AB`. Probably a slip in the CATS file.
- **East meets West at `F043`.** See §11.1.
- **`SG.STAGE.ENTRY` has no physical signal**, only a two-lamp panel icon.
- **The four `Stage-Exit-n` signals** have no head letter in their names; written as `A`.

Not carried, on purpose: `ASSISTANCE` and any flash rate (the mast's generic top end owns
flashing; Codeline issue 10).

The derivation's findings on the result: 0 errors, 0 warnings, 1 info, 110 missing.

| Finding | Count | Meaning |
| :--- | :--- | :--- |
| `mast.device` | 45 | no field device is bound to the mast yet (the bindings slice) |
| `switch.lever`, `switch.lock.local` | 24 each | as before |
| `switch.home` | 14 | a way into a dispatcher's switch from an end of track passes no signal |
| `regime.none` | 3 | as before |

The 14 `switch.home` findings are the derivation's own count of what D4 §9.2 called open
legs, now made from the signals in the file and not by my throwaway walker.

Open after this slice:

- What a mast's `signal` is when the office has no levers (the question put to the owner).
- Whether anything reads `facing` along a stretch of track between control points
  (Codeline issue 12).
- Head devices and bindings (slice 3).

### 11.1 Facing at the wye: East meets West (2026-12-05)

`F043`, `F044` and `NI020` are the three switches of a wye; each is an ordinary switch
with one C and two legs. `F043`'s C is the stem to Pleasanton; its N leg goes to `F044`
and its R leg to `NI020` (the owner: "CP F043 as the common facing points end, with CP
F044 and CP NI020 as the N and R routes").

I first reported `F043.AB` as having no left or right to face. That was wrong about the
track and the fault was the importer's: CATS gives a signal no direction letter, so the
importer reads the direction off the page, and here the track runs up the page into the
points.

What was agreed with the owner:

- **Relative is enough.** `LEFT` and `RIGHT` are the two names, as on a panel lever. No
  absolute direction is needed.
- **It need only agree within one control point.** At a switch the mast on the points
  side faces one way and the masts on its two legs face the other.
- **A wye cannot agree everywhere.** It is the "reverse loop" of model railroading, with
  the balloon track: the place where "East meets West". The prototype did the same: each
  control point of a wye named its signals by timetable direction, with its own lever.

What the importer does now:

- A signal on vertical track faces the way the track first turns beyond it; where the
  track divides at once, the way its train came from. `F043.AB` faces `LEFT`: the stem
  runs off to the right (west on Seth's plan).
- Where the masts on a switch's two legs disagree with each other, they are set opposite
  to the mast at its points, and that is reported. On Seth's layout this changes one
  mast: `F043.B`, drawn moving left, is written `RIGHT`.

The cost: on the West Leg of the wye, `NI020.B` and `F043.B` both say `RIGHT` while
facing each other. That is the one turn of the wye, in the open.

### 11.2 The railroad behind the plan (owner's context, 2026-12-05; to confirm with Seth)

The owner's account: the layout compresses about 22 prototype miles of the East Bay, set
in 1999, into a folded dogbone. It combines parts of three Union Pacific subdivisions
(Oakland, Niles, Milpitas) into one CTC corridor. East and north are to the left of the
plan (Pleasanton, Radum); west and south to the right (Milpitas). Hidden staging stands
for the Niles Sub and the Milpitas/Coast Sub beyond.

The CATS file agrees, read from each block's `STATION` and its grid position:

| Part of the panel | Left to right | Mileposts in the names |
| :--- | :--- | :--- |
| Upper (rows 2 to 9) | Staging, Trevarno (the wye), Altamont, Hearst, Pleasanton, Niles, Irvington | `F057` at the left, `F044`, `F043`, `F039`, `F038`, `F030` at the right: they rise to the left (east) |
| Lower (rows 15 to 18) | Nummi, Warm Springs, Milpitas, San Jose, Diridon | `M004` at the left to `M019` at the right: they rise to the right (south) |

Two things follow, both my reading:

- **The names already carry a direction.** Within each letter the milepost rises one way
  along the track. Where a signal's name has a milepost, "towards the higher milepost" is
  a direction the file states, with no need to read the page.
- **The top row to the right of the wye is probably not the main.** Its blocks are named
  `North Back`, `Back Connector` and `Berryessa`. The `F` mileposts run from Niles
  (`F030`) through Hearst (`F038`, `F039`) up the stem to `F043`, then left through `F044`
  to Altamont (`F057`) and staging. That makes the stem and `F043`'s normal route the
  main, and the right-hand route the reverse loop, which matches the owner's reading that
  the left route is the high-traffic one.

Questions for Seth, as of 2026-12-05:

- **Open:** which track is the main at the wye.
- **Open:** whether the second signal named `F043.A` (on the vertical track below the
  points of `F043`, with heads `SH.F043.AB_0` and `_1`) should be `F043.AB`. Both are
  drawn in red on `seth-cats-41-trackplan.svg`.
- **Answered (owner):** timetable west and south are to the right of the plan (Milpitas),
  east and north to the left (Pleasanton, Radum).
- **Answered (Seth):** `BK` has no meaning he knows of. In the file it is only the start
  of two block (CATS) names, `BK-North-San-Jose` and `BK-Diridon`, the two blocks at the
  right-hand end of the lower line. Nothing else refers to those names. Their detectors
  have ordinary JMRI names (`OD.North.San.Jose`, `IS.Diridon.front`), and those are what
  the importer uses, so `BK` never reaches Codeline. He could rename the two blocks to
  match his `OD-` names, or leave them.

`seth-cats-41-trackplan.svg` is drawn by `cats_plan_svg.py` in this folder, with every
signal and switch name written on it.

### 11.3 The plan as sheets (2026-12-05)

The track plan is drawn with every name on it, as a way to show Seth the gaps and
inconsistencies where they are. The owner asked for it cut into sheets like SPCoast's:
each cut on the track between control points, so that a control point is whole on one
sheet and the connection to the next sheet is named.

![Overview of the sheets](pages/plan-overview.svg)

| Sheet | Holds |
| :--- | :--- |
| [1. Staging](pages/plan-1-staging.svg) | the staging tracks and their throat |
| [2. Altamont and North Back](pages/plan-2-altamont-and-north-back.svg) | `F044`, `NI020`, `NCRY.Back`: the top of the wye |
| [3. Radum wye](pages/plan-3-radum-wye.svg) | `F043`, `Radum.Sand`, `Radum.Lead`: the stem of the wye, to Pleasanton |
| [4. Hearst](pages/plan-4-hearst.svg) | `F039`, `F038` and the siding |
| [5. Back Connector and Berryessa](pages/plan-5-back-connector-and-berryessa.svg) | `NI010` |
| [6. Niles](pages/plan-6-niles.svg) | `F030`, `NCRY.Niles`, `Niles.Industrial`, `Pabrico` |
| [7. Nummi](pages/plan-7-nummi.svg) | `M004`, `M005` and the industrial tracks |
| [8. Warm Springs](pages/plan-8-warm-springs.svg) | `M009` |
| [9. Milpitas](pages/plan-9-milpitas.svg) | `M010`, `M012`, the yard |
| [10. San Jose and Diridon](pages/plan-10-san-jose-and-diridon.svg) | `M019` |

What the drawing is, and is not. It is the CATS panel's own grid: every tile is where CATS
Designer put it. The connections between tiles are read as track, and that is how a sheet
knows which sheet a track leaves for. Nothing lays the plan out afresh from the
connections, as the SPCoast sheets are drawn. The sheets are windows cut from the one
picture, listed in `seth-cats-41-pages.txt`.

One cut is not on open track: sheets 7 and 8 meet at the joint where `M005.AB` and
`M009.AB` stand back to back, because those two control points share that joint.

### 11.4 Questions and gaps, shown on the plan (2026-12-05)

The owner's idea: the importer is in effect linting Seth's layout, and the plan is the
place to show what it finds. `seth-cats-41-findings.txt` lists each question or gap with
the tile it is at. Each gets a numbered orange ring on the overview and on its sheet, and
its text is printed below. There are 11 now: two questions (the main at the wye, the
second `F043.A`) and nine things Seth may wish to regularize (a station spelt two ways, a
stale block name, a panel-only signal, signal names with no head letter, one block name on
two blocks, a typo, a slash in a name, the `BK-` names, three single-route switch points).

The list is kept by hand. The importer's own "Invented or not stated" notes are the
natural source for it, and making the importer write this file is not done.

### 11.5 The review written for Seth (2026-12-05)

The findings are now a report for Seth: [UP-Oakland-Sub-layout-review.md](UP-Oakland-Sub-layout-review.md).
It is written in his words and says nothing of Codeline's model. The list grew from 11 to
17 and was renumbered, so the numbers in §11.4 are superseded: two questions (1, 2),
eleven things to tidy (3 to 13) and four operating notes (14 to 17). The order of
`seth-cats-41-findings.txt` is the report's numbering; keep the two in step.

New since §11.4, all read from the files while making the report's tables:

- `OS-MI017` is the block (CATS) of `M019`, a second stale milepost beside `OS-NI023`.
- `OS-M011` is the Milpitas main and holds no switch; `West Leg Wye` is the OS of `NI020`.
- Three of the eight undetected blocks (CATS) are `ABS`; the other five are `CTC`.
- The staging crossover is two motor commands (`CT21`, `CT22`) on one fascia input (`CS21`).
- The lock lights are on `Radum.Lead`, at tile (26,8).

The report's appendix is printed by `cats_review_tables.py` in this folder:

```bash
uv run python docs/research/seth-cats-41/cats_review_tables.py docs/research/seth-cats-41/seth-cats-41.xml docs/research/seth-cats-41/StagingLogix8.xml docs/research/seth-cats-41/seth-cats-41-pages.txt
```

A finding about the whole layout has no tile in the findings file and no ring: the
overview lists it as such.

### 11.5 A mast's signal is a name (2026-12-05)

Codeline issue 11 is implemented in the layout model as schema 3.7.0 (the planning
session, commit ca8324f): a mast's `signal` may be any name, and the digits-only rule and
the "no desk lever" finding are asked only where the office is a lever machine.

The importer now writes schema 3.7.0 and states `signal` on every mast: the name without
its head letters (`F044.AB`, `F044.A` and `F044.B` are the three masts of signal `F044`;
`M010` has four). A signal whose name gives no head letters (`Stage-Exit-4`,
`SG.STAGE.ENTRY`) is its own signal under its whole name. The derivation finds no letter
on two masts of one signal facing one way.

The office: the owner's ruling is that CATS is the office unit of Seth's layout, not a
US&S machine with columns. The importer states one office unit, named `CATS`, of Style
`Digicon` (the owner's words for both, 2026-12-05), and nothing else in it: no columns and
no levers. Gangs are still read from names as digits plus a
letter (Codeline issue 13), which will matter for `M010` and `M010A`.

Owner's review, 2026-12-05:

- The slash in `OD.Milpitas.A/D` is not a finding for Seth. It is something the importer
  must deal with, and does. It was removed from the report.
- The three single-route switch points read like SPCoast's hand-operated switches in dark
  track: no part in the logic or the office, but a record of where a crew does work. The
  report now puts that reading to Seth for confirmation.
- The report must not leak the importer ("the import writes..."). Where an answer is
  asked for, it says what Codeline would use the answer for.
