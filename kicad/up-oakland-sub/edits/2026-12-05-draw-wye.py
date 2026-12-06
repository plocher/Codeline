#!/usr/bin/env python3
"""Draw the Radum wye of Seth Neumann's layout (UP-Oakland-Sub) as one KiCad sheet. A playtest, 2026-12-05.

RETIRED the same day. The owner redrew the sheet by hand from this script's output, and the sheet in this
directory is his drawing, not this script's. The script is kept as the record of the first, mechanical drawing
(README.md, "How mechanical was it"). Running it would overwrite the hand drawing, so it refuses unless told:

    uv run python kicad/radum-wye/edits/2026-12-05-draw-wye.py --overwrite-the-hand-drawing [--donor DIR]

What follows describes the first drawing.

Writes, beside this script's parent directory (kicad/radum-wye/):

    Radum-Trackplan.kicad_sym   the project's own symbol library
    radum-wye.kicad_sch         the sheet
    radum-wye.kicad_pro         the project
    sym-lib-table               the project's library table (Radum-Trackplan only)

The specification is docs/research/seth-cats-41/KICAD-wye-worksheet.md. The donor library is
~/Dropbox/KiCad/Railroad/symbols/Railroad-Trackplan.kicad_sym (read, never written): the symbols
in COPIED are taken from it as they are. Two things are this playtest's own (README.md):

  * Switch_Dual_Wye: a dual-control switch with no tangent. C on one side, N and R leaving the
    other side at equal angles, the N leg marked with a small N since no tangent shows it.
  * the fields `signal` and `heads` on the mast symbols, because a mast Name such as F044.AB is
    not the SPCoast grammar (784WBC) from which the KiCad importer reads them.

The sheet is drawn by script so that it can be drawn again; every UUID is derived from a name,
so a second run writes the same file. Positions are millimetres on KiCad's 1.27 grid. The script
places each symbol, computes where its pins land with KiCad's own transform (mirror, then turn
counter-clockwise on the page), and draws each wire from pin to pin, so a wire cannot miss a pin.
"""
import argparse
import copy
import json
import math
import re
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
LIB = "Radum-Trackplan"
PROJECT = "radum-wye"
INTERLOCKING = "Radum"
NS = uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/plocher/Codeline/kicad/radum-wye")
COPIED = ["Bumper", "GCOR Rule 10 BEGIN_CTC", "House", "IRJ", "IRJ-Signal", "Interlocking", "NextCP Not Modeled",
          "Signal Mast Double", "Signal Mast Single", "Switch_Dual", "Switch_Lock", "Track Circuit"]
MASTS = ("Signal Mast Double", "Signal Mast Single")

# ------------------------------------------------------------------------------------------ s-expressions

TOKEN = re.compile(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+')


class Q(str):
    """A quoted string."""


def parse(text):
    stack = [[]]
    for m in TOKEN.finditer(text):
        t = m.group(0)
        if t == "(":
            new = []
            stack[-1].append(new)
            stack.append(new)
        elif t == ")":
            stack.pop()
        elif t[0] == '"':
            stack[-1].append(Q(t[1:-1].replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")))
        else:
            stack[-1].append(t)
    return stack[0][0]


def dump(x, depth=0):
    if isinstance(x, Q):
        return '"' + x.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    if isinstance(x, str):
        return x
    if all(not isinstance(c, list) for c in x):
        return "(" + " ".join(dump(c) for c in x) + ")"
    i = 0
    while i < len(x) and not isinstance(x[i], list):
        i += 1
    out = "(" + " ".join(dump(c) for c in x[:i])
    for c in x[i:]:
        out += "\n" + "\t" * (depth + 1) + dump(c, depth + 1)
    return out + "\n" + "\t" * depth + ")"


def find(x, name):
    return [c for c in x if isinstance(c, list) and c and c[0] == name]


def one(x, name):
    found = find(x, name)
    return found[0] if found else None


def num(v):
    """A coordinate as KiCad writes it."""
    v = round(float(v), 4) + 0.0
    return str(int(v)) if v == int(v) else repr(v)


def uid(*parts):
    return Q(str(uuid.uuid5(NS, "/".join(parts))))


# ------------------------------------------------------------------------------------------ the library

def stroke(width):
    return ["stroke", ["width", num(width)], ["type", "default"]]


def line(points, width=0.4064):
    return ["polyline", ["pts"] + [["xy", num(x), num(y)] for x, y in points], stroke(width), ["fill", ["type", "none"]]]


def pin(name, number, x, y, angle):
    small = ["effects", ["font", ["size", "0", "0"]]]
    return ["pin", "passive", "line", ["at", num(x), num(y), str(angle)], ["length", "0"],
            ["name", Q(name), small], ["number", Q(number), small]]


def wye_switch(dual):
    """Switch_Dual_Wye, from Switch_Dual: every field kept, the body and the pins redrawn with no tangent."""
    sym = copy.deepcopy(dual)
    sym[1] = Q("Switch_Dual_Wye")
    for p in find(sym, "property"):
        if p[1] == "Description":
            p[2] = Q("Dual-control switch with no tangent (a wye): N and R both diverge from C. The N leg is marked N. "
                     "A playtest shape (Codeline kicad/radum-wye), not yet accepted into Railroad-Trackplan.")
    r = 1.27 / math.sqrt(2)
    body = [
        line([(-7.62, 0), (-1.27, 0)]),
        line([(r, r), (7.62, 7.62)]),
        line([(r, -r), (7.62, -7.62)]),
        ["circle", ["center", "0", "0"], ["radius", "1.27"], ["stroke", ["width", "0.4064"], ["type", "solid"]],
         ["fill", ["type", "color"], ["color", "255", "0", "0", "1"]]],
        line([(-3.175, 1.905), (-3.175, 3.175)], 0), line([(-2.54, 1.905), (-2.54, 3.175)], 0),      # the dual mark
        line([(-1.905, 1.905), (-1.905, 3.175)], 0),
        ["text", Q("N"), ["at", "5.08", "7.62", "0"], ["effects", ["font", ["size", "0.762", "0.762"]]]],
        pin("C", "1", -7.62, 0, 0), pin("N", "2", 7.62, 7.62, 180), pin("R", "3", 7.62, -7.62, 180),
    ]
    units = find(sym, "symbol")
    for u in units:
        sym.remove(u)
    at = sym.index(one(sym, "embedded_fonts")) if one(sym, "embedded_fonts") else len(sym)
    sym.insert(at, ["symbol", Q("Switch_Dual_Wye_1_1")] + body)
    return sym


def add_field(sym, name):
    """A hidden field after the symbol's last property."""
    props = find(sym, "property")
    new = ["property", Q(name), Q(""), ["at", "0", "0", "0"], ["show_name", "no"], ["do_not_autoplace", "no"],
           ["hide", "yes"], ["effects", ["font", ["size", "1.27", "1.27"]]]]
    sym.insert(sym.index(props[-1]) + 1, new)


def build_library(donor):
    lib = parse(donor.read_text(encoding="utf-8"))
    by_name = {s[1]: s for s in find(lib, "symbol")}
    missing = [n for n in COPIED if n not in by_name]
    if missing:
        sys.exit(f"the donor library has no {missing}")
    symbols = [by_name[n] for n in COPIED]
    for s in symbols:
        if s[1] in MASTS:
            add_field(s, "signal")
            add_field(s, "heads")
    symbols.append(wye_switch(by_name["Switch_Dual"]))
    symbols.sort(key=lambda s: s[1])
    head = [c for c in lib if not (isinstance(c, list) and c[0] == "symbol")]
    return head + symbols


# ------------------------------------------------------------------------------------------ the sheet

class Sheet:
    def __init__(self, library):
        self.lib = {s[1]: s for s in find(library, "symbol")}
        self.root = uid("sheet")
        self.items = []
        self.used = []
        self.count = {}
        self.pins = {}                                                     # (key, pin name) -> page point

    @staticmethod
    def transform(at, rot, mirror, p):
        """KiCad's placement of a library point (y up) on the page (y down): turn counter-clockwise on the page, then
        mirror on the page (x: top for bottom, y: left for right), then translate. Asked of kicad-cli, not assumed: with
        a quarter turn the order matters, and mirror-then-turn puts the pins where KiCad does not."""
        a = math.radians(rot)
        dx = p[0] * math.cos(a) - p[1] * math.sin(a)
        dy = -(p[0] * math.sin(a) + p[1] * math.cos(a))
        if mirror == "y":
            dx = -dx
        if mirror == "x":
            dy = -dy
        return (round(at[0] + dx, 4), round(at[1] + dy, 4))

    def no_connect(self, key, pin_name):
        x, y = self.pins[(key, pin_name)]
        self.items.append(["no_connect", ["at", num(x), num(y)], ["uuid", uid("nc", key, pin_name)]])

    def place(self, key, symbol, at, rot=0, mirror=None, value="", fields=None, show=None):
        """Place a symbol. `fields` sets instance field values; `show` moves a visible field: name -> (dx, dy,
        justify) or (dx, dy, justify, angle), page millimetres from the symbol's origin. On a symbol turned a quarter,
        angle 90 makes the words read along the page; left and right justification then change places on a symbol
        turned 90, and not on one turned 270."""
        lib = self.lib[symbol]
        if symbol not in self.used:
            self.used.append(symbol)
        fields = dict(fields or {})
        fields["Value"] = value
        prefix = one_prop(lib, "Reference")
        n = self.count[prefix] = self.count.get(prefix, 0) + 1
        fields["Reference"] = f"{prefix}{n}"
        out = ["symbol", ["lib_id", Q(f"{LIB}:{symbol}")], ["at", num(at[0]), num(at[1]), str(rot)]]
        if mirror:
            out.append(["mirror", mirror])
        out += [["unit", "1"], ["body_style", "1"], ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"],
                ["in_pos_files", "yes"], ["dnp", "no"], ["uuid", uid("symbol", key)]]
        for p in find(lib, "property"):
            name = p[1]
            text = fields.pop(name, p[2])
            where = one(p, "at")
            x, y = self.transform(at, rot, mirror, (float(where[1]), float(where[2])))
            effects = copy.deepcopy(one(p, "effects"))
            hide = one(p, "hide")
            turn = 0
            if show and name in show:
                dx, dy, justify, turn = (*show[name], 0)[:4]
                x, y = at[0] + dx, at[1] + dy
                effects = [c for c in effects if not (isinstance(c, list) and c[0] == "justify")]
                if justify:
                    effects.append(["justify", justify])
                hide = None
            prop = ["property", Q(name), Q(text), ["at", num(x), num(y), str(turn)]]
            if hide:
                prop.append(["hide", "yes"])
            prop += [["show_name", "no"], ["do_not_autoplace", "no"], effects]
            out.append(prop)
        if fields:
            sys.exit(f"{symbol} has no field {sorted(fields)}")
        for unit in find(lib, "symbol"):
            for pn in find(unit, "pin"):
                where = one(pn, "at")
                name, number = one(pn, "name")[1], one(pn, "number")[1]
                self.pins[(key, name)] = self.transform(at, rot, mirror, (float(where[1]), float(where[2])))
                out.append(["pin", Q(number), ["uuid", uid("pin", key, number)]])
        out.append(["instances", ["project", Q(PROJECT), ["path", Q(f"/{self.root}"), ["reference", Q(f"{prefix}{n}")],
                                                          ["unit", "1"]]]])
        self.items.append(out)

    def at(self, key, pin_name):
        return self.pins[(key, pin_name)]

    def wire(self, *points):
        """A run of track through points; a point is a page point or a (key, pin) pair."""
        pts = [self.pins[p] if p in self.pins else p for p in points]
        for a, b in zip(pts, pts[1:]):
            if a == b:
                continue
            self.items.append(["wire", ["pts", ["xy", num(a[0]), num(a[1])], ["xy", num(b[0]), num(b[1])]], stroke(0.4064),
                               ["uuid", uid("wire", f"{a}-{b}")]])

    def text(self, key, words, at, size=1.27, justify="left"):
        self.items.append(["text", Q(words), ["exclude_from_sim", "no"], ["at", num(at[0]), num(at[1]), "0"],
                           ["effects", ["font", ["size", num(size), num(size)]], ["justify", justify, "top"]], ["uuid", uid("text", key)]])

    def write(self):
        symbols = []
        for name in sorted(self.used):
            s = copy.deepcopy(self.lib[name])
            s[1] = Q(f"{LIB}:{name}")
            symbols.append(s)
        return ["kicad_sch", ["version", "20260306"], ["generator", Q("eeschema")], ["generator_version", Q("10.0")],
                ["uuid", self.root], ["paper", Q("USLetter")],
                ["title_block", ["title", Q("Radum Wye")], ["date", Q("2026-12-05")], ["rev", Q("playtest")],
                 ["company", Q("UP Oakland Sub (Seth Neumann), from CATS")],
                 ["comment", "1", Q("drawn by kicad/radum-wye/edits/2026-12-05-draw-wye.py")],
                 ["comment", "2", Q("A playtest of the Railroad-Trackplan symbols on a CATS layout")]],
                ["lib_symbols"] + symbols] + self.items + [
                ["sheet_instances", ["path", Q("/"), ["page", Q("1")]]], ["embedded_fonts", "no"]]


def one_prop(sym, name):
    return next(p[2] for p in find(sym, "property") if p[1] == name)


def draw(library):
    s = Sheet(library)
    top, cy, legs = 43.18, 50.8, 58.42                                  # the South Leg, the two C tracks, the two R legs

    # ---- the interlocking and its three control points (worksheet 4.5; the reading is not settled)
    s.place("ix", "Interlocking", (50.8, 20.32), value=INTERLOCKING)
    s.place("house-F044", "House", (40.64, 38.1), value="F044", show={"Value": (0, 6.35, None)})
    s.place("house-NI020", "House", (177.8, 38.1), value="NI020", show={"Value": (0, 6.35, None)})
    s.place("house-F043", "House", (142.24, 81.28), value="F043", show={"Value": (0, 6.35, None)})

    for cp in ("F044", "NI020", "F043"):                                # no maintainer call and no code line drawn here
        s.no_connect(f"house-{cp}", "MC")
        s.no_connect(f"house-{cp}", "Codeline")

    def switch(key, symbol, at, rot, mirror, cp, tc, label):
        s.place(key, symbol, at, rot, mirror, value=key,
                fields={"CP Name": cp, "TC": tc} | ({} if tc else {"Indication": ""}),
                show={"Value": label, "TC": (label[0], label[1] + 2.54, *label[2:])} if tc else {"Value": label})

    def signal(mast, joint_at, rot, cp, label, upright=None):
        """A signal joint and its mast. The joint's pin A is the governed side. Along the page, `rot` turns joint and
        mast alike: the mast stands on the right of the track as its trains see it, and its glyph points the way they
        run. On track that runs up and down the page (`upright`, the mast's own turn: 0 points LEFT, 180 RIGHT) the
        joint is turned a quarter and mirrored so that its SIGNAL pin leaves the track on the side the mast lies
        toward, and the mast is not turned with the track: a quarter-turned glyph points neither LEFT nor RIGHT."""
        j = f"joint-{mast}"
        s.place(j, "IRJ-Signal", joint_at, rot, "y" if upright is not None else None, value="", fields={"CP Name": cp})
        sig, heads = mast.rsplit(".", 1)
        s.place(mast, "Signal Mast Double" if len(heads) == 2 else "Signal Mast Single", s.at(j, "SIGNAL"),
                rot if upright is None else upright, value=mast,
                fields={"signal": sig, "heads": ",".join(heads)}, show={"Value": label})
        return j

    def circuit(name, at, cp=""):
        s.place(name, "Track Circuit", at, value=name, fields={"CP Name": cp})

    # ---- F044: C to the left (Stockton), N to the South Leg, R to the East Leg
    switch("F044", "Switch_Dual_Wye", (71.12, cy), 0, None, "F044", "OS.F044", (0, 3.81, None))
    jab = signal("F044.AB", (55.88, cy), 180, "F044", (4.445, 6.35, None))
    ja = signal("F044.A", (88.9, top), 0, "F044", (1.27, -5.08, "left"))
    jb = signal("F044.B", (88.9, legs), 0, "F044", (1.27, -1.27, "left"))
    s.wire((jab, "A"), ("F044", "C"))
    s.wire(("F044", "N"), (ja, "A"))
    s.wire(("F044", "R"), (jb, "A"))
    circuit("OD.Stockton", (44.45, cy))
    s.place("end-Stockton", "NextCP Not Modeled", (30.48, cy), 180, value="Stockton", show={"Value": (0, -3.81, None)})
    s.wire(("end-Stockton", "To"), ("OD.Stockton", "TC"), (jab, "B"))

    # ---- NI020: C to the right (North Back), N to the South Leg, R to the West Leg
    switch("NI020", "Switch_Dual_Wye", (147.32, cy), 0, "y", "NI020", "OS.NI020", (0, 3.81, None))
    kab = signal("NI020.AB", (162.56, cy), 0, "NI020", (-4.445, -6.35, None))
    ka = signal("NI020.A", (129.54, top), 180, "NI020", (-1.27, 2.54, "left"))
    kb = signal("NI020.B", (129.54, legs), 180, "NI020", (-1.27, 2.54, "left"))
    s.wire(("NI020", "C"), (kab, "A"))
    s.wire((ka, "A"), ("NI020", "N"))
    s.wire((kb, "A"), ("NI020", "R"))
    circuit("OD.North Back", (173.99, cy))
    s.place("end-North Back", "NextCP Not Modeled", (187.96, cy), 0, value="North Back", show={"Value": (0, -3.81, None)})
    s.wire((kab, "B"), ("OD.North Back", "TC"), ("end-North Back", "To"))

    # ---- the South Leg, between the two N legs
    # A leg circuit lies between two control points of one interlocking, so it must say which it belongs to
    # (the importer's control_point.chains). The three are shared out one each; the files state no owner.
    # The one regime sign stands here because this net holds two joint faces: a sign on a net with one joint face
    # is pinned to that face and its regime does not cross the joint, so a sign at the edge of the sheet would
    # leave the wye under no regime. Every other piece on the sheet inherits CTC from this one.
    circuit("OD.South Leg Wye", (109.22, top), "F044")
    s.place("ctc", "GCOR Rule 10 BEGIN_CTC", (99.06 - 1.27, top), value="CTC", show={"Value": (0, 6.35, None)})
    s.wire((ja, "B"), ("ctc", "To"), ("OD.South Leg Wye", "TC"), (ka, "B"))

    # ---- F043: C down the page (the stem), N up to the East Leg, R up to the West Leg
    switch("F043", "Switch_Dual_Wye", (109.22, 99.06), 90, None, "F043", "OS.F043", (-3.81, -1.27, "left", 90))
    la = signal("F043.A", (101.6, 86.36), 90, "F043", (1.27, 5.08, "right"), upright=180)
    lb = signal("F043.B", (116.84, 86.36), 90, "F043", (1.27, 5.08, "right"), upright=180)
    lab = signal("F043.AB", (109.22, 111.76), 270, "F043", (-4.445, -6.35, None), upright=0)
    s.wire((la, "A"), ("F043", "N"))
    s.wire((lb, "A"), ("F043", "R"))
    s.wire(("F043", "C"), (lab, "A"))

    # ---- the East Leg (F044 R to F043 N) and the West Leg (NI020 R to F043 R)
    circuit("OD.East Leg Wye", (101.6, 71.12), "F043")
    s.wire((jb, "B"), (101.6, legs), ("OD.East Leg Wye", "TC"), (la, "B"))
    circuit("OD.West Leg Wye", (116.84, 71.12), "NI020")
    s.wire((kb, "B"), (116.84, legs), ("OD.West Leg Wye", "TC"), (lb, "B"))

    # ---- the stem: Radum.Sand, OD.Pleasanton, Radum.Lead, and on to Hearst
    switch("Radum.Sand", "Switch_Lock", (109.22, 130.81), 90, None, "F043", "", (3.81, 0, "right", 90))
    assert s.at("Radum.Sand", "N") == s.at(lab, "B"), "Radum.Sand's N leg meets the joint of F043.AB"
    spur("sand", s, ("Radum.Sand", "R"))
    circuit("OD.Pleasanton", (109.22, 147.32))
    switch("Radum.Lead", "Switch_Lock", (109.22, 170.18), 90, None, "F043", "", (3.81, 0, "right", 90))
    s.wire(("Radum.Sand", "C"), ("OD.Pleasanton", "TC"), ("Radum.Lead", "N"))
    spur("lead", s, ("Radum.Lead", "R"), toward="B")
    s.place("end-Hearst", "NextCP Not Modeled", (109.22, 187.96), 270, value="Hearst", show={"Value": (3.81, 0, "left", 90)})
    s.wire(("Radum.Lead", "C"), ("end-Hearst", "To"))

    # ---- words on the sheet
    s.text("title", "Radum Wye", (203.2, 15.24), 5.08, "right")
    s.text("east-west",
           "East meets West. Facing is LEFT or RIGHT and need only agree inside one control point:\n"
           "the mast at a switch's points faces one way, the masts on its two legs the other.\n"
           "F043 stands on end. Its masts are not turned with the track: a mast glyph lies along\n"
           "the page and points LEFT or RIGHT wherever it stands. Turned a quarter it would say neither.",
           (132.08, 99.06), 1.016)
    s.text("spurs", "Undetected track: wire between\nplain joints, no track circuit.", (55.88, 106.68), 1.016)
    return s


def spur(key, s, leg, toward="A"):
    """An undetected spur off a switch's R leg, up the page: a plain joint, then a bumper. `toward` is the joint's pin
    on the switch's side; a plain joint's A and B mean nothing, and each spur follows the CATS import's row."""
    x, y = s.at(*leg)
    s.place(f"joint-{key}", "IRJ", (x, y - 3.81), 90 if toward == "A" else 270)
    s.place(f"bumper-{key}", "Bumper", (x, y - 10.16), 270)
    s.wire(leg, (f"joint-{key}", toward))
    s.wire((f"joint-{key}", "B" if toward == "A" else "A"), (f"bumper-{key}", "EoT"))


def project(root):
    return {"board": {}, "boards": [], "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": [LIB]},
            "meta": {"filename": f"{PROJECT}.kicad_pro", "version": 3}, "net_settings": {"classes": [], "meta": {"version": 4}},
            "schematic": {"legacy_lib_dir": "", "legacy_lib_list": [], "meta": {"version": 1}},
            "sheets": [[str(root), "Root"]], "text_variables": {}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--donor", type=Path, default=Path.home() / "Dropbox/KiCad/Railroad/symbols",
                    help="the directory that holds Railroad-Trackplan.kicad_sym (read only)")
    ap.add_argument("--overwrite-the-hand-drawing", action="store_true",
                    help="write the files although the sheet here is now the owner's hand drawing")
    a = ap.parse_args()
    if not a.overwrite_the_hand_drawing:
        sys.exit("retired: the sheet in this directory is drawn by hand now, and this script would overwrite it "
                 "(see the head of this file)")
    library = build_library(a.donor / "Railroad-Trackplan.kicad_sym")
    (HERE / f"{LIB}.kicad_sym").write_text(dump(library) + "\n", encoding="utf-8")
    sheet = draw(library)
    (HERE / f"{PROJECT}.kicad_sch").write_text(dump(sheet.write()) + "\n", encoding="utf-8")
    (HERE / f"{PROJECT}.kicad_pro").write_text(json.dumps(project(sheet.root), indent=2) + "\n", encoding="utf-8")
    (HERE / "sym-lib-table").write_text(
        f'(sym_lib_table\n\t(version 7)\n\t(lib (name "{LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{LIB}.kicad_sym")(options "")'
        f'(descr "The Radum wye playtest: symbols copied from Railroad-Trackplan, and the new shapes"))\n)\n', encoding="utf-8")
    print(f"wrote {len(sheet.items)} items to {HERE / (PROJECT + '.kicad_sch')}")


if __name__ == "__main__":
    main()
