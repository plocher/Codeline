"""It states level 2 east of Sargent in the example file: joints, track circuits, blocks, signals and masts. Throwaway.

Every dispatcher's switch has a track circuit of its own between insulated joints at its ends, and a home signal:
a mast of two heads that faces the points, and a mast of one head on each leg (a dwarf on a yard leg). The two main
tracks east of Logan are two main tracks, signalled both ways: the band states no current of traffic. The yard legs
stay dark. Run once; then tools/derive_model.py and prototypes/fileform2/corporal.py.

    uv run python prototypes/fileform2/east2.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "docs/examples/corporal.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
assert "irj" not in places["Logan"], "already run"

for track in design["layout"]["subdivision"]["Coast"]["line"]["Coast"]["mains"]["M5"]["main tracks"]:
    track.pop("current of traffic", None)


def ref(place, here, thing):
    """The reference to a thing `(place, kind, id, end)`, as a record of `here` writes it."""
    at, kind, key, end = thing
    return {**({"at": at} if at != here else {}), kind: key, "end": end}


def joint(place, key, left, right, signal=None, direction=None, heads=1, dwarf=False):
    """An insulated joint between two things, with the mast of a signal that stands at it. Each side is
    `(place, kind, id, end)`; the record of each side is made to name the joint."""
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


L, A, Y, J = "Logan", "Aromas", "Watsonville Yard", "Watsonville Junction"

# Logan: 895, where one main track becomes two.
joint(L, "J1", ("Sargent", "section", "S2", "b"), (L, "switch", "SW1", "common"), "SG1", "right", 2)
joint(L, "J2", (L, "switch", "SW1", "normal"), (L, "section", "S1", "a"), "SG1", "left")
joint(L, "J3", (L, "switch", "SW1", "reverse"), (L, "section", "S2", "a"), "SG1", "left")
circuit(L, "895T1", switches=["SW1"])
circuit(L, "896T", "S1")
circuit(L, "897T", "S2")

# Aromas: two crossovers from the upper main track to the lower, each a signal of four masts.
for n, (lead, follow, leg, west_up, east_up, west_low, east_low, name) in enumerate((
        ("SW1", "SW2", "S2", (L, "section", "S1", "b"), (A, "section", "S1", "a"), (L, "section", "S2", "b"), (A, "section", "S3", "a"), "905"),
        ("SW3", "SW4", "S4", (A, "section", "S1", "b"), (A, "section", "S5", "a"), (A, "section", "S3", "b"), (A, "section", "S6", "a"), "951"))):
    sg, k = f"SG{n + 1}", 4 * n
    joint(A, f"J{k + 1}", west_up, (A, "switch", lead, "common"), sg, "right", 2)
    joint(A, f"J{k + 2}", (A, "switch", lead, "normal"), east_up, sg, "left")
    joint(A, f"J{k + 3}", west_low, (A, "switch", follow, "normal"), sg, "right")
    joint(A, f"J{k + 4}", (A, "switch", follow, "common"), east_low, sg, "left", 2)
    circuit(A, f"{name}T1", leg, switches=[lead])
    circuit(A, f"{name}T2", switches=[follow])
circuit(A, "906T", "S1")
circuit(A, "907T", "S3")
circuit(A, "952T", "S5")
circuit(A, "950T", "S6")

# Watsonville Yard: 953 and 971 to the yard, each with a dwarf on its yard leg.
joint(Y, "J1", (A, "section", "S6", "b"), (Y, "switch", "SW1", "common"), "SG1", "right", 2)
joint(Y, "J2", (Y, "switch", "SW1", "normal"), (Y, "section", "S3", "a"), "SG1", "left")
joint(Y, "J3", (Y, "switch", "SW1", "reverse"), (Y, "section", "S1", "b"), "SG1", "left", dwarf=True)
joint(Y, "J4", (Y, "section", "S3", "b"), (Y, "switch", "SW2", "normal"), "SG2", "right")
joint(Y, "J5", (Y, "switch", "SW2", "common"), (Y, "section", "S4", "a"), "SG2", "left", 2)
joint(Y, "J6", (Y, "section", "S2", "b"), (Y, "switch", "SW2", "reverse"), "SG2", "right", dwarf=True)
circuit(Y, "953T1", switches=["SW1"])
circuit(Y, "971T1", switches=["SW2"])
circuit(Y, "954T", "S3")
circuit(Y, "972T", "S4")

# Watsonville Junction: 973, where the two main tracks become one.
joint(J, "J1", (J, "switch", "SW1", "common"), (J, "section", "S1", "b"), "SG1", "left", 2)
joint(J, "J2", (A, "section", "S5", "b"), (J, "switch", "SW1", "normal"), "SG1", "right")
joint(J, "J3", (Y, "section", "S4", "b"), (J, "switch", "SW1", "reverse"), "SG1", "right")
circuit(J, "973T1", switches=["SW1"])
circuit(J, "974T", "S1")

FILE.write_text(json.dumps(design, indent=1))
