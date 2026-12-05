# The Radum wye as a KiCad sheet: a playtest

One sheet of Seth Neumann's layout (UP-Oakland-Sub, from CATS and JMRI files) drawn in KiCad with the
`Railroad-Trackplan` symbols, 2026-12-05. The specification is
`docs/research/seth-cats-41/KICAD-wye-worksheet.md`. KiCad is an interim step and Studio is the goal: what is
proven here is the symbols and their fields, not the drawing tool.

The owner has ruled on one point (2026-12-05, worksheet section 4.5): the wye is one interlocking with three
control points, `F043`, `F044` and `NI020`. Not settled, and marked so below: where the project lives, how the
three outgoing tracks end, the interlocking's name, and which control point the two spur switches go with.

## The files

| File | What it is |
| :--- | :--- |
| `radum-wye.kicad_pro`, `radum-wye.kicad_sch` | The project and its one sheet. Opens in KiCad 10; `kicad-cli sch erc` reports no violation. |
| `Radum-Trackplan.kicad_sym`, `sym-lib-table` | The project's own symbol library and the table that names it. |
| `radum-wye.pdf` | The sheet as KiCad plots it, for a reader without KiCad. |
| `edits/2026-12-05-draw-wye.py` | The script that writes the four KiCad files. The sheet is not drawn by hand. |
| `compare.py`, `comparison.txt` | The row-by-row comparison with the CATS import, and its output. |

The location `kicad/radum-wye/` in Codeline is a default taken by the session that asked for this sheet. The
owner has not confirmed it.

## How to draw it again and check it

```bash
uv run python kicad/radum-wye/edits/2026-12-05-draw-wye.py
```

The script reads the donor library `~/Dropbox/KiCad/Railroad/symbols/Railroad-Trackplan.kicad_sym` and writes
nothing outside this directory. Every UUID is derived from a name, so a second run writes the same files, and a
row keeps its id.

The KiCad importer is not in Codeline yet. It was run from a worktree of FieldUnit-Subdivision at
`feat/kicad-encoders` (13aac9e):

```bash
uv run python tools/compile_layout.py <Codeline>/kicad/radum-wye/radum-wye.kicad_sch -o OUT.json --symbols <Codeline>/kicad/radum-wye
```

That command writes no file today: the importer's own schema (3.6.0) refuses a signal that is not a number
(FieldUnit-Subdivision issue 168). For this playtest the importer's modules were called without that gate and
the file was stamped 3.7.0. Codeline then derives it with no error and no warning:

```bash
uv run python tools/derive_layout.py OUT.json -o OUT.derived.json
uv run python tools/cats_import.py docs/research/seth-cats-41/seth-cats-41.xml docs/research/seth-cats-41/StagingLogix8.xml --name UP-Oakland-Sub -o CATS.json
uv run python kicad/radum-wye/compare.py OUT.json CATS.json
```

## What is on the sheet

Everything in section 4 of the worksheet.

- Three dual-control switches with no tangent, `F044`, `NI020` and `F043`, each with its OS circuit in its `TC`
  field (`OS.F044`, ...). No marker is drawn for an OS circuit, as on the SPCoast sheets.
- Nine signal joints (`IRJ-Signal`), each with its mast: a `Signal Mast Double` at each switch's points
  (`F044.AB`, ...) and a `Signal Mast Single` on each leg (`F044.A`, `F044.B`, ...). Pin A of every joint is on
  the switch's side.
- Six track circuit markers: `OD.South Leg Wye`, `OD.East Leg Wye`, `OD.West Leg Wye` on the three legs,
  `OD.Stockton` and `OD.North Back` on the two tracks that leave the top row, `OD.Pleasanton` on the stem.
- The stem, running down the page from `F043`: the electric-lock switches `Radum.Sand` and `Radum.Lead`
  (`Switch_Lock`, no `TC`), each with a spur off its R leg. A spur is a wire, a plain `IRJ`, a wire and a
  `Bumper`: undetected track, as the industry tracks at Gilroy, Sargent and Corporal.
- Three ends, `NextCP Not Modeled`, where track leaves the sheet: Stockton, North Back, Hearst.
- One `GCOR Rule 10` sign, on the South Leg.
- One `Interlocking`, `Radum`, and three `House` symbols, `F044`, `NI020` and `F043`.

## What this playtest invented

Each of these is mine and waits for the owner.

1. **`Switch_Dual_Wye`**, the one new shape. It is `Switch_Dual` with every field kept and the body redrawn:
   C on one side, N and R leaving the other side at equal angles, the small-switch proportions of
   `Switch_Powered_Small`. With no tangent nothing shows which leg is normal, so the N leg carries a small N.
   Both legs leave on the same side of the symbol on purpose (see "East meets West").
2. **No new shape for track that runs up and down the page.** KiCad turns a joint, a switch, a marker or an end
   a quarter, and the importer reads the netlist, so `F043` and the stem are the ordinary symbols turned 90.
   Two things did need care, and neither is a shape. A symbol that is both mirrored and turned a quarter is
   misplaced by the importer (issue 169 below), so the sheet has none on a track pin that matters: both spurs
   leave the stem to the left. And a mast (next item).
3. **A mast is not turned with vertical track.** The importer reads a mast's facing from its glyph: unturned is
   LEFT, a half turn is RIGHT, a quarter turn is neither. So the three masts of `F043` lie along the page
   beside the vertical track, and each of their joints is mirrored so that its SIGNAL pin leaves the track on
   the side the glyph lies toward. There the glyph is a label that points LEFT or RIGHT; it is no longer a
   picture of the signal. The six masts of `F044` and `NI020` stand on track along the page and are drawn as
   SPCoast draws them: on the right of the track as their trains see it, pointing the way those trains run.
4. **Fields `signal` and `heads` on the two mast symbols.** A Name such as `F044.AB` is not the SPCoast form
   (`784WBC`), so the importer reads nothing from it. It does copy every field into `given` as it is spelt,
   so fields with the model's own lower-case names reach the file. That works by accident (issue 170).
5. **Owners for the three leg circuits.** A circuit between two control points of one interlocking must say
   which it belongs to (the importer's `control_point.chains`, an error without it). They are shared out one
   each: South Leg to `F044`, East Leg to `F043`, West Leg to `NI020`. The files state no owner.
6. **Where the regime sign stands.** A sign on a net that holds one joint face is pinned to that face, and its
   regime does not cross the joint (the owner's rule of 2026-11-13, in `tools/layout_model/derive.py`). A
   `BEGIN CTC` at each edge of the sheet, as SPCoast places them, therefore left every piece inside the wye
   under no regime. One sign on the South Leg, whose net holds two joint faces, puts all eleven pieces under
   GCOR Rule 10, ten of them by inheritance.

## East meets West

Facing is LEFT or RIGHT and need only agree inside one control point: the mast at a switch's points faces one
way and the masts on its two legs the other (the owner, 2026-12-05; Codeline issue 12). All nine masts on the
sheet import with the facing the worksheet's section 4.2 asks for.

What the drawing showed: the glyphs of one switch can agree only if its two legs leave on the same side of the
symbol. Draw a wye switch as a wye, one leg to the left and one to the right along the page, and one leg mast
is passed by trains moving right and the other by trains moving left; no pair of glyphs can then say the same
word. `Switch_Dual_Wye` is a Y lying on its side for that reason, and the triangle is closed by the wires.

## The control points, and the questions still open

- **One interlocking, three control points: settled.** The owner's ruling (2026-12-05; worksheet section 4.5).
  The sheet has one `Interlocking` and three houses, `F043`, `F044` and `NI020`; each switch, its three joints
  and its OS circuit carry that house's `CP Name`. The importer accepts three control points on one sheet. The
  masts carry no `CP Name` (the mast symbols have no such field) and the derivation reaches each through its
  joint. The cost of this ruling is item 5 above: someone must say which control point owns each leg circuit.
- **The interlocking's name, `Radum`: not settled.** The CATS research session's suggestion.
- **The two spur switches go with `F043`: not settled.** The same session's suggestion. `Radum.Sand` and
  `Radum.Lead` carry `CP Name` `F043` on the sheet.
- **Where the project lives: not settled.** `kicad/radum-wye/` in Codeline, with a library of its own.
- **How the three outgoing tracks end: not settled.** `NextCP Not Modeled`, as an SPCoast sheet ends a track that goes to a
  place not drawn. The CATS file goes on to the next signal or switch instead.

## The comparison

`comparison.txt` holds every row. 30 of 63 comparisons agree; the 33 that differ fall into seven groups, and
none is a fault of the track as drawn.

Agreeing, row for row: the nine masts (Kind, Style, signal, heads) and their nine facings; five of the nine
signal joints entirely; the legs of `Radum.Sand`; both spurs (plain joint, then bumper); what the three leg
markers and `OD.Pleasanton` stand on.

| Difference | Rows | Why |
| :--- | :--- | :--- |
| The OS circuit has a marker in the CATS import and none in KiCad | the legs of `F044`, `NI020`, `F043`; three signal joints; `OS.*` (6) | Convention. CATS draws the block on one leg and the CATS importer hangs a marker there. An SPCoast sheet states the OS circuit in the switch's `TC` field. Both derive `osCircuit` `OS.F044` (and so on) and the same circuit on each joint's governed side. |
| A switch says `Style: dual` or `lock` in KiCad, `Authorization` and `Operation` in the CATS import | 5 | Gap in the symbols. The switch symbols state one Style word; layout model 3.7.0 also has the two words of `engine/Types.h`. The derivation reads either. |
| KiCad states more on a switch and a marker: `CP Name`, `Indication` | 5 + 6 | The symbols' default `Indication` (`${TC}K`, `${Name}K`) and the control point names. The CATS files state neither. |
| Track ends at the edge of the sheet | `Radum.Lead` C, joints of `F044.AB` and `NI020.AB`, `OD.Stockton`, `OD.North Back`, the three ends (8) | The drawing. One sheet stops where the CATS file goes on to `SG.STAGE.ENTRY`, `NCRY.Back` and `F039.AB`. |
| One regime sign in KiCad, nine in the CATS import | 1 | Convention. The CATS importer writes a sign on every net; KiCad draws one and the rest inherit. Every piece derives GCOR Rule 10 on both sides. |
| Three houses in KiCad, none in the CATS import | 1 | The owner's ruling on the control points, above; the CATS files name none. |
| The interlocking is `Radum` in KiCad, `UP-Oakland-Sub` in the CATS import | 1 | The CATS importer writes the whole layout as one interlocking; this sheet is a part of it. |

Not compared, because the sheet does not draw it: the office. The CATS import writes one office unit, `CATS`,
of Style `Digicon`; the sheet has no office symbol.

## Where the KiCad importer fell short

The worksheet's five predictions, then what else turned up.

1. **Mast names: confirmed.** `mast.name` at missing for all nine. Signal and heads reach the file only through
   item 4 above; facing only through the glyph. A mast turned a quarter states no facing, and a mast with a
   signal and no facing then fails `mast.letters`, an error, so no file is written.
   Filed: [FieldUnit-Subdivision 170](https://github.com/plocher/FieldUnit-Subdivision/issues/170); noted on
   [Codeline 12](https://github.com/plocher/Codeline/issues/12).
2. **No tangent, and vertical track: half right.** A wye switch needed a symbol. Vertical track needed none,
   but it found a defect: the importer's geometry mirrors before it turns and KiCad turns before it mirrors,
   so a symbol that is mirrored and turned a quarter is placed where KiCad does not place it. A switch drawn
   so gave two false `geometry.run_end` errors; a signal joint drawn so gives no error and a
   `geometry.track` run that names the joint's sides the wrong way round, against the file's own relations.
   The sheet as committed has three such joints (the masts of `F043`); their relations are right and their
   geometry runs are wrong.
   Filed: [FieldUnit-Subdivision 169](https://github.com/plocher/FieldUnit-Subdivision/issues/169).
3. **Circuit names with dots and spaces: no trouble.** `OS.F043` and `OD.East Leg Wye` pass the importer, the
   schema and the derivation.
4. **Switch names that end in a letter: no trouble here.** `Radum.Sand` and `Radum.Lead` are not taken for a
   gang; neither derives one.
5. **Three control points on one sheet: accepted**, at the cost of item 5 of the inventions.
6. **The importer's schema is 3.6.0** and refuses a signal that is not a number, so `compile_layout.py` as it
   stands writes no file for this sheet. Already filed by the owner:
   [FieldUnit-Subdivision 168](https://github.com/plocher/FieldUnit-Subdivision/issues/168).
7. **Not shortfalls, but a first-time drawer meets them:** the leg circuits' owners (invention 5) and the
   pinned regime sign (invention 6). Both are rules working as written.

The importer's remaining notes are what the sheet does not draw: no `Railroad` symbol, no processor and no code
line on the interlocking, no levers, no local locks, no mast devices. The derivation adds `switch.home` for
`Radum.Sand` and `Radum.Lead`: a train reaches each from a bumper or from Hearst without passing a controlled
signal. It says the same of the CATS import.

## How mechanical was it

This decides whether a general CATS-to-KiCad tool is worth building, so here is what took thought and what
did not. The judgement at the end is mine.

Mechanical, given the rows `tools/cats_import.py` already writes:

- every field: names, `TC`, mast Kind and Style, signal, heads;
- every connection: which pin meets which. The script draws each wire from pin to pin through KiCad's own
  placement transform, so a wire cannot miss a pin. The one wrong netlist was the script's own first guess at that transform
  (it mirrored before turning, the importer's mistake of issue 169), which `kicad-cli sch erc` caught;
- the symbol for a switch, from its Authorization, Operation and whether it has a tangent;
- a mast's turn, from its facing and the way its track runs.

Not mechanical:

- **Position.** Every coordinate on this sheet was chosen by hand. The CATS grid gives an order, but the
  symbols have fixed sizes (a `Switch_Lock` is 29 mm long with its R leg 16.5 mm off the track), so a grid
  tile cannot simply be scaled.
- **Labels.** Four rounds of plotting and looking. On a symbol turned a quarter a field's angle and
  justification do not behave as on one that is not.
- **Decisions the CATS files do not hold:** the control points, the owners of the circuits between them, where
  the sheet stops and how each track ends there, where one regime sign must stand.
- **The importer's limits,** each found by running it: the mirrored quarter turn, the quarter-turned mast, the
  schema.

My reading: a generator from the layout model to a KiCad sheet is feasible, and the connecting half of it
exists in this script. It would produce sheets that import correctly and look poor, and a person would still
place them. Since the CATS importer already writes the same model directly, such a tool buys a drawing, not
data. Whether that is worth building depends on whether KiCad sheets of a CATS layout are wanted for their own
sake before Studio exists.
