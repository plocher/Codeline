# UP Oakland Sub: a review of the layout as its CATS and JMRI files describe it

Prepared for Seth Neumann. Draft of 5 December 2026.

> Draft status: section 1 is written. Sections 2 to 6 are an outline, for John's review
> before they are filled in. This note goes away when the report is complete.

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
- **A short list of things that could be tidied in the files.** They are names, spellings
  and leftovers. None of them changes how the layout operates.
- **A few operating notes.** These are what a rulebook reader notices. They are
  observations, not faults. Where Seth has already said that one is deliberate, the note
  says so and asks nothing.

### How this report is laid out

- Section 2 is the layout as read from the files, for correction where the reading is
  wrong.
- Section 3 lists the findings. Each has a number.
- Section 4 shows the track plan on ten sheets. Each finding is an orange ring on its
  sheet, with the same number.
- Section 5 is one table to mark up and return. Nothing else is needed back.
- Section 6 lists every signal, turnout and sensor as read.

## 2. The railroad as read from the files

*Outline.* The overview plan, then a short account and a few counts in Seth's words, each
one a thing to confirm or correct:

- The setting: about 22 prototype miles of the East Bay in 1999, three UP subdivisions
  as a folded dogbone, east and north to the left of the plan. Names by subdivision
  letter and milepost (`F`, `M`, `NI`).
- 17 stations, 48 blocks (40 with a sensor, 8 without), 31 turnouts (25 with a motor and
  a fascia switch, 6 without a motor command), 45 signals on the panel (44 on the
  layout), 6 C/MRI nodes.
- How the turnouts are worked, as Seth described it: controlled sidings are dual control; spurs
  are locked; the dispatcher grants Track Authority in CATS.

## 3. Findings

*Outline.* Each finding gets the same four short parts: what was seen; where (sheet and
ring); why it matters; what could be done, and at what cost to the owner.

### 3.1 Questions only the owner can answer

1. Which track is the main at the wye.
2. Two signals are named `F043.A`.

### 3.2 Things that could be tidied in the files

3. A station is spelled `Altmont` once and `Altamont` elsewhere.
4. The CATS block `OS-NI023` is `NI010` in JMRI.
5. The four `Stage-Exit` signals have no head letter in their names.
6. The CATS block name `OS-E-Hearst` is on two separate blocks.
7. The CATS block `OD-Nummi-Sidint` (a typo), and its JMRI name with hyphens.
8. The JMRI name `OD.Milpitas.A/D` holds a slash.
9. The two `BK-` block names.
10. Three turnouts with a single route.
11. Three undetected blocks are marked `ABS`; the other five are `CTC`.
12. Two signal heads at `M009` have CATS's "software assistance" for flashing; no others do.
13. Node 20 is described in JMRI as "1 in 15 out"; the files use 2 inputs and 14 outputs.

### 3.3 Operating notes

14. Fourteen turnouts that a train can reach without passing a signal.
15. Eight tracks without a sensor.
16. Turnouts report no position (a deliberate choice; noted, nothing asked).
17. No time locking (Seth: ten or twenty seconds "would be nice").
18. Only `F040` shows a crew that it holds Track Authority.

Not a finding: `SG.STAGE.ENTRY` has a panel icon and no signal on the layout. It is read
as the dummy mast Seth described for the staging throat. It is named in section 2.

## 4. The ten sheets

*Outline.* The overview, then each sheet with its rings and a line saying which findings
are on it.

## 5. Answers requested

*Outline.* One table: finding number, the question in a few words, a blank for the answer.
Only the findings that ask something are in it.

## 6. Appendix: signals, turnouts and sensors

*Outline.* Three tables, made by a script from the two files: every signal (name, heads,
sheet), every turnout (name, how it is worked, sheet), every sensor (JMRI name, CATS block
name, C/MRI address, sheet).
