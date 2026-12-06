# The Radum wye as a KiCad sheet: a playtest

One sheet of Seth Neumann's layout (UP-Oakland-Sub, from CATS and JMRI files) drawn in KiCad with the
`Railroad-Trackplan` symbols, 2026-12-05. The specification is
`docs/research/seth-cats-41/KICAD-wye-worksheet.md`. KiCad is an interim step and Studio is the goal: what is
proven here is the symbols and their fields, not the drawing tool.

The sheet was drawn twice on that day. A script drew it first, with an invented wye switch symbol, vertical
track and three houses. The owner then redrew it by hand, and the sheet here is his drawing: ordinary switch
symbols, one house. This file describes the hand drawing and says what the first drawing taught.

## The files

| File | What it is |
| :--- | :--- |
| `Radum.kicad_sch` | The sheet, drawn by hand; one sheet of the project `UP-Oakland-Sub` (see `README.md`). Opens in KiCad 10; `kicad-cli sch erc` reports no violation. |
| `Radum-Trackplan.kicad_sym`, `sym-lib-table` | The project's own symbol library and the table that names it. Only the two mast symbols are still used from it. |
| `UP-Oakland-Sub.pdf` | The project as KiCad plots it, for a reader without KiCad; the wye is its second page. |
| `compare.py`, `Radum.comparison.txt` | The row-by-row comparison with the CATS import, and its output. The script also compares another segment when given its switches and circuits. |
| `edits/2026-12-05-draw-wye.py` | Retired. The script that made the first drawing; it refuses to run without `--overwrite-the-hand-drawing`. |

Every symbol on the sheet except the masts now comes from the owner's `Railroad-Trackplan` library, among them
the new `Switch_Lock_NO_TC` and the `IRJ-Signal` that shows the direction of traffic. KiCad embeds every symbol
in the sheet, so the sheet opens anywhere. The nine masts keep the project's two mast symbols, for the fields
described under the findings; the owner has removed everything else from the project's library.

Where the project lives, `kicad/up-oakland-sub/` in Codeline, is a default the owner has not confirmed. It was
`kicad/radum-wye/` until the Hearst sheet joined it; the issues filed that day name the old directory.

## How to check it

The KiCad importer is not in Codeline yet. It was run from FieldUnit-Subdivision at `feat/kicad-encoders`:

```bash
uv run python tools/compile_layout.py <Codeline>/kicad/up-oakland-sub/UP-Oakland-Sub.kicad_sch -o OUT.json --symbols <Codeline>/kicad/up-oakland-sub
```

That command writes no file today: the importer's own schema (3.6.0) refuses a signal that is not a number
([FieldUnit-Subdivision 168](https://github.com/plocher/FieldUnit-Subdivision/issues/168)). For this playtest
the importer's modules were called without that gate and the file was stamped 3.7.0. Codeline then derives it
with no error and no warning:

```bash
uv run python tools/derive_layout.py OUT.json -o OUT.derived.json
uv run python tools/cats_import.py docs/research/seth-cats-41/seth-cats-41.xml docs/research/seth-cats-41/StagingLogix8.xml --name UP-Oakland-Sub -o CATS.json
uv run python kicad/up-oakland-sub/compare.py OUT.json CATS.json --interlocking Radum
```

## What is on the sheet

- Three dual-control switches, `F044`, `NI020` and `F043`, drawn with the ordinary `Switch_Dual`, each with
  Seth's OS circuit in its `TC` field (`OS.${VALUE}`, so `OS.F044`). The wye is made by the wires: each switch
  lies along the page and its diverging leg bends to meet the next.
- Nine signal joints (`IRJ-Signal`), each with its mast: a `Signal Mast Double` at each switch's points
  and a `Signal Mast Single` on each leg. Each mast states `signal`, `direction` and `heads` as fields, and its
  Value is formed from them (`${signal}${direction}${heads}`): `F044EA,B` at the points of `F044`, `F044WA` and
  `F044WB` on its legs, and so on. Seth's names for them are `F044.AB`, `F044.A`, `F044.B`.
- Six track circuit markers: `OD.South Leg Wye`, `OD.East Leg Wye`, `OD.West Leg Wye` on the legs (the East and
  West markers turned a quarter onto wires that run up the page), `OD.Stockton`, `OD.North Back` and
  `OD.Pleasanton`.
- The lead toward Hearst, along the page from `F043`: the electric-lock switches `Radum.Sand` and `Radum.Lead`
  (`Switch_Lock_NO_TC`: they stand in `OD.Pleasanton` and have no circuit of their own), each with a spur of
  undetected track: a wire, a plain `IRJ`, a wire and a `Bumper`.
- Three exits, each a hierarchical label: `WMT` toward Stockton, `EMT1` toward North Back, `EMT2` toward
  Hearst. On the root sheet `WMT` and `EMT1` each end in a `NextCP Not Modeled`, a plain `IRJ` and a CTC sign;
  `EMT2` is wired to Hearst's `WMT`.
- One `Interlocking`, `Radum`, and one `House`, `Radum`.
- Two blue bus lines lettered CTC, above the top row and below the lead. They are the owner's sketch of how a
  prototype plan states the control regime: a band along the page whose ends mark where the regime changes.
  The importer does not read a bus or a text; the three signs state the regime.

## What the playtest found

Each judgement here is the drawing session's, unless it names the owner.

1. **No new shape is needed for a wye.** The first drawing invented `Switch_Dual_Wye`, a switch with no
   tangent. The owner's drawing uses `Switch_Dual` and bends the wires. It imports to the same rows.
2. **No new shape is needed for track that runs up the page.** A wire turns a corner; a track circuit marker
   turned a quarter imports correctly. The first drawing also turned switches and joints a quarter and met two
   importer defects doing so (below). The hand drawing turns none.
3. **A mast states its facts as fields, and nothing reads them out of its name.** The importer takes a mast's
   signal, direction and heads by parsing its Name, which fits only the SPCoast form (`784WBC`). Seth's names
   fit no grammar (`F044.AB`, but also `SG.STAGE.ENTRY`, and `F043.A` used for two masts). The owner's rulings
   (2026-12-05): the facts are three fields, `signal`, `direction` and `heads`; the Value is drawing, formed
   from them; the Name is identity; nothing that ingests a mast depends on the text of either. `direction` is
   N, S, E or W, the letter that on the prototype separates the masts one signal lever governs: N or W faces
   LEFT, S or E faces RIGHT, and Codeline does not care which pair a layout uses. `heads` is the model's comma
   list (`A,B`), so a two-head mast's Value carries the comma; the owner accepts that. On this sheet the three
   fields reach the file only because the importer copies every field as it is spelt, and `mast.name` still
   reports all nine ([FieldUnit-Subdivision 170](https://github.com/plocher/FieldUnit-Subdivision/issues/170)).
4. **East meets West.** Facing is LEFT or RIGHT and need only agree inside one control point: the mast at a
   switch's points faces one way and the masts on its two legs the other (the owner, 2026-12-05;
   [Codeline 12](https://github.com/plocher/Codeline/issues/12)). All nine masts import with the facing the
   worksheet asks for. Nothing checks a mast's glyph against its joint's governed side: three masts drawn the
   other way round imported without a word, because they still agreed with each other.
5. **A signal joint can be the wrong way round and look right.** `IRJ-Signal` has a governed side (pin A) and
   an approach side (pin B). Its body is nearly symmetric, so a joint turned a half turn to bring its SIGNAL
   pin to the mast keeps the mast where it was and swaps A and B. The joint of `F043.AB` was so for one
   commit: the mast right, the file saying it governed away from its switch, and no report. The owner's cue:
   the joint's `CP Name` text belongs on the mast's side, between mast and track
   ([FieldUnit-Subdivision 172](https://github.com/plocher/FieldUnit-Subdivision/issues/172)).
6. **A switch inside someone else's circuit needs a symbol with no `TC`.** Every powered switch symbol
   defaults its `TC` to `${VALUE}T1`, an OS circuit of its own, which is SPCoast's practice at a control
   point. Seth's two spur switches stand in `OD.Pleasanton`; a `TC` on them is `circuit.names`, an error. They
   are electric locks, crew operated and released by the dispatcher's block authority, so
   `Switch_Powered_NO_TC` would say the wrong thing. The owner added `Switch_Lock_NO_TC` (2026-12-05).
7. **A mast cannot be turned a quarter.** The importer reads LEFT from an unturned glyph and RIGHT from a half
   turn, and nothing from a quarter turn. The owner's rule (2026-12-05): WEST and NORTH are the same, EAST and
   SOUTH are the same, so a quarter turn should still state a facing (noted on FieldUnit-Subdivision 170).

## Houses and control points

In the strict sense of a US&S CTC machine the three wye switches are three control points; in the sense of a
Digicon office the wye is one interlocking (the owner, 2026-12-05). The first drawing had three houses,
because the model's only word for a control point is a `House` of Kind `CONTROL_POINT`, and that forced an
invented owner for each leg circuit. The sheet now has one house, and nothing needs an invented owner.

The layout needs no field processor, so the owner would draw no house and state no `CP Name`. Today that
fails: Codeline's own derivation requires a house to reach every switch, mast and circuit, and the CATS
import needs `--control-point` for the same reason. The owner's ruling: an interlocking with no house is one
control point, called by the interlocking's name, and a `CP Name` that names the interlocking is accepted
([Codeline 15](https://github.com/plocher/Codeline/issues/15)). The `Interlocking` symbol stays required. A
sheet without one imports as an empty file with no error
([FieldUnit-Subdivision 171](https://github.com/plocher/FieldUnit-Subdivision/issues/171)).

Not settled: the interlocking's name, `Radum`, which is the CATS research session's suggestion.

## The regime signs

As now drawn, the project has a CTC sign at each of its three ends on the root sheet, and both sheets derive
GCOR Rule 10. One sign alone did the same, by inheritance; the owner drew all three for documentation and safety. What follows describes the wye sheet before the sheets were joined, when each of
its three exits had its own end, joint and sign. The finding stands.

The owner's rule (2026-12-05): on the prototype a regime changes at an insulated joint, so a BEGIN or END sign
lands on one pin of an `IRJ`, and the regime is on that pin's side. That is why each exit has a plain `IRJ`
with the sign on its inner side. The whole wye derives GCOR Rule 10.

The derivation does not yet read it that way. It decides where a sign stands by counting the joint faces on
the sign's net, so the three exits, drawn alike, are read two ways: at Hearst the sign is taken to stand at
its joint, and the stub beyond is reported under no regime, which the owner says is right for this drawing; at
Stockton and North Back the first signal's joint shares the net, the sign is taken to stand at neither, and
CTC spreads outward as well. The rule and its four weak cases are
[Codeline 16](https://github.com/plocher/Codeline/issues/16).

The two CTC bus lines raise the same question from the other side. A band along the bottom of a linear plan
says where a regime holds by position across the page. Read by a tool, that is geometry, which the importer
avoids everywhere else, and on a wye one band is not enough: this sheet needs two, and the legs that run up
the page lie under neither's ends. As drawn, the bands are for the reader and the signs are for the tool, and
nothing keeps the two in agreement.

## The comparison

`Radum.comparison.txt` holds every row. 24 of 63 comparisons agree. A mast is matched by its signal and heads, not by
its name, so `F044EA,B` on the sheet is compared with `F044.AB` of the CATS import.

Agreeing, row for row: the nine masts' facings; five of the nine
signal joints entirely; the legs of `Radum.Sand`; both spurs (plain joint, then bumper); what the three leg markers and
`OD.Pleasanton` stand on.

| Difference | Rows | Why |
| :--- | :--- | :--- |
| The OS circuit has a marker in the CATS import and none in KiCad | the legs of the three wye switches, three signal joints, `OS.*` (12) | Convention. CATS draws the block on one leg and the CATS importer hangs a marker there; an SPCoast sheet states the OS circuit in the switch's `TC` field. Both say `OS.F044` and so on. |
| A switch says `Style: dual` or `lock` in KiCad, `Authorization` and `Operation` in the CATS import | the five switches' fields (5, shared with the rows above and below) | Gap in the symbols. The switch symbols state one Style word; layout model 3.7.0 also has the two words of `engine/Types.h`. The derivation reads either. |
| KiCad states a mast's `direction` | the nine masts' fields (9) | The new field. Kind, Style, signal and heads agree on all nine; the CATS import states no direction, only the facing, which agrees. |
| KiCad states more on a switch and a marker: `CP Name`, `Indication` | the switches and the six markers (6 more) | The symbols' default `Indication` and the house's name. The CATS files state neither. |
| Track leaves the sheet | `Radum.Lead` C, the joints of `F044.AB` and `NI020.AB`, `OD.Stockton`, `OD.North Back` (5) | The drawing. At Stockton and North Back the layout as drawn stops at a plain joint and an end, where the CATS file goes on to `SG.STAGE.ENTRY` and `NCRY.Back`. `Radum.Lead` C agrees in fact: it reaches the joint of `F039`'s mast, which is on the Hearst sheet, and the script does not name a joint of another sheet. |
| Two regime signs on these nets in KiCad, nine in the CATS import | 1 | Convention. The CATS importer writes a sign on every net; KiCad draws one at each end of the project, on the root sheet, and the rest inherit. |
| One house in KiCad, none in the CATS import | 1 | Codeline 15. |
| The interlocking is `Radum` in KiCad, `UP-Oakland-Sub` in the CATS import | 1 | The CATS importer writes the whole layout as one interlocking; this sheet is a part of it. |

The three rows "end toward ..." agree only because `compare.py` looks for an end on the circuit's own net,
and each end now stands beyond a joint: both sides show none. The script was written for the first drawing.

Not compared, because the sheet does not draw it: the office. The CATS import writes one office unit, `CATS`,
of Style `Digicon`; the sheet has no office symbol.

## Where the KiCad importer fell short

The worksheet's five predictions, then what else turned up.

1. **Mast names: confirmed.** `mast.name` at missing for all nine; see items 3 and 7 of the findings.
2. **No tangent, and vertical track: neither needed a shape.** The first drawing did find a defect: the
   importer's geometry mirrors before it turns and KiCad turns before it mirrors, so a symbol that is mirrored
   and turned a quarter is placed where KiCad does not place it
   ([FieldUnit-Subdivision 169](https://github.com/plocher/FieldUnit-Subdivision/issues/169)).
3. **Circuit names with dots and spaces: no trouble.**
4. **Switch names that end in a letter: no trouble here.** `Radum.Sand` and `Radum.Lead` are not taken for a
   gang.
5. **Three control points on one sheet: accepted**, at a cost the owner's one house removes.
6. **The importer's schema is 3.6.0** (FieldUnit-Subdivision 168).
7. **A sheet with no `Interlocking` symbol is an empty file and no error** (FieldUnit-Subdivision 171).

The importer's remaining notes are what the sheet does not draw: no `Railroad` symbol, no processor and no code
line on the interlocking, no levers, no local locks, no mast devices. The derivation adds `switch.home` for
`Radum.Sand` and `Radum.Lead`: a train reaches each from a bumper or from Hearst without passing a controlled
signal. It says the same of the CATS import.

## How mechanical was it

This decides whether a general CATS-to-KiCad tool is worth building. The judgement is the drawing session's.

The first drawing was made by script from the rows `tools/cats_import.py` writes. Mechanical: every field,
every connection (each wire drawn from pin to pin through KiCad's placement transform), the symbol for a
switch, a mast's turn. Not mechanical: every position, the labels (four rounds of plotting and looking), and
the decisions the CATS files do not hold: the houses, where the sheet stops, where a regime sign stands.

The owner, who redrew it, judges it differently from the drawing session's first reading (2026-12-05): the
original trackwork was almost completely right. All he did was refactor the three wye switches onto ordinary
symbols, flip the left and right of `Radum.Sand` and `Radum.Lead`, and work through a few defects
interactively. So a generator's sheet is a sound start that a person adjusts, not one a person redraws. The
CATS importer already writes the same model directly, so such a tool buys a drawing and the review that a
drawing allows, not data.

The second segment, Hearst, is drawn by a generator with his corrections built in: `Hearst.md`.
