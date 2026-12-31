"""It takes the example file east of Sargent: Logan, Aromas, Watsonville Yard and Watsonville Junction. Throwaway.

The track is that of tools/coast.design.json, level 1. The switches get IDs that say nothing and keep their distances.
The two crossovers become gangs: the switch nearer Watsonville Junction on the upper main track leads, and the other
end follows it with the letter A. Run once; then tools/derive_model.py and prototypes/fileform2/corporal.py.

    uv run python prototypes/fileform2/east.py
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
FILE = ROOT / "docs/examples/corporal.design.json"
coast = json.loads((ROOT / "tools/coast.design.json").read_text())
design = json.loads(FILE.read_text())
design.pop("derived", None)

IDS = {("Logan", "895"): "SW1", ("Aromas", "905"): "SW1", ("Aromas", "903"): "SW2",
       ("Watsonville Yard", "951"): "SW1", ("Watsonville Yard", "949"): "SW2", ("Watsonville Yard", "953"): "SW3",
       ("Watsonville Yard", "973"): "SW4", ("Watsonville Junction", "973"): "SW1"}
FOLLOWS = {("Aromas", "SW2"): "SW1", ("Watsonville Yard", "SW2"): "SW1"}


def renamed(v, place):
    if isinstance(v, list):
        return [renamed(x, place) for x in v]
    if not isinstance(v, dict):
        return v
    v = {k: renamed(x, place) for k, x in v.items()}
    at = v.get("at", place)
    if isinstance(v.get("switch"), str) and (at, v["switch"]) in IDS:
        v["switch"] = IDS[(at, v["switch"])]
    if v.get("at") == "Corporal" and v.get("section") == "S1":       # the Coast's single track from Corporal
        v.update(at="Sargent", section="S2")
    return v


for place in ("Logan", "Aromas", "Watsonville Yard", "Watsonville Junction"):
    rec = renamed(copy.deepcopy(coast["places"][place]), place)
    rec["switch"] = {IDS[(place, k)]: v for k, v in rec["switch"].items()}
    for name, sw in rec["switch"].items():
        sw.pop("location", None)
        sw.pop("switch.speed.reverse", None)
        sw.setdefault("switch.size", "MEDIUM")
        if (place, name) in FOLLOWS:
            sw.pop("switch.authorization"), sw.pop("switch.distance")
            sw.update({"follows": FOLLOWS[(place, name)], "switch.letter": "A"})
    design["places"][place] = rec

sargent = design["places"]["Sargent"]
sargent.pop("edge")
sargent["section"]["S2"]["b"] = {"at": "Logan", "switch": "SW1", "end": "common"}
for place in ("Corporal", "Sargent", "Logan", "Aromas", "Watsonville Yard", "Watsonville Junction"):
    rec = design["places"][place]             # where a dispatcher controls something, the place is a control point
    rec.pop("control point", None)
    design["places"][place] = {**({"location": rec.pop("location")} if "location" in rec else {}), "control point": True, **rec}

line = design["layout"]["subdivision"]["Coast"]["line"]["Coast"]
there = coast["layout"]["subdivision"]["Coast"]["line"]["Coast"]
have = {spot["id"] for spot in line["locations"]}
line["locations"] += [spot for spot in there["locations"] if spot["distance"] > 83.6 and spot["id"] not in have
                      and spot["id"] not in ("MP 89.6", "MP 97.4")]
for station in ("Logan", "Aromas", "Watsonville Junction"):
    line["stations"][station] = {}
east = {"at": "Watsonville Junction", "edge": "E1"}
line["mains"]["M3"]["to"] = {"at": "Logan", "switch": "SW1"}
line["mains"]["M5"] = {"from": {"at": "Logan", "switch": "SW1"}, "to": east, "main tracks": there["mains"]["M5"]["main tracks"]}
for band in ("passenger speed", "freight speed"):
    for b in line[band].values():
        if b["to"] == {"at": "Sargent", "edge": "E1"}:
            b["to"] = east
for place in ("Logan", "Aromas", "Watsonville Yard", "Watsonville Junction"):   # the tags of the example's main tracks
    for sec in design["places"][place]["section"].values():
        sec["tags"] = [{"T6": "T4"}.get(t, t) for t in sec["tags"]]

FILE.write_text(json.dumps(design, indent=1))
