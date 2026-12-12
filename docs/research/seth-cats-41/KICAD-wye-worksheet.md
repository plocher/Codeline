# Worksheet: the Radum wye as a KiCad sheet

For the session that draws the sheet. Written 2026-12-05 by the CATS research session, at the
owner's request.

## 1. Purpose

The owner wants one sheet of Seth Neumann's layout (UP-Oakland-Sub, from CATS and JMRI files)
drawn in KiCad with the `Railroad-Trackplan` symbols. It is a playtest with three questions:

1. Which new symbol shapes does a CATS layout need? The owner expects two: a switch with no
   tangent (a wye), and track that runs up and down the page. The small switch symbols on the
   Watsonville sheet are the starting point.
2. Can the existing KiCad importer read the sheet into the same layout model that
   `tools/cats_import.py` writes from the CATS files? Section 6 lists where I expect it cannot.
3. How much of the drawing could a tool do? This sheet is drawn once, by hand or by script, to
   find out. Nobody has decided to build a general CATS-to-KiCad generator.

KiCad is an interim step; Studio is the goal. The symbols and their fields are what must be
proven. The CATS tile grid is not to be carried over: use it as a hint for order and position
only.

The wye is the right sheet because it holds every hard case: three switches with no tangent, a
vertical stem, and the place where East meets West.

## 2. Sources

| What | Where |
| :--- | :--- |
| The picture of the sheet, as CATS draws it | `pages/plan-3-radum-wye.svg` (and `pages/plan-overview.svg`) |
| The importer and its rules | `tools/cats_import.py` (header) |
| The CATS and JMRI files | `seth-cats-41.xml`, `StagingLogix8.xml` in this folder |
| How the wye was reasoned out | `D3-cats-in-a-codeline-world.md` sections 11.1 to 11.5 |
| The SPCoast precedent for a reverse loop | `~/Dropbox/KiCad/Railroad/SPCoast/Watsonville.kicad_sch` ("This is where South becomes North") |

To see the imported rows that this worksheet summarises:

```bash
uv run python tools/cats_import.py docs/research/seth-cats-41/seth-cats-41.xml docs/research/seth-cats-41/StagingLogix8.xml --name UP-Oakland-Sub -o /tmp/seth.layout.json
```

## 3. The railroad on this sheet

Three power switches form the wye. Each has a mast at its points and a mast on each leg, so
there are nine masts on nine signal joints. Three circuits join the legs. Below the wye the stem
runs down the page to two spur switches and on toward Pleasanton and Hearst.

On the CATS page, left is timetable east and right is timetable west.

`pages/plan-3-radum-wye.svg` is the drawing: `F044` at the top left, `NI020` at the top right,
`F043` below and between them, and the stem running down from `F043`.

## 4. What must be on the sheet

Names are the Values. The CATS cell (column, row) is a position hint only.

### 4.1 Switches

| Value | Symbol | TC field | C leg goes to | N leg goes to | R leg goes to |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `F044` | `Switch_Dual` | `OS.F044` | joint of `F044.AB`, then `OD.Stockton` | joint of `F044.A`, then `OD.South Leg Wye` | joint of `F044.B`, then `OD.East Leg Wye` |
| `NI020` | `Switch_Dual` | `OS.NI020` | joint of `NI020.AB`, then `OD.North Back` | joint of `NI020.A`, then `OD.South Leg Wye` | joint of `NI020.B`, then `OD.West Leg Wye` |
| `F043` | `Switch_Dual` | `OS.F043` | joint of `F043.AB`, then the stem | joint of `F043.A`, then `OD.East Leg Wye` | joint of `F043.B`, then `OD.West Leg Wye` |
| `Radum.Sand` | `Switch_Lock` | none stated | `OD.Pleasanton` and `Radum.Lead` N | joint of `F043.AB` (the stem, up the page) | plain joint, then a bumper |
| `Radum.Lead` | `Switch_Lock` | none stated | joint of `F039.AB` (off the sheet, at Hearst) | `OD.Pleasanton` and `Radum.Sand` C | plain joint, then a bumper |

The importer states `Authorization: dual, Operation: power` for the first three and
`Authorization: locked, Operation: power` for the two spur switches. The symbol's default TC is
`<Value>T1`; Seth's circuits are not named that way, so the TC field must be set.

Each wye switch is one switch with a C leg and two diverging legs. The CATS tile that draws
three tracks meeting is one switch, not three (owner, 2026-12-05).

### 4.2 Signal joints and masts

Every joint here is an `IRJ-Signal`. Its pin A is the side the mast governs (toward the switch);
its pin B is the approach side.

| Mast Value | Symbol | Kind | Heads | Faces | Joint: A (governed) | Joint: B (approach) | CATS cell |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `F044.AB` | Signal Mast Double | CONTROLLED | A,B | RIGHT | `F044` C, `OS.F044` | `OD.Stockton` | 15,2 |
| `F044.A` | Signal Mast Single | CONTROLLED | A | LEFT | `F044` N | `OD.South Leg Wye` | 18,2 |
| `F044.B` | Signal Mast Single | CONTROLLED | B | LEFT | `F044` R | `OD.East Leg Wye` | 17,3 |
| `NI020.AB` | Signal Mast Double | CONTROLLED | A,B | LEFT | `NI020` C | `OD.North Back` | 24,2 |
| `NI020.A` | Signal Mast Single | CONTROLLED | A | RIGHT | `NI020` N, `OS.NI020` | `OD.South Leg Wye` | 21,2 |
| `NI020.B` | Signal Mast Single | CONTROLLED | B | RIGHT | `NI020` R | `OD.West Leg Wye` | 23,3 |
| `F043.AB` | Signal Mast Double | CONTROLLED | A,B | LEFT | `F043` C | `Radum.Sand` N | 20,6 |
| `F043.A` | Signal Mast Single | CONTROLLED | A | RIGHT | `F043` N, `OS.F043` | `OD.East Leg Wye` | 18,5 |
| `F043.B` | Signal Mast Single | CONTROLLED | B | RIGHT | `F043` R | `OD.West Leg Wye` | 21,5 |

The signal (what the office calls it) is the part of the Value before the dot: `F044`, `NI020`,
`F043`. The office is a screen office (`officeUnits: CATS`, Style `Digicon`), so a signal need
not be a number.

`F043.AB` is named `F043.A` in Seth's file, where two signals carry that name. The importer
renames the two-headed one from its JMRI head names and reports it. Seth has been asked.

### 4.3 Track circuits

| Value | On the net between |
| :--- | :--- |
| `OS.F044`, `OS.NI020`, `OS.F043` | each switch's own OS circuit (the switch's TC field) |
| `OD.South Leg Wye` | the joints of `F044.A` and `NI020.A` |
| `OD.East Leg Wye` | the joints of `F044.B` and `F043.A` |
| `OD.West Leg Wye` | the joints of `F043.B` and `NI020.B` |
| `OD.Stockton` | the joint of `F044.AB` and the next signal to the left (`SG.STAGE.ENTRY`, off the sheet) |
| `OD.North Back` | the joint of `NI020.AB` and the switch `NCRY.Back` (off the sheet) |
| `OD.Pleasanton` | `Radum.Sand` C and `Radum.Lead` N |

The importer hangs each OS circuit's marker on the one leg where CATS drew the block (CATS), as
the tables above show. That is an accident of the CATS drawing. Draw the OS circuit the way the
SPCoast sheets do.

### 4.4 Ends, plain joints and the edge of the sheet

- `Radum.Sand` R: a plain `IRJ`, then a `Bumper`. The track beyond the joint has no circuit.
- `Radum.Lead` R: the same.
- Three tracks leave the sheet: Stockton (left of `F044.AB`), North Back (right of `NI020.AB`)
  and the stem below `Radum.Lead` (to `F039.AB` at Hearst). End each the way a single SPCoast
  sheet ends a track that goes to a place not drawn; `NextCP Not Modeled` looks right to me.
- Regime: CATS marks every circuit on this sheet as CTC. The importer writes a `GCOR_RULE_10`
  policy row on each net. Use the BEGIN_CTC and END_CTC symbols as SPCoast does.

### 4.5 The house and control points

CATS has no notion of an interlocking's sheet. Its control points here are the three wye
switches: `F043`, `F044` and `NI020` (a signal with a panel icon makes a control point). The
owner's ruling (2026-12-05): the wye is one interlocking with three control points. So the
sheet has three houses of Kind `CONTROL_POINT` named `F043`, `F044` and `NI020`, and each
switch, its three masts and its OS circuit carry that `CP Name`. Two details are mine and not
ruled on: the interlocking's name, `Radum`, and that the two spur switches go with `F043`.

## 5. East meets West: what the facing must come out as

Facing is relative, LEFT or RIGHT, like a panel lever. It need only agree inside one control
point: the mast at a switch's points faces one way, and the two masts on its legs face the
other way. It need not agree from one control point to the next (owner, 2026-12-05; Codeline
issue 12).

So `F043.A` and `F043.B` are both RIGHT, although on the CATS page they point in opposite
directions, and `F043.B` meets `NI020.B`, which is also RIGHT, across the West Leg. That is
the reverse loop, and it is correct. The owner's ruling: two facing signals may share a
direction, because a signal is known by its signal and head letters, and it governs the route
a train is lined onto.

On an SPCoast sheet the mast's Name carries a side letter and the importer checks the glyph
against it. Here the Name has no side letter, so the glyph alone states the facing. How to
draw nine glyphs around a triangle so that each one states the value in section 4.2 is the
heart of the playtest.

## 6. Where I expect the existing KiCad importer to fall short

These are predictions from reading `tools/layout_compiler/` in FieldUnit-Subdivision; the
drawing session should check each.

1. **Mast names.** The importer takes signal, facing and heads from a Name of the form digits,
   side letter, head letters (`784WBC`). `F043.AB` is not that form, so it will state none of
   them and report them missing; facing then comes from the glyph. The model (schema 3.7.0)
   has `given.signal` and `given.heads`; the mast symbols have no such fields today.
2. **No tangent, and vertical track.** No symbol draws a wye switch or a switch on a vertical
   track. These are the shapes to invent.
3. **Circuit names.** `OS.F043`, `OD.East Leg Wye`: dots and spaces. I do not know that every
   reader accepts them.
4. **Switch names and gangs.** A gang is read as a Value minus its trailing letter (Codeline
   issue 13). `Radum.Sand` and `Radum.Lead` end in letters; they must not be taken for a gang.
5. **Three control points on one sheet** (section 4.5).

## 7. What done looks like

- A new KiCad project (not in the SPCoast project) with this one sheet, using
  `Railroad-Trackplan` symbols and whatever new shapes are needed. New shapes go in a library
  of the playtest's own until the owner accepts them.
- The KiCad importer run on it, and its output compared row by row with the importer's rows
  for the same items (section 2's command): the same switches with the same three legs, the
  same nine masts with the same Kind, heads and facing, the same joints with the same governed
  and approach sides, the same circuits.
- A short list of what differed and why: a symbol or field that is missing, a rule of the
  KiCad importer that assumes SPCoast naming, or an error in this worksheet or in
  `cats_import.py`.

## 8. Open, for the owner or Seth

- Which track is the main at the wye (the top row, or a leg)? It decides which leg of each
  switch is N. The table follows CATS's own normal and reverse.
- Is the second `F043.A` really `F043.AB`?
