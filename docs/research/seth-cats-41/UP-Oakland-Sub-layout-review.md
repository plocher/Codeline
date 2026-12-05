# UP Oakland Sub: a review of the layout as its CATS and JMRI files describe it

For Seth Neumann, from John Plocher. Draft of 5 December 2026.

> Draft status: section 1 is written. Sections 2 to 6 are an outline, for John's review
> before they are filled in. This note goes away when the report is complete.

## 1. Summary

### What we read

Three files that you sent, and nothing else about the track:

| File | What it is | Used |
| :--- | :--- | :--- |
| `seth-cats-41.xml` | Your CATS layout: the track, blocks, turnouts and signals, and their C/MRI addresses. | Yes |
| `StagingLogix8.xml` | Your JMRI PanelPro file: the names of the sensors, turnouts and signal heads, and the Logix for staging, the Diridon repeaters and the signal at F040. | Yes |
| `UserPrefscatsConfig2.xml` | JMRI window preferences. It holds nothing about the railroad. | No |

We also had your answers of 4 December to our first questions, and your two screenshots
of the C/MRI node setup.

We have not seen the layout. We have not run CATS with your files, and we have not
watched an operating session. Where this report says "the layout", it means the layout
as these files state it.

### Why

John is writing a program that reads a CATS layout into the file format of his own CTC
project. To do that, the program must follow every track, block, turnout and signal, and
match each one to its JMRI name. A program that reads this closely notices whatever does
not line up: a name used twice, a block spelled two ways, a turnout with only one route.

We then read the result the way a signal maintainer or a rules examiner would, against
railroad practice.

This report gives you what turned up. You did not ask for it, so take from it what is
useful to you.

### What we found

- **The layout is sound.** The track joins up end to end. Every signal stands at a block
  boundary. Every C/MRI address in use fits its node. Your names follow one scheme
  closely enough that a program can tell, from the name alone, which control point a
  turnout, sensor or signal head belongs to.
- **CATS needs nothing changed.** Nothing in this report stops the layout from running
  as it runs today.
- **Two questions only you can answer.** Which track is the main at the wye, and whether
  the second signal named `F043.A` should be `F043.AB`.
- **A short list of things you may wish to tidy in the files.** They are names, spellings
  and leftovers. None of them changes how the layout operates.
- **A few operating notes.** These are what a rulebook reader notices. They are
  observations, not faults. You have already told us that some are deliberate, and where
  you have, the note says so and asks nothing.

### How to use this report

- Section 2 is the layout as we read it. Please correct anything we have wrong.
- Section 3 lists the findings. Each has a number.
- Section 4 shows the track plan on ten sheets. Each finding is an orange ring on its
  sheet, with the same number.
- Section 5 is one table. Mark it up and send it back, and that is all we need.
- Section 6 lists every signal, turnout and sensor as we read them.

## 2. Your railroad as we read it

*Outline.* The overview plan, then a short account and a few counts in Seth's words, each
one a thing he can confirm or correct:

- The setting: about 22 prototype miles of the East Bay in 1999, three UP subdivisions
  as a folded dogbone, east and north to the left of the plan. Names by subdivision
  letter and milepost (`F`, `M`, `NI`).
- 17 stations, 48 blocks (40 with a sensor, 8 without), 31 turnouts (25 with a motor and
  a fascia switch, 6 without a motor command), 45 signals on the panel (44 on the
  layout), 6 C/MRI nodes.
- How the turnouts are worked, as he told us: controlled sidings are dual control; spurs
  are locked; the dispatcher grants Track Authority in CATS.

## 3. Findings

*Outline.* Each finding gets the same four short parts: what we saw; where (sheet and
ring); why it matters; what you could do, and what it would cost you.

### 3.1 Questions only you can answer

1. Which track is the main at the wye.
2. Two signals are named `F043.A`.

### 3.2 Things you may wish to tidy in the files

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
16. Turnouts report no position (your choice; noted, nothing asked).
17. No time locking (you said ten or twenty seconds "would be nice").
18. Only `F040` shows a crew that it holds Track Authority.

Not a finding: `SG.STAGE.ENTRY` has a panel icon and no signal on the layout. We read it
as the dummy mast you described for the staging throat. It is named in section 2.

## 4. The ten sheets

*Outline.* The overview, then each sheet with its rings and a line saying which findings
are on it.

## 5. What we would like back

*Outline.* One table: finding number, the question in a few words, a blank for his answer.
Only the findings that ask something are in it.

## 6. Appendix: signals, turnouts and sensors

*Outline.* Three tables, made by a script from the two files: every signal (name, heads,
sheet), every turnout (name, how it is worked, sheet), every sensor (JMRI name, CATS block
name, C/MRI address, sheet).
