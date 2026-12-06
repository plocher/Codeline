# UP-Oakland-Sub as a KiCad project: a playtest

Seth Neumann's layout (UP-Oakland-Sub, from CATS and JMRI files) drawn in KiCad with the owner's
`Railroad-Trackplan` symbols, one sheet per segment, begun 2026-12-05. KiCad is an interim step and Studio is
the goal: what is proven here is the symbols and their fields.

Open `UP-Oakland-Sub.kicad_pro`. `UP-Oakland-Sub.pdf` is the same for a reader without KiCad.

| Sheet | Segment | How it was drawn | Notes |
| :--- | :--- | :--- | :--- |
| `UP-Oakland-Sub.kicad_sch` | the root: one sheet symbol per segment, no track | `kicad/draw_cats_root.py` | |
| `Radum.kicad_sch` | the Radum wye | by a script first, then by the owner's hand | `Radum.md` |
| `Hearst.kicad_sch` | the passing siding at Hearst | `kicad/draw_cats_segment.py` | `Hearst.md` |

Each segment is its own interlocking with its own house, as the SPCoast project draws each control point on
its own sheet. Imported, the project is one layout of two interlockings, `Radum` and `Hearst`, and the import
the derivation and `kicad-cli sch erc` report no error. Each of the three ends on the root sheet (Stockton, North
Back, Niles) has a plain `IRJ` and a CTC sign, the owner's, for documentation and safety: one would spread CTC
everywhere, as the rules stand.

## Adding a segment

1. Close the project in KiCad.
2. Draw the segment's sheet:

```bash
uv run python kicad/draw_cats_segment.py docs/research/seth-cats-41/seth-cats-41.xml docs/research/seth-cats-41/StagingLogix8.xml --window X0 Y0 X1 Y1 --name NAME --out kicad/up-oakland-sub --project UP-Oakland-Sub --first-reference N01 --pages docs/research/seth-cats-41/seth-cats-41-pages.txt
```

3. In KiCad, place a sheet symbol for `NAME.kicad_sch` on the root sheet, import its pins, and wire them to the
   neighbouring sheets' pins.

The windows are the pages of `docs/research/seth-cats-41/seth-cats-41-pages.txt`. Give each sheet its own
hundred of references (Hearst has 201 on), so no two sheets share one. Where track leaves the segment the
generator draws a hierarchical label, `WMT` on the left and `EMT` on the right, numbered when a side has more
than one; it prints where each leads. The generator refuses a segment it cannot draw and says why
(`Hearst.md`), and it overwrites a sheet of the same name, hand edits included.

`kicad/draw_cats_root.py` wrote the first root sheet. It refuses to write over one that is there, because the
owner joins the sheets on it by hand.

## The other files

| File | What it is |
| :--- | :--- |
| `compare.py`, `Radum.comparison.txt`, `Hearst.comparison.txt` | The row-by-row comparison of a sheet with the CATS import, and its output for each. |
| `Radum-Trackplan.kicad_sym`, `sym-lib-table` | The project's own library: the two mast symbols the wye sheet uses, until the owner's library has the mast fields. |
| `edits/2026-12-05-draw-wye.py` | Retired: the script that made the first drawing of the wye. |
| `edits/2026-12-05-join-project.py` | The one-time edit that made the wye sheet, drawn as a project of its own, a sheet of this project. |
| `edits/2026-12-05-root-id.py` | The one-time edit that makes the project file and the sheets agree on the root sheet's id; its head says why. |

## Open, for the whole project

- **How two sheets join: by hierarchical labels**, the owner's answer (2026-12-05). Each exit is a label on
  its sheet and a pin on the root sheet, and a wire on the root joins two pins. The importer follows it: the
  joint of Hearst's `F039` mast has `Radum.Lead` C on its approach side, as the CATS import has.
- **A circuit that crosses a cut** has a marker on both sheets (`OD.Niles` will).
- **The names of the interlockings**, `Radum` and `Hearst`, are the research pages' titles.
- **No `Railroad` symbol** states the layout's name, region, era and rulebook; the importer reports it missing.
