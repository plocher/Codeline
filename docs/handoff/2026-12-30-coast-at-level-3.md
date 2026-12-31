# Handoff, 2026-12-30: the Coast at level 3, and the example parked

For the session that takes this work over. Read `AGENTS.md` first, then milestone M4 in
`docs/Roadmap.md` section 4, then this note. It says where the work stands on 2026-12-30,
what was ruled since the notes of 2026-12-26 and where each ruling is written, and where
the next two pieces of work start. It is a record and is not kept up to date: the
documents it names are the authority. The earlier notes still hold for what they cover.

Branch `claude/appliance-model-33ad9c`, pull request 35.

## 1. Where things are

| Thing | State |
| :--- | :--- |
| `tools/coast.design.json` | 23 places, San Jose to Castroville. Levels 0 to 3 from Delmas to Castroville: 126 masts, 22 of them permissive, 32 signals, 19 field units, one office, routes at every interlocking. Shark, Alameda and Bird are at level 1. No level 4. Its 3 findings are of level 1: one equation and two subdivisions that edges name. Each platform of one section states its side, `right`, where the plan drew it (`prototypes/fileform2/sides.py`). The owner's (`prototypes/fileform2/sanjose.py`, `platforms.py`): at San Jose the platform of Track 1 on the left, over it, and four island platforms that each serve two tracks; at Tamien one platform between Main 2 and the siding; Capitol and Blossom Hill on the left of Main 1, the upper track; Morgan Hill on the left; San Martin and Gilroy on the right. |
| `docs/examples/corporal.design.json` | The documents' example, parked. 8 places, levels 0 to 3, and level 4 at Corporal and Sargent. No finding. `docs/FileForm.md` 2.3 prints it and `scenarios/model_givens_checked.py` pins it. |
| `tools/spcoast.design.json` | The stand-in, a reference. Nothing is tuned to it. |
| `tools/derive_model.py` | Derives both files. A place that states no level 4 is complete. |
| `web/viewer.html` | Draws both files in its three tabs. `docs/TrackPlanMethod.md` states its rules. Parked on 2026-12-30 with the Studio trial: the owner turned to the Smart Appliances and the simulation. |
| `tools/studio.py`, `web/studio.js` | The Studio trial, as `docs/Studio.md` section 8 describes it. |

## 2. What was built

**The example grew east** from Sargent to Castroville: Logan (the end of double track), Aromas
(two crossovers), Watsonville Yard, Watsonville Junction (the end of double track and a wye
to the Santa Cruz Branch) and Castroville (a siding and the junction with the Monterey
Branch). Each branch is an edge.

**The patterns** that came out of it are written in `docs/Studio.md` section 7, "The
patterns of a signalled place": a dispatcher's switch, a crossover, a siding, the end of
double track, a wye, a junction with a branch.

**The fold.** `prototypes/fileform2/fold.py` put the example's places into the Coast in
place of the Coast's Corporal, Logan, Aromas, Watsonville Yard and Watsonville Junction,
and applied the patterns to the Coast's own places from Delmas to Carnadero. What it
changed in the Coast's level 1:

- The switches of the places it signalled have IDs that say nothing (`SW1`), as the
  example's have. A switch is named by its distance.
- Mack and Michael repeated the names 477 and 481. Mack's third switch is now 483, and
  Michael's are 485 and 487 with 487A.
- The two ends of the Gilroy siding state distances: 777 and 781 (Roadmap section 6, item 29).
  Each is a place of its own, Gilroy North and Gilroy South. The
  place Gilroy is gone: its switch 769 is in the interlocking Gilroy Caltrain Yard, with the six
  switches of the yard (`prototypes/fileform2/gilroy.py`). Gilroy Caltrain Yard is at 76.35 and both
  ends of the siding at the location Gilroy Interchange, 77.46
  (`prototypes/fileform2/gilroy2.py`); the station Lonoke, of the 1980s, is out of the file. The names are
  those of `prototypes/fileform2/gilroy3.py`.
- The automatic block signals are those of the single track (`prototypes/fileform2/abs.py`):
  four between Coyote and Morgan Hill North, two between Morgan Hill South and Gilroy
  Caltrain Yard, two between Sargent and Logan, and three between Watsonville Junction and
  Castroville. Each is a joint with a permissive mast each way, in the nearer of the two
  places, named by a milepost that divides the stretch evenly: at 61.5 the masts are 615WA
  and 616EA, and the block east of the joint is 616T. Corporal to Sargent is one block.
  Each joint has an optical detector, 615T at 61.5, in the block on each side
  (`prototypes/fileform2/abs2.py`): on a layout it sees the rolling stock that a track
  circuit misses, such as cars with plastic wheels (owner, 2026-12-30).
- At Shark, Alameda and Bird each crossover is a leader and its follower on one lever, and
  the levers of a place are numbered 1, 3, 5 and on in the order of their columns
  (`prototypes/fileform2/shark.py`). Shark has two industry stubs at its west end, with
  dispatcher's switches 1 and 3; its crossovers are 5 and 7 (`shark2.py`). Gilroy Caltrain Yard has the same after switch 769: 1, 3,
  5, 7, 9 and 11, each its own lever (`prototypes/fileform2/gilroy5.py`, `yardorder.py`,
  `yardlever.py`).
- Gilroy Caltrain Yard is a ladder of four tracks. Each has a joint and a dwarf of signal 770
  at its west end, 770WB on TK4 to 770WE on TK1, and the three switches of the ladder are in
  the OS section of 769 (`prototypes/fileform2/yardsignals.py`). The tracks beyond the dwarfs
  are dark.
- The follower of each crossover lost its number: 475 is 477A, 479 is 481A, 513 is 515A,
  509 is 511A.
- The track east of Corporal is the example's simplification of the prototype: one yard
  track at Watsonville Yard, the wye off Main 1, switches 979, 1067, 1081 and 1083.

## 3. What was ruled, and where it is written

| Ruling (owner) | Written in |
| :--- | :--- |
| A design is complete at level 3. A missing statement of level 4 is no finding. Wiring is not made up. (2026-12-30) | `docs/DataModel.md` 3.6; `docs/FileForm.md` 3.20; `docs/Roadmap.md` M4 |
| Automatic block signaling is no method of authority: CTC, DTC, track warrants and train orders layer on it. One block between interlockings is the norm on a layout. | `docs/DataModel.md` 3.3; `docs/Studio.md` 7, "Dark, ABS and CTC" |
| A leg is never flatter than 45 degrees: a unit across for each lane. | `docs/TrackPlanMethod.md` |
| The timetable draws a crossover, and the arrows of the current of traffic stand where double track begins and ends. | `docs/TrackPlanMethod.md` |
| The Coast is what a layout could model, and its yards are layout design work. A design need not be at one level everywhere. (2026-12-30) | `docs/Roadmap.md` M4, "The sources" and "The levels" |
| The switches define the track. The main track that goes on where two bands meet is the one on the switch's normal leg, and the timetable draws it as one straight line while its name changes. The plan and the machine draw each switch's legs as the designer stated them. (2026-12-30) | `docs/TrackPlanMethod.md` |
| An intermediate signal on a layout has an optical detector at its joint: it sees rolling stock that a track circuit misses. (2026-12-30) | This note, section 2; the pattern is `docs/FileForm.md` 3.13 |
| The example is parked as the documents' example, and development goes on in the Coast. (2026-12-30) | `docs/Roadmap.md` M4, "The sources"; section 6, item 27; `AGENTS.md` |

## 4. Where the next work starts

**The Smart Appliances** (M5's design, and the binding of M4). The Coast states every
appliance by derivation and nothing below it. `uv run python tools/expand_layout.py
tools/coast.design.json` prints them. What stands behind an appliance is open: simulated,
stand-alone over MQTT, a proxy for remote inputs and outputs such as C/MRI, or local over
I2C (`docs/DataModel.md` 3.6). The example's level 4 at Corporal and Sargent is the one
worked case of the last kind, with wiring that is made up.

The owner's thought for this work (2026-12-30): one appliance for the joint of an
intermediate signal, with two automatic block masts, a current-sensing track circuit and an
optical detector, would make such a joint easy to build. The Coast has eleven of them to
try it on. Not designed, and not in any document but this note.

**The simulation** (M4's bar). An office and its field units run from levels 0 to 3 of a
design file. Nothing in the new chain runs a railroad yet: `src/codeline/model/` builds CP
Corporal by hand in `testing/CorporalModel.h`, and nothing builds the objects from a
design file. The Coast is the file to run.

## 5. What is open

**Three gaps of level 3 that the example's wiring covered.** The fold showed them, because the
Coast states no processor. They are the first questions of the Smart Appliance work
(Roadmap section 6, item 30).

- A field unit states its interlockings and nothing else. The turnouts and crew controls of
  the Beet Loader, a place with no interlocking, are in no field unit's plant: the example
  says whose they are only through the devices of Corporal's processor.
- The expander prints `built on`, the processor, in the line of each appliance, and
  `scenarios/model_example_appliances.py` checks it. A reader above the seam gets a fact of
  wiring with every appliance.
- The transport and the encoding of the code line are fields of a processor
  (`docs/FileForm.md` 3.20, 3.21). A design with no level 4 cannot state how its office
  reaches its field units.

The checks of level 4 themselves point upward: an element names the appliance that it
serves, and nothing of levels 0 to 3 names a pin.

**Other points.**

- The Studio holds no working copy of the Coast: the page shows the file itself.
- The viewer's known weak points, for whoever takes it up again: the lanes of a place's side
  tracks follow the order in which the place lists its switches (`docs/TrackPlanMethod.md`
  section 5); the plan and the machine print a distance in tenths over the track, so 77.46
  reads 77.5; the plan draws no detector, so the optical ones are not seen.
- The Coast's speed bands begin at Corporal. The prototype's 34 are at commit 3dce197
  (Roadmap section 6, item 26).
- Every track of the Coast west of Corporal carries the tag `main track` (the same item).
  The patterns took a reverse leg with no main track ID for a dwarf's leg.
- Switches 1 and 3 of Michael are the dispatcher's and state no distance: each is named by
  its ID, and so is its signal.
- In the viewer: mast names crowd at Lick, Aromas and inside the wye; a reversing loop is
  not drawn (issue 72).
- Set aside: a yard ladder with one signal, an entrance-exit selector, hidden staging, a
  second subdivision at a junction, the small example under timetable and train orders.
