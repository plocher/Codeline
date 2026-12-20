"""Throwaway: SPCoast's stated part rewritten with anonymous track (playtest of 2026-12-19).

It reads tools/spcoast.design.json and writes the same railroad in a trial form:

  * there is no `track` kind. An end of a switch, a derail, a joint or a bumper names the end
    that the rail from it reaches: {"irj": "J5", "end": "right"}, {"switch": "829", "end": "normal"};
  * a block names what it covers: `sections` is a list of spots, and the default is gone;
  * a spot is anything that stands on the track: an end, a switch, a block;
  * what a track record stated is a statement at a spot: the current of traffic is
    `"traffic": [{"spot": ..., "direction": "left"}]` of a place;
  * a ladder's `start`, a bumper's `track` and the line's `main track` are spots.

The rewrite is mechanical, so that the playtest tests the form and not my typing. What it met
that the trial form cannot say goes to stderr.

    uv run python prototypes/anonymous-track/to_trial.py > prototypes/anonymous-track/spcoast.trial.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
D = json.loads((ROOT / "tools/spcoast.design.json").read_text())
D.pop("derived", None)
PLACES = D["places"]
ENDS = {"switch": ("common", "normal", "reverse"), "derail": ("common", "reverse"),
        "irj": ("left", "right"), "bumper": ("track",)}
met = []

# every end that names a track, by (place, track)
named = {}
for place, rec in PLACES.items():
    for kind, ends in ENDS.items():
        for name, r in rec.get(kind, {}).items():
            for end in ends:
                v = r.get(end)
                if isinstance(v, str):
                    named.setdefault((place, v), []).append((place, kind, name, end))
                elif isinstance(v, dict) and "track" in v:
                    named.setdefault((v.get("at", place), v["track"]), []).append((place, kind, name, end))


def ref(here, port):
    place, kind, name, end = port
    r = {} if place == here else {"at": place}
    r[kind] = name
    if kind != "bumper":
        r["end"] = end
    return r


def back(place, port, value):
    """A stated end that already names another end: write that end in full."""
    at = value.get("at", place)
    kind = next(k for k in ("switch", "derail", "irj", "bumper") if k in value)
    if kind == "irj":   # the side of the joint that names this port back
        joint = PLACES[at]["irj"][value["irj"]]
        side = next((s for s in ENDS["irj"] if isinstance(joint.get(s), dict)
                     and joint[s].get(port[1]) == port[2] and joint[s].get("at", at) == port[0]
                     and joint[s].get("end", port[3]) == port[3]), None)
        return ref(place, (at, "irj", value["irj"], side))
    return ref(place, (at, kind, value[kind], value.get("end", "track")))


for (tplace, track), ports in sorted(named.items()):
    if len(ports) == 1:     # a track that one end names: it needs something at its far end
        stub = f"end of {track}"
        PLACES[tplace].setdefault("bumper", {})[stub] = {"track": track}
        ports.append((tplace, "bumper", stub, "track"))
        met.append(f"{tplace}: track {track} is named by one end. The trial form has no rail without two ends, "
                   f"so a bumper `{stub}` was made for its far end.")
    if len(ports) > 2:
        met.append(f"{tplace}: track {track} is named by {len(ports)} ends; the trial form cannot say that.")

for place, rec in PLACES.items():
    for kind, ends in ENDS.items():
        for name, r in rec.get(kind, {}).items():
            for end in ends:
                v = r.get(end)
                port = (place, kind, name, end)
                if isinstance(v, str) or (isinstance(v, dict) and "track" in v):
                    key = (place, v) if isinstance(v, str) else (v.get("at", place), v["track"])
                    far = next(p for p in named[key] if p != port)
                    r[end] = ref(place, far)
                elif isinstance(v, dict):
                    r[end] = back(place, port, v)


def spot_of(tplace, track, here):
    """A spot on a track: the first end that names it, one of `here` before any other."""
    ports = sorted(named.get((tplace, track), []), key=lambda p: (p[0] != here, p[1] != "irj"))
    if not ports:
        met.append(f"{tplace}: track {track} is named by no end: it joins nothing, and the trial form cannot hold it.")
        return None
    return ref(here, ports[0])


for place, rec in PLACES.items():
    tracks = rec.pop("track", {})
    for bname, b in rec.get("block", {}).items():
        if "sections" in b:
            b["sections"] = [spot_of(place, s["track"], place) if "track" in s else s for s in b["sections"]]
        elif bname in tracks:
            spot = spot_of(place, bname, place)
            b["sections"] = [spot] if spot else []
        else:
            met.append(f"{place}: block {bname} covered the track of its own name, and there is none.")
    for tname, t in tracks.items():
        for k, v in t.items():
            if k == "direction":
                rec.setdefault("traffic", []).append({"spot": spot_of(place, tname, place), "direction": v})
            else:
                met.append(f"{place}: track {tname} states `{k}`; the trial form has no place for it yet.")
        if tname not in rec.get("block", {}):
            met.append(f"{place}: track {tname} is in no block: dark, and it now has no name.")
    for lname, lad in rec.get("ladder", {}).items():
        lad["start"] = spot_of(place, lad["start"], place)

for sub in D["layout"].get("subdivision", {}).values():
    for line in sub.get("line", {}).values():
        if "main track" in line:
            m = line["main track"]
            line["main track"] = spot_of(m["at"], m["track"], None)

print(json.dumps(D, indent=1, ensure_ascii=False))
for m in met:
    print(m, file=sys.stderr)
