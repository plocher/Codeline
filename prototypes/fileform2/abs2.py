"""It puts an optical detector at each joint of an intermediate signal of the Coast (owner, 2026-12-30).

On a layout the detector at the joint sees rolling stock that the track circuits do not, such as cars with
plastic wheels. It is a track circuit of the joint's place with the odd number of the joint, 615T at 61.5, and
it is in the block on each side. Throwaway. Run once after abs.py; then tools/derive_model.py.

    uv run python prototypes/fileform2/abs2.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
assert "615T" not in places["Coyote"]["track circuit"], "already run"


def block_of(place, section):
    """(place, block) of the block whose track circuit is on that section."""
    tc = next(k for k, v in places[place]["track circuit"].items() if v.get("on") == {"section": section})
    return next(k for k, v in places[place]["block"].items() if tc in v["track circuits"])


count = 0
for here, p in places.items():
    for joint in p.get("irj", {}).values():
        masts = [m for m in joint.get("masts", []) if p["mast"][m]["kind"] == "PERMISSIVE"]
        if not masts:
            continue
        optical = masts[0][:-2] + "T"
        p["track circuit"][optical] = {"detector": "optical"}
        joint["track circuits"] = [optical]
        for side, front in (("left", False), ("right", True)):
            at = joint[side].get("at", here)
            circuits = places[at]["block"][block_of(at, joint[side]["section"])]["track circuits"]
            ref = optical if at == here else {"at": here, "track circuit": optical}
            circuits.insert(0, ref) if front else circuits.append(ref)
        count += 1
FILE.write_text(json.dumps(design, indent=1) + "\n")
print(count, "joints")
