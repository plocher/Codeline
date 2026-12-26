"""It puts the ID of each main track on its sections, as a tag. Throwaway.

It runs after edges.py and before threemains.py, whose three main tracks it does not read. A second run changes nothing,
and it refuses a file that directions.py has written:

    uv run python prototypes/fileform2/tracknames.py tools/coast.design.json
    uv run python prototypes/fileform2/threemains.py
    uv run python prototypes/fileform2/directions.py tools/coast.design.json
    uv run python tools/derive_model.py tools/coast.design.json -o tools/coast.design.json
    uv run python prototypes/fileform2/tracknames.py tools/spcoast.design.json
    uv run python prototypes/fileform2/directions.py tools/spcoast.design.json
    uv run python tools/derive_model.py tools/spcoast.design.json -o tools/spcoast.design.json

It reads two things that hold for the lists of these two files and that the form of the file does not say: a list has its main
tracks from the top down, and a main track goes on by the normal end of each switch.

  * A band of two main tracks: its first limit that is a switch with two legs into the band has one track on
    each leg, and the hand of the switch says which leg is on top (Data Model 3.4). From there each goes on to the other limit.
    A section that both run over gets neither ID. A track that does not reach the other limit gets none.
  * A band of one main track: where one way alone leads over the track from limit to limit, its sections get the ID.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
name = sys.argv[1]
design = json.loads((ROOT / name).read_text())
places = design["places"]
ON = {"a": ["b"], "b": ["a"], "left": ["right"], "right": ["left"], "common": ["normal", "reverse"], "normal": ["common"],
      "reverse": ["common"]}


def met(place, kind, i, end):
    """(place, kind, ID, end) of what an end of a thing meets, or None."""
    v = places[place][kind][i].get(end)
    if v is None:
        return None
    k = next(k for k in v if k not in ("at", "end"))
    return v.get("at", place), k, v[k], v.get("end")


def position(place):
    loc = places[place].get("location")
    return ORDER.index(loc["location"] if loc else place)


def side(place, i, end):
    """The side to which the track leaves a switch at this end: from the first joint, or the first place further on."""
    todo, seen = [met(place, "switch", i, end)], set()
    while todo:
        q = todo.pop(0)
        if q is None or q[:3] in seen:
            continue
        seen.add(q[:3])
        if q[1] in ("irj", "joint"):
            return ON[q[3]][0]
        if position(q[0]) != position(place) and q[1] != "section":
            return "left" if position(q[0]) < position(place) else "right"
        todo += [met(*q[:3], e) for e in ("a", "b", "common", "normal", "reverse") if e != q[3] and e in places[q[0]][q[1]][q[2]]]
    return None


def stops(limit):
    """Whether a thing is a limit of a band. A location is where the edges at it are."""
    if "location" in limit:
        return lambda q: q[1] == "edge" and position(q[0]) == ORDER.index(limit["location"])
    kind = next(k for k in limit if k != "at")
    return lambda q: q[:3] == (limit["at"], kind, limit[kind])


def ways(q, stop, normal_only, seen=frozenset()):
    """The ways over the track from here to the other limit, each as its sections."""
    if q is None or q[:3] in seen:
        return []
    if stop(q):
        return [[]]
    if q[1] == "edge":
        return []
    ends = ON[q[3]]
    if q[1] == "derail":
        ends = ["reverse"] if q[3] == "common" else ["common"]
    elif normal_only:
        ends = ends[:1]
    here = [q[:3]] if q[1] == "section" else []
    return [here + w for e in ends for w in ways(met(*q[:3], e), stop, normal_only, seen | {q[:3]})]


def tag(bid, t, sections, how, both=frozenset()):
    print(f"{bid} {t}: {how}: " + ", ".join(f"{p} {s}{' (both tracks: no ID)' if (p, k, s) in both else ''}" for p, k, s in sections))
    for p, k, s in sections:
        tags = places[p][k][s]["tags"]
        if (p, k, s) not in both and t not in tags:
            tags.append(t)


for sub in design["layout"]["subdivision"].values():
    for line in sub["line"].values():
        if not all("is" in band for band in line.get("mains", {}).values()):
            sys.exit(f"{name}: a band has no kind: directions.py has run, and this program runs before it")
        if any(band["is"] == "3MT" for band in line.get("mains", {}).values()):
            sys.exit(f"{name}: a band of 3MT is there: threemains.py has run, and this program runs before it")
        ORDER = [loc["id"] for loc in line["locations"]]
        for bid, band in line.get("mains", {}).items():
            ids = [t["id"] for t in band["main tracks"]]
            here, there, way = next((x, y, w) for x, y, w in ((band["from"], band["to"], "right"), (band["to"], band["from"], "left"))
                                    if "switch" in x and (len(ids) == 1 or side(x["at"], x["switch"], "common") != w))
            start, stop = (here["at"], "switch", here["switch"]), stops(there)
            if len(ids) == 1:
                found = [w for e in ("common", "normal", "reverse") if side(here["at"], here["switch"], e) == way
                         for w in ways(met(*start, e), stop, False, frozenset({start}))]
                if len(found) == 1:
                    tag(bid, ids[0], found[0], "the one way from limit to limit")
                else:
                    print(f"{bid} {ids[0]}: {len(found)} ways from limit to limit, and no section has its ID")
                continue
            hand = places[start[0]]["switch"][start[2]]["switch.hand"][:2]
            legs = ("reverse", "normal") if (hand == "LH") == (way == "right") else ("normal", "reverse")
            runs = [(ways(met(*start, leg), stop, True) or [[]])[0] for leg in legs]
            for t, leg, run in zip(ids, legs, runs):
                tag(bid, t, run, f"the {leg} leg of {start[0]} {start[2]}", set(runs[0]) & set(runs[1]))
(ROOT / name).write_text(json.dumps(design, indent=1, ensure_ascii=False) + "\n")
