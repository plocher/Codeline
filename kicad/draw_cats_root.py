#!/usr/bin/env python3
"""Write the root sheet and the project file of a KiCad project of several sheets, one sheet per segment.

    uv run python kicad/draw_cats_root.py --project UP-Oakland-Sub --out kicad/up-oakland-sub Radum Hearst

Writes OUT/<project>.kicad_sch and OUT/<project>.kicad_pro. The root sheet holds one sheet symbol per name, for the
file OUT/<Name>.kicad_sch, in the order given. It draws no track. The ids of the root sheet and of each sheet symbol
come from the names (draw_cats_segment.project_ids), so a sheet that kicad/draw_cats_segment.py writes with
--project already carries the path this root gives it; a sheet drawn by hand is given that path once, by hand.

It refuses to write over a root sheet that is there: the owner joins the sheets on it by hand (each sheet's
hierarchical labels are its pins there), and may draw more on it. A sheet added later: place its sheet symbol on
the root sheet in KiCad, naming the file; draw_cats_segment.py reads the symbol's id from the root sheet.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from draw_cats_segment import Q, dump, num, project_ids                    # noqa: E402

G = 1.27


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--project", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--company", default="UP Oakland Sub (Seth Neumann), from CATS")
    ap.add_argument("sheets", nargs="+", help="the sheets' names; each is the file <Name>.kicad_sch")
    a = ap.parse_args()
    root, _ = project_ids(a.project)
    items = [["text", Q(a.project), ["exclude_from_sim", "no"], ["at", num(20 * G), num(20 * G), "0"],
              ["effects", ["font", ["size", "5.08", "5.08"]], ["justify", "left", "top"]], ["uuid", Q(project_ids(a.project, "title")[1])]]]
    for k, name in enumerate(a.sheets):
        x, y, w, h = 20 * G + (k % 4) * 50 * G, 40 * G + (k // 4) * 30 * G, 40 * G, 20 * G
        small = ["effects", ["font", ["size", "1.27", "1.27"]]]
        items.append(["sheet", ["at", num(x), num(y)], ["size", num(w), num(h)], ["exclude_from_sim", "no"], ["in_bom", "yes"],
                      ["on_board", "yes"], ["dnp", "no"], ["stroke", ["width", "0.1524"], ["type", "solid"]],
                      ["fill", ["color", "0", "0", "0", "0"]], ["uuid", Q(project_ids(a.project, name)[1])],
                      ["property", Q("Sheetname"), Q(name), ["at", num(x), num(y - 0.7), "0"], ["show_name", "no"],
                       ["do_not_autoplace", "no"], small + [["justify", "left", "bottom"]]],
                      ["property", Q("Sheetfile"), Q(f"{name.replace(' ', '-')}.kicad_sch"), ["at", num(x), num(y + h + 0.6), "0"],
                       ["show_name", "no"], ["do_not_autoplace", "no"], small + [["justify", "left", "top"]]],
                      ["instances", ["project", Q(a.project), ["path", Q(f"/{root}"), ["page", Q(str(k + 2))]]]]])
    sheet = ["kicad_sch", ["version", "20260306"], ["generator", Q("eeschema")], ["generator_version", Q("10.0")],
             ["uuid", Q(root)], ["paper", Q("USLetter")],
             ["title_block", ["title", Q(a.project)], ["date", Q("2026-12-05")], ["rev", Q("playtest")], ["company", Q(a.company)],
              ["comment", "1", Q("written by kicad/draw_cats_root.py: one sheet per segment")]],
             ["lib_symbols"]] + items + [["sheet_instances", ["path", Q("/"), ["page", Q("1")]]], ["embedded_fonts", "no"]]
    a.out.mkdir(parents=True, exist_ok=True)
    if (a.out / f"{a.project}.kicad_sch").exists():
        sys.exit(f"refused: {a.out}/{a.project}.kicad_sch is there, and may hold the owner's drawing; add a sheet symbol to it in KiCad")
    (a.out / f"{a.project}.kicad_sch").write_text(dump(sheet) + "\n", encoding="utf-8")
    pro = a.out / f"{a.project}.kicad_pro"
    if pro.exists():
        print(f"kept {pro} as it is")
    else:
        pro.write_text(json.dumps(
            {"board": {}, "boards": [], "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
             "meta": {"filename": pro.name, "version": 3}, "net_settings": {"classes": [], "meta": {"version": 4}},
             "schematic": {"legacy_lib_dir": "", "legacy_lib_list": [], "meta": {"version": 1}},
             "sheets": [[root, "Root"]] , "text_variables": {}}, indent=2) + "\n", encoding="utf-8")
    for name in a.sheets:
        print(f"{name}: /{root}/{project_ids(a.project, name)[1]}")


if __name__ == "__main__":
    main()
