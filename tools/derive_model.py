#!/usr/bin/env python3
"""The deriver of the Functional Data Model: a layout file's derived part from its stated part.

It reads a layout file in the form of docs/FileForm.md and writes the file again with its
derived part (File Form 6.4): the blocks with what each is made up of, the automatic signals,
the signaled track between home signals, the routes of each controlled mast, the positions of
each ladder, the code line bindings and the findings.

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
