"""CATS importer, first slice: the track of a CATS layout as a Layout Data Model File.

    uv run python tools/cats_import.py CATS.xml JMRI.xml --name NAME [--control-point CP] -o OUT.layout.json

Reads a CATS Designer layout file and the JMRI panel file it includes, and writes what the
two files state about the track as `given` and `relations`. It writes no `derived`: that is
the derivation's work. Derive and check the result with

    uv run python tools/derive_layout.py OUT.layout.json -o OUT.derived.layout.json

The whole layout is written as ONE interlocking, named by --name (the owner, 2026-12-04: an
interlocking is one or more control points treated as a unit, and CATS treats a layout as
one).

What this slice writes
  * switches, each with its three legs (C, N, R), `Authorization` and `Operation` where the
    file states them, and `TC` where the switch has an OS circuit of its own;
  * a plain insulated joint (Kind IRJ) at every block (CATS) boundary;
  * an end (Kind BUMPER) wherever the drawn track stops;
  * a track circuit for every block (CATS) that has an occupancy input, named by the JMRI
    user name of that input (CATS block names are not unique: two blocks may share one);
  * a GCOR Rule 10 sign on every block (CATS) whose discipline is CTC;
  * `geometry.track`: one run per track segment, in grid units, so the plan can be drawn.

What it does not write yet
  * signals (every signal boundary is written as a plain joint), control points, houses;
  * C/MRI bindings, the office, the Logix;
  * glyph placements for appliances and rows (geometry holds the runs only);
  * named blocks for a dispatcher's authority: Codeline has no vocabulary for them yet.

How each fact is read (nothing depends on the order of elements in the XML)
  * Track: a SECTION is a grid tile; each TRACK joins two of its edges; a SEC_EDGE meets the
    neighbour tile's opposite edge, or the edge its SHARED element names.
  * Switch: a SWITCHPOINTS on an edge with two ROUTEINFO. That edge is C; the ROUTEINFO with
    NORMAL="true" names the N leg's edge; the other names R. A SWITCHPOINTS with one
    ROUTEINFO is not a switch and is treated as plain track (reported).
  * Name: the JMRI tables are the source of names, shared by the CATS and Codeline worlds
    (the owner, 2026-12-04): the user name, or failing that the system name. A switch takes
    the name of its first command, request or report address, with the appliance prefix
    (TO., FS., FBK., IS., CATS.TO.) removed. Two switch points with one
    name are a gang: the second gets the suffix A (reported). A switch point with no
    address at all is named for its grid position (reported).
  * Authorization and Operation: a switch point with a ROUTECOMMAND (a motor) and a
    ROUTEREQUEST (a crew's lever) is `dual` + `power`, or `locked` + `power` when it is
    marked SPUR (the dispatcher cannot line it). Anything else states neither (reported).
  * OS circuit: a switch whose track circuit's name begins with "OS" states it as its
    `TC`. This is the layout owner's naming rule, not a general one. Other switches state
    no `TC`; the derivation gives them the circuit they stand in.
  * Regime: a joint between blocks of different discipline is a declared regime boundary,
    so that a block whose discipline is not CTC inherits nothing (reported as having none).

  * Owner: the files name no control point for anything. With --control-point NAME the
    interlocking gets one house of that name and nothing else: an appliance that states no
    `CP Name` belongs to the single house of its interlocking (the owner's hierarchy,
    FieldUnit-Subdivision issue 166; the derivation does reach every appliance this way).

Every choice the files do not state is listed on stderr under "Invented or not stated".
"""
import argparse
import collections
import json
import sys
import xml.etree.ElementTree as ET

SCHEMA = "layout-model/v3.6.0"
SEGMENT = {
    "HORIZONTAL": ("LEFT", "RIGHT"), "VERTICAL": ("TOP", "BOTTOM"),
    "UPPERSLASH": ("LEFT", "TOP"), "LOWERSLASH": ("RIGHT", "BOTTOM"),
    "UPPERBACKSLASH": ("RIGHT", "TOP"), "LOWERBACKSLASH": ("LEFT", "BOTTOM"),
}
OPPOSITE = {"LEFT": "RIGHT", "RIGHT": "LEFT", "TOP": "BOTTOM", "BOTTOM": "TOP"}
STEP = {"LEFT": (-1, 0), "RIGHT": (1, 0), "TOP": (0, -1), "BOTTOM": (0, 1)}
MIDPOINT = {"LEFT": (0.0, 0.5), "RIGHT": (1.0, 0.5), "TOP": (0.5, 0.0), "BOTTOM": (0.5, 1.0)}
NAME_PREFIXES = ("CATS.TO.", "TO.", "FS.", "FBK.", "IS.")


class Union:
    def __init__(self):
        self.parent = {}

    def find(self, a):
        while self.parent.setdefault(a, a) != a:
            self.parent[a] = self.parent[self.parent[a]]
            a = self.parent[a]
        return a

    def join(self, a, b):
        self.parent[self.find(a)] = self.find(b)


def read(cats_path, jmri_path):
    cells = {}
    for s in ET.parse(cats_path).getroot().find("TRACKPLAN").findall("SECTION"):
        cells[(int(s.get("X")), int(s.get("Y")))] = {
            "edges": {e.get("EDGE"): e for e in s.findall("SEC_EDGE")},
            "tracks": [(t.text or "").strip() for t in s.findall("TRACKGROUP/TRACK")],
        }
    user = {}
    for e in ET.parse(jmri_path).getroot().iter():
        sn, un = e.find("systemName"), e.find("userName")
        if sn is not None and un is not None and sn.text and un.text:
            user[sn.text] = un.text
    return cells, user


def neighbour(cells, x, y, edge):
    shared = cells[(x, y)]["edges"][edge].find("SHARED")
    n = (int(shared.get("X")), int(shared.get("Y"))) if shared is not None else (x + STEP[edge][0], y + STEP[edge][1])
    return n if n in cells and OPPOSITE[edge] in cells[n]["edges"] else None


def slug(x, y, edge):
    return f"{x}-{y}-{edge[0]}"


def build(cells, user, ix, control_point=None):
    notes = []

    # ---- switches
    switches = {}                                   # (x, y) -> {"name", "ports": {C/N/R: edge}, "given"}
    taken = collections.Counter()
    for (x, y), c in sorted(cells.items()):
        for edge, e in c["edges"].items():
            sp = e.find("SWITCHPOINTS")
            if sp is None:
                continue
            routes = sp.findall("ROUTEINFO")
            normal = [r.get("ROUTEID") for r in routes if r.get("NORMAL") == "true"]
            if len(routes) != 2 or len(normal) != 1:
                notes.append(f"({x},{y}) {edge}: SWITCHPOINTS with {len(routes)} route(s) is not a switch; read as plain track")
                continue
            reverse = [r.get("ROUTEID") for r in routes if r.get("ROUTEID") != normal[0]][0]
            address = None
            for tag in ("ROUTECOMMAND", "ROUTEREQUEST", "SELECTEDREPORT"):
                for r in sp.iter(tag):
                    i = r.find("IOSPEC")
                    if i is not None and address is None:
                        address = f'{i.get("JMRIPREFIX")}{i.get("DECADDR")}'
            label = user.get(address) if address else None
            if address is None:
                name = f"sw-{x}-{y}"
                notes.append(f"({x},{y}): switch has no address; named {name} for its grid position")
            elif label is None:
                name = address
                notes.append(f"({x},{y}): switch address {address} has no JMRI user name; the system name is used")
            else:
                name = label
                for p in NAME_PREFIXES:
                    if name.startswith(p):
                        name = name[len(p):]
                        break
            taken[name] += 1
            if taken[name] > 1:
                gang = name + chr(ord("A") + taken[name] - 2)
                notes.append(f"({x},{y}): second switch point named {name}; read as a gang follower and named {gang}")
                name = gang
            given = {"Appliance": "switch"}
            motor, lever = sp.find(".//ROUTECOMMAND") is not None, sp.find(".//ROUTEREQUEST") is not None
            if motor and lever:
                given["Authorization"] = "locked" if sp.get("SPUR") == "true" else "dual"
                given["Operation"] = "power"
            else:
                notes.append(f"switch {name}: no motor command or no crew lever in the file; Authorization and Operation not stated")
            switches[(x, y)] = {"name": name, "ports": {"C": edge, "N": normal[0], "R": reverse}, "given": given}

    # ---- nets (wires between pins) and blocks (CATS)
    net, block = Union(), Union()
    runs = []
    for (x, y), c in cells.items():
        sw = switches.get((x, y))
        legs = set(sw["ports"].values()) if sw else set()
        for t in c["tracks"]:
            a, b = SEGMENT[t]
            block.join((x, y, a), (x, y, b))
            if not (sw and a in legs and b in legs):
                net.join((x, y, a), (x, y, b))
            runs.append(((x, y), a, b))
    joints, ends = [], []
    for (x, y), c in sorted(cells.items()):
        for edge, e in sorted(c["edges"].items()):
            net.find((x, y, edge))
            n = neighbour(cells, x, y, edge)
            if n is None:
                ends.append((x, y, edge))
                continue
            other = (n[0], n[1], OPPOSITE[edge])
            if e.find("BLOCK") is None and cells[n]["edges"][OPPOSITE[edge]].find("BLOCK") is None:
                net.join((x, y, edge), other)
                block.join((x, y, edge), other)
            elif (x, y, edge) < other:
                joints.append(((x, y, edge), other))

    blocks = {}                                     # block root -> BLOCK element
    for (x, y), c in cells.items():
        for edge, e in c["edges"].items():
            b = e.find("BLOCK")
            if b is not None and b.get("NAME"):
                root = block.find((x, y, edge))
                if root in blocks and blocks[root].get("NAME") != b.get("NAME"):
                    notes.append(f"block {blocks[root].get('NAME')} is also named {b.get('NAME')}")
                blocks.setdefault(root, b)

    def block_of(node):
        return blocks.get(block.find(node))

    # ---- pins on each net
    pins = collections.defaultdict(list)            # net root -> [pin]
    for (x, y), sw in switches.items():
        for port, edge in sw["ports"].items():
            pins[net.find((x, y, edge))].append(f"{ix}:{sw['name']}.{port}")
    joint_rows, end_rows = [], []
    for a, b in joints:
        jid = "joint-" + slug(*a)
        pins[net.find(a)].append(f"{jid}.A")
        pins[net.find(b)].append(f"{jid}.B")
        given = {"Kind": "IRJ"}
        da, db = block_of(a), block_of(b)
        if (da.get("DISCIPLINE") if da is not None else None) != (db.get("DISCIPLINE") if db is not None else None):
            given["RegimeBoundary"] = "yes"
        joint_rows.append((jid, given, a, b))
    for node in ends:
        eid = "end-" + slug(*node)
        pins[net.find(node)].append(f"{eid}.EoT")
        end_rows.append((eid, node))
    if ends:
        notes.append(f"{len(ends)} track ends are written as Kind BUMPER; the files do not say what lies beyond them")

    appliances, policies = {}, []
    circuit_name = {}
    cats_names = collections.Counter(b.get("NAME") for b in blocks.values())
    for root, b in sorted(blocks.items()):
        name = b.get("NAME")
        occupied = b.find("OCCUPIEDSPEC/IOSPEC")
        if occupied is not None:
            address = f'{occupied.get("JMRIPREFIX")}{occupied.get("DECADDR")}'
            if address not in user:
                notes.append(f"block {name}: its occupancy input {address} has no JMRI user name; the system name is used")
            name = user.get(address, address)
        if cats_names[b.get("NAME")] > 1:
            notes.append(f"block name {b.get('NAME')!r} is on {cats_names[b.get('NAME')]} separate blocks; this one is written as {name!r}")
        if "/" in name or ":" in name:
            safe = name.replace("/", "-").replace(":", "-")
            notes.append(f"name {name!r} holds a character a name may not; written as {safe!r}")
            name = safe
        circuit_name[root] = name
        anchor = min(n for n in net.parent if block.find(n) == root)
        if b.find("OCCUPIEDSPEC") is not None:
            pin = f"{ix}:{name}.TC"
            pins[net.find(anchor)].append(pin)
            appliances[name] = {"given": {"Appliance": "track_circuit"}, "_pins": {"TC": (anchor, pin)}}
        else:
            notes.append(f"block {name}: no occupancy input, so no track circuit; it is dark track and its name is not carried")
        if b.get("DISCIPLINE") == "CTC":
            pid = "rule10-" + slug(*anchor)
            pin = f"{pid}.track"
            pins[net.find(anchor)].append(pin)
            policies.append((pid, anchor, pin))
        else:
            notes.append(f"block {name}: discipline {b.get('DISCIPLINE')} states no rule a sign can carry; no regime written")

    def reaches(node, me):
        return sorted(p for p in pins[net.find(node)] if p != me)

    for (x, y), sw in switches.items():
        b = block_of((x, y, sw["ports"]["C"]))
        circuit = circuit_name.get(block.find((x, y, sw["ports"]["C"])), "")
        if b is not None and circuit.startswith("OS") and b.find("OCCUPIEDSPEC") is not None:
            sw["given"]["TC"] = circuit
        rel = {}
        for port, edge in sw["ports"].items():
            me = f"{ix}:{sw['name']}.{port}"
            rel[port] = reaches((x, y, edge), me)
            if any(p.startswith(f"{ix}:{sw['name']}.") for p in rel[port]):
                notes.append(f"switch {sw['name']}: two of its own legs meet with nothing between them")
        if sw["name"] in appliances:
            notes.append(f"name {sw['name']} is used by a switch and a track circuit")
        appliances[sw["name"]] = {"given": sw["given"], "relations": rel}
    for name, a in appliances.items():
        if "_pins" in a:
            node, pin = a.pop("_pins")["TC"]
            a["relations"] = {"TC": reaches(node, pin)}

    track = {
        "joints": [{"id": jid, "given": given,
                    "relations": {"A": reaches(a, f"{jid}.A"), "B": reaches(b, f"{jid}.B")}}
                   for jid, given, a, b in joint_rows],
        "ends": [{"id": eid, "given": {"Kind": "BUMPER"}, "relations": {"EoT": reaches(node, f"{eid}.EoT")}}
                 for eid, node in end_rows],
        "policies": [{"id": pid, "given": {"Kind": "GCOR_RULE_10"}, "relations": {"track": reaches(node, pin)}}
                     for pid, node, pin in policies],
    }

    def point(x, y, edge):
        return f"{x + MIDPOINT[edge][0]},{y + MIDPOINT[edge][1]}"

    geometry = {"track": [{"points": f"{point(x, y, a)} {point(x, y, b)}"} for (x, y), a, b in sorted(runs)]}
    interlocking = {"given": {"Kind": "INTERLOCKING"}, "appliances": appliances, "track": track, "geometry": geometry}
    if control_point:
        interlocking["houses"] = {control_point: {"given": {"Kind": "CONTROL_POINT"}}}
    counts = {"switches": len(switches), "track circuits": len(appliances) - len(switches), "joints": len(joint_rows),
              "ends": len(end_rows), "rule signs": len(policies), "runs": len(runs)}
    return interlocking, notes, counts


def document(cells, user, name, control_point=None):
    """The whole file: (model, what was invented or not stated, counts)."""
    interlocking, notes, counts = build(cells, user, name, control_point)
    model = {
        "schema": SCHEMA,
        "layout": {"name": name, "given": {"Kind": "RAILROAD"}},
        "interlockings": {name: interlocking},
        "provenance": {"sourceType": "CATS", "writer": {"name": "tools/cats_import.py", "version": "slice 1: track"}},
    }
    return model, notes, counts


def main():
    ap = argparse.ArgumentParser(description="Write the track of a CATS layout as a Layout Data Model File.")
    ap.add_argument("cats")
    ap.add_argument("jmri")
    ap.add_argument("--name", required=True, help="the layout's name, also the name of its one interlocking")
    ap.add_argument("--control-point", help="the one house of the interlocking; it owns every appliance that names no other")
    ap.add_argument("-o", "--output", required=True)
    args = ap.parse_args()
    cells, user = read(args.cats, args.jmri)
    model, notes, counts = document(cells, user, args.name, args.control_point)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(model, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    print(f"wrote {args.output}: " + ", ".join(f"{v} {k}" for k, v in counts.items()), file=sys.stderr)
    print(f"Invented or not stated ({len(notes)}):", file=sys.stderr)
    for n in notes:
        print("  " + n, file=sys.stderr)


if __name__ == "__main__":
    main()
