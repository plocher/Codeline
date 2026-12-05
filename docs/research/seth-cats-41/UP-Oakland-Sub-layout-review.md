# UP Oakland Sub: a review of the layout as its CATS and JMRI files describe it

Prepared for Seth Neumann. Draft of 5 December 2026.

> Draft for John Plocher's review. Nothing has been sent to Seth.

## 1. Summary

### Goal

Import a CATS and JMRI layout into Codeline, a CTC system under development. The import
follows every track, block, turnout and signal, and matches each one to its JMRI name.
Whatever does not line up along the way is recorded here, together with notes from a
reading of the result against railroad rules and signal practice.

### Sources

Documents provided:

| File | Contents | Used |
| :--- | :--- | :--- |
| `seth-cats-41.xml` | The CATS layout: track, blocks, turnouts and signals, with their C/MRI addresses. | Yes |
| `StagingLogix8.xml` | The JMRI PanelPro file: the names of the sensors, turnouts and signal heads, and the Logix for staging, the Diridon repeaters and the signal at F040. | Yes |
| `UserPrefscatsConfig2.xml` | JMRI window preferences. Nothing about the railroad. | No |
| Two screenshots | The C/MRI connection and node setup in JMRI's Preferences. | Yes |

Discussions:

- Seth's answers of 4 December 2026 to a first round of questions, relayed by John
  Plocher.

Scope: the review covers the layout as these files state it. It is not based on the
physical layout, on CATS running with these files, or on an operating session.

### Findings in brief

- **The layout is sound.** The track joins up end to end. Every signal stands at a block
  boundary. Every C/MRI address in use fits its node. The names follow one scheme
  closely enough that the control point of a turnout, sensor or signal head can be told
  from its name alone.
- **CATS needs nothing changed.** Nothing in this report stops the layout from running
  as it runs today.
- **Two questions that only the layout's owner can answer.** Which track is the main at
  the wye, and whether the second signal named `F043.A` should be `F043.AB`.
- **Twelve things that could be tidied in the files.** They are names, spellings
  and leftovers. None of them changes how the layout operates.
- **Four operating notes.** These are what a rulebook reader notices. They are
  observations, not faults. Where Seth has already said that one is deliberate, the note
  says so and asks nothing.

### How this report is laid out

- Section 2 is the layout as read from the files, for correction where the reading is
  wrong.
- Section 3 lists the findings. Each has a number.
- Section 4 shows the track plan on ten sheets. Each finding is an orange ring on its
  sheet, with the same number.
- Section 5 is one table to mark up and return. Nothing else is needed back.
- Section 6 lists every signal, turnout and block as read.

## 2. The railroad as read from the files

This section is the reading that everything else rests on. A correction here is as
useful as an answer to a finding.

![The whole plan, with the ten sheets outlined and the findings ringed](pages/plan-overview.svg)

The drawing is the CATS panel's own grid: every tile is where CATS Designer put it.
Dotted track has no sensor. An orange ring is a finding of section 3.

### The setting

- Union Pacific in the East Bay, set in 1999: about 22 prototype miles as a folded
  dogbone. This comes from John Plocher's account and from the place names. The files
  do not state it.
- Three subdivisions, named by letter and milepost: `F` (Oakland), `M` (Milpitas) and
  `NI` (Niles).
- East and north are to the left of the plan (Altamont, Radum, Pleasanton). West and
  south are to the right (Milpitas, San Jose).
- The upper line runs from staging through Altamont, the wye at Radum, Hearst and Niles
  to Irvington. The `F` mileposts rise to the left: `F030` at Niles, `F057` at Altamont.
- The lower line runs from Nummi through Warm Springs and Milpitas to San Jose and
  Diridon. The `M` mileposts rise to the right: `M004` at Nummi, `M019` at Diridon.
- The two lines join end to end: Irvington to Nummi, and Berryessa to Diridon.

### The counts

| What | Count | Notes |
| :--- | :--- | :--- |
| Stations | 17 | Staging, Altamont, Trevarno, Radum, Pleasanton, Hearst, Niles Canyon, Niles, Irvington, North Back, Back Connector, Berryessa, Nummi, Warm Springs, Milpitas, San Jose, Diridon |
| Blocks | 48 | 40 with a sensor, 8 without |
| Turnouts | 31 | 25 with a motor and a fascia switch; 4 at staging, worked by the track selector; 2 hand thrown, with point contacts |
| Signals | 45 on the panel | 44 on the layout; 24 with one head, 21 with two. All are at control points. There are no signals between control points. |
| Control points | 13, and the staging throat | `F030`, `F038`, `F039`, `F043`, `F044`, `M004`, `M005`, `M009`, `M010`, `M012`, `M019`, `NI010`, `NI020` |
| C/MRI nodes | 6 | 0, 1, 2, 3, 4 and 20 |

The JMRI file holds 87 sensors, 190 turnouts and 63 signal heads. 140 of the JMRI
turnouts are signal lamps.

### How the turnouts are worked

As Seth described it, and as CATS behaves:

- **Turnouts to controlled sidings are dual control.** The dispatcher lines them. A crew
  can work them from the fascia switch after the dispatcher grants Track Authority on
  the block. There are 18.
- **Turnouts to industry spurs are locked.** The dispatcher cannot line them. A crew
  works them from the fascia switch after the dispatcher grants Track Authority. There
  are 7. CATS marks them `SPUR`.
- **Every one of these 25 turnouts has a motor.** They are crew operated, not hand
  thrown: the fascia switch asks CATS, and CATS moves the points.
- **The staging ladder** (`STAGING.2`, `STAGING.3`, `STAGING.4`, `Staging.Spur`) is lined
  by the rotary track selector through Logix.
- **Two turnouts are hand thrown**, with point contacts that report their position:
  `JPB.Track` and `Yard.Throat` at the Milpitas yard.
- **Two pairs are crossovers.** `M010` is two sets of points on one motor command. The
  staging crossover is two motor commands (`Staging 1-6 XO`, `Staging 6-1 XO`) on one
  fascia switch.

### The C/MRI nodes

From the two screenshots and Seth's notes. Every address the files use fits its node.

| Node | Answers as | Where | Notes |
| :--- | :--- | :--- | :--- |
| 0 | SMINI | Radum, behind the work bench | |
| 1 | SMINI | Radum, behind the work bench | |
| 2 | SMINI | under Milpitas and Nummi | |
| 3 | SMINI | under Milpitas and Nummi | |
| 4 | cpNode | Radum, behind the work bench | once an SMINI, converted as a test |
| 20 | SMINI | Milpitas | a cpNode with a BB-Leo that answers as an SMINI; it runs the Diridon panel |

### Logix

The Logix in `StagingLogix8.xml` is read as doing four jobs:

- the staging track selector, with the rotary switch read on two inputs in Gray code;
- repeater lamps for the Diridon panel;
- the switching signal at `F040`, tied to the lock of `Radum.Lead`;
- a relay test.

## 3. Findings

There are 18. The number of a finding is the number in its orange ring on the plan.
Every finding has the same parts: what was seen, where, why it matters, and what could
be done. Where Seth has already spoken to it, his response is given and nothing more is
asked.

CATS block names and JMRI sensor names are two separate sets of names for the same
track. The import takes the JMRI names. The appendix lists both side by side.

### 3.1 Questions only the owner can answer

#### 1. Which track is the main at the wye

- **Seen.** `F043`, `F044` and `NI020` are the three turnouts of the wye. The normal
  route of `F043` goes left, to `F044`, Altamont and staging. Its reverse route goes
  right, to `NI020`, North Back, Back Connector and Berryessa. The `F` mileposts carry
  on to the left (`F044`, then `F057`). The names to the right are `NI` names.
- **Where.** Sheet 3, ring 1.
- **Why it matters.** The main decides which route a signal's upper head speaks for, and
  which way each signal at the wye faces by the timetable. The files give a normal
  route. They do not say which track is the main.
- **Reading, to confirm.** The main is the stem from Hearst, then the normal route of
  `F043`, then `F044` and Altamont. The route to the right is the connection to the
  Niles Sub.
- **What could be done.** Answer the question. Nothing changes in the files.

#### 2. Two signals are named `F043.A`

- **Seen.** One `F043.A` is on the left leg of the wye, with one head. The other is on
  the stem, below the points of `F043`. It has two heads, and its JMRI signal heads are
  `SH.F043.AB_0` and `SH.F043.AB_1`. At every other control point the signal at the
  points is named `.AB` and the signals on the two legs are `.A` and `.B`.
- **Where.** Sheet 3, ring 2. Both signals are drawn in red.
- **Why it matters.** Two signals share one name. Anything that looks a signal up by its
  name finds the wrong one half the time.
- **Reading, to confirm.** The signal on the stem should be `F043.AB`. The import writes
  it that way.
- **What could be done.** Rename the one signal in CATS Designer. The JMRI signal heads
  already have the right names.

### 3.2 Things that could be tidied in the files

None of these changes how the layout runs. Each is a few minutes in CATS Designer or in
a JMRI table. All of them can be left alone.

#### 3. A station is spelled `Altmont`

- **Seen.** The block `OS-Altamont-Wye` gives its station as `Altmont`. The next block,
  `OD-F057`, gives `Altamont`.
- **Where.** Sheet 2, ring 3.
- **Why it matters.** CATS takes these as two stations.
- **What could be done.** Correct the station on the one block.

#### 4. Two block names carry an old milepost

- **Seen.** The block at turnout `NI010` is named `OS-NI023`. The block at turnout `M019`
  is named `OS-MI017`. In JMRI the sensors are `OS.NI010` and `OS.M019`, and the signals
  are `NI010.x` and `M019.x`.
- **Where.** Sheet 5, ring 4 (`OS-NI023`). Sheet 10, ring 4 (`OS-MI017`).
- **Response on file.** For `NI023`, Seth: it is really `NI10`; the name was changed
  half way and never finished. `OS-MI017` was not raised before.
- **Why it matters.** The dispatcher's panel and the JMRI tables name the same place
  differently.
- **What could be done.** Rename the two blocks to `OS-NI010` and `OS-M019`. Nothing
  else in the two files refers to a block name.

#### 5. The block name `OS-E-Hearst` is on two blocks

- **Seen.** Two separate blocks carry the name `OS-E-Hearst`, each with its own sensor.
  One is the block of turnout `F039` (JMRI sensor `OS.F039`). The other is the long
  block from the wye to `F039`, which holds `Radum.Sand` and `Radum.Lead` (JMRI sensor
  `OD.Pleasanton`).
- **Where.** Sheet 3, ring 5 (the long block). Sheet 4, ring 5 (the block of `F039`).
- **Why it matters.** On the panel the two cannot be told apart by name. The long block
  is not an OS block in Seth's sense: it is much longer than a turnout.
- **What could be done.** Rename the long block, for example `OD-Pleasanton` to match
  its sensor.

#### 6. Two block names say something other than what the block is

- **Seen.** `OS-M011` is the Milpitas main between `M010` and `M012`. It holds no
  turnout, and its JMRI sensor is `OD.Milpitas.Main`. `West Leg Wye` is the block of
  turnout `NI020` (JMRI sensor `OS.NI020`). The west leg itself is the block
  `OD-West-Wye`.
- **Where.** Sheet 9, ring 6 (`OS-M011`). Sheet 2, ring 6 (`West Leg Wye`).
- **Why it matters.** By Seth's own rule an `OS` is a detected turnout, "never enough
  room to hide a train". These two names break the rule in opposite ways.
- **What could be done.** Rename them, for example `OD-Milpitas-Main` and `OS-NI020`.

#### 7. `OD-Nummi-Sidint`

- **Seen.** The block of the Nummi siding is named `OD-Nummi-Sidint`. Its JMRI sensor is
  `OD-Nummi-Siding`, with hyphens. Every other `OD` sensor in JMRI is written with dots.
- **Where.** Sheet 7, ring 7.
- **Why it matters.** It is a typo and an odd one out. Nothing depends on it.
- **What could be done.** Correct the block name. Rename the sensor `OD.Nummi.Siding`
  if the Logix does not use the old name.

#### 8. The two `BK-` names

- **Seen.** `BK-North-San-Jose` and `BK-Diridon` are the only block names that begin
  with `BK`. Their JMRI sensors are `OD.North.San.Jose` and `IS.Diridon.front`.
- **Where.** Sheet 9, ring 8 (`BK-North-San-Jose`). Sheet 10, ring 8 (`BK-Diridon`).
- **Response on file.** Seth: not sure what `BK` stands for; it is not a CATS or JMRI
  term.
- **Why it matters.** It does not, beyond the puzzle. The import never sees `BK`.
- **What could be done.** Rename them to match the `OD-` names, or leave them.

#### 9. The staging exit signals have no head letter

- **Seen.** The four signals are named `Stage-Exit-1` to `Stage-Exit-4`. Every other
  signal name ends in the letters of its heads: `.A`, `.B`, `.AB`, `.BC` or `.D`.
- **Where.** Sheet 1, ring 9.
- **Why it matters.** The head letters are how the rest of the names tell which head is
  which. Here each signal has one head, so nothing is lost.
- **What could be done.** Nothing is needed. Each is taken as a one-head signal.

#### 10. `SG.STAGE.ENTRY` is on the panel and not on the layout

- **Seen.** The signal has a two-lamp panel icon and no physical signal behind it. Its
  name begins with `SG.`, which elsewhere is the prefix of a signal lamp.
- **Where.** Sheet 1, ring 10.
- **Response on file.** Seth, on the staging throat: select a track, and if the dummy
  mast is better than Stop, the exit shows Restricting.
- **Reading, to confirm.** `SG.STAGE.ENTRY` is that dummy mast. It exists so that CATS
  has a signal to clear into staging, and the Logix reads it.
- **What could be done.** Confirm the reading. Nothing changes in the files.

#### 11. Three turnouts with a single route

- **Seen.** At three places the CATS file has turnout points with one route and no
  address. Two are at the ends of the Nummi industrial track. One is at the east end of
  the Milpitas yard. All three are in track with no sensor.
- **Where.** Sheet 7, two rings 11. Sheet 9, ring 11.
- **Why it matters.** A turnout with one route is plain track to CATS. If there are real
  hand-thrown turnouts at these places, the file does not show where their other tracks
  go.
- **Reading, to confirm.** They are left over from drawing, or stand for yard and
  industry tracks that the panel does not show. The import reads them as plain track.
- **What could be done.** Say which it is. To clean up, remove the points in CATS
  Designer.

#### 12. Three blocks without a sensor are marked `ABS`

- **Seen.** Of the eight blocks without a sensor, three have the discipline `ABS`:
  `Nummi Industrial`, `JPB` and `Milpitas Yard`. The other five are `CTC`, like every
  other block: `Sand-Spur`, `Pleasanton-Lead`, `NCRy`, `Pabrico`, `Niles Industries`.
- **Where.** Sheet 7, ring 12 (`Nummi Industrial`). Sheet 9, two rings 12 (`JPB`,
  `Milpitas Yard`).
- **Response on file.** Seth: not remembered; perhaps for Diridon.
- **Why it matters.** In an `ABS` block CATS honours a fascia switch without Track
  Authority. None of these three blocks holds a turnout with a fascia switch, so no
  effect was found.
- **What could be done.** Leave them, or set all eight alike. A statement of what the
  three are by the rules (yard limits, or other than main track) would be welcome.

#### 13. Two signal heads at `M009` are flashed by CATS

- **Seen.** `SH.M009.B` and `SH.M009.AB_1` have `ASSISTANCE="true"` in the CATS file. The
  other 56 head entries do not. The term is CATS's "software assistance": CATS itself
  times the flashing of that head, where otherwise the JMRI signal head does it.
- **Where.** Sheet 8, two rings 13. The CATS file, lines 2690 and 3241.
- **Response on file.** Seth asked where `ASSISTANCE` was; it could not be found in
  Designer. The two places are above.
- **Why it matters.** Two heads flash by a different mechanism from the rest. If their
  flashing looks out of step with other signals, this is why.
- **What could be done.** If it was not intended, clear it on the two heads. It is
  presumably a setting on the signal's head in Designer; its label was not confirmed.

#### 14. A slash in `OD.Milpitas.A/D`

- **Seen.** The sensor `OD.Milpitas.A/D` and its block `OD-Milpitas-A/D` hold a slash.
- **Where.** Sheet 9, ring 14.
- **Why it matters.** It is harmless in CATS and JMRI. A program that uses names as
  paths trips on it. The import writes `OD.Milpitas.A-D`.
- **What could be done.** Nothing is needed.

### 3.3 Operating notes

These come from reading the plan as a rules examiner would. They are observations, not
faults. A model railroad chooses how much of the prototype's locking it wants, and the
radio and the rulebook cover the rest.

#### 15. Fourteen turnouts can be reached without passing a signal

- **Seen.** At 14 turnouts on controlled track, a train can arrive at the turnout from
  one side without passing a signal. In 12 cases it comes off track with no sensor, so
  CATS cannot see it waiting.

| A train coming from | Reaches | Sheet |
| :--- | :--- | :--- |
| `Sand-Spur` | `Radum.Sand` | 3 |
| `Pleasanton-Lead` | `Radum.Lead` | 3 |
| `NCRy` | `NCRY.Back`, `NCRY.Niles` | 2, 4, 6 |
| `Pabrico` | `Pabrico` | 6 |
| `Niles Industries` | `Niles.Industrial` | 6 |
| `Nummi Industrial` | `Nummi.Industrial.East`, `Nummi.Industry.West` | 7 |
| `JPB` and `Milpitas Yard`, west end | `M010` (both sets of points) | 9 |
| `Milpitas Yard`, east end | `West Milpitas Yard`, `M012` | 9 |
| the far end of staging tracks 1 and 2 | `Staging 1-6 XO`, `Staging 6-1 XO` | 1 |

- **Where.** Ring 15, ten times: on each track in the first column, and on both staging tracks.
- **Response on file.** Seth: spur turnouts are locked; the dispatcher must grant
  authority and cannot line them. That covers the seven spur turnouts. He also called
  the NCRY turnout "definitely funky".
- **Why it matters.** Seven of the 14 are turnouts the dispatcher lines: `M010` (two),
  `M012`, `West Milpitas Yard`, `NCRY.Back` and the two staging crossovers. The
  dispatcher can line one, or clear a signal over it, while a move that CATS cannot see
  is about to come out. On the prototype a signal or a derail stands on that track.
  Here the rule does the work: a crew asks before it fouls controlled track.
- **What could be done.** Nothing is needed while the rule is kept. The alternative is a
  sensor and a signal on the track coming out, which is hardware.

#### 16. Turnouts do not report their position

- **Seen.** The 25 motor turnouts have no position report of their own. `M010` reads
  back its own motor command. The staging ladder reports what Logix last asked for. The
  two hand-thrown turnouts, `JPB.Track` and `Yard.Throat`, do have point contacts.
- **Where.** The whole layout. No ring.
- **Response on file.** Seth: generally none, by choice. C/MRI polling leaves no doubt
  that the command arrived, and failures are very rare.
- **Why it matters.** A signal clears on what was commanded, not on what the points did.
  With a record of three failed machines in the layout's life, the choice is reasonable.
- **What could be done.** Nothing is asked.

#### 17. No time locking

- **Seen.** The CATS timers for time lock, turnout safety, code delay and debounce are
  all 0. A dispatcher can take a signal away from an approaching train and line a
  different route at once.
- **Where.** The whole layout. No ring.
- **Response on file.** Seth: not implemented. Ten or twenty seconds "would be nice,
  just to make the DS stop and think".
- **Why it matters.** Time locking is what keeps a route from changing in the face of a
  train that has already seen a better signal.
- **What could be done.** The CATS file has a `TIMELOCK` counter, now 0. A value there
  is presumably how CATS runs time. This was not tested.

#### 18. Only `Radum.Lead` shows a crew that it holds Track Authority

- **Seen.** `Radum.Lead` is the one turnout with lock lights. They drive the switching
  signal at `F040` through Logix: flashing red when unlocked and reversed. At the other
  motor turnouts nothing tells a crew whether its fascia switch is live.
- **Where.** Sheet 3, ring 18.
- **Response on file.** Seth: `F040` is a switching signal. It lets the local work the
  long Radum spur with the main as a lead, and keeps `F039` from clearing if the local
  vanishes into the spur.
- **Why it matters.** A fascia switch does nothing until the dispatcher grants Track
  Authority, and it looks the same either way. The radio covers it.
- **What could be done.** Nothing is asked. Lock lights elsewhere would cost an output
  and a lamp for each turnout.

## 4. The ten sheets

Each sheet is a window cut from the plan above. The cuts fall on the track between
control points, so every control point is whole on one sheet. Where a track leaves a
sheet, the sheet names the one it goes to. The legend is on the overview in section 2.

| Sheet | Findings on it |
| :--- | :--- |
| 1. Staging | 9, 10, 15 |
| 2. Altamont and North Back | 3, 6 |
| 3. Radum wye | 1, 2, 5, 15, 18 |
| 4. Hearst | 5, 15 |
| 5. Back Connector and Berryessa | 4 |
| 6. Niles | 15 |
| 7. Nummi | 7, 11, 12, 15 |
| 8. Warm Springs | 13 |
| 9. Milpitas | 6, 8, 11, 12, 14, 15 |
| 10. San Jose and Diridon | 4, 8 |

Findings 16 and 17 are about the whole layout and are on no sheet.

![Sheet 1, Staging](pages/plan-1-staging.svg)

![Sheet 2, Altamont and North Back](pages/plan-2-altamont-and-north-back.svg)

![Sheet 3, Radum wye](pages/plan-3-radum-wye.svg)

![Sheet 4, Hearst](pages/plan-4-hearst.svg)

![Sheet 5, Back Connector and Berryessa](pages/plan-5-back-connector-and-berryessa.svg)

![Sheet 6, Niles](pages/plan-6-niles.svg)

![Sheet 7, Nummi](pages/plan-7-nummi.svg)

![Sheet 8, Warm Springs](pages/plan-8-warm-springs.svg)

![Sheet 9, Milpitas](pages/plan-9-milpitas.svg)

![Sheet 10, San Jose and Diridon](pages/plan-10-san-jose-and-diridon.svg)

## 5. Answers requested

Only the findings that ask something are here. A word or two in the last column is
enough.

| Finding | Question | Answer |
| :--- | :--- | :--- |
| Section 2 | Is anything in the reading of the railroad wrong? | |
| 1 | Is the main at the wye the normal route of `F043`, to `F044` and Altamont? | |
| 2 | Should the two-head signal on the stem be `F043.AB`? | |
| 10 | Is `SG.STAGE.ENTRY` the dummy mast of the staging throat? | |
| 11 | The three turnouts with one route: left over, or real turnouts whose tracks are not drawn? | |
| 12 | What are `Nummi Industrial`, `JPB` and `Milpitas Yard` by the rules: yard limits, or other than main track? | |
| 13 | Is CATS meant to flash the two heads at `M009`? | |
| 3 to 8 | Which of these names, if any, will be changed in the files? | |

## 6. Appendix: signals, turnouts and blocks

These tables are made from the two files by `cats_review_tables.py`. Addresses are as
JMRI writes them: `CT` is a C/MRI output, `CS` a C/MRI input, `IT` and `IS` are JMRI
internal. The node is the address divided by 1000.

### Signals (45)

| Signal | Heads | CATS template | JMRI signal heads | Sheet |
| :--- | :--- | :--- | :--- | :--- |
| `F030.A` | 1 | single-high | SH.F030.A | 6 |
| `F030.AB` | 2 | double-head | SH.F030.AB_0, SH.F030.AB_1 | 6 |
| `F030.B` | 1 | single-low | SH.F030.B | 6 |
| `F038.A` | 1 | single-high | SH.F038.A | 4 |
| `F038.AB` | 2 | double-head | SH.F038.AB_0, SH.F038.AB_1 | 4 |
| `F038.B` | 1 | single-low | SH.F038.B | 4 |
| `F039.A` | 1 | single-high | SH.F039.A | 4 |
| `F039.AB` | 2 | double-head | SH.F039.AB_0, SH.F039.AB_1 | 4 |
| `F039.B` | 1 | single-low | SH.F039.B | 4 |
| `F043.A` | 1 | single-high | SH.F043.A | 3 |
| `F043.A` | 2 | double-head | SH.F043.AB_0, SH.F043.AB_1 | 3 |
| `F043.B` | 1 | single-low | SH.F043.B | 3 |
| `F044.A` | 1 | single-high | SH.F044.A | 2 |
| `F044.AB` | 2 | double-head | SH.F044.AB_0, SH.F044.AB_1 | 2 |
| `F044.B` | 1 | single-low | SH.F044.B | 2 |
| `M004.A` | 1 | single-high | SH.M004.A | 7 |
| `M004.AB` | 2 | double-head | SH.M004.AB_0, SH.M004.AB_1 | 7 |
| `M004.B` | 1 | single-low | SH.M004.B | 7 |
| `M005.A` | 1 | single-high | SH.M005.A | 7 |
| `M005.AB` | 2 | double-head | SH.M005.AB_0, SH.M005.AB_1 | 7 |
| `M005.B` | 1 | single-low | SH.M005.B | 7 |
| `M009.A` | 1 | single-high | SH.M009.A | 8 |
| `M009.AB` | 2 | dbl with low dwarf | SH.M009.AB_0, SH.M009.AB_1 (flashed by CATS) | 8 |
| `M009.B` | 1 | dwarf | SH.M009.B (flashed by CATS) | 8 |
| `M010.A` | 1 | single-high | SH.M010.A | 9 |
| `M010.AB` | 2 | double-head | SH.M010.AB_0, SH.M010.AB_1 | 9 |
| `M010.BC` | 2 | double-head-dwarf | SH.M010.BC_0, SH.M010.BC_1 | 9 |
| `M010.D` | 1 | single-low | SH.M010.D | 9 |
| `M012.A` | 1 | single-high | SH.M012.A | 9 |
| `M012.AB` | 2 | double-head | SH.M012.AB_0, SH.M012.AB_1 | 9 |
| `M012.B` | 1 | single-low | SH.M012.B | 9 |
| `M019.A` | 1 | single-high | SH.M019.A | 10 |
| `M019.AB` | 2 | dbl with low dwarf | SH.M019.AB_0, SH.M019.AB_1 | 10 |
| `M019.B` | 1 | dwarf | SH.M019.B | 10 |
| `NI010.A` | 1 | single-high | SH.NI010.A | 5 |
| `NI010.AB` | 2 | double-head | SH.NI010.AB_0, SH.NI010.AB_1 | 5 |
| `NI010.B` | 1 | single-low | SH.NI010.B | 5 |
| `NI020.A` | 1 | single-high | SH.NI020.A | 2 |
| `NI020.AB` | 2 | double-head | SH.NI020.AB_0, SH.NI020.AB_1 | 2 |
| `NI020.B` | 1 | single-low | SH.NI020.B | 2 |
| `SG.STAGE.ENTRY` | 2 | none (panel icon only) |  | 1 |
| `Stage-Exit-1` | 1 | dwarf | SH.STAGING.EXIT.1 | 1 |
| `Stage-Exit-2` | 1 | dwarf | SH.STAGING.EXIT.2 | 1 |
| `Stage-Exit-3` | 1 | dwarf | SH.STAGING.EXIT.3 | 1 |
| `Stage-Exit-4` | 1 | dwarf | SH.STAGING.EXIT.4 | 1 |

### Turnouts (31, and 3 with one route)

| Turnout | Worked by | Motor | Fascia switch | Position report | In CATS block | Sheet |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `(no name)` | one route only: not a turnout |  |  |  | `Milpitas Yard` | 9 |
| `(no name)` | one route only: not a turnout |  |  |  | `Nummi Industrial` | 7 |
| `(no name)` | one route only: not a turnout |  |  |  | `Nummi Industrial` | 7 |
| `F030` | dispatcher; crew under Track Authority | CT2003 | CS2003 |  | `OS-F030` | 6 |
| `F038` | dispatcher; crew under Track Authority | CT15 | CS15 |  | `OS-W-Hearst` | 4 |
| `F039` | dispatcher; crew under Track Authority | CT13 | CS13 |  | `OS-E-Hearst` | 4 |
| `F043` | dispatcher; crew under Track Authority | CT4 | CS4 |  | `OS-Radum-Wye` | 3 |
| `F044` | dispatcher; crew under Track Authority | CT5 | CS5 |  | `OS-Altamont-Wye` | 2 |
| `JPB.Track` | no motor command in CATS; position is reported |  |  | CS2016 | `Yard Throat` | 9 |
| `M004` | dispatcher; crew under Track Authority | CT2004 | CS2004 |  | `OS-M004` | 7 |
| `M005` | dispatcher; crew under Track Authority | CT2007 | CS2007 |  | `OS-M005` | 7 |
| `M009` | dispatcher; crew under Track Authority | CT2006 | CS2006 |  | `OS-M009` | 8 |
| `M010` | dispatcher; crew under Track Authority | CT2009 | CS2009 | CT2009 | `OS-M010-A` | 9 |
| `M010` | dispatcher; crew under Track Authority | CT2009 | CS2009 | CT2009 | `OS-M010-B` | 9 |
| `M012` | dispatcher; crew under Track Authority | CT2012 | CS2012 |  | `OS-M012` | 9 |
| `M019` | dispatcher; crew under Track Authority | IT2014 | IS2014 |  | `OS-MI017` | 10 |
| `NCRY.Back` | dispatcher; crew under Track Authority | CT2 | CS2 |  | `North Back` | 2 |
| `NCRY.Niles` | crew, under Track Authority; the dispatcher cannot line it | CT14 | CS14 |  | `Niles` | 6 |
| `NI010` | dispatcher; crew under Track Authority | CT3 | CS3 |  | `OS-NI023` | 5 |
| `NI020` | dispatcher; crew under Track Authority | CT1 | CS1 |  | `West Leg Wye` | 2 |
| `Niles.Industrial` | crew, under Track Authority; the dispatcher cannot line it | CT2001 | CS2001 |  | `Niles` | 6 |
| `Nummi.Industrial.East` | crew, under Track Authority; the dispatcher cannot line it | CT2005 | CS2005 |  | `OD-Nummi-Sidint` | 7 |
| `Nummi.Industry.West` | crew, under Track Authority; the dispatcher cannot line it | CT2008 | CS2008 |  | `OD-Nummi-Sidint` | 7 |
| `Pabrico` | crew, under Track Authority; the dispatcher cannot line it | CT2002 | CS2002 |  | `Niles` | 6 |
| `Radum.Lead` | crew, under Track Authority; the dispatcher cannot line it | CT12 | CS12 |  | `OS-E-Hearst` | 3 |
| `Radum.Sand` | crew, under Track Authority; the dispatcher cannot line it | CT6 | CS6 |  | `OS-E-Hearst` | 3 |
| `STAGING.2` | no motor command in CATS; position is reported |  |  | IS12 | `OD-Staging-Throat` | 1 |
| `STAGING.3` | no motor command in CATS; position is reported |  |  | IS13 | `OD-Staging-Throat` | 1 |
| `STAGING.4` | no motor command in CATS; position is reported |  |  | IS14 | `OD-Staging-Throat` | 1 |
| `Staging 1-6 XO` | dispatcher; crew under Track Authority | CT21 | CS21 |  | `STAGE-1` | 1 |
| `Staging 6-1 XO` | dispatcher; crew under Track Authority | CT22 | CS21 |  | `STAGE-2` | 1 |
| `Staging.Spur` | no motor command in CATS; position is reported |  |  | CT10 | `OD-Staging-Throat` | 1 |
| `West Milpitas Yard` | dispatcher; crew under Track Authority | CT2011 | CS2011 |  | `OS-M012` | 9 |
| `Yard.Throat` | no motor command in CATS; position is reported |  |  | CS2017 | `Yard Throat` | 9 |

### Blocks and their sensors (48 blocks, 40 with a sensor)

| JMRI sensor | CATS block | Station | Address | Where | CATS discipline | Sheet |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `IS.Diridon.front` | `BK-Diridon` | Diridon | IS4003 | JMRI internal | CTC | 10 |
| `OD-Nummi-Siding` | `OD-Nummi-Sidint` | Nummi | CS3013 | node 3, input 13 | CTC | 7 |
| `OD.Berryessa` | `Berryessa` | Berryessa | CS3007 | node 3, input 7 | CTC | 5 |
| `OD.East Leg Wye` | `OD-East-Wye` | Trevarno | CS1014 | node 1, input 14 | CTC | 2 |
| `OD.Hearst Main` | `Hearst-Main` | Hearst | CS1009 | node 1, input 9 | CTC | 4 |
| `OD.Hearst Siding` | `Hearst-Siding` | Hearst | CS1010 | node 1, input 10 | CTC | 4 |
| `OD.Irvington` | `Irvington` | Irvington | CS3001 | node 3, input 1 | CTC | 6 |
| `OD.Milpitas.A/D` | `OD-Milpitas-A/D` | Milpitas | CS3014 | node 3, input 14 | CTC | 9 |
| `OD.Milpitas.Main` | `OS-M011` | Milpitas | CS3005 | node 3, input 5 | CTC | 9 |
| `OD.Niles` | `Niles` | Niles | CS1011 | node 1, input 11 | CTC | 4 |
| `OD.Niles.Cutoff` | `OD-Niles-Cutoff` | Niles | CS3015 | node 3, input 15 | CTC | 5 |
| `OD.North Back` | `North Back` | North Back | CS3024 | node 3, input 24 | CTC | 2 |
| `OD.North.San.Jose` | `BK-North-San-Jose` | San Jose | CS3006 | node 3, input 6 | CTC | 9 |
| `OD.Nummi.Main` | `OD-Nummi-Main` | Nummi | CS3002 | node 3, input 2 | CTC | 7 |
| `OD.Pleasanton` | `OS-E-Hearst` | Hearst | CS1008 | node 1, input 8 | CTC | 3 |
| `OD.South Leg Wye` | `OD-South-Wye` | Trevarno | CS1006 | node 1, input 6 | CTC | 2 |
| `OD.Staging 1` | `STAGE-1` | Staging | CS1017 | node 1, input 17 | CTC | 1 |
| `OD.Staging 2` | `STAGE-2` | Staging | CS1018 | node 1, input 18 | CTC | 1 |
| `OD.Staging 3` | `STAGE-3` | Staging | CS1019 | node 1, input 19 | CTC | 1 |
| `OD.Staging 4` | `STAGE-4` | Staging | CS1020 | node 1, input 20 | CTC | 1 |
| `OD.Staging.Throat` | `OD-Staging-Throat` | Trevarno | CS1015 | node 1, input 15 | CTC | 1 |
| `OD.Stockton` | `OD-F057` | Altamont | CS1013 | node 1, input 13 | CTC | 1 |
| `OD.Warm Springs` | `Warm Springs` | Warm Springs | CS3003 | node 3, input 3 | CTC | 8 |
| `OD.West Leg Wye` | `OD-West-Wye` | Trevarno | CS1007 | node 1, input 7 | CTC | 2 |
| `OD.Yard.Lead` | `Yard Lead` | Milpitas | CS3016 | node 3, input 16 | CTC | 8 |
| `OS.F030` | `OS-F030` | Niles | CS3021 | node 3, input 21 | CTC | 6 |
| `OS.F038` | `OS-W-Hearst` | Hearst | CS1005 | node 1, input 5 | CTC | 4 |
| `OS.F039` | `OS-E-Hearst` | Hearst | CS1004 | node 1, input 4 | CTC | 4 |
| `OS.F043` | `OS-Radum-Wye` | Trevarno | CS1003 | node 1, input 3 | CTC | 3 |
| `OS.F044` | `OS-Altamont-Wye` | Altmont | CS1016 | node 1, input 16 | CTC | 2 |
| `OS.M004` | `OS-M004` | Nummi | CS3008 | node 3, input 8 | CTC | 7 |
| `OS.M005` | `OS-M005` | Nummi | CS3009 | node 3, input 9 | CTC | 7 |
| `OS.M009` | `OS-M009` | Warm Springs | CS3019 | node 3, input 19 | CTC | 8 |
| `OS.M010.A` | `OS-M010-A` | Milpitas | CS3011 | node 3, input 11 | CTC | 9 |
| `OS.M010.B` | `OS-M010-B` | Milpitas | CS3020 | node 3, input 20 | CTC | 9 |
| `OS.M012` | `OS-M012` | Milpitas | CS3012 | node 3, input 12 | CTC | 9 |
| `OS.M019` | `OS-MI017` | Diridon | CS3010 | node 3, input 10 | CTC | 10 |
| `OS.NI010` | `OS-NI023` | Back Connector | CS3023 | node 3, input 23 | CTC | 5 |
| `OS.NI020` | `West Leg Wye` | Trevarno | CS1001 | node 1, input 1 | CTC | 2 |
| `OS.Yard.Lead` | `Yard Throat` | Milpitas | CS3017 | node 3, input 17 | CTC | 9 |
| none: undetected | `JPB` | Milpitas |  |  | ABS | 9 |
| none: undetected | `Milpitas Yard` | Milpitas |  |  | ABS | 9 |
| none: undetected | `NCRy` | Niles Canyon |  |  | CTC | 2 |
| none: undetected | `Niles Industries` | Niles |  |  | CTC | 6 |
| none: undetected | `Nummi Industrial` | Nummi |  |  | ABS | 7 |
| none: undetected | `Pabrico` | Niles |  |  | CTC | 6 |
| none: undetected | `Pleasanton-Lead` | Pleasanton |  |  | CTC | 3 |
| none: undetected | `Sand-Spur` | Radum |  |  | CTC | 3 |
