# UP-Oakland-Sub as a KiCad project: a playtest

Seth Neumann's layout (UP-Oakland-Sub, from CATS and JMRI files) drawn in KiCad with the owner's
`Railroad-Trackplan` symbols, one sheet per segment, begun 2026-12-05. KiCad is an interim step and Studio is
the goal: what is proven here is the symbols and their fields.

Open `UP-Oakland-Sub.kicad_pro`. `UP-Oakland-Sub.pdf` is the same for a reader without KiCad.

| Sheet | Segment (CATS tiles) | How it was drawn | Checked by the owner |
| :--- | :--- | :--- | :--- |
| `UP-Oakland-Sub.kicad_sch` | the root: a sheet symbol per segment and the wires that join them | by the owner; the five new sheets and their joins by `kicad/add_cats_sheets.py` | his part |
| `Radum.kicad_sch` | the Radum wye | by a script first, then by the owner's hand (`Radum.md`) | yes |
| `Hearst.kicad_sch` | Hearst, 28 5 38 10 | `kicad/draw_cats_segment.py`, then the owner's exits (`Hearst.md`) | yes |
| `Berryessa.kicad_sch` | North Back and Berryessa, 26 1 49 3 | `kicad/draw_cats_segment.py` | no |
| `Niles.kicad_sch` | Niles, 39 4 49 10 | the same | no |
| `Nummi.kicad_sch` | Nummi and Warm Springs, 0 13 22 18 | the same | no |
| `Milpitas.kicad_sch` | Milpitas, 23 13 39 18 | the same | no |
| `San-Jose.kicad_sch` | San Jose and Diridon, 40 13 49 18 | the same | no |

Not drawn: **Staging** (tiles 0 1 14 6). The generator draws it, but its yard ladder stacks four switches in one
column of tiles, and the switch symbols drawn one below the other touch pin on pin; the importer then sees two
switches shorted. It wants laying out by hand, or a rule for ladders. The wye's Stockton exit therefore still
ends on the root sheet.

Each segment is its own interlocking with its own house, as the SPCoast project draws each control point on its
own sheet. Imported, the project is one layout of seven interlockings. On a copy of the project as committed:

- the importer reports no error, and Codeline's derivation no error and no warning;
- every mast on the five new sheets has the facing the CATS import gives it, and every signal joint the same
  governed side;
- `kicad-cli sch erc` reports six warnings and no error. The warnings are Hearst's six masts, whose embedded
  symbol no longer matches the library since the library's masts were given their three fields the same day.
  "Update symbols from library" on that sheet clears them.

## How the sheets join

Each exit of a sheet is a hierarchical label and a pin on the root sheet (the owner, 2026-12-05); a wire on the
root joins two pins that are the same track. The importer follows it. `kicad/add_cats_sheets.py` found the pairs
from the CATS file, each on a lane of its own between the two rows of sheets:

| Joined | The track |
| :--- | :--- |
| Radum `EMT2` to Hearst `WMT` | the lead from the wye (the owner's wire) |
| Hearst `EMT` to Niles `WMT1` | the main; the owner's end there (joint, sign, NextCP) gave way to the join |
| Berryessa `SMT1` to Niles `WMT2` | the dark back connector, which no sheet draws between the two |
| Berryessa `SMT2` to Niles `NMT` | the Niles cutoff |
| Niles `EMT` to Nummi `WMT` | the layout wraps: the right end of the middle line is the left end of the lower one |
| Nummi `EMT1`, `EMT2` to Milpitas `WMT1`, `WMT2` | the main and the yard lead |
| Milpitas `EMT` to San Jose `WMT` | the main |
| Berryessa `EMT` to San Jose `EMT` | the right ends of the upper and the lower line are one track |

Not joined yet: **Radum `EMT1` and Berryessa `WMT`**, the two sides of North Back. Each ends on the root
sheet. Joined, the track between the wye's `NI020` signal and Berryessa's `NI010` signal holds `NCRY.Back`, a
dual-control switch with no signal of its own. I left the join out because the donor importer reports that as an
error (`reference.track`). That was the wrong reason. The drawing would be well formed, and the error is the
importer's opinion of the railroad, not a fault in the file. Codeline's derivation no longer has that rule (the
owner, 2026-12-04): a track net that joins two sheets is a fact of the drawing, and any switch may stand on it.
Whether signals protect a dispatcher's switch is asked of every such switch alike (`home_signals`). The donor
importer's own log still prints the old error; Codeline does not read it. The join waits only for the owner's
word and a closed KiCad. `NCRY.Back` itself is a fact of Seth's layout, already in the research review as an
operating note (a train reaches a switch on controlled track without passing a signal).

## Adding or redrawing a sheet

1. Close the project in KiCad.
2. Draw the sheet:

```bash
uv run python kicad/draw_cats_segment.py docs/research/seth-cats-41/seth-cats-41.xml docs/research/seth-cats-41/StagingLogix8.xml --window X0 Y0 X1 Y1 --name NAME --out kicad/up-oakland-sub --project UP-Oakland-Sub --first-reference N01 --pages docs/research/seth-cats-41/seth-cats-41-pages.txt --placed kicad/up-oakland-sub/NAME.placed.json
```

3. Put it on the root sheet and join it:

```bash
uv run python kicad/add_cats_sheets.py docs/research/seth-cats-41/seth-cats-41.xml docs/research/seth-cats-41/StagingLogix8.xml --project UP-Oakland-Sub --dir kicad/up-oakland-sub --hand kicad/up-oakland-sub/hand-exits.json --pages docs/research/seth-cats-41/seth-cats-41-pages.txt kicad/up-oakland-sub/*.placed.json
```

Give each sheet its own hundred of references (Hearst 201, Berryessa 301, Niles 401, Nummi 501, Milpitas 601,
San Jose 701), so no two sheets share one. The windows must not overlap each other or the hand-drawn wye.

What the generator does (the head of `kicad/draw_cats_segment.py` says more):

- Every symbol lies along the page; only wires bend. Track that CATS draws slanting or up the page is a wire
  from one edge of its tile to another, and a joint on such track lies across it.
- A switch's diverging leg ends on the next row beside the switch, and a joint on that leg sits against the
  symbol's R pin.
- A mast states `signal`, `direction` (W for LEFT, E for RIGHT) and `heads`.
- A joint with two masts back to back is an `IRJ-Signals`.
- A circuit that crosses the cut between two sheets has one marker, on the sheet that holds the circuit's first
  tile; joined, two markers would name one circuit twice.
- A switch the CATS import gives no Authorization or Operation is drawn `Switch_Manual` when the CATS file gives
  it no motor (`JPB.Track`, `Yard.Throat` at Milpitas). That is the generator's reading.
- It overwrites a sheet of the same name, hand edits included. `Radum` and `Hearst` must not be redrawn.

`add_cats_sheets.py` adds sheet symbols, pins, joins and ends; it leaves alone what is on the root sheet, except
an end that a new join replaces, and it says what it removed. It rewrites the root sheet's file layout once.

## The other files

| File | What it is |
| :--- | :--- |
| `compare.py`, `*.comparison.txt` | The row-by-row comparison of a sheet with the CATS import, and its output for each sheet. |
| `*.placed.json` | What the generator placed on a sheet and where its exits lead: read by `add_cats_sheets.py` and `compare.py`. |
| `hand-exits.json` | The same for the exits of the two sheets drawn by hand. |
| `Radum-Trackplan.kicad_sym`, `sym-lib-table` | The project's own library: the two mast symbols the wye sheet still uses. |
| `edits/` | One-time edits and the retired first drawing of the wye; each file's head says what it did. |

`kicad/draw_cats_root.py` wrote the first root sheet. It refuses to write over one that is there.

## Reading the comparisons

A sheet's comparison counts few agreeing rows (3 of 22 for Berryessa) and that reads worse than it is. The rows
that differ are, on every sheet: the OS circuit as a `TC` field where the CATS import hangs a marker; `Style`
where the CATS import says `Authorization` and `Operation`; the masts' `direction`, which the CATS import does
not state; a joint of another sheet, which `compare.py` cannot name; and the house and the interlocking's name.
No row differs in what joins what, or in which way a mast faces.

## Open, for the whole project

- **The five new sheets are unchecked by the owner**, and their layout is the CATS grid's: correct, not tidy.
- **Staging**, and with it the wye's Stockton exit.
- **`NCRY.Back`**: the join of Radum `EMT1` and Berryessa `WMT` is not drawn yet (above).
- **The names of the interlockings** are the research pages' titles, shortened.
- **No `Railroad` symbol** states the layout's name, region, era and rulebook; the importer reports it missing.
- **CTC signs.** The owner's signs stand at the wye's Stockton and North Back ends. The other ends are joins now,
  and the new end at Berryessa's North Back side has no sign. Every piece still derives GCOR Rule 10.
