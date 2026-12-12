#!/usr/bin/env python3
"""Draw one segment of a CATS layout as a KiCad sheet of Railroad-Trackplan symbols. A playtest, 2026-12-05.

    uv run python kicad/draw_cats_segment.py CATS.xml JMRI.xml --window X0 Y0 X1 Y1 --name Hearst --out DIR
        [--project UP-Oakland-Sub --first-reference 201] [--pages PAGES.txt] [--donor DIR]

Alone, it writes a project of one sheet: OUT/<name>.kicad_sch and OUT/<name>.kicad_pro. With --project it writes
OUT/<Name>.kicad_sch as one sheet of that project, whose root sheet kicad/draw_cats_root.py writes; references
then start at --first-reference so that no two sheets of the project share one. It prints what it drew and what
it did not, and it refuses (exit 1, nothing written) a segment that holds something it cannot draw.

The second drawing of this playtest; the first was the Radum wye (kicad/up-oakland-sub/Radum.md), which the owner
corrected by hand. What he changed there is built in here:

  * the owner's own symbols, taken from his library (read, never written) and embedded in the sheet: a switch
    is Switch_Dual or Switch_Lock, or Switch_Lock_NO_TC when it has no circuit of its own; no invented shape;
  * one Interlocking and one House, named for the segment;
  * a mast states `signal`, `direction` and `heads` as fields, and its Value is formed from them. LEFT is W and
    RIGHT is E. The library's mast symbols have had the three fields since 2026-12-05; a symbol without them is
    given them where it is placed;
  * a signal joint is turned so that its pin A is on the side its mast governs, and the mast stands on its
    SIGNAL pin: nothing is turned a quarter;
  * where track leaves the segment: a hierarchical label, WMT on the left edge and EMT on the right (numbered
    down the page when a side has more than one). The root sheet joins the label to the next sheet's, or ends
    it; the owner made the exits so on 2026-12-05, in place of an end, a joint and a CTC sign on each sheet.

Names, fields and connections come from the layout model that tools/cats_import.py writes; positions and the
track inside each tile come from the CATS file.

How it lays the sheet out. The CATS grid gives the order: a column of tiles is a column of the sheet, a row a
row. A column that holds a switch is as wide as the switch symbol; a row is as high as the symbol's diverging
leg, so that leg ends on the next row's track. Track that CATS draws slanting or up the page is a wire from one
edge of its tile to another; only wires bend, and every symbol lies along the page. A joint on track that runs
up the page lies across it, its two pins a grid step apart, and the track above and below ends on them.

What it reports and does not settle (the notes it prints):
  * a switch whose CATS tile does not have C and N along the row and R to the next row: its legs are wired to the
    symbol's pins as best they reach, and want tidying by hand;
  * a switch the model gives no Authorization or Operation: drawn controlled and power when the CATS file gives
    it a motor, manual when it gives none. That is this script's reading, not the importer's;
  * a mast the model gives no Kind (no panel icon in CATS: an intermediate).

Not built (refused, and nothing written): an end of track on a top or bottom edge.
"""
import argparse
import collections
import copy
import json
import math
import re
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cats_import                                                         # noqa: E402  (read only: read(), document())

LIB = "Railroad-Trackplan"
G = 1.27                                                                   # KiCad's grid, millimetres
WIDE, NARROW, ROW = 28 * G, 14 * G, 13 * G                                 # a switch column, a plain column, a row (the R leg's drop)
X0, Y0 = 22 * G, 50 * G                                                    # the first column's left edge, the first row's track
OPPOSITE = cats_import.OPPOSITE
STEP = cats_import.STEP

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
    v = round(float(v), 4) + 0.0
    return str(int(v)) if v == int(v) else repr(v)


# ------------------------------------------------------------------------------------------ the sheet

def project_ids(project, sheet=None, directory=None):
    """The root sheet's id of a project of several sheets, and the id of the sheet symbol that holds `sheet`. Read
    from the project's root sheet in `directory` when it is there, since the owner may have placed the sheet symbol by
    hand; otherwise derived from the names, as draw_cats_root.py writes them."""
    ns = uuid.uuid5(uuid.NAMESPACE_URL, f"https://github.com/plocher/Codeline/kicad/{project}")
    root, symbol = str(uuid.uuid5(ns, "root")), str(uuid.uuid5(ns, f"sheet/{sheet}")) if sheet else None
    path = Path(directory) / f"{project}.kicad_sch" if directory else None
    if path and path.exists():
        drawn = parse(path.read_text(encoding="utf-8"))
        root = one(drawn, "uuid")[1]
        for s in find(drawn, "sheet"):
            if any(p[1] == "Sheetfile" and p[2] == f"{(sheet or '').replace(' ', '-')}.kicad_sch" for p in find(s, "property")):
                symbol = one(s, "uuid")[1]
    return root, symbol


def sheet_path(project, sheet, directory=None):
    root, symbol = project_ids(project, sheet, directory)
    return f"/{root}/{symbol}"


class Sheet:
    """Symbols placed through KiCad's own transform, and wires drawn from pin to pin."""

    def __init__(self, library, project, title, child=None, first=1, directory=None):
        """`child`: the sheet's name when it is one sheet of `project`, not a project of its own; `directory` holds
        that project's root sheet."""
        self.lib = {s[1]: s for s in find(library, "symbol")}
        self.project, self.title, self.child, self.first = project, title, child, first
        self.ns = uuid.uuid5(uuid.NAMESPACE_URL, f"https://github.com/plocher/Codeline/kicad/{project}" + (f"/{child}" if child else ""))
        self.root = self.uid("sheet")
        self.path = sheet_path(project, child, directory) if child else f"/{self.root}"
        self.items, self.used, self.count, self.pins, self.right, self.keys = [], [], {}, {}, 0.0, set()

    def uid(self, *parts):
        return Q(str(uuid.uuid5(self.ns, "/".join(parts))))

    @staticmethod
    def transform(at, rot, mirror, p):
        """A library point (y up) on the page (y down): turn counter-clockwise, then mirror on the page, then move."""
        a = math.radians(rot)
        dx = p[0] * math.cos(a) - p[1] * math.sin(a)
        dy = -(p[0] * math.sin(a) + p[1] * math.cos(a))
        if mirror == "y":
            dx = -dx
        if mirror == "x":
            dy = -dy
        return (round(at[0] + dx, 4), round(at[1] + dy, 4))

    def place(self, key, symbol, at, rot=0, mirror=None, fields=None, extra=None, show=None):
        """Place a symbol. `fields` sets fields the symbol has; `extra` adds hidden fields it has not; `show` puts a
        field, hidden or not, at (dx, dy, justify) from the symbol's origin. On a symbol turned a half turn KiCad
        draws left-justified words to the left of the point."""
        if symbol not in self.lib:
            sys.exit(f"the library has no symbol {symbol!r}")
        lib = self.lib[symbol]
        if symbol not in self.used:
            self.used.append(symbol)
        fields, extra = dict(fields or {}), dict(extra or {})
        for name in [p[1] for p in find(lib, "property") if p[1] in extra]:   # a field the library has since been given
            fields[name] = extra.pop(name)
        prefix = next(p[2] for p in find(lib, "property") if p[1] == "Reference")
        n = self.count[prefix] = self.count.get(prefix, self.first - 1) + 1
        fields["Reference"] = f"{prefix}{n}"
        out = ["symbol", ["lib_id", Q(f"{LIB}:{symbol}")], ["at", num(at[0]), num(at[1]), str(rot)]]
        if mirror:
            out.append(["mirror", mirror])
        out += [["unit", "1"], ["body_style", "1"], ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"],
                ["in_pos_files", "yes"], ["dnp", "no"], ["uuid", self.uid("symbol", key)]]
        for p in find(lib, "property"):
            name = p[1]
            text = fields.pop(name, p[2])
            where = one(p, "at")
            x, y = self.transform(at, rot, mirror, (float(where[1]), float(where[2])))
            effects = copy.deepcopy(one(p, "effects"))
            hide = one(p, "hide")
            if show and name in show:
                dx, dy, justify = show[name]
                x, y = at[0] + dx, at[1] + dy
                effects = [c for c in effects if not (isinstance(c, list) and c[0] == "justify")]
                if justify:
                    effects.append(["justify", justify])
                hide = None
            prop = ["property", Q(name), Q(text), ["at", num(x), num(y), "0"]]
            if hide:
                prop.append(["hide", "yes"])
            out.append(prop + [["show_name", "no"], ["do_not_autoplace", "no"], effects])
        if fields:
            sys.exit(f"{symbol} has no field {sorted(fields)}")
        for name, text in extra.items():
            out.append(["property", Q(name), Q(text), ["at", num(at[0]), num(at[1]), "0"], ["hide", "yes"], ["show_name", "no"],
                        ["do_not_autoplace", "no"], ["effects", ["font", ["size", "1.27", "1.27"]]]])
        for unit in find(lib, "symbol"):
            for pn in find(unit, "pin"):
                where = one(pn, "at")
                self.pins[(key, one(pn, "name")[1])] = self.transform(at, rot, mirror, (float(where[1]), float(where[2])))
                out.append(["pin", Q(one(pn, "number")[1]), ["uuid", self.uid("pin", key, one(pn, "number")[1])]])
        out.append(["instances", ["project", Q(self.project), ["path", Q(self.path), ["reference", Q(f"{prefix}{n}")],
                                                               ["unit", "1"]]]])
        self.items.append(out)
        self.keys.add(("symbol", key))
        self.right = max(self.right, at[0])

    def wire(self, *points):
        pts = [self.pins[p] if p in self.pins else p for p in points]
        for a, b in zip(pts, pts[1:]):
            if a != b:
                self.items.append(["wire", ["pts", ["xy", num(a[0]), num(a[1])], ["xy", num(b[0]), num(b[1])]],
                                   ["stroke", ["width", "0.4064"], ["type", "default"]], ["uuid", self.uid("wire", f"{a}-{b}")]])

    def no_connect(self, key, pin_name):
        x, y = self.pins[(key, pin_name)]
        self.items.append(["no_connect", ["at", num(x), num(y)], ["uuid", self.uid("nc", key, pin_name)]])

    def label(self, name, at, edge):
        """A hierarchical label: the sheet's pin of that name on the root sheet. `edge`: the side of the sheet it leaves by."""
        turn, justify = {"LEFT": ("180", "right"), "RIGHT": ("0", "left"), "TOP": ("90", "left"), "BOTTOM": ("270", "right")}[edge]
        self.items.append(["hierarchical_label", Q(name), ["shape", "bidirectional"], ["at", num(at[0]), num(at[1]), turn],
                           ["effects", ["font", ["size", "1.27", "1.27"]], ["justify", justify]],
                           ["uuid", self.uid("label", name)]])

    def text(self, key, words, at, size=1.27, justify="left"):
        self.items.append(["text", Q(words), ["exclude_from_sim", "no"], ["at", num(at[0]), num(at[1]), "0"],
                           ["effects", ["font", ["size", num(size), num(size)]], ["justify", justify, "top"]],
                           ["uuid", self.uid("text", key)]])

    def junctions(self):
        """A junction where three or more wires end at one point: track that divides with no switch drawn there."""
        ends = collections.Counter()
        for i in self.items:
            if i[0] == "wire":
                for xy in one(i, "pts")[1:]:
                    ends[(xy[1], xy[2])] += 1
        return [["junction", ["at", x, y], ["diameter", "0"], ["color", "0", "0", "0", "0"], ["uuid", self.uid("junction", f"{x},{y}")]]
                for (x, y), n in sorted(ends.items()) if n >= 3]

    def write(self, paper, source):
        symbols = []
        for name in sorted(self.used):
            s = copy.deepcopy(self.lib[name])
            s[1] = Q(f"{LIB}:{name}")
            symbols.append(s)
        return ["kicad_sch", ["version", "20260306"], ["generator", Q("eeschema")], ["generator_version", Q("10.0")],
                ["uuid", self.root], ["paper", Q(paper)],
                ["title_block", ["title", Q(self.title)], ["date", Q("2026-12-05")], ["rev", Q("playtest")],
                 ["company", Q(source)], ["comment", "1", Q("drawn by kicad/draw_cats_segment.py; not yet checked by the owner")],
                 ["comment", "2", Q("A playtest of the Railroad-Trackplan symbols on a CATS layout")]],
                ["lib_symbols"] + symbols] + self.junctions() + self.items + (
                [] if self.child else [["sheet_instances", ["path", Q("/"), ["page", Q("1")]]]]) + [["embedded_fonts", "no"]]


# ------------------------------------------------------------------------------------------ the segment

class Refused(Exception):
    pass


def across(cells, x, y, edge):
    """The tile edge that track leaving tile (x, y) by `edge` arrives at, or None. Two tiles that CATS joins by a
    SHARED edge need not be neighbours, nor meet by opposite edges: the right ends of two lines can be one track."""
    n = cats_import.neighbour(cells, x, y, edge)
    if n is None:
        return None
    if cells[(x, y)]["edges"][edge].find("SHARED") is not None:
        for e2, el in cells[n]["edges"].items():
            back = el.find("SHARED")
            if back is not None and (int(back.get("X")), int(back.get("Y"))) == (x, y):
                return (n[0], n[1], e2)
    return (n[0], n[1], OPPOSITE[edge])


def cell_of(row_id):
    """A row id of the CATS import, joint-31-8-R: the tile and the edge it stands on."""
    m = re.fullmatch(r"[a-z0-9]+-(\d+)-(\d+)-([LRTB])", row_id)
    return (int(m.group(1)), int(m.group(2)), {"L": "LEFT", "R": "RIGHT", "T": "TOP", "B": "BOTTOM"}[m.group(3)]) if m else None


class Segment:
    def __init__(self, cells, model, window, name, pages):
        self.cells, self.window, self.name, self.pages = cells, window, name, pages
        (self.prefix, self.ix), = model["interlockings"].items()
        self.appliances = self.ix["appliances"]
        self.notes, self.refusals = [], []

        # ---- the switches of the CATS file: tile -> the edges of C, N and R; and whether a motor and a lever work it
        self.points, self.works = {}, {}
        for (x, y), c in cells.items():
            for edge, e in c["edges"].items():
                sp = e.find("SWITCHPOINTS")
                if sp is None:
                    continue
                routes = sp.findall("ROUTEINFO")
                normal = [r.get("ROUTEID") for r in routes if r.get("NORMAL") == "true"]
                if len(routes) == 2 and len(normal) == 1:
                    reverse = [r.get("ROUTEID") for r in routes if r.get("ROUTEID") != normal[0]][0]
                    self.points[(x, y)] = {"C": edge, "N": normal[0], "R": reverse}
                    self.works[(x, y)] = (sp.find(".//ROUTECOMMAND") is not None, sp.find(".//ROUTEREQUEST") is not None)

        # ---- nets, as tools/cats_import.py makes them: joined along track and across an edge with no block boundary
        self.joints = {}                                                   # (x, y, edge), the lesser side -> the model's row
        for row in self.ix["track"]["joints"]:
            at = cell_of(row["id"])
            if at:
                self.joints[at] = row
        x0, y0, x1, y1 = window
        self.inside = lambda x, y: x0 <= x <= x1 and y0 <= y <= y1
        self.net, self.piece = cats_import.Union(), cats_import.Union()     # a net; all that track reaches inside the window
        for (x, y), c in cells.items():
            legs = set(self.points[(x, y)].values()) if (x, y) in self.points else set()
            for t in c["tracks"]:
                a, b = cats_import.SEGMENT[t]
                if self.inside(x, y):
                    self.piece.join((x, y, a), (x, y, b))
                if not (a in legs and b in legs):
                    self.net.join((x, y, a), (x, y, b))
            for edge in c["edges"]:
                n = cats_import.neighbour(cells, x, y, edge)
                if n is not None:
                    other = (n[0], n[1], OPPOSITE[edge])
                    if self.inside(x, y) and self.inside(*n):
                        self.piece.join((x, y, edge), other)
                    if (x, y, edge) not in self.joints and other not in self.joints:
                        self.net.join((x, y, edge), other)

        # ---- a signal joint's governed side: the tile whose edge holds the CATS signal (a train enters that tile)
        self.far, self.governed = {}, {}
        for at, row in self.joints.items():
            x, y, edge = at
            n = cats_import.neighbour(cells, x, y, edge)
            self.far[at] = (n[0], n[1], OPPOSITE[edge])
            if row["given"]["Kind"] == "IRJ_SIGNAL":
                held = [node for node in (at, self.far[at]) if cells[node[:2]]["edges"][node[2]].find("SECSIGNAL") is not None]
                if len(held) != 1:
                    raise Refused(f"joint {row['id']}: {len(held)} of its two edges hold a signal")
                self.governed[at] = held[0]

        # ---- what the model says stands on each net: the pins named on a joint's two sides, an end, a sign
        self.pins = collections.defaultdict(set)                           # net root -> pin names
        for at, row in self.joints.items():
            rel = row["relations"]
            if at in self.governed:
                gov = self.governed[at]
                sides = {"governed": gov, "approach": self.far[at] if gov == at else at}
            else:
                sides = {"A": at, "B": self.far[at]}
            for side, node in sides.items():
                self.pins[self.net.find(node)].update(self.bare(p) for p in rel.get(side, []))
        for kind in ("ends", "policies"):
            for row in self.ix["track"][kind]:
                at = cell_of(row["id"])
                if at:
                    for pins in row["relations"].values():
                        self.pins[self.net.find(at)].update(self.bare(p) for p in pins)

        # ---- the part of the window to draw: every tile that track of the segment's own signals runs through
        own = {self.piece.find(node) for at, row in self.joints.items() if row["given"]["Kind"] == "IRJ_SIGNAL"
               for node in (at, self.far[at]) if self.inside(node[0], node[1])}
        self.drawn = sorted((x, y) for (x, y), c in cells.items() if self.inside(x, y) and c["tracks"]
                            and any(self.piece.find((x, y, e)) in own for e in c["edges"]))
        dark = sorted((x, y) for (x, y), c in cells.items() if self.inside(x, y) and c["tracks"] and (x, y) not in self.drawn)
        if dark:
            self.notes.append(f"not drawn: track in the window that no signal of this segment reaches, in tiles {dark}")
        if not self.drawn:
            raise Refused("no signal joint in the window")

        self.switch_at = {at: self.switch_name(at) for at in self.points if at in self.drawn}
        cols = sorted({x for x, _ in self.drawn})
        self.left, x = {}, X0
        for c in range(cols[0], cols[-1] + 1):
            self.left[c] = x
            x += WIDE if any((c, y) in self.switch_at for y in range(y0, y1 + 1)) else NARROW
        self.left[cols[-1] + 1] = x
        rows = sorted({y for _, y in self.drawn})
        self.track_y = {r: Y0 + (r - rows[0]) * ROW for r in range(rows[0], rows[-1] + 1)}

        # ---- how each switch symbol lies, and where its diverging leg therefore meets the next row: that point stands
        # for the tile edge the leg leaves by, so a joint there, or the track beyond, starts beside the R pin
        self.lie, self.moved, self.leg = {}, {}, set()                   # leg: the switch's own side of such an edge
        sides = ("LEFT", "RIGHT")
        for (x, y), p in self.points.items():
            if (x, y) not in self.switch_at:
                continue
            c_side = p["C"] if p["C"] in sides else next((OPPOSITE[p[k]] for k in ("N", "R") if p[k] in sides), "LEFT")
            r_down = p["R"] == "BOTTOM" if p["R"] not in sides else p["N"] == "TOP" if p["N"] not in sides else p["C"] == "TOP"
            self.lie[(x, y)] = (c_side == "LEFT", r_down)
            ny = y + (1 if r_down else -1)
            if p["R"] not in sides and (p["R"] == "BOTTOM") == r_down and ny in self.track_y and (x, ny) not in self.switch_at:
                at = (self.left[x + 1] - 3 * G if c_side == "LEFT" else self.left[x] + 3 * G, self.track_y[ny])    # the R pin
                self.moved[(x, y, p["R"])] = self.moved[(x, ny, OPPOSITE[p["R"]])] = at
                self.leg.add((x, y, p["R"]))

    def bare(self, ref):
        return ref.split(":", 1)[1] if ref.startswith(self.prefix + ":") else ref

    def facing(self, mast):
        way = self.appliances[self.bare(mast)].get("relations", {}).get("facing")
        if way not in ("LEFT", "RIGHT"):
            raise Refused(f"mast {self.bare(mast)} states no facing")
        return way

    def switch_name(self, at):
        """The model's switch at a tile: the one whose C, N and R are named on the nets of that tile's three edges."""
        x, y = at
        found = None
        for name, a in self.appliances.items():
            if a["given"].get("Appliance") != "switch":
                continue
            seen = [f"{name}.{p}" in self.pins[self.net.find((x, y, e))] for p, e in self.points[at].items()]
            other = any(q.endswith(f".{p}") and q != f"{name}.{p}" and self.appliances.get(q.rsplit(".", 1)[0], {}).get("given", {}).get("Appliance") == "switch"
                        and not seen[k] for k, (p, e) in enumerate(self.points[at].items()) for q in self.pins[self.net.find((x, y, e))])
            if any(seen) and not other:
                if found:
                    raise Refused(f"the switch at tile {at} could be {found} or {name}")
                found = name
        if not found:
            raise Refused(f"the model names no switch at tile {at}")
        return found

    # ---- positions: a tile's four edge points, all on KiCad's grid

    def pt(self, x, y, edge):
        if (x, y, edge) in self.moved:
            return self.moved[(x, y, edge)]
        left, right, ty = self.left[x], self.left[x + 1], self.track_y[y]
        return {"LEFT": (left, ty), "RIGHT": (right, ty), "TOP": ((left + right) / 2, ty - 7 * G), "BOTTOM": ((left + right) / 2, ty + 6 * G)}[edge]

    def middle(self, x, y, track):
        """A point inside a tile where its track is drawn through, for a wire to end and a marker to stand; or None."""
        cx = (self.left[x] + self.left[x + 1]) / 2
        return (cx, self.track_y[y]) if track in ("HORIZONTAL", "VERTICAL") else None

    # ---- drawing

    def draw(self, sheet):
        s, house = sheet, self.name
        s.place("interlocking", "Interlocking", (30 * G, 21 * G), fields={"Value": self.name})
        s.place("house", "House", (44 * G, 30 * G), fields={"Value": house})
        s.wire(("interlocking", "Codeline"), ("house", "Codeline"))
        s.no_connect("interlocking", "Processor")
        s.no_connect("house", "MC")

        self.exits = []
        ends = {}                                                          # (x, y, edge) -> the page point track there is drawn to
        boundary = {}                                                      # the same, for a joint: the pin on that side

        def place_mast(mast, at, right):
            given = self.appliances[mast]["given"]
            symbol = {"single": "Signal Mast Single", "double": "Signal Mast Double", "triple": "Signal Mast Triple"}.get(given.get("Style"))
            if symbol is None or not given.get("signal") or not given.get("heads"):
                self.refusals.append(f"mast {mast}: Style, signal or heads not stated")
                return
            fields = {"Value": "${signal}${direction}${heads}"}
            if given.get("Kind") != "CONTROLLED":
                fields["Kind"] = given.get("Kind", "")
                self.notes.append(f"mast {mast}: the CATS file gives it no panel icon, so the model states no Kind; drawn with Kind {fields['Kind']!r}")
            s.place(mast, symbol, at, rot=180 if right else 0, fields=fields,
                    extra={"signal": given["signal"], "direction": "E" if right else "W", "heads": given["heads"]})

        # ---- joints, with their masts. A joint lies along the page whatever way its track runs: nothing is turned a quarter
        for at, row in sorted(self.joints.items()):
            x, y, edge = at
            far = self.far[at]
            here, there = (x, y) in self.drawn, far[:2] in self.drawn
            if not here:                                                   # on the window's edge it is drawn on the sheet of its west or upper side
                continue
            px, py = self.pt(x, y, edge)
            key = row["id"]
            kind = row["given"]["Kind"]
            right = {"IRJ_SIGNAL": lambda: self.facing(self.bare(row["relations"]["mast"])) == "RIGHT",
                     "IRJ_SIGNALS": lambda: self.facing(self.bare(row["relations"]["masts"]["A"])) == "RIGHT"}.get(kind, lambda: False)()
            a_node = self.governed[at] if kind == "IRJ_SIGNAL" else at       # the side pin A is for; A is on the left unless turned
            for node in (at, far):
                if node in self.leg:                                       # beside a switch's R pin: that side's pin lands on it
                    on_left = (node == a_node) != right
                    px += G if on_left else -G
            if kind == "IRJ_SIGNAL":
                mast = self.bare(row["relations"]["mast"])
                s.place(key, "IRJ-Signal", (px, py), rot=180 if right else 0, fields={"CP Name": house})
                gov = self.governed[at]
                boundary[gov], boundary[far if gov == at else at] = s.pins[(key, "A")], s.pins[(key, "B")]
                place_mast(mast, s.pins[(key, "SIGNAL")], right)
            elif kind == "IRJ_SIGNALS":                                    # two masts back to back: mast A governs into side A
                a_mast, b_mast = (self.bare(row["relations"]["masts"][k]) for k in ("A", "B"))
                if self.facing(b_mast) == self.facing(a_mast):
                    self.refusals.append(f"joint {row['id']}: its two masts {a_mast} and {b_mast} face the same way")
                    continue
                s.place(key, "IRJ-Signals", (px, py), rot=180 if right else 0, fields={"CP Name": house})
                boundary[at], boundary[far] = s.pins[(key, "A")], s.pins[(key, "B")]
                place_mast(a_mast, s.pins[(key, "SIGNAL_A")], right)
                place_mast(b_mast, s.pins[(key, "SIGNAL_B")], not right)
            elif kind == "IRJ":
                s.place(key, "IRJ", (px, py))
                boundary[at], boundary[far] = s.pins[(key, "A")], s.pins[(key, "B")]
            else:
                self.refusals.append(f"joint {row['id']} is a {kind}")

        # ---- ends of track inside the window
        for row in self.ix["track"]["ends"]:
            at = cell_of(row["id"])
            if at and (at[0], at[1]) in self.drawn:
                x, y, edge = at
                if edge not in ("LEFT", "RIGHT"):
                    self.refusals.append(f"end {row['id']} is on a {edge} edge")
                    continue
                s.place(row["id"], "Bumper", (self.pt(x, y, edge)[0] + (G if edge == "LEFT" else -G), self.track_y[y]), rot=0 if edge == "LEFT" else 180)
                ends[at] = s.pins[(row["id"], "EoT")]

        def point(x, y, edge):
            """Where track that reaches this edge of this tile is drawn to."""
            at = (x, y, edge)
            return ends.get(at) or boundary.get(at) or self.pt(x, y, edge)

        # ---- exits: where track of the segment crosses the window's edge, a hierarchical label
        exits = collections.defaultdict(list)
        for (x, y) in self.drawn:
            for edge in self.cells[(x, y)]["edges"]:
                n = cats_import.neighbour(self.cells, x, y, edge)
                if n is not None and not self.inside(*n):
                    exits[edge].append((y, x, n))
        for edge, found in exits.items():
            for k, (y, x, n) in enumerate(sorted(found)):
                name = {"LEFT": "WMT", "RIGHT": "EMT", "TOP": "NMT", "BOTTOM": "SMT"}[edge] + (str(k + 1) if len(found) > 1 else "")
                outside = across(self.cells, x, y, edge)
                s.label(name, boundary.get(outside) or point(x, y, edge), edge)
                self.exits.append({"name": name, "inside": [x, y, edge], "outside": list(outside)})
                self.notes.append(f"exit {name}: toward {self.pages(n) or f'tile {n[0]},{n[1]}'}; join or end it on the root sheet")

        # ---- switches. The symbol lies along the page: C at one end, N at the other, R beside N one row up or down
        done = set()                                                       # (tile, track) drawn by a switch
        sides = ("LEFT", "RIGHT")
        for at, name in sorted(self.switch_at.items()):
            x, y = at
            p = self.points[at]
            c_left, r_down = self.lie[at]
            if not (p["C"] in sides and p["N"] == OPPOSITE[p["C"]] and p["R"] not in sides):
                self.notes.append(f"switch {name}: CATS draws C on {p['C']}, N on {p['N']}, R on {p['R']}; its legs are wired to the "
                                  "symbol's pins as best they reach, and want tidying by hand")
            given = self.appliances[name]["given"]
            kind = (given.get("Authorization"), given.get("Operation"))
            tc = given.get("TC")
            if kind == (None, None):
                motor, lever = self.works[at]
                kind = ("controlled", "power") if motor else ("uncontrolled", "manual")
                self.notes.append(f"switch {name}: the model states no Authorization or Operation; the CATS file gives it "
                                  f"{'a motor and no crew lever' if motor else 'no motor'}, so it is drawn {' and '.join(kind)} (the generator's reading)")
            symbol = {("dual", "power"): "Switch_Dual", ("locked", "power"): "Switch_Lock" if tc else "Switch_Lock_NO_TC",
                      ("controlled", "power"): "Switch_Powered" if tc else "Switch_Powered_NO_TC", ("uncontrolled", "manual"): "Switch_Manual"}.get(kind)
            if symbol is None:
                self.refusals.append(f"switch {name}: Authorization and Operation {kind} have no symbol chosen yet")
                continue
            has = {q[1] for q in find(s.lib[symbol], "property")}
            fields = {"Value": name, "CP Name": house}
            if tc and "TC" in has:
                fields["TC"] = "OS.${VALUE}" if tc == f"OS.{name}" else tc
            elif "TC" in has and symbol == "Switch_Dual":
                fields["TC"], fields["Indication"] = "", ""
                self.notes.append(f"switch {name}: no circuit of its own; Switch_Dual with its TC blanked (no Switch_Dual_NO_TC)")
            rot, mirror = {(True, True): (0, "x"), (True, False): (0, None), (False, True): (180, None), (False, False): (0, "y")}[(c_left, r_down)]
            ox = self.left[x] + 11 * G if c_left else self.left[x + 1] - 11 * G
            s.place(name, symbol, (ox, self.track_y[y]), rot=rot, mirror=mirror, fields=fields)
            s.wire(point(x, y, p["C"]), (name, "C"))
            s.wire((name, "N"), point(x, y, p["N"]))
            s.wire((name, "R"), point(x, y, p["R"]))
            done.update((at, t) for t in self.cells[at]["tracks"])

        # ---- plain track: a wire from edge to edge of each tile, through its middle where it runs straight
        for (x, y) in self.drawn:
            for t in self.cells[(x, y)]["tracks"]:
                if ((x, y), t) in done:
                    continue
                a, b = cats_import.SEGMENT[t]
                via = self.middle(x, y, t)
                s.wire(*([point(x, y, a)] + ([via] if via else []) + [point(x, y, b)]))

        # ---- track circuits: a marker on the net the model hangs it on; a switch's own circuit is its TC field
        # A circuit that runs across the cut between two sheets gets one marker, not one on each: joined on the root
        # sheet the two would name one circuit twice. It stands on the sheet that holds the circuit's first tile.
        own = {a["given"].get("TC") for a in self.appliances.values() if a["given"].get("Appliance") == "switch"}
        first = {}                                                         # circuit -> its first tile in the whole layout, by row then column
        for (x, y), c in self.cells.items():
            for t in c["tracks"]:
                for q in self.pins[self.net.find((x, y, cats_import.SEGMENT[t][0]))]:
                    if q.endswith(".TC") and (y, x) < first.get(q[:-3], (99999, 0)):
                        first[q[:-3]] = (y, x)
        for name, a in sorted(self.appliances.items()):
            if a["given"].get("Appliance") != "track_circuit" or name in own:
                continue
            if name in first and not self.inside(first[name][1], first[name][0]):
                if any(f"{name}.TC" in self.pins[self.net.find((x, y, e))] for (x, y) in self.drawn for e in self.cells[(x, y)]["edges"]):
                    self.notes.append(f"track circuit {name} runs on to this sheet; its marker is on the sheet that holds tile "
                                      f"{first[name][1]},{first[name][0]}")
                continue
            spots = []                                                     # (preference, tile, page point)
            for (x, y) in self.drawn:
                for t in self.cells[(x, y)]["tracks"]:
                    e = cats_import.SEGMENT[t][0]
                    if ((x, y), t) in done or f"{name}.TC" not in self.pins[self.net.find((x, y, e))]:
                        continue
                    via = self.middle(x, y, t)
                    spots.append(({"HORIZONTAL": 0, "VERTICAL": 1}.get(t, 2), (y, x), via or point(x, y, e)))
            if spots:
                best = min(q[0] for q in spots)
                level = sorted(q for q in spots if q[0] == best)
                s.place(name, "Track Circuit", level[len(level) // 2][2], fields={"Value": name})
            elif any(f"{name}.TC" in self.pins[self.net.find((x, y, e))] for (x, y) in self.drawn for e in self.cells[(x, y)]["edges"]):
                self.refusals.append(f"track circuit {name}: its track on this sheet is all inside switches; no place for its marker")

        s.text("title", self.name, (self.left[max(self.left)], 12 * G), size=5.08, justify="right")
        self.placed = {"name": self.name, "window": list(self.window), "exits": self.exits, "switches": sorted(self.switch_at.values()),
                       "masts": sorted(f"{g['signal']}.{g['heads'].replace(',', '')}" for n, a in self.appliances.items()
                                       for g in [a["given"]] if g.get("Appliance") == "mast" and ("symbol", n) in s.keys),
                       "circuits": sorted(n for n, a in self.appliances.items() if a["given"].get("Appliance") == "track_circuit"
                                          and (("symbol", n) in s.keys or any(self.appliances[w]["given"].get("TC") == n for w in self.switch_at.values())))}
        return max(self.left.values())

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cats")
    ap.add_argument("jmri")
    ap.add_argument("--window", nargs=4, type=int, required=True, metavar=("X0", "Y0", "X1", "Y1"), help="grid tiles, inclusive")
    ap.add_argument("--name", required=True, help="the interlocking's and the house's name, and the files' (lower case, hyphens)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--project", help="write one sheet of this project of several sheets, not a project of its own")
    ap.add_argument("--first-reference", type=int, default=1, help="the first reference number on this sheet")
    ap.add_argument("--placed", type=Path, help="write the names of the switches, masts and circuits drawn, as JSON, for compare.py")
    ap.add_argument("--pages", type=Path, help="a file of 'Title | x0 y0 x1 y1' lines, to name where an exit leads")
    ap.add_argument("--donor", type=Path, default=Path.home() / "Dropbox/KiCad/Railroad/symbols",
                    help="the directory that holds Railroad-Trackplan.kicad_sym (read only)")
    a = ap.parse_args()

    windows = []
    if a.pages:
        for ln in a.pages.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                title, _, box = ln.partition("|")
                windows.append((title.strip(), [int(v) for v in box.split()]))

    def pages(tile):
        return next((t for t, (x0, y0, x1, y1) in windows if x0 <= tile[0] <= x1 and y0 <= tile[1] <= y1), None)

    cells, user = cats_import.read(a.cats, a.jmri)
    model, _, _ = cats_import.document(cells, user, "layout")
    library = parse((a.donor / f"{LIB}.kicad_sym").read_text(encoding="utf-8"))
    project = a.project or a.name.lower().replace(" ", "-")
    stem = a.name.replace(" ", "-") if a.project else project
    sheet = Sheet(library, project, a.name, child=a.name if a.project else None, first=a.first_reference, directory=a.out)
    try:
        segment = Segment(cells, model, a.window, a.name, pages)
        width = segment.draw(sheet)
    except Refused as e:
        sys.exit(f"refused: {e}")
    for n in segment.notes:
        print("note:", n)
    if segment.refusals:
        for r in segment.refusals:
            print("cannot draw:", r, file=sys.stderr)
        sys.exit("refused: nothing written")
    paper = next((p for p, w in (("USLetter", 279.4), ("USLedger", 431.8), ("A2", 594.0), ("A1", 841.0)) if width + 16 <= w), "A0")
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / f"{stem}.kicad_sch").write_text(dump(sheet.write(paper, "UP Oakland Sub (Seth Neumann), from CATS")) + "\n", encoding="utf-8")
    if not a.project:
        (a.out / f"{project}.kicad_pro").write_text(json.dumps(
            {"board": {}, "boards": [], "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
             "meta": {"filename": f"{project}.kicad_pro", "version": 3}, "net_settings": {"classes": [], "meta": {"version": 4}},
             "schematic": {"legacy_lib_dir": "", "legacy_lib_list": [], "meta": {"version": 1}},
             "sheets": [[str(sheet.root), "Root"]], "text_variables": {}}, indent=2) + "\n", encoding="utf-8")
    if a.placed:
        a.placed.write_text(json.dumps(segment.placed, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {a.out}/{stem}.kicad_sch on {paper}: {len(segment.switch_at)} switches, "
          f"{sum(1 for i in sheet.items if i[0] == 'symbol')} symbols, {sum(1 for i in sheet.items if i[0] == 'wire')} wires")


if __name__ == "__main__":
    main()
