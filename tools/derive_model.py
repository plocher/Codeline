#!/usr/bin/env python3
"""The deriver of the Functional Data Model: a layout file's derived part from its stated part.

It reads a layout file in the form of docs/FileForm.md and writes the file again with its
derived part (File Form 6.4): the blocks with what each is made up of, the automatic signals,
the signaled track between home signals, the routes of each controlled mast, the positions of
each ladder, the code line bindings and the findings. Among the findings are those of levels 0 and
1 (check_givens): each value of the preferences, the lines, a place's `control point` and `track`,
and a switch's speeds that the File Form rules out.

A piece of track has no record (File Form 3.7): two ends that name each other are one. A block
names the spots that it covers, and track that no block covers is dark.

Each rule is the documents' rule. Where a rule is missing or can be read two ways, took()
records what was taken, and the list goes to stderr: each entry is a gap in the documents.

    uv run python tools/derive_model.py FILE            # the file with its derived part, to stdout
    uv run python tools/derive_model.py FILE -o OUT     # to OUT, which may be FILE itself

SPCoast in this form is tools/spcoast.design.json. Derive it again in place with every change
to this program or to its stated part, and commit both: scenarios/model_derived_part.py fails
while the file's derived part is not what this program gives.

Not built: the line form and the order of File Form 6.1 (the output is indented JSON), and the
rest of the table of File Form 6.4 (main tracks, segments, track class, gangs, limits).
"""

import hashlib
import json
import re
import sys
from pathlib import Path

DESIGN = json.loads(Path(sys.argv[1]).read_text())
DESIGN.pop("derived", None)
PLACES = DESIGN["places"]

_took = []


def took(fact):
    if fact not in _took:
        _took.append(fact)


FINDINGS = {None: []}
NO_ROUTE = {}


def finding(place, text):
    FINDINGS.setdefault(place, [])
    if text not in FINDINGS[place]:
        FINDINGS[place].append(text)


# --------------------------------------------------------------- the track
# A port is (place, kind, name, end). A piece of track has no name: it is the net of the two ends
# that name each other.

ENDS = {"switch": ("common", "normal", "reverse"), "derail": ("common", "reverse"),
        "irj": ("left", "right"), "bumper": ("track",), "edge": ("track",)}

parent = {}


def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(a, b):
    parent[find(a)] = find(b)


def target(place, port, value):
    """The end that a stated end names."""
    at = value.get("at", place)
    kind = next((k for k in ENDS if k in value), None)
    if kind is None or value[kind] not in PLACES.get(at, {}).get(kind, {}):
        finding(place, f"{port[1]} {port[2]}: its {port[3]} end names {json.dumps(value)}, which this file does not hold")
        return None
    return (at, kind, value[kind], value.get("end", "track"))


def spot_ports(place, spot):
    """The ends that a spot stands for: the one it names, or every end of the thing."""
    at = spot.get("at", place)
    if "block" in spot:     # every end in the block
        return sorted(n for rg, bs in BLOCKS.items() if (at, spot["block"]) in bs for n in MEMBERS[rg])
    kind = next((k for k in ENDS if k in spot), None)
    if kind is None or spot[kind] not in PLACES.get(at, {}).get(kind, {}):
        return []
    return [(at, kind, spot[kind], e) for e in ([spot["end"]] if "end" in spot else ENDS[kind])]


STATED = {}
PORTS = []
for place, rec in PLACES.items():
    for kind, ends in ENDS.items():
        for name, r in rec.get(kind, {}).items():
            for end in ends:
                port = (place, kind, name, end)
                PORTS.append(port)
                find(port)
                if end not in r:
                    if kind == "irj":
                        finding(place, f"irj {name}: nothing on its {end}")
                    continue
                t = target(place, port, r[end])
                if t is None:
                    continue
                STATED[port] = t
                union(port, t)
for port, t in STATED.items():
    if STATED.get(t, port) != port:
        finding(port[0], f"{port[1]} {port[2]}: its {port[3]} end names {t[1]} {t[2]} ({t[3]}), "
                         f"and that end names another")

NET = {}        # net -> its ports and tracks
for node in list(parent):
    NET.setdefault(find(node), []).append(node)


def others(port):
    """The ports on the same net as this one."""
    return [n for n in NET[find(port)] if n != port]


# A region is the track that one train occupies as one: nets joined through switches and derails,
# and cut by the insulated joints.
rparent = {}


def rfind(x):
    rparent.setdefault(x, x)
    while rparent[x] != x:
        rparent[x] = rparent[rparent[x]]
        x = rparent[x]
    return x


for place, rec in PLACES.items():
    for kind in ("switch", "derail"):
        for name in rec.get(kind, {}):
            ends = [find((place, kind, name, e)) for e in ENDS[kind]]
            for e in ends[1:]:
                rparent[rfind(e)] = rfind(ends[0])


def region(port):
    return rfind(find(port))


MEMBERS = {}    # region -> everything in it
for net, nodes in NET.items():
    MEMBERS.setdefault(rfind(net), []).extend(nodes)

BLOCKS = {}     # region -> [(place, block)]
for place, rec in PLACES.items():
    for bname, b in rec.get("block", {}).items():
        regs = {region(spot_ports(place, s)[0]) for s in b.get("sections", []) if spot_ports(place, s)}
        if not regs:
            finding(place, f"block {bname}: no spot states where it is")
            continue
        for rg in regs:
            BLOCKS.setdefault(rg, []).append((place, bname))


def block_of(rg, place):
    """The block of a region, for a reader at `place`. Two places may each state a block of one region."""
    bs = BLOCKS.get(rg, [])
    return next((b for b in bs if b[0] == place), bs[0] if bs else None)


def ref(here, at, word, name):
    return name if at == here else {"at": at, word: name}


# ----------------------------------------------------------------- blocks

def derive_blocks(out):
    for rg, nodes in MEMBERS.items():
        things = sorted({(n[0], n[1], n[2]) for n in nodes if n[1] in ("switch", "derail")})
        bs = BLOCKS.get(rg, [])
        if not bs:
            continue                # track that no block covers is dark
        if len(bs) > 1:
            took("Two blocks of one piece of track with no insulated joint between them (1T1 of Corporal and "
                 "1T1 of Sargent, on the beet loader tracks). Each block was given the track of its own place.")
            names = ", ".join(f"{p}:{b}" for p, b in bs)
            for p, b in bs:
                finding(p, f"block {b}: no insulated joint between it and the others on the same track ({names})")
        for place, bname in bs:
            mine = [t for t in things if len(bs) == 1 or t[0] == place]
            covers = [({} if p == place else {"at": p}) | {k: n} for p, k, n in mine]
            out[place].setdefault("block", {})[bname] = {"sections": [{"track circuit": bname, "covers": covers}]}
    for place, rec in PLACES.items():       # a detector at a joint is a second detector of the block on each side
        for jname, j in rec.get("irj", {}).items():
            for det in j.get("track circuits", []):
                for side in ENDS["irj"]:
                    b = block_of(region((place, "irj", jname, side)), place)
                    if b:
                        d = out[b[0]]["block"][b[1]].setdefault("detectors", [])
                        d.append(ref(b[0], place, "track circuit", det))


# ------------------------------------------------------- walking the track

def masts_at(place, jname):
    return {m: PLACES[place]["mast"][m] for m in PLACES[place]["irj"][jname].get("masts", [])}


def other_side(port):
    return (port[0], "irj", port[2], "right" if port[3] == "left" else "left")


def joints_of(rg):
    return [n for n in MEMBERS.get(rg, []) if n[1] == "irj"]


def mast_joints():
    for place, rec in PLACES.items():
        for jname, j in rec.get("irj", {}).items():
            for mname in j.get("masts", []):
                m = rec["mast"][mname]
                yield place, jname, mname, m, (place, "irj", jname, m["direction"])


def derive_automatic(out):
    for place, jname, mname, m, ahead in mast_joints():
        if m["kind"] != "PERMISSIVE":
            continue
        rear = block_of(region(other_side(ahead)), place)
        r = {"protects": []}
        if rear:
            r["approach"] = ref(place, rear[0], "block", rear[1])
        port = ahead
        while True:
            rg = region(port)
            b = block_of(rg, port[0])
            if b is None:
                finding(place, f"mast {mname}: the track that it protects is in no block")
                break
            r["protects"].append(ref(place, b[0], "block", b[1]))
            exits = [j for j in joints_of(rg) if j != port]
            if len(exits) != 1:
                if len(exits) > 1:
                    took("An automatic signal whose block has a switch in it, and so more than one way out. "
                         "Its `next` was left out.")
                break
            nxt = [n for n, mm in masts_at(exits[0][0], exits[0][2]).items() if mm["direction"] == m["direction"]]
            if nxt:
                r["next"] = ({} if exits[0][0] == place else {"at": exits[0][0]}) | {"mast": nxt[0]}
                break
            port = other_side(exits[0])
        out[place].setdefault("automatic", {})[mname] = r


def where(place):
    """(subdivision, line, milepost) of a place: its `location`, or the station of its name (File Form 3.6)."""
    loc = PLACES[place].get("location")
    for sub in DESIGN["layout"].get("subdivision", {}).values():
        for lname, line in sub.get("line", {}).items():
            stations = {s["name"]: s.get("milepost") for s in line.get("stations", [])}
            if loc and loc.get("line") == lname:
                return sub, line, loc.get("milepost", stations.get(loc.get("station")))
            if not loc and place in stations:
                return sub, line, stations[place]
    return None, None, None


def derive_between(lines):
    seen = set()
    lname = next((ln for sub in DESIGN["layout"].get("subdivision", {}).values() for ln in sub.get("line", {})), None)
    if len([ln for sub in DESIGN["layout"].get("subdivision", {}).values() for ln in sub.get("line", {})]) > 1:
        took("Which line a stretch between two home signals belongs to, where the layout has several lines.")
    for place, jname, mname, m, ahead in mast_joints():
        if m["kind"] != "CONTROLLED":
            continue
        port, blocks, far = other_side(ahead), [], None
        while True:
            rg = region(port)
            b = block_of(rg, port[0])
            exits = [j for j in joints_of(rg) if j != port]
            if b is None or len(exits) != 1 or any(n[1] in ("switch", "derail", "bumper", "edge") for n in MEMBERS[rg]):
                break
            blocks.append(b)
            ms = {n: mm for n, mm in masts_at(exits[0][0], exits[0][2]).items() if mm["kind"] == "CONTROLLED"}
            if ms:
                # the home signal that faces the stretch governs the way this walk goes
                facing = [n for n, mm in ms.items() if exits[0][3] != mm["direction"]]
                if not facing:
                    took("A stretch that ends at a joint whose controlled mast faces away from it. "
                         "No stretch was written.")
                    break
                far = (exits[0][0], facing[0])
                break
            port = other_side(exits[0])
        if far is None or not blocks:
            continue
        key = frozenset(blocks)
        if key in seen:
            continue
        seen.add(key)
        ends = [(place, mname), far]

        def rank(e):         # along the line, by the milepost of the place
            mp = where(e[0])[2]
            return mp if mp is not None else float("inf")
        if rank(ends[0]) > rank(ends[1]) or (rank(ends[0]) == rank(ends[1]) and m["direction"] == "right"):
            ends, blocks = ends[::-1], blocks[::-1]
        lines.setdefault(lname, {}).setdefault("between", {})[blocks[0][1]] = {
            "ends": [{"at": p, "mast": n} for p, n in ends],
            "blocks": [{"at": p, "block": n} for p, n in blocks]}


# ------------------------------------------------------------------ routes

TRAFFIC = {}    # region -> its current of traffic
for place, rec in PLACES.items():
    for t in rec.get("track", []):
        for port in spot_ports(place, t["on"])[:1] if "direction" in t else []:
            TRAFFIC[region(port)] = t["direction"]


def leader(place, kind, name):
    """A gang is written as its leader (File Form 6.4): the switch that it follows, or XXX for XXX[A-Z]."""
    r = PLACES[place][kind][name]
    if "follows" in r:
        return r["follows"]
    m = re.fullmatch(r"(.*\d)[A-Z]", name)
    if m and m.group(1) in PLACES[place].get("switch", {}):
        return m.group(1)
    return name


def signals_into(rg):
    """The signals with a mast whose insulated joint leads into this track (Object:ROUTE): the mast
    stands at a joint of it and faces it."""
    return sorted({mm["signal"] for j in joints_of(rg) for mm in masts_at(j[0], j[2]).values()
                   if "signal" in mm and mm["direction"] == j[3]})


def derive_routes(out):
    for place, jname, mname, m, ahead in mast_joints():
        if m["kind"] != "CONTROLLED":
            continue
        rear = block_of(region(other_side(ahead)), place)
        routes = []

        def walk(port, switches, blocks, seen):
            """`port` is where the route stands, having just come onto its net."""
            rg = region(port)
            b = block_of(rg, port[0])
            if b is None:
                finding(place, f"mast {mname}: a route of it runs over track that is in no block")
            elif not blocks or blocks[-1][0] != b:
                sigs, last = signals_into(rg), blocks[-1][1] if blocks else m.get("signal")
                if not blocks or last in sigs:
                    sig = last                  # the mast's own signal, or the section runs on
                elif not sigs:
                    took("The section of a block of a route that no mast leads into: the section before it.")
                    sig = last
                else:
                    if len(sigs) > 1:
                        took("The section of a block of a route that masts of several signals lead into: "
                             "the first signal by name.")
                    sig = sigs[0]
                blocks = blocks + [(b, sig)]
            nxt = others(port)
            if len(nxt) != 1:
                if len(nxt) > 1:
                    finding(place, f"mast {mname}: a route of it meets {len(nxt) + 1} ends joined as one")
                return
            q = nxt[0]
            if q in seen:
                return
            seen = seen | {q}
            if q[1] == "bumper":
                finding(place, f"mast {mname}: a way from it ends at bumper {q[2]} and at no signal; no route")
            elif q[1] == "edge":
                finding(place, f"mast {mname}: a way from it leaves the layout at edge {q[2]} and at no signal; "
                               f"no route")
            elif q[1] == "irj":
                if masts_at(q[0], q[2]):        # the next signal, or the limit of the interlocking
                    way = "right" if q[3] == "left" else "left"
                    rg2 = region(other_side(q))
                    b2 = block_of(rg2, place)
                    beyond = [b2[1] if b2 else None] if TRAFFIC.get(rg2, way) != way else []
                    # A way that leaves against a track's current of traffic is a route (the owner): the
                    # dispatcher has more to do before he authorizes it. The route says which track.
                    routes.append((switches, blocks, beyond))
                elif len(NET[find(other_side(q))]) == 1:
                    finding(place, f"mast {mname}: a way from it leaves the file at irj {q[2]} and at no signal; "
                                   f"no route")
                else:
                    walk(other_side(q), switches, blocks, seen)
            else:
                lead = leader(q[0], q[1], q[2])
                if q[3] == "common":
                    ways = [("normal", "NORMAL"), ("reverse", "REVERSE")] if q[1] == "switch" \
                        else [("reverse", "REVERSE")]
                else:
                    ways = [("common", q[3].upper())]
                if q[1] == "derail" and lead == q[2]:
                    took("The position of a derail that follows no switch, for a route over it. REVERSE was "
                         "written, since a derail's two ends are `common` and `reverse`.")
                for end, position in ways:
                    if switches.get(lead, position) != position:
                        continue                # a gang cannot be at both positions
                    if q[3] == "common" and end == "reverse" \
                            and PLACES[q[0]][q[1]][q[2]].get("switch.authorization") == "LOCKED":
                        continue                # locked only at normal: this way can never hold (File Form 6.4)
                    walk((q[0], q[1], q[2], end), {**switches, lead: position}, blocks, seen)

        took("A way from a controlled mast is a route only where it ends at a joint with a mast. One that ends "
             "at a bumper is no route.")

        walk(ahead, {}, [], {ahead})
        written = []
        for switches, blocks, against in routes:
            sections = []
            for b, sig in blocks:
                if not sections or sections[-1].get("signal") != sig:
                    sections.append(({"signal": sig} if sig else {}) | {"switches": {}, "blocks": []})
                sections[-1]["blocks"].append(ref(place, b[0], "block", b[1]))
            took("Which signal of a route a switch is written under: the first of the route's signals whose "
                 "blocks cover that switch or one of its gang.")
            for lead, position in switches.items():
                home = next((s for s in sections for bb in s["blocks"]
                             if covers_gang(place, bb, lead)), sections[0] if sections else None)
                if home is not None:
                    home["switches"][lead] = position
            r = {"sections": sections}
            if against:
                took("A route that leaves onto a track against its current of traffic. The route was written "
                     "with `against`, the block of that track; the file form has no such field.")
                r["against"] = against[0]
            if rear:
                r["approach"] = ref(place, rear[0], "block", rear[1])
            written.append(r)
        if written:
            out[place].setdefault("route", {})[mname] = written


def covers_gang(place, bref, lead):
    at, bname = (place, bref) if isinstance(bref, str) else (bref["at"], bref["block"])
    for rg, bs in BLOCKS.items():
        if (at, bname) in bs:
            return any(n[1] in ("switch", "derail") and n[0] == at and leader(n[0], n[1], n[2]) == lead
                       for n in MEMBERS[rg])
    return False


# ---------------------------------------------------------------- bindings

def derive_bindings():
    offices = list(DESIGN.get("offices", {}))
    runs = {}
    for pname, p in DESIGN.get("processors", {}).items():
        for r in p.get("runs", []):
            for k, v in r.items():
                runs[(k, v)] = pname
    out = {}
    took("The office of a field unit, for its code line: the only office of the file. Assignments were not read.")
    for fu in DESIGN.get("field units", {}):
        if ("field unit", fu) not in runs:
            finding(None, f"field unit {fu}: runs on no processor")
            continue
        for o in offices[:1]:
            op = runs.get(("office", o))
            for tname, t in DESIGN["processors"].get(op, {}).get("transports", {}).items():
                for enc in t.get("encodings", {}):
                    out[fu] = {"code lines": {o: {"processor": op, "transport": tname, "encoding": enc}}}
    return out


# ----------------------------------------------------------------- ladders

def onward(port):
    """From a port, the ports that the track leads on to: across the port's own joint, the other
    side's net. For a switch end, the ports on its net."""
    return [n for n in NET[find(port)] if n != port]


def tracks_on(port):
    """The name of the plain track that a port is on: its block's. Dark track has none."""
    if any(n[1] in ("switch", "derail") for n in NET[find(port)]):
        return []
    b = block_of(region(port), port[0])
    return [b[1]] if b else []


def dispatchers_points(port):
    return (port[1] == "switch" and port[3] == "common"
            and PLACES[port[0]]["switch"][port[2]].get("switch.authorization") == "DISPATCHER")


def plain_track(port):
    """From a port that the walk arrives at, along plain track: (the tracks passed, the port that ends it).
    The end is a switch end, a bumper, or None where the track parts or stops."""
    tracks = []
    while True:
        tracks += [t for t in tracks_on(port) if t not in tracks]
        nxt = onward(port)
        if len(nxt) != 1:
            return tracks, None
        if nxt[0][1] != "irj":
            return tracks, nxt[0]
        port = other_side(nxt[0])
        if port[1] != "irj":
            return tracks, port


def ladder_legs(port, path, legs):
    """Every dispatcher's switch that is met at its points, both legs, left leg first by its hand."""
    place, _, name, _ = port
    sw = PLACES[place]["switch"][name]
    hand = sw.get("switch.hand")
    if hand not in ("LH", "RH"):
        finding(place, f"switch {name}: it is on a ladder and states no hand, so its legs are taken normal first")
    order = (("reverse", "REVERSE"), ("normal", "NORMAL")) if hand == "LH" else \
        (("normal", "NORMAL"), ("reverse", "REVERSE"))
    for end, position in order:
        here = {**path, name: position}
        tracks, stop = plain_track((place, "switch", name, end))
        if stop and dispatchers_points(stop):
            ladder_legs(stop, here, legs)
        else:
            legs.append({"track": tracks[0] if tracks else None, "tracks": tracks, "switches": here})


def derive_ladders(out):
    """Object:SELECTOR: the positions of a selector follow from its ladder (File Form 3.27, 6.4)."""
    for place, rec in PLACES.items():
        ladders, behind, on = {}, {}, {}
        for name, lad in rec.get("ladder", {}).items():
            starts = spot_ports(place, lad["start"])
            if not starts:
                finding(place, f"ladder {name}: its start {json.dumps(lad['start'])} is nothing of this file")
                continue
            first = None
            for port in sorted({n for st in starts for n in NET[find(st)]}):
                tracks, stop = plain_track(other_side(port)) if port[1] == "irj" else ([], port)
                if stop and dispatchers_points(stop):
                    if first is not None and first != stop:
                        finding(place, f"ladder {name}: from its start the track meets the points of "
                                       f"{first[2]} and of {stop[2]}")
                    first = stop
                elif stop and stop[1] == "switch":
                    behind[name] = (stop[2], stop[3])
            if first is None:
                finding(place, f"ladder {name}: from its start the track meets no dispatcher's switch at its points")
                continue
            legs = []
            ladder_legs(first, {}, legs)
            if len(legs[-1]["switches"]) < len(legs[0]["switches"]):   # begin beside the start
                legs.reverse()
            ladders[name] = legs
            for sw in {s for leg in legs for s in leg["switches"]}:
                on.setdefault(sw, []).append(name)
        for sw, names in sorted(on.items()):
            if len(names) > 1:
                finding(place, f"switch {sw}: it is on the ladders {' and '.join(sorted(names))}")
        # Two ladders that reach the same tracks from opposite ends give a track one number.
        names = sorted(ladders)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                reach = {leg["track"]: set(leg["tracks"]) for leg in ladders[b]}
                pair = {}
                for n, leg in enumerate(ladders[a]):
                    far = [t for t, along in reach.items() if along & set(leg["tracks"])]
                    if len(far) == 1:
                        pair[n] = far[0]
                if len(pair) != len(ladders[a]) or len(set(pair.values())) != len(ladders[b]):
                    continue
                sa, sb = behind.get(a), behind.get(b)
                parted = sa and sb and sa[0] == sb[0] and {sa[1], sb[1]} == {"normal", "reverse"}
                if parted and sb[1] == "normal":       # the ladder on the normal leg leads
                    order = {t: n for n, t in enumerate(leg["track"] for leg in ladders[b])}
                    ladders[a].sort(key=lambda leg, o=order, pr={l2["track"]: pair[n] for n, l2 in
                                                                 enumerate(ladders[a])}: o[pr[leg["track"]]])
                else:
                    if not parted:
                        took("Which of two ladders that face each other leads, where they do not part at one "
                             "switch; the first by name was taken.")
                    order = {pair[n]: n for n in pair}
                    ladders[b].sort(key=lambda leg, o=order: o[leg["track"]])
        for name, legs in ladders.items():
            out[place].setdefault("ladder", {})[name] = {"positions": {
                str(n): ({"block": leg["track"]} if leg["track"] else {}) | {"switches": leg["switches"]}
                for n, leg in enumerate(legs, 1)}}


def derive_train_orders():
    """File Form 5.3: a train order signal at a station whose method of operation is other than TT&TO."""
    for place, rec in PLACES.items():
        sub, line, _ = where(place)
        method = sub.get("method", {}).get("is") if sub else None
        if line and line.get("method"):
            took("The method of operation of a place where the line has `method` bands; the subdivision's was used.")
        for name in rec.get("train order", {}):
            if method != "TT&TO":
                finding(place, f"train order {name}: its station is under {method}, and a train order "
                               f"signal belongs to TT&TO")


# ------------------------------------------------- levels 0 and 1: what is stated of the line
# The words of each closed list (File Form 3.1, 3.4), and the checks of the fields of the layout, the
# subdivisions, the lines, a place's `control point` and `track`, and a switch's speeds.

SPEED_LIMITS = ("stated", "track class", "none")
MAINS = ("MT", "2MT", "Double", "Staging")
METHODS = ("TT&TO", "DTC", "TWC", "CTC", "Current of Traffic", "Yard Limits")
LOCATED = ("switch", "derail", "crossing", "irj", "mast")
SPEEDS = ("switch.speed.normal", "switch.speed.reverse", "switch.freight.normal", "switch.freight.reverse")
INF = float("inf")


def whole(v):
    return isinstance(v, int) and not isinstance(v, bool)


def milepost_of(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_preferences(who, prefs):
    if not isinstance(prefs, dict):
        return
    v = prefs.get("speed limits", "stated")
    if v not in SPEED_LIMITS:
        finding(None, f"{who}: its preference `speed limits` is {json.dumps(v)}, which is not one of "
                      f"{', '.join(json.dumps(w) for w in SPEED_LIMITS)}")


def loc_text(loc):
    if not isinstance(loc, dict):
        return json.dumps(loc)
    if "station" in loc:
        return f"station {loc['station']}"
    kind = next((k for k in LOCATED if k in loc), None)
    if kind:
        return f"{kind} {loc[kind]} of {loc.get('at', '?')}"
    if "milepost" in loc:
        return f"milepost {loc['milepost']}"
    if "end" in loc:
        return f"the {loc['end']} end"
    return json.dumps(loc)


class Line:
    """One line of the layout, for placing its locations in order (File Form 3.2, 4.4)."""

    def __init__(self, name, rec):
        self.name, self.rec = name, rec
        self.stations = [s for s in rec.get("stations", []) if isinstance(s, dict)]
        self.equations = [e for e in rec.get("equations", []) if isinstance(e, dict)]
        names = [s.get("name") for s in self.stations]
        # the count of each station: the equations whose station comes before it in the list
        afters = [names.index(e.get("after")) if e.get("after") in names else None for e in self.equations]
        self.count = {n: sum(1 for a in afters if a is not None and a < i) for i, n in enumerate(names)}
        self.milepost = {s.get("name"): s.get("milepost") for s in self.stations}
        self.places = [p for p in PLACES if where(p)[1] is rec]

    def counts_of(self, mp):
        """The counts of mileposts (between the equations) that hold this milepost."""
        ks = []
        for k in range(len(self.equations) + 1):
            lo = self.equations[k - 1].get("right", -INF) if k > 0 else -INF
            hi = self.equations[k].get("left", INF) if k < len(self.equations) else INF
            if milepost_of(lo) and milepost_of(hi) and lo <= mp <= hi:
                ks.append(k)
        return ks

    def position(self, loc, what):
        """(count, milepost) of a location along the line, for its order; None where it has none."""
        if not isinstance(loc, dict):
            finding(None, f"line {self.name}: {what} is {json.dumps(loc)}, which is no location")
            return None
        if "station" in loc:
            s = loc["station"]
            if s not in self.milepost:
                finding(None, f"line {self.name}: {what} names station {s}, which the line does not list")
                return None
            mp = self.milepost[s]
            return (self.count[s], mp) if milepost_of(mp) else None
        kind = next((k for k in LOCATED if k in loc), None)
        if kind:
            at = loc.get("at")
            if at is None:
                finding(None, f"line {self.name}: {what} names {kind} {loc[kind]} and no `at`")
                return None
            rec = PLACES.get(at, {}).get(kind, {}).get(loc[kind])
            if rec is None:
                finding(None, f"line {self.name}: {what} names {kind} {loc[kind]} of {at}, which this file "
                              f"does not hold")
                return None
            mp = rec.get("milepost")
            if kind == "mast":          # a mast has the milepost of its joint
                mp = next((j.get("milepost") for j in PLACES[at].get("irj", {}).values()
                           if loc[kind] in j.get("masts", [])), None)
            if not milepost_of(mp):
                finding(None, f"line {self.name}: {what} is {kind} {loc[kind]} of {at}, which states no "
                              f"milepost, so its order along the line is unknown")
                return None
            return self.on_count(mp, what)
        if "milepost" in loc:
            if not milepost_of(loc["milepost"]):
                finding(None, f"line {self.name}: {what} has milepost {json.dumps(loc['milepost'])}, "
                              f"which is not a number")
                return None
            return self.on_count(loc["milepost"], what)
        if "end" in loc:
            if loc["end"] not in ("left", "right"):
                finding(None, f"line {self.name}: {what} is the end {json.dumps(loc['end'])}, "
                              f"which is not `left` or `right`")
                return None
            high = loc["end"] == self.rec.get("mileposts rise to", "right")
            return (len(self.equations) + 1, INF) if high else (-1, -INF)
        finding(None, f"line {self.name}: {what} is {json.dumps(loc)}, which is no location")
        return None

    def on_count(self, mp, what):
        ks = self.counts_of(mp)
        if len(ks) == 1:
            return (ks[0], mp)
        side = "neither side" if not ks else "both sides"
        finding(None, f"line {self.name}: {what} is at milepost {mp}, which falls on {side} of an equation")
        return None


def check_band(ln, listname, band, mains):
    """One band of `mains`, `method` or `speed` (File Form 3.4). Its (from, to) positions, or None."""
    if not isinstance(band, dict):
        finding(None, f"line {ln.name}: an entry of `{listname}` is {json.dumps(band)}, which is no band")
        return None
    what = " ".join([f"{listname} band"] + [f"{end} {loc_text(band[end])}" for end in ("from", "to") if end in band])
    pos = []
    for end in ("from", "to"):
        if end not in band:
            finding(None, f"line {ln.name}: {what}: it has no `{end}`")
            pos.append(None)
        else:
            pos.append(ln.position(band[end], f"the `{end}` of a {listname} band"))
    if None not in pos and pos[0] > pos[1]:
        finding(None, f"line {ln.name}: {what}: its `from` is past its `to`")
    if "DTC blocks" in band and listname != "method":
        finding(None, f"line {ln.name}: {what} states `DTC blocks`, which belong to `method` alone")
    if listname == "mains":
        if "main" in band:
            finding(None, f"line {ln.name}: {what} states `main`, which a band of `mains` has not")
        if "is" not in band:
            finding(None, f"line {ln.name}: {what} states no `is`")
        elif band["is"] not in MAINS:
            finding(None, f"line {ln.name}: {what} is {json.dumps(band['is'])}, which is not one of "
                          f"{', '.join(json.dumps(w) for w in MAINS)}")
    elif listname == "method":
        if "is" not in band:
            finding(None, f"line {ln.name}: {what} states no `is`")
        elif band["is"] not in METHODS:
            finding(None, f"line {ln.name}: {what} is {json.dumps(band['is'])}, a method that this reader "
                          f"does not know (a warning)")
        if band.get("is") == "DTC" and "DTC blocks" not in band:
            finding(None, f"line {ln.name}: {what} is DTC and lists no `DTC blocks`")
        for blk in band.get("DTC blocks", []) if isinstance(band.get("DTC blocks"), list) else []:
            if not isinstance(blk, dict) or "from" not in blk:
                finding(None, f"line {ln.name}: {what}: DTC block {json.dumps(blk)} has no `from`")
                continue
            ln.position(blk["from"], f"the `from` of DTC block {blk.get('name', '?')}")
            if "to" in blk:
                ln.position(blk["to"], f"the `to` of DTC block {blk.get('name', '?')}")
            if "name" not in blk:
                finding(None, f"line {ln.name}: {what}: a DTC block states no `name`")
    else:
        if "is" in band:
            finding(None, f"line {ln.name}: {what} states `is`, which a speed band has not")
        stated = [k for k in ("passenger", "freight") if k in band]
        if not stated:
            finding(None, f"line {ln.name}: {what} states neither `passenger` nor `freight`")
        for k in stated:
            if not whole(band[k]):
                finding(None, f"line {ln.name}: {what}: its `{k}` is {json.dumps(band[k])}, which is not a "
                              f"whole number of mph")
    if "main" in band and listname != "mains" and band["main"] not in mains:
        finding(None, f"line {ln.name}: {what} is for main {json.dumps(band['main'])}, which no track of the "
                      f"line states")
    return tuple(pos) if None not in pos else None


def check_line(ln):
    rec = ln.rec
    names = [s.get("name") for s in ln.stations]
    for s in rec.get("stations", []):
        if not isinstance(s, dict) or not isinstance(s.get("name"), str):
            finding(None, f"line {ln.name}: station {json.dumps(s)} has no name")
        elif "milepost" in s and not milepost_of(s["milepost"]):
            finding(None, f"line {ln.name}: station {s['name']} has milepost {json.dumps(s['milepost'])}, "
                          f"which is not a number")
        elif "passenger" in s and not isinstance(s["passenger"], bool):
            finding(None, f"line {ln.name}: station {s['name']}: `passenger` is {json.dumps(s['passenger'])}, "
                          f"which is not true or false")
    for e in rec.get("equations", []):
        if not isinstance(e, dict) or e.get("after") not in names:
            finding(None, f"line {ln.name}: equation {json.dumps(e)} is after no station of the line")
        elif not (milepost_of(e.get("left")) and milepost_of(e.get("right"))):
            finding(None, f"line {ln.name}: the equation after {e['after']} lacks a `left` or a `right` milepost")
    # The mileposts rise along the list of stations, except across an equation (File Form 3.3).
    prev = None
    for s in ln.stations:
        mp = s.get("milepost")
        if not milepost_of(mp) or s.get("name") not in ln.count:
            continue
        here = (ln.count[s["name"]], mp)
        if prev and here[0] == prev[1][0] and here[1] < prev[1][1]:
            finding(None, f"line {ln.name}: station {s['name']}, at milepost {mp}, is listed after "
                          f"{prev[0]}, at milepost {prev[1][1]}")
        prev = (s["name"], here)

    has_track = any(p[0] in ln.places for p in PORTS)
    spot = rec.get("main track")
    if spot is None:
        if has_track:
            finding(None, f"line {ln.name}: it has track and states no `main track`")
    elif not isinstance(spot, dict) or "at" not in spot:
        finding(None, f"line {ln.name}: its `main track` {json.dumps(spot)} states no `at`")
    elif not spot_ports(spot["at"], spot):
        finding(None, f"line {ln.name}: its `main track` {json.dumps(spot)} is nothing of this file")

    mains = {t.get("main") for p in ln.places for t in PLACES[p].get("track", []) if isinstance(t, dict)}
    for listname in ("mains", "method", "speed"):
        bands = rec.get(listname, [])
        spans = [(b, check_band(ln, listname, b, mains)) for b in bands]
        if listname != "speed":
            continue
        # Two bands that state the same kind of train for the same main track at one point (File Form 3.4).
        # Bands that meet at a point, one's `to` the other's `from`, share no stretch.
        for i, (a, pa) in enumerate(spans):
            for b, pb in spans[i + 1:]:
                if pa is None or pb is None or not (pa[0] < pb[1] and pb[0] < pa[1]):
                    continue
                if "main" in a and "main" in b and a["main"] != b["main"]:
                    continue
                main = a.get("main", b.get("main"))
                for kind in ("passenger", "freight"):
                    if kind in a and kind in b:
                        finding(None, f"line {ln.name}: speed bands from {loc_text(a['from'])} to "
                                      f"{loc_text(a['to'])} and from {loc_text(b['from'])} to {loc_text(b['to'])} "
                                      f"both state the {kind} limit of "
                                      f"{'main ' + str(main) if main is not None else 'every main track'} "
                                      f"where they overlap")

    for note in rec.get("annotations", []):
        if not isinstance(note, dict):
            finding(None, f"line {ln.name}: annotation {json.dumps(note)} is no annotation")
            continue
        label = f"annotation {note.get('name', json.dumps(note))}"
        for field in ("kind", "name"):
            if field not in note:
                finding(None, f"line {ln.name}: {label} states no `{field}`")
        ends = [f for f in ("from", "to") if f in note]
        if "at" in note and ends:
            finding(None, f"line {ln.name}: {label} states `at` together with `{ends[0]}`")
        elif len(ends) == 1:
            finding(None, f"line {ln.name}: {label} states `{ends[0]}` without the other end")
        elif "at" not in note and not ends:
            finding(None, f"line {ln.name}: {label} states neither `at` nor `from` and `to`")
        for f in ("at", "from", "to"):
            if f in note:
                ln.position(note[f], f"the `{f}` of {label}")


def check_givens():
    """Levels 0 and 1 (File Form 3.1 to 3.8): the preferences, the subdivisions' methods, each line's
    stations, main track, bands and annotations, and what a place states of them."""
    layout = DESIGN.get("layout", {})
    check_preferences("layout", layout.get("preferences"))
    lines = {}
    for sname, sub in layout.get("subdivision", {}).items():
        check_preferences(f"subdivision {sname}", sub.get("preferences"))
        method = sub.get("method")
        if not isinstance(method, dict) or "is" not in method:
            finding(None, f"subdivision {sname}: it states no `method`")
        elif method["is"] not in METHODS:
            finding(None, f"subdivision {sname}: its method is {json.dumps(method['is'])}, a method that this "
                          f"reader does not know (a warning)")
        for lname, rec in sub.get("line", {}).items():
            lines[id(rec)] = Line(lname, rec)
            check_line(lines[id(rec)])
    for place, rec in PLACES.items():
        if "control point" in rec and not isinstance(rec["control point"], bool):
            finding(place, f"control point: it is {json.dumps(rec['control point'])}, which is not true or false")
        _, line, _ = where(place)
        ln = lines.get(id(line))
        for t in rec.get("track", []):
            if not isinstance(t, dict):
                continue
            on = json.dumps(t.get("on"))
            if "station" in t:
                if ln is None:
                    finding(place, f"track at {on}: it states station {t['station']}, and the place is on no line")
                elif t["station"] not in ln.milepost:
                    finding(place, f"track at {on}: it states station {t['station']}, which line {ln.name} "
                                   f"does not list")
            if "platform" in t:
                if "station" not in t:
                    finding(place, f"track at {on}: it states a platform and no station")
                if not whole(t["platform"]):
                    finding(place, f"track at {on}: its platform is {json.dumps(t['platform'])}, which is not "
                                   f"a whole number of scale feet")
        for kind in ("switch", "derail"):
            for name, sw in rec.get(kind, {}).items():
                for field in SPEEDS:
                    if field in sw and not whole(sw[field]):
                        finding(place, f"{kind} {name}: its `{field}` is {json.dumps(sw[field])}, which is not a "
                                       f"whole number of mph")


def fingerprint():
    text = json.dumps(DESIGN, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(text.encode()).hexdigest()[:16]


def derive():
    places = {p: {} for p in PLACES}
    lines = {}
    derive_blocks(places)
    derive_between(lines)
    derive_routes(places)
    derive_automatic(places)
    bindings = derive_bindings()
    check_givens()
    derive_train_orders()
    derive_ladders(places)
    for place, rec in places.items():
        ordered = {k: dict(sorted(rec[k].items())) for k in ("route", "automatic", "block") if k in rec}
        if "ladder" in rec:
            ordered["ladder"] = rec["ladder"]
        if FINDINGS.get(place):
            ordered["findings"] = FINDINGS[place]
        places[place] = ordered
    d = {"of": fingerprint(), "lines": lines, "places": {p: r for p, r in places.items() if r}}
    if bindings:
        d["field units"] = bindings
    if FINDINGS[None]:
        d["findings"] = FINDINGS[None]
    return d


if __name__ == "__main__":
    derived = derive()
    text = json.dumps({**DESIGN, "derived": derived}, indent=1, ensure_ascii=False) + "\n"
    if "-o" in sys.argv:
        Path(sys.argv[sys.argv.index("-o") + 1]).write_text(text)
    else:
        sys.stdout.write(text)
    print("\nWhat the deriver could not take from the documents' rules:", file=sys.stderr)
    for fact in _took:
        print(f"  - {fact}", file=sys.stderr)
