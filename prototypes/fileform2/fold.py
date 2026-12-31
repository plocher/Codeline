"""It folds the example into the Coast, and signals the Coast's own track south of Bird. Throwaway.

    uv run python prototypes/fileform2/fold.py
    uv run python tools/derive_model.py tools/coast.design.json -o tools/coast.design.json

Part A. The places of docs/examples/corporal.design.json, levels 0 to 3, take the place of the Coast's Corporal, Logan,
Aromas, Watsonville Yard and Watsonville Junction, and add Beet Loader, Sargent and Castroville. Level 4 stays in the
example: a design is complete at level 3. The two main tracks from Luchessa and Carnadero end at the joints of Corporal.

Part B. The patterns of docs/Studio.md 7, "The patterns of a signalled place", on each place from Delmas to Carnadero:
  * two switches of one place whose reverse legs meet are a crossover: the one of the lesser distance follows the other,
    and one insulated joint is the leg;
  * an insulated joint at each end of each switch, and a track circuit of its own for each switch;
  * one signal for a switch and its followers; a mast of two heads at the points and of one head on each leg, a dwarf
    on a reverse leg that is no main track;
  * a track circuit and a block on each section that ends at a joint;
  * a field unit for the place.
Shark, Alameda and Bird stay at level 1, and so does the ladder of Gilroy Yard.
"""

import copy
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
FILE = ROOT / "tools/coast.design.json"
coast = json.loads(FILE.read_text())
example = json.loads((ROOT / "docs/examples/corporal.design.json").read_text())
places = coast["places"]
line = coast["layout"]["subdivision"]["Coast"]["line"]["Coast"]
assert "irj" not in places["Delmas"], "fold.py has run"

# ---------------------------------------------------------------- part A: the example's places
REPLACED = ["Corporal", "Logan", "Aromas", "Watsonville Yard", "Watsonville Junction"]
RETAG = {"T4": "T6", "T9": "T10"}           # the example's IDs of main tracks, as the Coast has them
for p in REPLACED:
    del places[p]
for p, rec in example["places"].items():
    rec = copy.deepcopy(rec)
    for s in rec.get("section", {}).values():
        s["tags"] = [RETAG.get(t, t) for t in s["tags"]]
    places[p] = rec

corporal = places["Corporal"]               # the double track from the west ends at its joints, and no longer at two edges
for k, ids in (("section", ("S5", "S6")), ("track circuit", ("826T", "824T")), ("block", ("826T", "824T"))):
    for i in ids:
        del corporal[k][i]
del corporal["edge"]
for place, joint in (("Carnadero", "J1"), ("Luchessa", "J2")):
    assert places[place]["section"]["S2"]["b"]["at"] == "Corporal"
    places[place]["section"]["S2"]["b"] = {"at": "Corporal", "irj": joint, "end": "left"}
    corporal["irj"][joint]["left"] = {"at": place, "section": "S2", "end": "b"}

mains = line["mains"]
mains["M3"]["to"] = {"at": "Corporal", "switch": "SW2"}
mains["M4"]["from"], mains["M4"]["to"] = {"at": "Corporal", "switch": "SW2"}, {"at": "Logan", "switch": "SW1"}
mains["M5"]["from"], mains["M5"]["to"] = {"at": "Logan", "switch": "SW1"}, {"at": "Watsonville Junction", "switch": "SW1"}
mains["M7"] = {"from": {"at": "Watsonville Junction", "switch": "SW1"}, "to": {"at": "Castroville", "edge": "E1"},
               "main tracks": [{"id": "T10"}]}

locations = line["locations"]
locations.insert(next(i for i, r in enumerate(locations) if r["id"] == "Sargent"), {"id": "Beet Loader", "distance": 83.3})
locations.append({"id": "Castroville", "distance": 107.5})
line["stations"]["Castroville"] = {}
coast["layout"]["tag table"] = copy.deepcopy(example["layout"]["tag table"])
coast["offices"] = copy.deepcopy(example["offices"])
coast["field units"] = copy.deepcopy(example["field units"])
speeds = example["layout"]["subdivision"]["Coast"]["line"]["Coast"]     # from Corporal east; the band west of it ended at an edge
line["passenger speed"] = {"V2": copy.deepcopy(speeds["passenger speed"]["V2"])}
line["freight speed"] = {"V3": {**copy.deepcopy(speeds["freight speed"]["V3"]), "from": {"at": "Corporal", "switch": "SW2"}}}

# A switch is named by its distance, and a name stands once on the line. Mack and Michael repeated 477 and 481; the two
# ends of the Gilroy siding are 777 and 781 (Roadmap section 6, item 29).
for place, switch, distance in (("Mack", "477", 48.3), ("Michael", "481", 48.5), ("Michael", "485", 48.7),
                                ("Gilroy Yard", "7", 77.7), ("Gilroy Yard", "8", 78.1)):
    places[place]["switch"][switch]["switch.distance"] = distance

# ---------------------------------------------------------------- part B: the recipe
ENDS = ("common", "normal", "reverse")
HIGH = {("Carnadero", "797", "reverse")}    # the leg to the Hollister Subdivision is another line's main track


def main_track(section):
    return any(re.fullmatch(r"T\d+", t) for t in section["tags"])


def recipe(place, only=None):
    rec = places[place]
    switches = rec["switch"]
    chosen = [s for s in switches if only is None or s in only]
    irj, mast, signal = rec.setdefault("irj", {}), rec.setdefault("mast", {}), rec.setdefault("signal", {})
    circuits, blocks = rec.setdefault("track circuit", {}), rec.setdefault("block", {})

    def number(s):
        return str(round(switches[s]["switch.distance"] * 10)) if "switch.distance" in switches[s] else s

    def new(table, letter):
        return f"{letter}{len(table) + 1}"

    def circuit(name, on=None):
        assert name not in circuits, (place, name)
        circuits[name] = {**({"on": on} if on else {}), "detector": "current-sensing"}
        blocks[name] = {"track circuits": [name]}

    leader = {s: s for s in chosen}
    for sid, s in list(rec["section"].items()):         # a crossover: one joint is its leg
        a, b = s["a"], s["b"]
        if not all(set(e) == {"switch", "end"} and e["end"] == "reverse" and e["switch"] in chosen
                   and "switch.distance" in switches[e["switch"]] for e in (a, b)) or main_track(s):
            continue
        x, y = a["switch"], b["switch"]
        if any({o["a"].get("switch"), o["b"].get("switch")} == {x, y} for i, o in rec["section"].items() if i != sid):
            continue                                    # the two ends of a siding
        lead, follower = (x, y) if switches[x]["switch.distance"] > switches[y]["switch.distance"] else (y, x)
        j = new(irj, "J")
        irj[j] = {"left": {"switch": x, "end": "reverse"}, "right": {"switch": y, "end": "reverse"}}
        switches[x]["reverse"], switches[y]["reverse"] = {"irj": j, "end": "left"}, {"irj": j, "end": "right"}
        del rec["section"][sid]
        for f in ("switch.authorization", "switch.distance", "location"):
            switches[follower].pop(f, None)
        switches[follower].update({"follows": lead, "switch.letter": "A"})
        leader[follower] = lead
    assert len(set(leader.values())) + sum(1 for s in leader if leader[s] != s) == len(chosen)

    signals = {}
    for s in chosen:                                    # the leaders first, so that a signal has its number in order
        if leader[s] == s:
            signals[s] = new(signal, "SG")
            signal[signals[s]] = {"signal.time": 2000}
    for s in chosen:
        lead = leader[s]
        name = f"{number(lead)}T{1 if lead == s else 2}"
        circuit(name)
        switches[s]["track circuits"] = [name]
        for end in ENDS:
            t = switches[s][end]
            if "section" not in t:
                continue
            at, sid, x = t.get("at", place), t["section"], t["end"]
            section = places[at]["section"][sid]
            back = section[x]
            assert back.get("at", at) == place and back.get("switch") == s and back["end"] == end, (place, s, end, back)
            j, m = new(irj, "J"), new(mast, "M")
            me, them = {"switch": s, "end": end}, {**({"at": at} if at != place else {}), "section": sid, "end": x}
            side, far = ("left", "right") if x == "a" else ("right", "left")    # the `a` end of a section is its left end
            irj[j] = {side: me, far: them, "masts": [m]}
            switches[s][end] = {"irj": j, "end": side}
            section[x] = {**({"at": place} if at != place else {}), "irj": j, "end": far}
            mast[m] = {"kind": "CONTROLLED", "signal": signals[lead], "direction": side, "heads": 2 if end == "common" else 1}
            if end == "reverse" and not main_track(section) and (place, s, end) not in HIGH:
                mast[m]["form"] = "dwarf"
    rec["control point"] = True
    coast["field units"][place] = {"interlockings": [place]}


TREATED = ("Delmas", "Mack", "Michael", "Lick", "Coyote", "Morgan Hill North", "Morgan Hill South", "Gilroy", "Gilroy Yard",
           "Luchessa", "Carnadero")
for p in TREATED:
    recipe(p, only=("7", "8") if p == "Gilroy Yard" else None)                  # the two ends of its siding; the ladder stays at level 1


def switch_at(place, end):
    """The number of the switch behind the joint that a section's end is at."""
    if "irj" not in end:
        return None
    at = end.get("at", place)
    for side in ("left", "right"):
        r = places[at]["irj"][end["irj"]].get(side, {})
        if "switch" in r:
            sw = places[at]["switch"][r["switch"]]
            lead = places[at]["switch"][sw["follows"]] if "follows" in sw else sw
            return round(lead["switch.distance"] * 10) if "switch.distance" in lead else None
    return None


USED = {n for r in places.values() for n in r.get("track circuit", {})}     # `between` is by the ID of a block: once on the line

for place, rec in places.items():                       # a track circuit on each section that ends at a joint
    if place in example["places"]:
        continue
    for sid, s in rec.get("section", {}).items():
        if not any("irj" in s[e] for e in ("a", "b")):
            continue
        circuits, blocks = rec.setdefault("track circuit", {}), rec.setdefault("block", {})
        n = switch_at(place, s["a"]) or switch_at(place, s["b"])
        name = next(f"{n + i}T" for i in range(1, 99) if f"{n + i}T" not in USED) if n else f"{sid}T"
        USED.add(name)
        circuits[name] = {"on": {"section": sid}, "detector": "current-sensing"}
        blocks[name] = {"track circuits": [name]}



def opaque(place):
    """The switches that state a distance, and their followers, get IDs that say nothing: the name is the distance's."""
    switches = places[place]["switch"]
    ids = {}
    for s, r in switches.items():
        if "switch.distance" in r or "follows" in r:
            ids[s] = f"SW{len(ids) + 1}"
    assert not set(ids.values()) & (set(switches) - set(ids))

    def walk(v, here):
        if isinstance(v, dict):
            if isinstance(v.get("switch"), str) and v.get("at", here) == place and v["switch"] in ids:
                v["switch"] = ids[v["switch"]]
            for x in v.values():
                walk(x, here)
        elif isinstance(v, list):
            for x in v:
                walk(x, here)

    for p, rec in places.items():
        walk(rec, p)
    walk(coast["layout"], None)
    for r in switches.values():
        if "follows" in r:
            r["follows"] = ids[r["follows"]]
    places[place]["switch"] = {ids.get(s, s): r for s, r in switches.items()}


for p in TREATED:
    opaque(p)

text = json.dumps(coast)
line["locations"] = [r for r in locations if not (r["id"].startswith("MP ") and text.count(json.dumps(r["id"])) == 1)]
order = ["version", "layout", "railroads", "rulebooks", "places", "offices", "field units", "derived"]
FILE.write_text(json.dumps({k: coast[k] for k in order}, indent=1) + "\n")
print("folded:", len(places), "places,", sum(len(r.get("mast", {})) for r in places.values()), "masts")
