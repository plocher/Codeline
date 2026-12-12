#!/usr/bin/env python3
"""Add sheets to the root sheet of a KiCad project of CATS segments, and join their track. Close the project first.

    uv run python kicad/add_cats_sheets.py CATS.xml JMRI.xml --project UP-Oakland-Sub --dir kicad/up-oakland-sub
        --hand kicad/up-oakland-sub/hand-exits.json  Berryessa.placed.json Niles.placed.json ...

Each *.placed.json is what kicad/draw_cats_segment.py --placed wrote for a sheet: its name and its exits, each
exit a hierarchical label and the tile edge it stands for. --hand gives the same for sheets drawn by hand, whose
labels this script cannot read a tile from.

For every sheet named that is not on the root sheet yet it places a sheet symbol, in a row below what is there,
with one pin per exit on its top edge. Then it joins exits:

  * two exits are the same track when one's outside is the other's inside, or when plain track that no sheet
    draws leads from one to the other (dark track between two segments); they are joined by a wire, each pair on
    a lane of its own between the rows, so that wires cross and never touch;
  * an exit of a hand-drawn sheet that is so joined loses what ended it on the root sheet before (a joint, a
    sign, an end): the track now goes on. The script prints what it removed;
  * an exit that reaches no other sheet gets a `NextCP Not Modeled` end, named for where the track goes.

It rewrites the root sheet through its own s-expression writer, so the file's layout changes once; KiCad writes
its own again on the next save. It does not touch a sheet symbol, a pin or a wire that is already there, apart
from the ends it replaces.
"""
import argparse
import copy
import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cats_import                                                         # noqa: E402
from draw_cats_segment import G, LIB, Q, Sheet, across, dump, find, num, one, parse, project_ids   # noqa: E402

OPPOSITE = cats_import.OPPOSITE


def node(v):
    return (v[0], v[1], v[2])


def walk(cells, start, insides, limit=400):
    """From the outside of an exit, along plain track no sheet draws, to another sheet's exit; or where it stops."""
    cur = start
    for _ in range(limit):
        if cur in insides:
            return insides[cur], cur
        x, y, edge = cur
        c = cells.get((x, y))
        if c is None:
            return None, cur
        tracks = [t for t in c["tracks"] if edge in cats_import.SEGMENT[t]]
        if len(tracks) != 1 or any(e.find("SWITCHPOINTS") is not None for e in c["edges"].values()):
            return None, cur
        out = next(e for e in cats_import.SEGMENT[tracks[0]] if e != edge)
        nxt = across(cells, x, y, out)
        if nxt is None:
            return None, cur
        cur = nxt
    return None, cur


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cats")
    ap.add_argument("jmri")
    ap.add_argument("--project", required=True)
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--hand", type=Path, help="JSON: {sheet: {label: {inside: [x, y, EDGE], outside: [x, y, EDGE]}}}")
    ap.add_argument("--pages", type=Path)
    ap.add_argument("--donor", type=Path, default=Path.home() / "Dropbox/KiCad/Railroad/symbols")
    ap.add_argument("placed", nargs="+", type=Path)
    a = ap.parse_args()

    cells, _ = cats_import.read(a.cats, a.jmri)
    windows = []
    if a.pages:
        for ln in a.pages.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                title, _, box = ln.partition("|")
                windows.append((title.strip(), [int(v) for v in box.split()]))

    def page_of(tile):
        return next((t for t, (x0, y0, x1, y1) in windows if x0 <= tile[0] <= x1 and y0 <= tile[1] <= y1), f"tile {tile[0]},{tile[1]}")

    path = a.dir / f"{a.project}.kicad_sch"
    root = parse(path.read_text(encoding="utf-8"))
    root_id = one(root, "uuid")[1]
    ns = uuid.uuid5(uuid.NAMESPACE_URL, f"https://github.com/plocher/Codeline/kicad/{a.project}/root")

    def uid(*parts):
        return Q(str(uuid.uuid5(ns, "/".join(parts))))

    # ---- what is on the root sheet: sheets and their pins
    there = {}                                                             # sheet name -> {pin name: (x, y)}
    boxes = []
    for s in find(root, "sheet"):
        name = next(p[2] for p in find(s, "property") if p[1] == "Sheetname")
        there[name] = {p[1]: (float(one(p, "at")[1]), float(one(p, "at")[2])) for p in find(s, "pin")}
        (x, y), (w, h) = [float(v) for v in one(s, "at")[1:3]], [float(v) for v in one(s, "size")[1:3]]
        boxes.append((x, y, x + w, y + h))

    # ---- every exit of every sheet
    exits = {}                                                             # (sheet, label) -> {"inside", "outside"}
    hand = json.loads(a.hand.read_text(encoding="utf-8")) if a.hand else {}
    for sheet, labels in ((k, v) for k, v in hand.items() if not k.startswith("_")):
        for label, e in labels.items():
            exits[(sheet, label)] = {"inside": node(e["inside"]), "outside": node(e["outside"])}
    new = []
    for f in a.placed:
        placed = json.loads(f.read_text(encoding="utf-8"))
        for e in placed["exits"]:
            exits[(placed["name"], e["name"])] = {"inside": node(e["inside"]), "outside": node(e["outside"])}
        if placed["name"] not in there:
            new.append(placed["name"])
    insides = {e["inside"]: key for key, e in exits.items()}

    # ---- pairs, and exits that lead nowhere drawn
    pairs, alone, seen = [], [], set()
    for key, e in sorted(exits.items()):
        if key in seen:
            continue
        other, stopped = walk(cells, e["outside"], insides)
        if other and other != key:
            pairs.append((key, other))
            seen.update((key, other))
        else:
            alone.append((key, stopped))

    # ---- new sheet symbols, in a row below what is there, pins on the top edge
    row_y = (max(b[3] for b in boxes) if boxes else 30 * G) + 22 * G
    row_y = round(row_y / G) * G
    lanes_y = row_y - 18 * G
    small = ["effects", ["font", ["size", "1.27", "1.27"]]]
    pages = len(find(root, "sheet")) + 1
    added = []
    for k, name in enumerate(new):
        labels = sorted(lbl for (s, lbl) in exits if s == name)
        w, h, x = max(30 * G, (len(labels) * 6 + 4) * G), 16 * G, 20 * G + sum(wd + 6 * G for wd in added)
        added.append(w)
        pins = []
        there[name] = {}
        for j, lbl in enumerate(labels):
            px = x + (4 + 6 * j) * G
            there[name][lbl] = (px, row_y)
            pins.append(["pin", Q(lbl), "bidirectional", ["at", num(px), num(row_y), "90"], ["uuid", uid("pin", name, lbl)],
                         small + [["justify", "right"]]])
        pages += 1
        root.insert(root.index(one(root, "sheet_instances")), [
            "sheet", ["at", num(x), num(row_y)], ["size", num(w), num(h)], ["exclude_from_sim", "no"], ["in_bom", "yes"],
            ["on_board", "yes"], ["dnp", "no"], ["stroke", ["width", "0.1524"], ["type", "solid"]], ["fill", ["color", "0", "0", "0", "0"]],
            ["uuid", Q(project_ids(a.project, name)[1])],
            ["property", Q("Sheetname"), Q(name), ["at", num(x), num(row_y + h + 0.6), "0"], ["show_name", "no"], ["do_not_autoplace", "no"],
             small + [["justify", "left", "top"]]],
            ["property", Q("Sheetfile"), Q(f"{name.replace(' ', '-')}.kicad_sch"), ["at", num(x), num(row_y + h + 2.6), "0"], ["show_name", "no"],
             ["do_not_autoplace", "no"], small + [["justify", "left", "top"]]]] + pins + [
            ["instances", ["project", Q(a.project), ["path", Q(f"/{root_id}"), ["page", Q(str(pages))]]]]])

    # ---- an end that a joined exit of a sheet already there had on the root sheet: take it away
    cache = {s[1]: s for s in find(one(root, "lib_symbols"), "symbol")}

    def pins_of(sym):
        at = one(sym, "at")
        mirror = one(sym, "mirror")
        lib = cache[one(sym, "lib_id")[1]]
        return [Sheet.transform((float(at[1]), float(at[2])), int(float(at[3])), mirror[1] if mirror else None,
                                (float(one(p, "at")[1]), float(one(p, "at")[2]))) for u in find(lib, "symbol") for p in find(u, "pin")]

    def remove_end(start):
        reach, gone = {start}, []
        grew = True
        while grew:
            grew = False
            for item in root:
                if not isinstance(item, list) or any(item is g for g in gone):
                    continue
                if item[0] == "wire":
                    ends = {(float(xy[1]), float(xy[2])) for xy in one(item, "pts")[1:]}
                elif item[0] == "symbol":
                    ends = set(pins_of(item))
                elif item[0] in ("junction", "no_connect"):
                    ends = {(float(one(item, "at")[1]), float(one(item, "at")[2]))}
                else:
                    continue
                if ends & reach:
                    gone.append(item)
                    reach |= ends
                    grew = True
        for g in gone:
            root.remove(g)
        return [one(g, "lib_id")[1].split(":")[1] if g[0] == "symbol" else g[0] for g in gone]

    def close(p, q):
        return abs(p[0] - q[0]) < 1e-6 and abs(p[1] - q[1]) < 1e-6

    def wired(at):
        return any(i[0] == "wire" and any(close((float(xy[1]), float(xy[2])), at) for xy in one(i, "pts")[1:]) for i in root if isinstance(i, list))

    def wire(*pts):
        for p, q in zip(pts, pts[1:]):
            if p != q:
                root.insert(root.index(one(root, "sheet_instances")), [
                    "wire", ["pts", ["xy", num(p[0]), num(p[1])], ["xy", num(q[0]), num(q[1])]], ["stroke", ["width", "0"], ["type", "default"]],
                    ["uuid", uid("wire", f"{p}-{q}")]])

    # ---- join the pairs, each on its own lane; a pin on a side of a sheet first runs out to a channel of its own
    channel = (max(b[2] for b in boxes) if boxes else 0) + 3 * G
    channel = round(channel / G) * G
    lane = 0
    for (s1, l1), (s2, l2) in pairs:
        p1, p2 = there.get(s1, {}).get(l1), there.get(s2, {}).get(l2)
        if p1 is None or p2 is None:
            print(f"not joined: {s1}.{l1} and {s2}.{l2} are the same track, but a pin is not on the root sheet")
            continue
        if s1 not in new and s2 not in new:
            if not (wired(p1) and wired(p2)):
                print(f"not joined: {s1}.{l1} and {s2}.{l2} are the same track; both sheets were there, so the wire is left to the owner")
            continue
        legs = []
        for s, p in ((s1, p1), (s2, p2)):
            if s in new:
                legs.append([p])
            else:
                if wired(p):
                    print(f"{s}: the end on its pin at {p} is replaced by a join; removed {', '.join(remove_end(p))}")
                legs.append([p, (channel, p[1])])
                channel += 4 * G
        y = lanes_y + lane * 2 * G
        lane += 1
        wire(*legs[0], (legs[0][-1][0], y), (legs[1][-1][0], y), *reversed(legs[1]))
        print(f"joined {s1}.{l1} to {s2}.{l2}")

    # ---- an exit that reaches no other sheet: an end of what is modelled
    library = parse((a.donor / f"{LIB}.kicad_sym").read_text(encoding="utf-8"))
    ends = Sheet(library, a.project, a.project, child=None, first=901)
    ends.ns, ends.path = ns, f"/{root_id}"
    for (s, lbl), stopped in alone:
        p = there.get(s, {}).get(lbl)
        if p is None or s not in new:
            continue
        key = f"end-{s}-{lbl}"
        ends.place(key, "NextCP Not Modeled", (p[0] + 2 * G, p[1] - 2 * G), fields={"Value": page_of(stopped)}, show={"Value": (3 * G, 0, "left")})
        wire(p, (p[0], p[1] - 2 * G), ends.pins[(key, "To")])
        print(f"ended {s}.{lbl}: the track goes on toward {page_of(stopped)}, which no sheet draws")
    for item in ends.items:
        root.insert(root.index(one(root, "sheet_instances")), item)
    have = {s[1] for s in find(one(root, "lib_symbols"), "symbol")}
    for name in ends.used:
        if f"{LIB}:{name}" not in have:
            sym = copy.deepcopy(ends.lib[name])
            sym[1] = Q(f"{LIB}:{name}")
            one(root, "lib_symbols").append(sym)

    path.write_text(dump(root) + "\n", encoding="utf-8")
    print(f"wrote {path}: {len(new)} sheets added, {len(pairs)} pairs of exits, {len(alone)} exits that lead to no sheet")


if __name__ == "__main__":
    main()
