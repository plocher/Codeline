"""The converter to the form of docs/FileForm.md that is a serialization of the catalog. Throwaway.

It reads a design file of the earlier form (that of docs/FileForm.md at 50eac5a) as commit 057c71f has it,
and writes its stated part in the form that replaced it. It is run once for each of the two files, and the
deriver then writes the derived part:

    uv run python prototypes/fileform2/convert.py tools/coast.design.json
    uv run python tools/derive_model.py tools/coast.design.json -o tools/coast.design.json
    uv run python prototypes/fileform2/convert.py tools/spcoast.design.json
    uv run python tools/derive_model.py tools/spcoast.design.json -o tools/spcoast.design.json

The IDs that it gives:
  S1, S2, ...   the sections of a place, in the order in which the file states their ends
  M1, ...       the bands of `mains`; A1, ... of `method`; V1, ... of `passenger speed`, then `freight speed`
  T1, ...       the main tracks, over the bands in order, each from the top down
  N1, ...       the annotations; P1, ... the platforms, over the stations
  a location    that of its station or place; else MP and its distance, as `MP 83.1`
  a track circuit   that of the block that it was derived from
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
EARLIER = "057c71f"         # the last commit whose design files are of the earlier form
ENDS = {"switch": ("common", "normal", "reverse"), "derail": ("common", "reverse"), "irj": ("left", "right"),
        "bumper": ("track",), "edge": ("track",)}
RAILROADS = {"Southern Pacific": "SP"}

# The bands of `mains` ended at stations. They now end at a switch or an end of track (File Form 3.4). A station
# with one switch where the number of main tracks changes gives that switch, and a line's first and last station
# give the ends of the line. The rows are (from, to, is, the main tracks from the top down, their current of traffic).
MAINS = {
    "tools/coast.design.json": [
        ({"end": "left"}, {"at": "Coyote", "switch": "599"}, "2MT", ["Main 1", "Main 2"], None),
        ({"at": "Coyote", "switch": "599"}, {"at": "Luchessa", "switch": "783"}, "MT", [None], None),
        # 783 and 895 are RH: the normal leg, which the file calls Main 2, is the one on top
        ({"at": "Luchessa", "switch": "783"}, {"at": "Corporal", "switch": "829"}, "Double", ["Main 2", "Main 1"], None),
        ({"at": "Corporal", "switch": "829"}, {"at": "Logan", "switch": "895"}, "MT", [None], None),
        ({"at": "Logan", "switch": "895"}, {"end": "right"}, "Double", ["Main 2", "Main 1"], None)],
    # The stand-in stated the current of traffic of six pieces of track. A band is where it is stated now, so the
    # two pieces at Watsonville need a band of their own: the MT from Corporal ends at 837, and a Double begins there.
    "tools/spcoast.design.json": [
        ({"at": "GCaltrain", "edge": "E1"}, {"at": "Luchessa", "switch": "783"}, "MT", [None], None),
        ({"at": "Luchessa", "switch": "783"}, {"at": "Corporal", "switch": "829"}, "Double", [None, None], ["left", "right"]),
        ({"at": "Corporal", "switch": "829"}, {"at": "Watsonville", "switch": "837"}, "MT", [None], None),
        ({"at": "Watsonville", "switch": "837"}, {"at": "Watsonville", "switch": "3"}, "Double", [None, None], ["left", "right"])],
}
# 815A is a follower by its name in the earlier form. A name is no longer read, so the converter writes `follows`.
FOLLOWS = {"tools/spcoast.design.json": {("Christopher", "815A"): "815"}}

NAME = sys.argv[1]
OLD = json.loads(subprocess.run(["git", "show", f"{EARLIER}:{NAME}"], cwd=ROOT, capture_output=True, text=True,
                                check=True).stdout)
PLACES = OLD["places"]
(SUB, sub), = OLD["layout"]["subdivision"].items()
(LINE, line), = sub["line"].items()


# ---------------------------------------------------------------- the locations of the line

def location_table():
    ids = {s["name"]: s["milepost"] for s in line["stations"]}
    for place, rec in PLACES.items():
        mp = rec.get("location", {}).get("milepost")
        if mp is not None and mp not in ids.values() and place not in ids:
            ids[place] = mp
    more = [r["location"]["milepost"] for r in PLACES.values() if "milepost" in r.get("location", {})]
    more += [t["milepost"] for r in PLACES.values() for k in ENDS for t in r.get(k, {}).values() if "milepost" in t]
    more += [b[e]["milepost"] for k in ("passenger speed", "freight speed") for b in line.get(k, []) for e in ("from", "to")]
    more += [n["at"]["milepost"] for n in line.get("annotations", []) if "milepost" in n["at"]]
    for mp in more:
        if mp not in ids.values():
            ids[f"MP {mp}"] = mp
    return dict(sorted(ids.items(), key=lambda e: e[1]))      # the counts of the two sides do not overlap


LOCATIONS = location_table()
AT_MP = {mp: i for i, mp in reversed(LOCATIONS.items())}


def distance_of(place, kind=None, name=None):
    r = PLACES[place].get(kind, {}).get(name, {})
    loc = PLACES[place].get("location", {"station": place})
    return r.get("milepost", loc.get("milepost", LOCATIONS.get(loc.get("station"))))


# ---------------------------------------------------------------- the track: each pair of ends that meet

def port_of(place, value):
    kind = next(k for k in ENDS if k in value)
    return value.get("at", place), kind, value[kind], value.get("end", "track")


MET = {}
for place, rec in PLACES.items():
    for kind in rec:
        if kind in ENDS:
            for name, r in rec[kind].items():
                for end in ENDS[kind]:
                    if end in r:
                        MET[(place, kind, name, end)] = port_of(place, r[end])
for p, q in MET.items():
    assert MET[q] == p, (p, q)

BLOCK_AT, TRACK_AT = {}, {}         # port -> (place, block); -> [(place, track entry)]
for place, rec in PLACES.items():
    for bname, b in rec.get("block", {}).items():
        for spot in b["sections"]:
            if "irj" in spot:
                BLOCK_AT[port_of(place, spot)] = (place, bname)
    for t in rec.get("track", []):
        TRACK_AT.setdefault(port_of(place, t["on"]), []).append((place, t))

SECTIONS = {}       # place -> {ID: (port a, port b)}
SECTION_AT = {}     # port -> (place, ID, end)


def left_first(p, q):
    """The ends in the order of the line: a joint says it, and else the distances."""
    for x, y in ((p, q), (q, p)):
        if x[1] == "irj":
            return (x, y) if x[3] == "right" else (y, x)
    dp, dq = distance_of(*p[:3]), distance_of(*q[:3])
    return (q, p) if dq < dp else (p, q)


for p, q in MET.items():
    if p in SECTION_AT or (p[1] == "irj") != (q[1] == "irj") and {p[1], q[1]} & {"switch", "derail"}:
        continue        # a joint stands at the end of a switch or a derail with no section between
    a, b = left_first(p, q)
    stated = [BLOCK_AT[x][0] for x in (p, q) if x in BLOCK_AT] + [TRACK_AT[x][0][0] for x in (p, q) if x in TRACK_AT]
    home = stated[0] if stated else a[0]
    sid = f"S{len(SECTIONS.setdefault(home, {})) + 1}"
    SECTIONS[home][sid] = (a, b)
    SECTION_AT[a], SECTION_AT[b] = (home, sid, "a"), (home, sid, "b")


# ---------------------------------------------------------------- main track, by the rule of the earlier form
# It goes on from the line's spot through every joint, derail and switch end, except one that `beyond` tags. A line
# with no spot has all the track that no end is tagged beyond.

def main_ports():
    tagged = {(p, k, n, e) for p, r in PLACES.items() for k in ("switch",) for n, s in r.get(k, {}).items()
              for e in s.get("beyond", {})}
    spot = line["main track"]
    todo = [port_of(spot["at"], spot)]
    found = set()
    while todo:
        p = todo.pop()
        if p in found or p not in MET:
            continue
        found.add(p)
        todo.append(MET[p])
        if p[1] in ("switch", "derail", "irj") and p not in tagged:
            todo += [q for e in ENDS[p[1]] if (q := p[:3] + (e,)) not in tagged]
    return found


MAIN = main_ports()


# ---------------------------------------------------------------- the records

def here(place, at):
    return {} if at == place else {"at": at}


def meets(place, p):
    """The connection of the end `p`, for the record of `p`."""
    if p in SECTION_AT:
        at, sid, end = SECTION_AT[p]
        return {**here(place, at), "section": sid, "end": end}
    return end_of(place, MET[p])


def end_of(place, q):
    return {**here(place, q[0]), q[1]: q[2]} | ({} if q[1] in ("bumper", "edge") else {"end": q[3]})


def tags(main):
    return [LINE, "main track"] if main else [LINE]


def thing(place, kind, name, r):
    out = {e: meets(place, (place, kind, name, e)) for e in ENDS[kind] if e in r}
    follows = r.get("follows", FOLLOWS.get(NAME, {}).get((place, name)))
    if follows:
        out["follows"] = follows
    if "milepost" in r:
        out["location"] = AT_MP[r["milepost"]]
    for field in ("masts", "leads to", "method"):
        if field in r:
            out[field] = r[field]
    circuits = [b for b, br in PLACES[place].get("block", {}).items() if {kind: name} in br["sections"]]
    circuits += r.get("track circuits", [])
    if circuits:
        out["track circuits"] = circuits
    out.update({f: v for f, v in r.items() if f.startswith("switch.")})
    if (place, name) in FOLLOWS.get(NAME, {}):      # its leader states the same authorization (File Form 3.8)
        assert out.pop("switch.authorization") == PLACES[place]["switch"][follows]["switch.authorization"]
    known = set(ENDS[kind]) | {"follows", "milepost", "masts", "leads to", "method", "track circuits", "beyond"}
    assert all(f in known or f.startswith("switch.") for f in r), r
    if kind != "irj":
        out["tags"] = tags(kind != "derail" and any((place, kind, name, e) in MAIN for e in ENDS[kind]))
    return out


def sections_of(place):
    out = {}
    for sid, (p, q) in SECTIONS.get(place, {}).items():
        r = {}
        entries = [t for x in (p, q) for _, t in TRACK_AT.get(x, [])]
        name = next((t["name"] for t in entries if "name" in t and "main" not in t), None)
        if name:
            r["name"] = name
        r |= {"a": end_of(place, p), "b": end_of(place, q)}
        r |= {"length": t["length"] for t in entries if "length" in t}
        r["tags"] = tags(p in MAIN)
        out[sid] = r
    return out


def detection(place, rec):
    """A track circuit for each block, and each optical one in the block on each side of its joint."""
    circuits, blocks = {}, {}
    for bname, b in rec.get("block", {}).items():
        assert set(b) == {"sections"} and len(b["sections"]) <= 1
        spot = next(iter(b["sections"]), None)
        tc = {}
        if spot and "irj" in spot:
            at, sid, _ = SECTION_AT[port_of(place, spot)]
            tc["on"] = {**here(place, at), "section": sid}
        circuits[bname] = tc | {"detector": "current-sensing"}
        blocks[bname] = {"track circuits": [bname]}
    for jname, j in rec.get("irj", {}).items():
        for tc in j.get("track circuits", []):
            circuits[tc] = {"detector": "optical"}
            left, right = (b for side in ("left", "right") for b in
                           [next(BLOCK_AT[p] for p in ((place, "irj", jname, side), MET[(place, "irj", jname, side)])
                                 if p in BLOCK_AT)])
            assert left[0] == right[0] == place
            blocks[left[1]]["track circuits"].append(tc)
            blocks[right[1]]["track circuits"].insert(0, tc)
    return circuits, blocks


def convert_place(place, rec):
    out = {}
    loc = rec.get("location")
    if loc:
        out["location"] = {"line": loc["line"], "location": loc.get("station") or AT_MP[loc["milepost"]]}
    out |= {f: rec[f] for f in ("control point", "field", "office") if f in rec}
    circuits, blocks = detection(place, rec)
    made = {"section": sections_of(place), "track circuit": circuits, "block": blocks}
    made["mast"] = {m: {**r, "heads": len(r["heads"])} for m, r in rec.get("mast", {}).items()}
    for kind in ENDS:
        made[kind] = {n: thing(place, kind, n, r) for n, r in rec.get(kind, {}).items()}
    for kind in ("house", "ladder", "maintainer call", "signal", "train order"):
        made[kind] = rec.get(kind, {})
    known = set(made) | {"location", "control point", "field", "office", "track"}
    assert set(rec) <= known, set(rec) - known
    return out | {k: made[k] for k in sorted(made) if made[k]}


# ---------------------------------------------------------------- the layout

def convert_line():
    track_id, mains = {}, {}
    for i, (start, end, kind, names, current) in enumerate(MAINS[NAME], 1):
        ids = [f"T{len(track_id) + n}" for n in range(1, len(names) + 1)]
        track_id |= {t: (i, n) for t, n in zip(ids, names)}
        mains[f"M{i}"] = {"from": start, "to": end, "is": kind,
                          "main tracks": [{"id": t} | ({"name": n} if n else {}) for t, n in zip(ids, names)]}
        if current:
            mains[f"M{i}"]["current of traffic"] = dict(zip(ids, current))
    assert [b["is"] for b in line["mains"]] == [m["is"] for m in mains.values()][:len(line["mains"])]

    def limit(mp):
        """A speed band ends at a switch where one stands at the milepost, and else at the location."""
        there = [{"at": p, "switch": n} for p, r in PLACES.items() for n, s in r.get("switch", {}).items() if s.get("milepost") == mp]
        return there[0] if len(there) == 1 else {"location": AT_MP[mp]}

    speeds, count = {}, 0
    for listname in ("passenger speed", "freight speed"):
        for b in line.get(listname, []):
            count += 1
            r = {"from": limit(b["from"]["milepost"]), "to": limit(b["to"]["milepost"])}
            if "tracks" in b:           # by its name in the band that holds the stretch, which is the first of the Coast
                r["tracks"] = [{"track": next(t for t, (i, n) in track_id.items() if i == 1 and n == f"Main {x}"),
                                "limit": b["limit"]} for x in b["tracks"]]
            else:
                r["limit"] = b["limit"]
            speeds.setdefault(listname, {})[f"V{count}"] = r

    stations, platforms = {}, 0
    for s in line["stations"]:
        r = {"passenger": s["passenger"]} if "passenger" in s else {}
        for place, rec in PLACES.items():
            for t in rec.get("track", []):
                if t.get("station") == s["name"]:
                    platforms += 1
                    at, sid, _ = SECTION_AT[port_of(place, t["on"])]
                    r.setdefault("platforms", {})[f"P{platforms}"] = {"sections": [{"at": at, "section": sid}],
                                                                      "length": t["platform"]}
        stations[s["name"]] = r
    out = {"locations": [{"id": i, "distance": mp} for i, mp in LOCATIONS.items()], "stations": stations}
    if "equations" in line:
        out["equations"] = line["equations"]
    out["mains"] = mains
    if "method" in line:
        out["method"] = {f"A{i}": b for i, b in enumerate(line["method"], 1)}
    out |= speeds
    if "annotations" in line:
        out["annotations"] = {f"N{i}": n | {"at": {"location": AT_MP[n["at"]["milepost"]]} if "milepost" in n["at"] else n["at"]}
                              for i, n in enumerate(line["annotations"], 1)}
    known = {"main track", "stations", "equations", "mains", "method", "passenger speed", "freight speed", "annotations"}
    assert set(line) <= known, set(line) - known
    return out


def processors():
    def walk(v, heads=None):
        if isinstance(v, list):
            return [walk(x, heads) for x in v]
        if not isinstance(v, dict):
            return v
        s = v.get("serves")
        if isinstance(s, dict) and "mast" in s:
            heads = PLACES[s["at"]]["mast"][s["mast"]]["heads"]
        out = {k: walk(x, heads) for k, x in v.items()}
        if "sense" in out:
            out["sense"] = out["sense"].upper()
        if "head" in out:
            out["head"] = "ABCDEFGH"[heads.index(out["head"])]     # a head is known by its order from the top
        return out
    return walk(OLD["processors"])


layout = {**OLD["layout"], "railroad": RAILROADS[OLD["layout"]["railroad"]],
          "subdivision": {SUB: {"method": sub["method"], "line": {LINE: convert_line()}}}}
new = {"version": "0.1", "layout": layout,
       "railroads": {RAILROADS[n]: {"name": n, "entries": e} for n, e in OLD["railroads"].items()},
       "rulebooks": OLD["rulebooks"], "places": {p: convert_place(p, r) for p, r in PLACES.items()}}
new |= {k: OLD[k] for k in ("offices", "field units") if k in OLD}
if "processors" in OLD:
    new["processors"] = processors()
assert set(OLD) - {"derived"} == set(new) and set(sub) == {"method", "line"}, set(OLD) ^ set(new)
(ROOT / NAME).write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n")
