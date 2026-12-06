# UP-Oakland-Sub as a KiCad project: a playtest

Seth Neumann's layout (UP-Oakland-Sub, from CATS and JMRI files) drawn in KiCad with the owner's
`Railroad-Trackplan` symbols, one sheet per segment, begun 2026-12-05. KiCad is an interim step and Studio is
the goal: what is proven here is the symbols and their fields.

Open `UP-Oakland-Sub.kicad_pro`. `UP-Oakland-Sub.pdf` is the same for a reader without KiCad.

| Sheet | Segment (CATS tiles) | How it was drawn | Checked by the owner |
| :--- | :--- | :--- | :--- |
| `UP-Oakland-Sub.kicad_sch` | the root: a sheet symbol per segment and the wires that join them | by the owner; the generated sheets were added by `kicad/add_cats_sheets.py` and their joins tidied by him | yes, but for Staging's end |
| `Radum.kicad_sch` | the Radum wye | by a script first, then by the owner's hand (`Radum.md`) | yes |
| `Hearst.kicad_sch` | Hearst, 28 5 38 10 | `kicad/draw_cats_segment.py`, then the owner's exits (`Hearst.md`) | yes |
| `Berryessa.kicad_sch` | North Back and Berryessa, 26 1 49 3 | `kicad/draw_cats_segment.py`, then cleaned up by the owner | yes |
| `Niles.kicad_sch` | Niles, 39 4 49 10 | the same | yes |
| `Nummi.kicad_sch` | Nummi, 0 13 18 18 | the same | yes |
| `Milpitas.kicad_sch` | Warm Springs and Milpitas, 19 13 39 18 | the same; the owner moved `M009` here from Nummi | yes |
| `San-Jose.kicad_sch` | San Jose and Diridon, 40 13 49 18 | the same | yes |

| `Staging.kicad_sch` | Staging, 0 1 14 6 | `kicad/draw_cats_segment.py`, as it came out | no: it is there for him to fix by hand |

**Staging wants the owner's hand.** It is drawn so that he has something to fix, not because it is right:

- Its yard ladder stacks four switches in one column of tiles. Drawn one below the other, `STAGING.2` and
  `STAGING.3` have C and N on one wire, and their R legs reach the wrong neighbour. The donor importer reports
  both (`track.shorted`); the comparison shows the three ladder switches' legs differing from the CATS import.
  `Staging.Spur` and the crossover's two switches want tidying too.
- It is not joined to the wye. Its `EMT` ends on the root sheet in a `NextCP Not Modeled`, and the wye's `WMT`
  keeps the owner's end with its CTC sign. Staging's `EMT` and the wye's `WMT` are the same track (my reading of
  the CATS grid: the Stockton line on row 2). Both sheets carry a marker for `OD.Stockton`; joined, one of the
  two must go, or the circuit is named twice.
- Every piece of it derives under no regime (`regime.none`), since no sign reaches it.

Each segment is its own interlocking with its own house, as the SPCoast project draws each control point on its
own sheet. Imported, the project is one layout of eight interlockings. On a copy of the project as committed:

- Codeline's derivation reports no error and no warning (it does not see Staging's shorted ladder; the donor importer does);
- the donor importer's own log has three errors of one retired rule (`reference.track`; see North Back below) and two for Staging's ladder;
- every mast on the five generated sheets has the facing the CATS import gives it, and every signal joint the
  same governed side;
- `kicad-cli sch erc` reports no violation.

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
| Nummi `EMT1` to Milpitas `WMT` | the main, cut at the points of `M009`: the owner moved the switch and its two westward masts to Milpitas, so the yard lead no longer crosses a sheet |
| Radum `EMT1` to Berryessa `WMT` | North Back, joined by the owner |
| Milpitas `EMT` to San Jose `WMT` | the main |
| Berryessa `EMT` to San Jose `EMT` | the right ends of the upper and the lower line are one track |

**North Back.** The track between the wye's `NI020` signal and Berryessa's `NI010` signal holds `NCRY.Back`, a
dual-control switch with no signal of its own. I first left this join out because the donor importer reports it
as an error (`reference.track`). That was the wrong reason: the drawing is well formed, and the error is the
importer's opinion of the railroad. Codeline's derivation has no such rule (the owner, 2026-12-04): a track net
that joins two sheets is a fact of the drawing, and any switch may stand on it. The donor importer's own log
still prints the old error, three times (for `NCRY.Back` and for `M009` at the Nummi and Milpitas cut); Codeline
does not read that log. What Codeline's derivation does say is true of Seth's layout and is reported as not yet
drawn, not as an error (`switch.home`): a train can reach `NCRY.Back` from the spur's end without passing a
signal.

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
| `edits/` | One-time edits and the retired first drawing of the wye; each file's head says what it did. |

`kicad/draw_cats_root.py` wrote the first root sheet. It refuses to write over one that is there.

## Reading the comparisons

A sheet's comparison counts few agreeing rows (3 of 22 for Berryessa) and that reads worse than it is. The rows
that differ are, on every sheet: the OS circuit as a `TC` field where the CATS import hangs a marker; `Style`
where the CATS import says `Authorization` and `Operation`; the masts' `direction`, which the CATS import does
not state; a joint of another sheet, which `compare.py` cannot name; and the house and the interlocking's name.
No row differs in what joins what, or in which way a mast faces.

## Open, for the whole project

- **`*.placed.json` for Nummi and Milpitas were corrected by hand** after the owner moved `M009`; the generator, run again on its old windows, would not reproduce his sheets.
- **Staging** is drawn but not right, and not joined to the wye (above).
- **The names of the interlockings** are the research pages' titles, shortened.
- **No `Railroad` symbol** states the layout's name, region, era and rulebook; the importer reports it missing.
- **CTC signs.** The owner's signs stand at the wye's Stockton and North Back ends. The other ends are joins now,
  and the new end at Berryessa's North Back side has no sign. Every piece still derives GCOR Rule 10.
