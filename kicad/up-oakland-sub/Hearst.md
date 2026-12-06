# Hearst as a KiCad sheet: the second segment of the playtest

The passing siding at Hearst on Seth Neumann's layout (UP-Oakland-Sub), drawn by script on 2026-12-05 from the
CATS and JMRI files. The owner's first look (2026-12-05): nothing he would need to edit by hand. He then changed one thing on every
sheet, the exits: each is now a hierarchical label, joined on the root sheet. So this sheet is the generator's
drawing with his exits; the generator has since been changed to draw exits the same way.

The first segment was the Radum wye (`Radum.md`), which a script drew and the owner corrected
by hand. This sheet is the same script idea with his corrections built in, on the next segment along the
track, to see how much of a sheet a tool gets right when nothing about the segment is unusual.

## The files

| File | What it is |
| :--- | :--- |
| `Hearst.kicad_sch` | The sheet; one sheet of the project `UP-Oakland-Sub` (see `README.md`). `kicad-cli sch erc` reports no violation. |
| `UP-Oakland-Sub.pdf` | The project as KiCad plots it; Hearst is its third page. |
| `Hearst.comparison.txt` | The row-by-row comparison with the CATS import. |
| `../draw_cats_segment.py` | The generator. It takes a window of CATS tiles and a name. |

The sheet uses no symbol of the project's own library. Every symbol is the owner's, from `Railroad-Trackplan`, and KiCad embeds
them in the sheet.

## How to draw it again and check it

```bash
uv run python kicad/draw_cats_segment.py docs/research/seth-cats-41/seth-cats-41.xml docs/research/seth-cats-41/StagingLogix8.xml --window 28 5 38 10 --name Hearst --out kicad/up-oakland-sub --project UP-Oakland-Sub --first-reference 201 --pages docs/research/seth-cats-41/seth-cats-41-pages.txt
```

A second run writes the same file. Once the owner edits the sheet by hand, do not run it again: it overwrites.

The import, the derivation and the comparison are run as for the wye (its README, "How to check it"), with:

```bash
uv run python kicad/up-oakland-sub/compare.py OUT.json CATS.json --interlocking Hearst --switches F039,F038 --circuits "OS.F039,OS.F038,OD.Hearst Main,OD.Hearst Siding,OD.Niles"
```

## What is on the sheet

- Two dual-control switches, `F039` and `F038`, each a `Switch_Dual` with `TC` = `OS.${VALUE}`.
- Six signal joints with their masts. Each mast states `signal`, `direction` and `heads`, and its Value is
  formed from them: `F039EA,B`, `F039WA`, `F039WB`, `F038EA`, `F038EB`, `F038WA,B`.
- Three track circuit markers: `OD.Hearst Main`, `OD.Hearst Siding`, `OD.Niles`.
- Two exits, each a hierarchical label: `WMT` toward the Radum wye, wired on the root sheet to the wye's `EMT2`,
  and `EMT` toward Niles, which ends on the root sheet in a `NextCP Not Modeled`.
- One `Interlocking` and one `House`, both `Hearst`. The name is the page's title in the research notes, not
  the owner's or Seth's ruling.

Not on the sheet: the dark track that crosses the window (the back connector from North Back toward Niles).
No signal of Hearst reaches it inside the window, and it runs up the page, which the generator does not draw.

## The result

- KiCad ERC: no violation. The importer: no error. Codeline's derivation: no error, no warning.
- All six masts have the facing the CATS import gives them, and all six joints the same governed and approach
  sides.
- `Hearst.comparison.txt`: 13 of 35 rows agree, and the 22 that differ are the conventions already listed for the
  wye, none a fault of the track: the OS circuit as a `TC` field and not a marker (6); `Style` where the CATS
  import says `Authorization` and `Operation`, with `CP Name` and `Indication` (2 switches, 3 markers); the
  masts' `direction`, which the CATS import does not state (6); track that stops toward Niles (2);
  one sign, one house and the interlocking's name (3).

## What the generator does, and does not

It lays the sheet out from the CATS grid: a column of tiles is a column of the sheet, a row a row. A column
with a switch is as wide as the switch symbol, and a row is as high as the symbol's diverging leg, so the leg
ends on the next row's track. Names, fields and connections come from the rows `tools/cats_import.py` writes.

It refuses a segment that holds something it cannot draw, writes nothing, and says what. Not built:

- track that runs up the page, and a diverging route that does not end on the next row beside its switch
  (a crossover, a ladder, the wye);
- a switch whose normal route is the diverging one;
- a joint or an end on a top or bottom edge, and a joint on the edge of the window;
- a symbol for a switch that is not `dual` or `locked` with `power`.

So it draws Hearst, and by design it would not draw the wye. Each of those is a case to add when a segment
needs it.

## Open

- **The mast fields are added to each placed mast.** The library's mast symbols do not have `signal`,
  `direction` and `heads` yet ([FieldUnit-Subdivision 170](https://github.com/plocher/FieldUnit-Subdivision/issues/170)).
- **`direction` is W for LEFT and E for RIGHT**, as on the wye sheet. Whether Hearst's masts are E and W or N
  and S is the owner's or Seth's to say.
- **How two sheets join** is settled: by hierarchical labels (the project's `README.md`). The joint of `F039`'s
  mast now has `Radum.Lead` C on its approach side, as the CATS import has.
- **`OD.Niles` has a marker here** and will have one on the Niles sheet: the circuit runs across the cut.
