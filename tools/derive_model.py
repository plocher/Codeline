#!/usr/bin/env python3
"""The deriver of the Functional Data Model: a layout file's derived part from its stated part.

It reads a layout file in the form of docs/FileForm.md and writes the file again with its
derived part (File Form 6.4): the blocks with what each is made up of, the automatic signals,
the signaled track between home signals, the routes of each controlled mast, the positions of
each ladder, the code line bindings and the findings.

It sorts each problem as File Form 5 does. A file with an error of form (5.2) is refused: each
error is printed to stderr with its path in the file, nothing is written, and the exit status is 1.
A warning (5.4) is printed to stderr, and the deriver goes on. A finding (5.3) is written into the
derived part. The checks of levels 0 and 1 (check_givens) cover the preferences, the lines, a
place's `control point` and `track`, and a switch's speeds and `beyond`; check_main_track follows
each line's main track through the switches (Data Model 3.3); check_shape and connection_form cover
the form of the places, their spots and their connections (4.1, 4.2). A file of a newer version
than 0.1 is derived with a warning, and the deriver does not save over it (6.3).

A piece of track has no record (File Form 3.7): two ends that name each other are one. A block
names the spots that it covers, and track that no block covers is dark.

Each rule is the documents' rule. Where a rule is missing or can be read two ways, took()
records what was taken, and the list goes to stderr: each entry is a gap in the documents.

    uv run python tools/derive_model.py FILE            # the file with its derived part, to stdout
    uv run python tools/derive_model.py FILE -o OUT     # to OUT, which may be FILE itself

SPCoast in this form is tools/spcoast.design.json. Derive it again in place with every change
to this program or to its stated part, and commit both: scenarios/model_derived_part.py fails
while the file's derived part is not what this program gives.

Not built: the line form and the order of File Form 6.1 (the output is indented JSON), the
rest of the table of File Form 6.4 (which track is main track, which check_main_track follows for its
findings and does not write; segments, track class, gangs, limits), the line
number of a problem (File Form 5.1; a problem names its path, and only text that is not JSON its
line), the track through a crossing (a connection to one is a finding, and main track is not followed
past it), and the check of every field of every record against its table (an unknown field or kind,
File Form 5.2): the deriver checks the fields that it reads, and names an unknown field of a band and
the field `speed` of a line alone.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

SOURCE = Path(sys.argv[1])
OWN_VERSION = (0, 1)        # the edition of the File Form that this program reads and writes (File Form 6.3)

# ---------------------------------------------------------------- problems
# File Form 5: an error of form (5.2) refuses the file, and nothing is written. A warning (5.4) is printed,
# and the deriver goes on. A finding (5.3) is written into the derived part. Each error and warning names
# its path in the file.

ERRORS, WARNINGS = [], []


def error(path, text):
    if (tuple(path), text) not in ERRORS:
        ERRORS.append((tuple(path), text))


def warning(path, text):
    if (tuple(path), text) not in WARNINGS:
        WARNINGS.append((tuple(path), text))


def report(word, items):
    for path, text in items:
        where_ = ", ".join(str(p) for p in path) if path else "the file"
        print(f"{SOURCE}: {word}: {where_}: {text}", file=sys.stderr)


def refuse():
    """File Form 5.1, 5.2: after an error of form the file is refused, and no derived part is written."""
    report("warning", WARNINGS)
    report("error of form", ERRORS)
    print(f"{SOURCE}: refused, with {len(ERRORS)} error{'s' if len(ERRORS) > 1 else ''} of form; "
          f"nothing was written", file=sys.stderr)
    sys.exit(1)


class Record(dict):
    """A JSON object, with the keys that its text writes twice (File Form 5.1)."""

    def __init__(self, pairs):
        super().__init__()
        self.twice = []
        for k, v in pairs:
            if k in self and k not in self.twice:
                self.twice.append(k)
            self[k] = v


def written_twice(v, path=()):
    if isinstance(v, Record):
        for k in v.twice:
            error(path + (k,), "the key is written twice in one object")
        for k, x in v.items():
            written_twice(x, path + (k,))
    elif isinstance(v, list):
        for i, x in enumerate(v):
            written_twice(x, path + (i,))


def load():
    """Pass 1 (File Form 5.1): text that is not JSON, or a whole that is not an object, ends it."""
    try:
        d = json.loads(SOURCE.read_text(), object_pairs_hook=Record)
    except json.JSONDecodeError as e:
        error((), f"line {e.lineno}, column {e.colno}: the text is not JSON: {e.msg}")
        refuse()
    if not isinstance(d, dict):
        error((), "the whole is not an object")
        refuse()
    written_twice(d)
    return d


def check_version():
    """File Form 2.1, 6.3: `version` is two whole numbers with a point between them, compared as numbers."""
    v = DESIGN.get("version")
    if v is None:
        error(("version",), "the file states no version")
        return None
    m = re.fullmatch(r"(\d+)\.(\d+)", v) if isinstance(v, str) else None
    if m is None:
        error(("version",), f"{json.dumps(v)} is not a version: two whole numbers with a point between them")
        return None
    n = (int(m[1]), int(m[2]))
    if n > OWN_VERSION:
        warning(("version",), f"the file is of version {v}, which is newer than {'.'.join(map(str, OWN_VERSION))}, "
                              f"the version that this deriver knows")
    return n


DESIGN = load()
DESIGN.pop("derived", None)
VERSION = check_version()

# The kinds whose records the deriver reads, and the forms of a connection and of a spot (File Form 4.1, 4.2).
CONNECTS = {"switch": ("common", "normal", "reverse"), "derail": ("common", "reverse"), "irj": ("left", "right"),
            "crossing": ("left", "right"), "bumper": ("track",), "edge": ("track",)}
SPOT_KINDS = tuple(CONNECTS) + ("block",)
RECORDS = tuple(CONNECTS) + ("block", "mast", "ladder", "train order")


def check_spot(path, spot):
    """A spot (File Form 4.2): an object that writes its kind."""
    if not isinstance(spot, dict):
        error(path, f"{json.dumps(spot)} is no spot")
    elif not any(k in spot for k in SPOT_KINDS):
        error(path, f"{json.dumps(spot)} is no spot: it writes no kind")
    elif "at" in spot and not isinstance(spot["at"], str):
        error(path + ("at",), f"{json.dumps(spot['at'])} is not the name of a place")
    elif any(not isinstance(spot[k], str) for k in SPOT_KINDS if k in spot):
        error(path, f"{json.dumps(spot)} is no spot: the name of its thing is not a string")


def check_shape():
    """Pass 2 (File Form 5.1), what the track is built from: the places, their records, their spots. The
    file is refused here when these do not have their form, for nothing more can be read of it."""
    places = DESIGN.get("places", {})
    if not isinstance(places, dict):
        error(("places",), "it is not an object")
        return
    for p, rec in places.items():
        if not isinstance(rec, dict):
            error(("places", p), "the place is not an object")
            continue
        for kind in RECORDS:
            if kind not in rec:
                continue
            if not isinstance(rec[kind], dict):
                error(("places", p, kind), "it is not an object of records")
                continue
            for name, r in rec[kind].items():
                if not isinstance(r, dict):
                    error(("places", p, kind, name), "the record is not an object")
        if not isinstance(rec.get("track", []), list):
            error(("places", p, "track"), "it is not a list")
        else:
            for i, t in enumerate(rec.get("track", [])):
                if not isinstance(t, dict):
                    error(("places", p, "track", i), f"{json.dumps(t)} is not an entry of `track`")
                elif "on" not in t:
                    error(("places", p, "track", i), "it states no `on`")
                else:
                    check_spot(("places", p, "track", i, "on"), t["on"])
        for name, b in rec.get("block", {}).items() if isinstance(rec.get("block"), dict) else []:
            sections = b.get("sections", []) if isinstance(b, dict) else []
            if not isinstance(sections, list):
                error(("places", p, "block", name, "sections"), "it is not a list")
                continue
            for i, s in enumerate(sections):
                check_spot(("places", p, "block", name, "sections", i), s)
        for name, lad in rec.get("ladder", {}).items() if isinstance(rec.get("ladder"), dict) else []:
            if isinstance(lad, dict):
                if "start" not in lad:
                    error(("places", p, "ladder", name), "it states no `start`")
                else:
                    check_spot(("places", p, "ladder", name, "start"), lad["start"])


before = len(ERRORS)
check_shape()
if len(ERRORS) > before:
    refuse()
PLACES = DESIGN.get("places", {})
for p_, rec_ in PLACES.items():         # File Form 3.9, 4.2: a derail has two ends
    for name_, r_ in rec_.get("derail", {}).items():
        if "normal" in r_:
            error(("places", p_, "derail", name_, "normal"), "a derail has no `normal` end")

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


def connection_form(place, port, value):
    """File Form 4.1, 4.2: the kind and the end that a connection writes, or None with an error of form."""
    path = ("places", place, port[1], port[2], port[3])
    if not isinstance(value, dict):
        error(path, f"{json.dumps(value)} is no connection")
        return None
    kinds = [k for k in CONNECTS if k in value]
    if len(kinds) != 1:
        error(path, f"{json.dumps(value)} is no connection: it writes {'no kind' if not kinds else 'two kinds'}")
        return None
    kind = kinds[0]
    if not isinstance(value[kind], str) or not isinstance(value.get("at", place), str):
        error(path, f"{json.dumps(value)} is no connection: a name in it is not a string")
        return None
    end = value.get("end")
    if kind in ("bumper", "edge"):
        if port[1] in ("bumper", "edge"):
            error(path, f"a {port[1]} meets {kind} {value[kind]}")
            return None
        if end not in (None, "track"):
            error(path, f"{json.dumps(value)}: a {kind} has no end {json.dumps(end)}")
            return None
        return kind, "track"
    if end is None:
        error(path, f"{json.dumps(value)} names a {kind} without its `end`")
        return None
    if end not in CONNECTS[kind]:
        error(path, f"{json.dumps(value)}: a {kind} has no end {json.dumps(end)}")
        return None
    if kind == "crossing" and value.get("track") not in (1, 2):
        error(path, f"{json.dumps(value)} names a crossing without its `track`, 1 or 2")
        return None
    return kind, end


def target(place, port, value):
    """The end that a stated end names."""
    form = connection_form(place, port, value)
    if form is None:
        return None
    at, kind = value.get("at", place), form[0]
    if kind not in ENDS or value[kind] not in PLACES.get(at, {}).get(kind, {}):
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


def obj(v):
    return v if isinstance(v, dict) else {}


def listed(v):
    return v if isinstance(v, list) else []


def where(place):
    """(subdivision, line, milepost) of a place: its `location`, or the station of its name (File Form 3.6)."""
    loc = PLACES[place].get("location")
    loc = loc if isinstance(loc, dict) else None
    for sub in obj(obj(DESIGN.get("layout")).get("subdivision")).values():
        for lname, line in obj(obj(sub).get("line")).items():
            if not isinstance(line, dict):
                continue
            stations = {s["name"]: s.get("milepost") for s in listed(line.get("stations"))
                        if isinstance(s, dict) and isinstance(s.get("name"), str)}
            if loc and loc.get("line") == lname:
                return sub, line, loc.get("milepost", stations.get(loc.get("station")))
            if not loc and place in stations:
                return sub, line, stations[place]
    return None, None, None


def derive_between(lines):
    seen = set()
    names = [ln for sub in obj(DESIGN.get("layout")).get("subdivision", {}).values() for ln in sub.get("line", {})]
    lname = names[0] if names else None
    if len(names) > 1:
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
        return r["follows"].get("switch") if isinstance(r["follows"], dict) else r["follows"]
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
# The fields of a band of each list (File Form 3.4): the stretch, and what the list states.
SPEED_LISTS = ("passenger speed", "freight speed")
BAND_FIELDS = {"mains": ("from", "to", "is"), "method": ("from", "to", "is", "DTC blocks")}
BAND_FIELDS |= {name: ("from", "to", "limit", "tracks") for name in SPEED_LISTS}
METHODS = ("TT&TO", "DTC", "TWC", "CTC", "Current of Traffic", "Yard Limits")
LOCATED = ("switch", "derail", "crossing", "irj", "mast")
SPEEDS = ("switch.speed.normal", "switch.speed.reverse", "switch.freight.normal", "switch.freight.reverse")
INF = float("inf")


def whole(v):
    return isinstance(v, int) and not isinstance(v, bool)


def milepost_of(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def words(ws):
    return ", ".join(json.dumps(w) for w in ws)


def check_preferences(path, prefs):
    if prefs is None:
        return
    if not isinstance(prefs, dict):
        error(path, f"{json.dumps(prefs)} is not an object")
        return
    v = prefs.get("speed limits", "stated")
    if v not in SPEED_LIMITS:
        error(path + ("speed limits",), f"{json.dumps(v)} is not one of {words(SPEED_LIMITS)}")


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

    def __init__(self, name, rec, path):
        self.name, self.rec, self.path = name, rec, path
        self.methods = []       # the bands of `method` that have a place on the line: ((from, to), the method)
        self.main = set()       # the nets of its main track
        self.stations = [s for s in listed(rec.get("stations")) if isinstance(s, dict) and isinstance(s.get("name"), str)]
        self.equations = [e for e in listed(rec.get("equations")) if isinstance(e, dict)]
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

    def position(self, loc, what, path):
        """(count, milepost) of a location along the line, for its order; None where it has none. A location
        of no form that File Form 4.4 gives is an error of form at `path`; one that it cannot place is a
        finding."""
        if not isinstance(loc, dict):
            error(path, f"{json.dumps(loc)} is no location")
            return None
        kind = next((k for k in LOCATED if k in loc), None)
        if "station" in loc:
            if not isinstance(loc["station"], str):
                error(path + ("station",), f"{json.dumps(loc['station'])} is not the name of a station")
                return None
        elif kind:
            if "at" not in loc:
                error(path, f"{json.dumps(loc)} names {kind} {loc[kind]} and no `at`")
                return None
            if not isinstance(loc["at"], str) or not isinstance(loc[kind], str):
                error(path, f"{json.dumps(loc)}: a name in it is not a string")
                return None
        elif "milepost" in loc:
            if not milepost_of(loc["milepost"]):
                error(path + ("milepost",), f"{json.dumps(loc['milepost'])} is not a milepost")
                return None
        elif "end" in loc:
            if loc["end"] not in ("left", "right"):
                error(path + ("end",), f"{json.dumps(loc['end'])} is not `left` or `right`")
                return None
        else:
            error(path, f"{json.dumps(loc)} is no location")
            return None
        if "station" in loc:
            s = loc["station"]
            if s not in self.milepost:
                finding(None, f"line {self.name}: {what} names station {s}, which the line does not list")
                return None
            mp = self.milepost[s]
            return (self.count[s], mp) if milepost_of(mp) else None
        if kind:
            at = loc["at"]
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
            return self.on_count(loc["milepost"], what)
        high = loc["end"] == self.rec.get("mileposts rise to", "right")
        return (len(self.equations) + 1, INF) if high else (-1, -INF)

    def on_count(self, mp, what):
        ks = self.counts_of(mp)
        if len(ks) == 1:
            return (ks[0], mp)
        side = "neither side" if not ks else "both sides"
        finding(None, f"line {self.name}: {what} is at milepost {mp}, which falls on {side} of an equation")
        return None


def check_band(ln, listname, i, band, mains):
    """One band of a list of BAND_FIELDS (File Form 3.4). Its (from, to) positions, or None. `mains` are the
    IDs of the main tracks that the track of the line states."""
    bp = ln.path + (listname, i)
    if not isinstance(band, dict):
        error(bp, f"{json.dumps(band)} is no band")
        return None
    what = " ".join([f"{listname} band"] + [f"{end} {loc_text(band[end])}" for end in ("from", "to") if end in band])
    pos = []
    for end in ("from", "to"):
        if end not in band:
            error(bp, f"the {what} states no `{end}`")
            pos.append(None)
        else:
            pos.append(ln.position(band[end], f"the `{end}` of a {listname} band", bp + (end,)))
    if None not in pos and pos[0] > pos[1]:
        finding(None, f"line {ln.name}: {what}: its `from` is past its `to`")
    for field in band:
        if field not in BAND_FIELDS[listname]:
            unknown_field(bp + (field,), f"a band of `{listname}` has no field `{field}`")
    if listname == "mains":
        if "is" not in band:
            finding(None, f"line {ln.name}: {what} states no `is`")
        elif band["is"] not in MAINS:
            error(bp + ("is",), f"{json.dumps(band['is'])} is not one of {words(MAINS)}")
    elif listname == "method":
        if "is" not in band:
            finding(None, f"line {ln.name}: {what} states no `is`")
        elif band["is"] not in METHODS:
            warning(bp + ("is",), f"{json.dumps(band['is'])} is a method that this deriver does not know; it is kept")
        if band.get("is") == "DTC" and "DTC blocks" not in band:
            finding(None, f"line {ln.name}: {what} is DTC and lists no `DTC blocks`")
        if "DTC blocks" in band and not isinstance(band["DTC blocks"], list):
            error(bp + ("DTC blocks",), "it is not a list")
        for k, blk in enumerate(listed(band.get("DTC blocks"))):
            kp = bp + ("DTC blocks", k)
            if not isinstance(blk, dict):
                error(kp, f"{json.dumps(blk)} is no DTC block")
                continue
            if "from" not in blk:
                error(kp, f"DTC block {blk.get('name', '?')} states no `from`")
            else:
                ln.position(blk["from"], f"the `from` of DTC block {blk.get('name', '?')}", kp + ("from",))
            if "to" in blk:
                ln.position(blk["to"], f"the `to` of DTC block {blk.get('name', '?')}", kp + ("to",))
            if "name" not in blk:
                finding(None, f"line {ln.name}: {what}: a DTC block states no `name`")
    else:
        if "limit" not in band:
            finding(None, f"line {ln.name}: {what} states no `limit`")
        elif not whole(band["limit"]):
            error(bp + ("limit",), f"{json.dumps(band['limit'])} is not a whole number of mph")
        if "tracks" in band and not isinstance(band["tracks"], list):
            error(bp + ("tracks",), "it is not a list")
        for k, t in enumerate(listed(band.get("tracks"))):
            if not isinstance(t, str):
                error(bp + ("tracks", k), f"{json.dumps(t)} is not the ID of a main track")
            elif t not in mains:
                finding(None, f"line {ln.name}: {what} is for main track {json.dumps(t)}, which no track of the "
                              f"line states")
    return tuple(pos) if None not in pos else None


def unknown_field(path, text):
    """File Form 5.2, 6.3: an unknown field is an error of form, and a file of a newer version keeps it."""
    if VERSION is None or VERSION <= OWN_VERSION:
        error(path, text)


def tracks_of(band):
    """The IDs that a band lists, or None where it holds for every main track of its stretch (File Form 3.4)."""
    return {t for t in band["tracks"] if isinstance(t, str)} if isinstance(band.get("tracks"), list) else None


def check_line(ln):
    rec, lp = ln.rec, ln.path
    names = [s.get("name") for s in ln.stations]
    if "speed" in rec:
        unknown_field(lp + ("speed",), "a line has no field `speed`; its limits are in `passenger speed` and "
                                       "`freight speed`")
    for field in ("stations", "equations", *BAND_FIELDS, "annotations"):
        if field in rec and not isinstance(rec[field], list):
            error(lp + (field,), "it is not a list")
    for i, s in enumerate(listed(rec.get("stations"))):
        sp = lp + ("stations", i)
        if not isinstance(s, dict):
            error(sp, f"{json.dumps(s)} is no station")
            continue
        if "name" not in s:
            error(sp, "the station states no `name`")
        elif not isinstance(s["name"], str):
            error(sp + ("name",), f"{json.dumps(s['name'])} is not a name")
        if "milepost" in s and not milepost_of(s["milepost"]):
            error(sp + ("milepost",), f"{json.dumps(s['milepost'])} is not a milepost")
        if "passenger" in s and not isinstance(s["passenger"], bool):
            error(sp + ("passenger",), f"{json.dumps(s['passenger'])} is not true or false")
    for i, e in enumerate(listed(rec.get("equations"))):
        ep = lp + ("equations", i)
        if not isinstance(e, dict):
            error(ep, f"{json.dumps(e)} is no equation")
            continue
        for field in ("after", "left", "right"):
            if field not in e:
                error(ep, f"the equation states no `{field}`")
        if "after" in e and not isinstance(e["after"], str):
            error(ep + ("after",), f"{json.dumps(e['after'])} is not the name of a station")
        elif "after" in e and e["after"] not in names:
            finding(None, f"line {ln.name}: the equation after {e['after']} is after no station of the line")
        for field in ("left", "right"):
            if field in e and not milepost_of(e[field]):
                error(ep + (field,), f"{json.dumps(e[field])} is not a milepost")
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
        if has_track and not any(tag == {"line": ln.name} for _, tag in tagged_ends()):
            finding(None, f"line {ln.name}: it has track and states no `main track`")
    else:
        before = len(ERRORS)
        check_spot(lp + ("main track",), spot)
        if len(ERRORS) == before and "at" not in spot:
            error(lp + ("main track",), f"{json.dumps(spot)} states no `at`")
        if len(ERRORS) == before and not spot_ports(spot["at"], spot):
            finding(None, f"line {ln.name}: its `main track` {json.dumps(spot)} is nothing of this file")

    mains = {t.get("main") for p in ln.places for t in listed(PLACES[p].get("track"))
             if isinstance(t, dict) and isinstance(t.get("main"), str)}
    for listname in BAND_FIELDS:
        spans = [(b, check_band(ln, listname, i, b, mains)) for i, b in enumerate(listed(rec.get(listname)))]
        if listname == "method":
            ln.methods = [(at, b["is"]) for b, at in spans if at is not None and isinstance(b.get("is"), str)]
        # Two bands of one list that share a stretch on one main track are a finding (File Form 3.4). Bands
        # that meet at a point, one's `to` the other's `from`, share no stretch.
        for i, (a, pa) in enumerate(spans):
            for b, pb in spans[i + 1:]:
                if pa is None or pb is None or not (pa[0] < pb[1] and pb[0] < pa[1]):
                    continue
                ta, tb = tracks_of(a), tracks_of(b)
                both = tb if ta is None else ta if tb is None else ta & tb
                if both is not None and not both:
                    continue
                on = "every main track" if both is None else "main track " + ", ".join(sorted(both))
                finding(None, f"line {ln.name}: the {listname} band from {loc_text(b['from'])} to {loc_text(b['to'])} "
                              f"and the one from {loc_text(a['from'])} to {loc_text(a['to'])} ({listname}, {i}) "
                              f"share a stretch on {on}")

    for i, note in enumerate(listed(rec.get("annotations"))):
        np_ = lp + ("annotations", i)
        if not isinstance(note, dict):
            error(np_, f"{json.dumps(note)} is no annotation")
            continue
        label = f"annotation {note.get('name', json.dumps(note))}"
        for field in ("kind", "name"):
            if field not in note:
                finding(None, f"line {ln.name}: {label} states no `{field}`")
        ends = [f for f in ("from", "to") if f in note]
        if "at" in note and ends:
            error(np_, f"the {label} states `at` together with `{ends[0]}`")
        elif len(ends) == 1:
            error(np_, f"the {label} states `{ends[0]}` without the other end")
        elif "at" not in note and not ends:
            finding(None, f"line {ln.name}: {label} states neither `at` nor `from` and `to`")
        for f in ("at", "from", "to"):
            if f in note:
                ln.position(note[f], f"the `{f}` of {label}", np_ + (f,))


OTHER_TRACK = "other track"


def check_beyond(path, kind, beyond, lines):
    """What begins beyond the ends of a switch (File Form 3.8)."""
    if kind != "switch":
        unknown_field(path, f"a {kind} has no field `beyond`")
        return
    if not isinstance(beyond, dict):
        error(path, f"{json.dumps(beyond)} is not an object")
        return
    for end, tag in beyond.items():
        if end not in ENDS["switch"]:
            error(path + (end,), f"a switch has no end {json.dumps(end)}")
        elif isinstance(tag, dict) and list(tag) == ["line"] and isinstance(tag["line"], str):
            if tag["line"] not in lines:
                error(path + (end,), f"it names line {tag['line']}, which this file does not have")
        elif tag != OTHER_TRACK:
            error(path + (end,), f"{json.dumps(tag)} is neither {{\"line\": ID}} nor {json.dumps(OTHER_TRACK)}")


def tagged_ends():
    """Each switch end that states what begins beyond it: (port, tag)."""
    return [((place, "switch", name, end), tag) for place, rec in PLACES.items()
            for name, sw in rec.get("switch", {}).items() for end, tag in obj(sw.get("beyond")).items()]


def check_main_track(lines):
    """Data Model 3.3: a line's main track goes on through every joint, every derail and every switch end that
    has no tag, and stops at a tagged end and at an end of track. Its findings are those of Data Model 4.3."""
    tags = dict(tagged_ends())
    ways = {}       # net -> the nets that main track goes on to
    for place, rec in PLACES.items():
        for kind in ("switch", "derail", "irj"):
            for name in rec.get(kind, {}):
                nets = {find((place, kind, name, e)) for e in ENDS[kind] if (place, kind, name, e) not in tags}
                for n in nets:
                    ways.setdefault(n, set()).update(nets)

    def reach(ports):
        """The nets that main track goes on to from these ports or nets."""
        found, todo = set(), [find(p) for p in ports]
        while todo:
            n = todo.pop()
            if n not in found:
                found.add(n)
                todo += ways.get(n, ())
        return found

    # A spot that names a whole thing or a block starts main track on its pieces of track that are not beyond a
    # tagged end. Where all of them are, a piece that meets no tagged end starts it, and shows the two readings.
    at_tag, beyond_tag = {find(p) for p in tags}, reach(tags)
    for ln in lines:
        spot = ln.rec.get("main track")
        stated = {find(p) for p in spot_ports(spot["at"], spot)} if spot else set()
        starts = stated if spot and "end" in spot else stated - beyond_tag or stated - at_tag
        ln.main = reach(starts | {find(p) for p, tag in tags.items() if tag == {"line": ln.name}})
        if stated and not ln.main:
            finding(None, f"line {ln.name}: its `main track` {json.dumps(spot)} is all beyond tagged ends, so the line "
                          f"has no main track")

    def on_main(port):
        return [ln for ln in lines if find(port) in ln.main]

    # A switch that main track reaches and that has a tag on each of its ends.
    closed = set()
    for place, rec in PLACES.items():
        for name in rec.get("switch", {}):
            ends = [(place, "switch", name, e) for e in ENDS["switch"]]
            if all(e in tags for e in ends):
                closed.add((place, name))
                if any(on_main(e) for e in ends):
                    finding(place, f"switch {name}: main track reaches it, and `beyond` tags all three of its ends")

    for port, tag in tags.items():
        place, _, name, end = port
        if tag != OTHER_TRACK:      # another line begins there, and not the one that reaches the switch
            for ln in lines:
                if tag == {"line": ln.name} and any(find((place, "switch", name, e)) in ln.main for e in ENDS["switch"]
                                                    if tags.get((place, "switch", name, e)) != tag):
                    finding(place, f"switch {name}: beyond its {end} end begins line {ln.name}, and the main track of "
                                   f"line {ln.name} already reaches the switch at another end")
        elif (place, name) not in closed:       # track that is main track, and is beyond an `other track` end
            beyond = reach([port])
            for ln in lines:
                if beyond & ln.main:
                    finding(place, f"switch {name}: beyond its {end} end is {OTHER_TRACK}, and the main track "
                                   f"of line {ln.name} reaches that track another way")

    def position(ln, port):
        """Where a thing is along the line, by its place and else by its own milepost; None where neither says.
        The two sides of an equation are one point."""
        _, line, mp = where(port[0])
        if line is not ln.rec:
            return None
        if not milepost_of(mp):
            mp = PLACES[port[0]][port[1]][port[2]].get("milepost")
        ks = ln.counts_of(mp) if milepost_of(mp) else []
        return point(ln, (ks[0], mp)) if len(ks) == 1 else None

    def point(ln, at):
        k, mp = at
        if 0 < k <= len(ln.equations) and mp == ln.equations[k - 1].get("right"):
            return k - 1, ln.equations[k - 1].get("left")
        return at

    def bands(ln):
        return sorted((point(ln, lo), point(ln, hi), method) for (lo, hi), method in ln.methods)

    # Main track with no method of operation: no band of the line covers it, and the subdivision states none.
    for ln in lines:
        if ln.method is not None or not ln.main:
            continue
        none = f"no `method` band of the line covers it, and subdivision {ln.sub} states none"
        if not ln.methods:
            finding(None, f"line {ln.name}: its main track has no method of operation: {none}")
            continue
        for net in sorted(ln.main):
            spots = sorted((at, p[0]) for p in NET[net] if (at := position(ln, p)) is not None)
            if not spots:
                continue
            (lo, first), (hi, last) = spots[0], spots[-1]
            covered = False
            for begin, end, _ in bands(ln):
                if begin <= lo <= end:
                    covered, lo = covered or end >= hi, end
            if not covered:
                stretch = f"at {first}" if first == last else f"between {first} and {last}"
                finding(None, f"line {ln.name}: its main track {stretch} has no method of operation: {none}")

    def methods_at(ln, port):
        """The methods of operation that can hold at a thing: those of the bands that reach it, and the
        subdivision's where no band covers the line on one side of it. None where its position decides it and is
        not known."""
        at = position(ln, port)
        if at is None:
            every = {method for *_, method in bands(ln)} | {ln.method}
            return every if len({m == "CTC" for m in every}) == 1 else None
        here = [(lo, hi, method) for lo, hi, method in bands(ln) if lo <= at <= hi]
        known = [point(ln, (ln.count[n], mp)) for n, mp in ln.milepost.items() if milepost_of(mp)]
        before = bool(known) and known[0] < at and not any(lo < at for lo, _, _ in here)
        after = bool(known) and known[-1] > at and not any(hi > at for _, hi, _ in here)
        return {m for *_, m in here} | ({ln.method} if before or after or not here else set())

    # Under CTC, a crew's switch with two or more of its ends on main track.
    for place, rec in PLACES.items():
        for kind in ("switch", "derail"):
            for name, sw in rec.get(kind, {}).items():
                follows = sw.get("follows", {"switch": leader(place, kind, name)} if kind == "switch" else None)
                if follows is None:
                    continue
                lead = spot_ports(place, follows if isinstance(follows, dict) else {"switch": follows})
                if not lead:
                    finding(place, f"{kind} {name}: it follows {json.dumps(follows)}, which this file does not hold")
                    continue
                at, _, leads, _ = lead[0]
                ends = [e for e in ENDS["switch"] if kind == "switch" and on_main((place, kind, name, e))]
                if len(ends) < 2 or PLACES[at]["switch"][leads].get("switch.authorization", "CREW") != "CREW":
                    continue
                here = on_main((place, kind, name, ends[0]))
                ln = next((n for n in here if n.rec is where(place)[1]), here[0])
                if "CTC" in (methods_at(ln, (place, kind, name, ends[0])) or ()):
                    finding(place, f"switch {name}: it is CREW, and its {', '.join(ends[:-1])} and {ends[-1]} ends are "
                                   f"on main track under CTC")


def check_givens():
    """Levels 0 and 1 (File Form 3.1 to 3.8): the preferences, the subdivisions' methods, each line's
    stations, main track, bands and annotations, and what a place states of them. Each value of a form that
    the File Form rules out is an error of form; each that is missing or names nothing is a finding."""
    layout = DESIGN.get("layout", {})
    if not isinstance(layout, dict):
        error(("layout",), "it is not an object")
        layout = {}
    check_preferences(("layout", "preferences"), layout.get("preferences"))
    lines = {}
    subs = layout.get("subdivision", {})
    if not isinstance(subs, dict):
        error(("layout", "subdivision"), "it is not an object")
        subs = {}
    for sname, sub in subs.items():
        sp = ("layout", "subdivision", sname)
        if not isinstance(sub, dict):
            error(sp, "the subdivision is not an object")
            continue
        check_preferences(sp + ("preferences",), sub.get("preferences"))
        method = sub.get("method")
        if method is None:
            finding(None, f"subdivision {sname}: it states no `method`")
        elif not isinstance(method, dict):
            error(sp + ("method",), f"{json.dumps(method)} is not an object")
        elif "is" not in method:
            finding(None, f"subdivision {sname}: its `method` states no `is`")
        elif method["is"] not in METHODS:
            warning(sp + ("method", "is"), f"{json.dumps(method['is'])} is a method that this deriver does not "
                                           f"know; it is kept")
        if not isinstance(sub.get("line", {}), dict):
            error(sp + ("line",), "it is not an object")
            continue
        for lname, rec in sub.get("line", {}).items():
            if not isinstance(rec, dict):
                error(sp + ("line", lname), "the line is not an object")
                continue
            ln = lines[id(rec)] = Line(lname, rec, sp + ("line", lname))
            ln.sub, ln.method = sname, obj(method).get("is")
            check_line(ln)
    for place, rec in PLACES.items():
        pp = ("places", place)
        if "location" in rec and not isinstance(rec["location"], dict):
            error(pp + ("location",), f"{json.dumps(rec['location'])} is no location")
        if "control point" in rec and not isinstance(rec["control point"], bool):
            error(pp + ("control point",), f"{json.dumps(rec['control point'])} is not true or false")
        _, line, _ = where(place)
        ln = lines.get(id(line))
        for i, t in enumerate(listed(rec.get("track"))):
            if not isinstance(t, dict):
                continue
            tp = pp + ("track", i)
            on = json.dumps(t.get("on"))
            if "main" in t and not isinstance(t["main"], str):
                error(tp + ("main",), f"{json.dumps(t['main'])} is not the ID of a main track")
            if "direction" in t and t["direction"] not in ("left", "right"):
                error(tp + ("direction",), f"{json.dumps(t['direction'])} is not `left` or `right`")
            if "station" in t:
                if not isinstance(t["station"], str):
                    error(tp + ("station",), f"{json.dumps(t['station'])} is not the name of a station")
                elif ln is None:
                    finding(place, f"track at {on}: it states station {t['station']}, and the place is on no line")
                elif t["station"] not in ln.milepost:
                    finding(place, f"track at {on}: it states station {t['station']}, which line {ln.name} "
                                   f"does not list")
            if "platform" in t:
                if "station" not in t:
                    finding(place, f"track at {on}: it states a platform and no station")
                if not whole(t["platform"]):
                    error(tp + ("platform",), f"{json.dumps(t['platform'])} is not a whole number of scale feet")
        for kind in ("switch", "derail"):
            for name, sw in rec.get(kind, {}).items():
                for field in SPEEDS:
                    if field in sw and not whole(sw[field]):
                        error(pp + (kind, name, field), f"{json.dumps(sw[field])} is not a whole number of mph")
                if "beyond" in sw:
                    check_beyond(pp + (kind, name, "beyond"), kind, sw["beyond"], {l.name for l in lines.values()})
    if not ERRORS:
        check_main_track(list(lines.values()))


def fingerprint():
    text = json.dumps(DESIGN, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(text.encode()).hexdigest()[:16]


def derive():
    check_givens()
    if ERRORS:
        refuse()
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
    if VERSION is not None and VERSION < OWN_VERSION:        # an older file is written in this version (6.3)
        DESIGN["version"] = ".".join(map(str, OWN_VERSION))
    derived = derive()
    report("warning", WARNINGS)
    out = Path(sys.argv[sys.argv.index("-o") + 1]) if "-o" in sys.argv else None
    if out is not None and VERSION is not None and VERSION > OWN_VERSION and out.resolve() == SOURCE.resolve():
        print(f"{SOURCE}: the file is newer than this deriver, which does not save over it; nothing was written",
              file=sys.stderr)
        sys.exit(1)
    text = json.dumps({**DESIGN, "derived": derived}, indent=1, ensure_ascii=False) + "\n"
    if out is not None:
        out.write_text(text)
    else:
        sys.stdout.write(text)
    print("\nWhat the deriver could not take from the documents' rules:", file=sys.stderr)
    for fact in _took:
        print(f"  - {fact}", file=sys.stderr)
