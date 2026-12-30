"""It takes the example file past Watsonville Junction: a wye to the Santa Cruz Branch, and Castroville. Throwaway.

It also takes the made-up wiring east of Sargent out again: a design is complete at level 3, and the places east of
Sargent state no processor (owner, 2026-12-30). Run once; then tools/derive_model.py and
prototypes/fileform2/corporal.py.

    uv run python prototypes/fileform2/east4.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "docs/examples/corporal.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
assert "Castroville" not in places, "already run"

# Level 4 east of Sargent goes out: the four processors, and what the office got for those places.
EAST = ["Logan", "Aromas", "Watsonville Yard", "Watsonville Junction"]
for name in EAST:
    design["processors"].pop(name)
south = design["processors"]["SouthCTC"]
for part in ("devices", "elements"):
    south[part] = [d for d in south[part] if d["serves"].get("at") not in EAST and d["serves"].get("code") not in EAST]
for chip in ("0x1D", "0x1E", "0x1F", "0x20", "0x21"):
    south["chips"].pop(chip)


def ref(place, here, thing):
    at, kind, key, end = thing
    return {**({"at": at} if at != here else {}), kind: key, "end": end}


def joint(place, key, left, right, signal=None, direction=None, heads=1, dwarf=False):
    """An insulated joint between two things, with the mast of a signal that stands at it."""
    rec = places[place]
    irj = rec.setdefault("irj", {})
    irj[key] = {"left": ref(place, place, left), "right": ref(place, place, right)}
    for side, (at, kind, name, end) in (("left", left), ("right", right)):
        places[at][kind][name][end] = ref(place, at, (place, "irj", key, side))
    if signal:
        mast = f"M{len(rec.setdefault('mast', {})) + 1}"
        rec["mast"][mast] = {"kind": "CONTROLLED", "signal": signal, "direction": direction, "heads": heads,
                             **({"form": "dwarf"} if dwarf else {})}
        irj[key]["masts"] = [mast]
        rec.setdefault("signal", {}).setdefault(signal, {"signal.time": 2000})


def circuit(place, name, section=None, switches=()):
    rec = places[place]
    rec.setdefault("track circuit", {})[name] = {**({"on": {"section": section}} if section else {}), "detector": "current-sensing"}
    rec.setdefault("block", {})[name] = {"track circuits": [name]}
    for sw in switches:
        rec["switch"][sw]["track circuits"] = [name]


def switch(place, key, distance, hand):
    places[place].setdefault("switch", {})[key] = {
        "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": hand,
        "tags": ["Coast", "main track"], "switch.distance": distance, "switch.size": "MEDIUM"}


def section(place, key, tags, **more):
    places[place].setdefault("section", {})[key] = {"tags": tags, **more}


def edge(place, key, name, sec, tags):
    places[place].setdefault("edge", {})[key] = {"name": name, "track": {"section": sec, "end": "a"}, "tags": tags}
    places[place]["section"][sec]["a"] = {"edge": key}


Y, J, C = "Watsonville Yard", "Watsonville Junction", "Castroville"
MAIN8, MAIN9 = ["Coast", "main track", "T8"], ["Coast", "main track", "T9"]
BRANCH = ["Coast", "Santa Cruz Branch"]

# Watsonville Junction. The end of double track, 973, moves to 97.9 and becomes 979: the wye takes 973, 975 and 977.
jct = places[J]
jct["switch"]["SW1"]["switch.distance"] = 97.9
for old, new in (("973T1", "979T1"), ("974T", "980T")):
    for kind in ("track circuit", "block"):
        jct[kind][new] = jct[kind].pop(old)
    jct["block"][new]["track circuits"] = [new]
jct["switch"]["SW1"]["track circuits"] = ["979T1"]
jct["section"]["S1"]["tags"] = MAIN9
del jct["edge"]

# The wye stands on Main 1, the track of 972T: SW2 and SW3 on the main track, their reverse legs down to SW4.
switch(J, "SW2", 97.3, "RH")
switch(J, "SW3", 97.5, "LH")
switch(J, "SW4", 97.7, "RH")
jct["switch"]["SW4"]["tags"] = BRANCH
section(J, "S2", MAIN8)                  # the base of the wye, between SW2 and SW3
section(J, "S3", MAIN8)                  # from SW3 to 979
section(J, "S4", BRANCH)                 # the west leg
section(J, "S5", BRANCH)                 # the east leg, which turns around: both its ends are the left side of a joint
section(J, "S6", BRANCH)                 # the tail, to Santa Cruz
joint(J, "J4", (Y, "section", "S4", "b"), (J, "switch", "SW2", "common"), "SG2", "right", 2)
joint(J, "J5", (J, "switch", "SW2", "normal"), (J, "section", "S2", "a"), "SG2", "left")
joint(J, "J6", (J, "switch", "SW2", "reverse"), (J, "section", "S4", "a"), "SG2", "left", dwarf=True)
joint(J, "J7", (J, "section", "S2", "b"), (J, "switch", "SW3", "normal"), "SG3", "right")
joint(J, "J8", (J, "switch", "SW3", "common"), (J, "section", "S3", "a"), "SG3", "left", 2)
joint(J, "J9", (J, "section", "S5", "a"), (J, "switch", "SW3", "reverse"), "SG3", "right", dwarf=True)
jct["irj"]["J3"]["left"] = {"section": "S3", "end": "b"}
jct["section"]["S3"]["b"] = {"irj": "J3", "end": "left"}
joint(J, "J10", (J, "section", "S4", "b"), (J, "switch", "SW4", "normal"), "SG4", "right")
joint(J, "J11", (J, "section", "S5", "b"), (J, "switch", "SW4", "reverse"), "SG4", "right")
joint(J, "J12", (J, "switch", "SW4", "common"), (J, "section", "S6", "b"), "SG4", "left", 2)
edge(J, "E1", "Santa Cruz", "S6", BRANCH)
circuit(J, "973T1", switches=["SW2"])
circuit(J, "975T1", switches=["SW3"])
circuit(J, "977T1", switches=["SW4"])
circuit(J, "974T", "S2")
circuit(J, "976T", "S3")
circuit(J, "973T", "S4")
circuit(J, "975T", "S5")
circuit(J, "978T", "S6")

# Castroville: a siding from 106.7 to 108.1, then the junction with the Monterey Branch at 108.3.
places[C] = {}
switch(C, "SW1", 106.7, "RH")
switch(C, "SW2", 108.1, "LH")
switch(C, "SW3", 108.3, "RH")
section(C, "S1", MAIN9)
section(C, "S2", ["Coast", "siding"], name="Siding")
section(C, "S3", MAIN9)
section(C, "S4", MAIN9)
section(C, "S5", ["Coast", "Monterey Branch"])
joint(C, "J1", (J, "section", "S1", "a"), (C, "switch", "SW1", "common"), "SG1", "right", 2)
joint(C, "J2", (C, "switch", "SW1", "normal"), (C, "section", "S1", "a"), "SG1", "left")
joint(C, "J3", (C, "switch", "SW1", "reverse"), (C, "section", "S2", "a"), "SG1", "left", dwarf=True)
joint(C, "J4", (C, "section", "S1", "b"), (C, "switch", "SW2", "normal"), "SG2", "right")
joint(C, "J5", (C, "section", "S2", "b"), (C, "switch", "SW2", "reverse"), "SG2", "right", dwarf=True)
joint(C, "J6", (C, "switch", "SW2", "common"), (C, "section", "S3", "a"), "SG2", "left", 2)
joint(C, "J7", (C, "section", "S3", "b"), (C, "switch", "SW3", "common"), "SG3", "right", 2)
joint(C, "J8", (C, "switch", "SW3", "normal"), (C, "section", "S4", "b"), "SG3", "left")
joint(C, "J9", (C, "switch", "SW3", "reverse"), (C, "section", "S5", "b"), "SG3", "left")
edge(C, "E1", "Salinas", "S4", ["Coast", "main track"])
edge(C, "E2", "Monterey", "S5", ["Coast", "Monterey Branch"])
circuit(C, "1067T1", switches=["SW1"])
circuit(C, "1081T1", switches=["SW2"])
circuit(C, "1083T1", switches=["SW3"])
circuit(C, "1068T", "S1")
circuit(C, "1069T", "S2")
circuit(C, "1082T", "S3")
circuit(C, "1084T", "S4")
circuit(C, "1085T", "S5")

line = design["layout"]["subdivision"]["Coast"]["line"]["Coast"]
line["locations"].append({"id": C, "distance": 107.5})
line["stations"][C] = {}
line["mains"]["M5"]["to"] = {"at": J, "switch": "SW1"}
line["mains"]["M6"] = {"from": {"at": J, "switch": "SW1"}, "to": {"at": C, "edge": "E1"}, "main tracks": [{"id": "T9"}]}
for band in ("passenger speed", "freight speed"):
    for v in line[band].values():
        if v["to"] == {"at": J, "edge": "E1"}:
            v["to"] = {"at": C, "edge": "E1"}
design["field units"][C] = {"interlockings": [C]}

FILE.write_text(json.dumps(design, indent=1) + "\n")
