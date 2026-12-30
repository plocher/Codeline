"""It makes Gilroy three interlockings, each with its own CODE button (owner, 2026-12-30). Throwaway.

Gilroy Yard is the switch at 76.9 and the six switches of the Caltrain yard. The siding east of it, called Gilroy
Interchange for now, has a control point at each end: Gilroy Interchange North (77.7) and Gilroy Interchange South
(78.1). The place Gilroy goes: the station Gilroy stays. Run once; then tools/derive_model.py.

    uv run python prototypes/fileform2/gilroy.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
NORTH, SOUTH = "Gilroy Interchange North", "Gilroy Interchange South"
assert NORTH not in places, "already run"

KINDS = ("section", "switch", "irj", "edge", "mast", "signal", "track circuit", "block")
# (place, kind, id) -> (place, id), for each thing that moves or is renamed.
MOVE = {}
for kind in KINDS:
    for key in places["Gilroy"].get(kind, {}):
        MOVE["Gilroy", kind, key] = ("Gilroy Yard", {"S1": "S13", "S2": "S14"}.get(key, key) if kind == "section" else key)
north = {"section": ["S10", "S11"], "switch": ["SW1"], "irj": ["J1", "J2", "J3"], "mast": ["M1", "M2", "M3"],
         "signal": ["SG1"], "track circuit": ["777T1", "778T", "779T"], "block": ["777T1", "778T", "779T"]}
south = {"section": ["S12"], "switch": ["SW2"], "irj": ["J4", "J5", "J6"], "mast": ["M4", "M5", "M6"],
         "signal": ["SG2"], "track circuit": ["781T1", "782T"], "block": ["781T1", "782T"]}
for place, things in ((NORTH, north), (SOUTH, south)):
    for kind, keys in things.items():
        for key in keys:
            MOVE["Gilroy Yard", kind, key] = (place, key)


def refs(value, here, home):
    """Every reference in a value, said from `home`, where it was said from `here`."""
    if isinstance(value, list):
        return [refs(v, here, home) for v in value]
    if not isinstance(value, dict):
        return value
    out = {k: refs(v, here, home) for k, v in value.items() if k != "at"}
    at = value.get("at", here)
    for kind in ("section", "switch", "irj", "edge"):
        if isinstance(value.get(kind), str):
            at, out[kind] = MOVE.get((at, kind, value[kind]), (at, value[kind]))
            return {**({"at": at} if at != home else {}), **out}
    return {**({"at": value["at"]} if "at" in value else {}), **out}


new = {}
for name, rec in places.items():
    for kind, things in rec.items():
        if kind not in KINDS:
            if name != "Gilroy":
                new.setdefault(name, {})[kind] = things
            continue
        for key, thing in things.items():
            home, to = MOVE.get((name, kind, key), (name, key))
            new.setdefault(home, {}).setdefault(kind, {})[to] = refs(thing, name, home)
for name, mile in ((NORTH, 77.7), (SOUTH, 78.1)):
    new[name] = {"location": {"line": "Coast", "location": name}, "control point": True, **new[name]}
order = [n for n in places if n != "Gilroy"]
order[order.index("Gilroy Yard") + 1:order.index("Gilroy Yard") + 1] = [NORTH, SOUTH]
design["places"] = {n: new[n] for n in order}

line = design["layout"]["subdivision"]["Coast"]["line"]["Coast"]
at = next(k for k, loc in enumerate(line["locations"]) if loc["id"] == "Gilroy Yard")
line["locations"][at + 1:at + 1] = [{"id": NORTH, "distance": 77.7}, {"id": SOUTH, "distance": 78.1}]
design["layout"] = refs(design["layout"], None, None)

units = design["field units"]
design["field units"] = {}
for name, unit in units.items():
    if name == "Gilroy":
        continue
    design["field units"][name] = unit
    if name == "Gilroy Yard":
        for more in (NORTH, SOUTH):
            design["field units"][more] = {"interlockings": [more]}

FILE.write_text(json.dumps(design, indent=1) + "\n")
