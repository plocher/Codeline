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

1. **The real railroad's shape.** Only the panel picture exists. No lengths, no geometry.
2. **Mileposts as data.** They exist only inside names and labels.
3. **Direction.** East and west are two labels on the panel. No signal or track says which
   way it faces except by where its icon points.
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
| G2 | `Authorization` is underdetermined | every powered switch has a fascia request, dispatcher-worked or not | ask Seth what permission a crew needs; may need a value Codeline lacks (see D2) |
| G3 | `Operation` is not stated | CATS has no such notion | default `power` where there is a command, `manual` where there is none |
| G4 | No direction on masts | names are `SH.F038.AB`, no `E` or `W` | derive from panel orientation and the East and West labels; confirm per line |
| G5 | No timers | all eight counters are zero | take Codeline's layout defaults |
| G6 | No office | CATS is a screen | generate a default office (one column per control point), or leave it out at first |
| G7 | No node definitions | absent from all three files | ask Seth for the JMRI connection profile |
| G8 | Interlocking membership is not stated | CATS has control points, but no grouping of them | one interlocking per control point as a first rule; `M010` and the wyes need a look |
| G9 | Undetected track between detected blocks | 9 undetected blocks (CATS) | state as track with no circuit and a yard or industry regime |

## 6. Differences: the same thing, conceived differently

**D-1. Regime.** CATS sets a discipline per block (CATS), from `CTC`, `APB`, `ABS`, `DTC`
and undefined. Codeline states a rule on track and derives ABS and APB from the masts.
On this layout the difference is small: the main is CTC throughout with no intermediate
signals, and the three `ABS` blocks are a way of saying "the dispatcher's routes stop
here". The reading for an importer: `CTC` becomes `GCOR_RULE_10`; `ABS` on undetected
track becomes yard limits or other than main track. Which of the two is a question for
the owner of the layout. A layout with real `APB` blocks would test this harder.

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

For Seth (asked, awaiting reply):
- Can a crew throw a dispatcher-worked switch from the fascia at any time, or only under
  some permission? How are the fascia switches wired?
- Is `OD-` an optical detector and `BK-` a current-sensing one, as we assume?
- `TO.NI010` is paired with `FS.NI023` in block `OS-NI023`: which name is current?
- The comment "MP5 at East Hearst" is on the switch in block `OS-W-Hearst`: which is right?
- What does `ASSISTANCE` on two heads at `M009` do?
- Can he supply the JMRI connection profile with the C/MRI node definitions?

For us:
- What is an interlocking on a layout that names only control points?
- Is the first slice track-only (no bindings, no office), or one control point end to end?
- Does the importer imitate the KiCad vocabulary first and generalise later, or the reverse?

## 9. A first sketch of the importer, for discussion

Not a plan. It only names the stages that the evidence above implies.

1. **Join** the CATS file and the JMRI file on system names.
2. **Rebuild** the track graph from the grid; cut it at block (CATS) boundaries.
3. **Name** appliances from JMRI user names; group them into control points.
4. **Classify** switches into `Authorization` and `Operation`; find gangs.
5. **Translate** signals: masts, heads, facing; templates into rulebook, head model, ceiling.
6. **State** regime on track.
7. **Bind** to C/MRI proxies.
8. **Recognise** the Logix patterns, or report them for a person.
9. **Write** `given` and `relations`; run the existing derivation; read its diagnostics.

Stages 1 and 2 already run as a throwaway script in this study, kept here as
[cats_topo.py](cats_topo.py). The Hearst west end
(`CP.F038`) would make a good first control point: one switch, three signals, four blocks.
