"""It signals the four tracks of Gilroy Caltrain Yard (owner, 2026-12-30).

The dwarf on the lead, behind switch 769, goes with its joint and its track circuit. Each of the four yard tracks
has an insulated joint at its west end, behind the ladder, with a dwarf of signal 770 that lets its train leave.
The three switches of the ladder are then inside the signals, in the OS section of switch 769. Throwaway. Run
once; then tools/derive_model.py.

    uv run python prototypes/fileform2/yardsignals.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
yard = design["places"]["Gilroy Caltrain Yard"]
assert "J3" in yard["irj"] and "M3" in yard["mast"], "already run"

# The lead: switch 769's reverse end meets the section to the ladder with no joint between.
del yard["irj"]["J3"], yard["mast"]["M3"], yard["track circuit"]["771T"], yard["block"]["771T"]
yard["switch"]["SW1"]["reverse"] = {"section": "S14", "end": "a"}
yard["section"]["S14"]["a"] = {"switch": "SW1", "end": "reverse"}

# A joint and a dwarf at the west end of each yard track, in the order of the tracks from the main track.
for n, (switch, end, section) in enumerate((("3", "reverse", "S7"), ("3", "normal", "S6"), ("5", "reverse", "S5"), ("5", "normal", "S4")), 3):
    assert yard["section"][section]["a"] == {"switch": switch, "end": end}
    joint = next(f"J{k}" for k in range(1, 99) if f"J{k}" not in yard["irj"])
    mast = f"M{n}"
    yard["irj"][joint] = {"left": {"switch": switch, "end": end}, "right": {"section": section, "end": "a"}, "masts": [mast]}
    yard["mast"][mast] = {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 1, "form": "dwarf"}
    yard["switch"][switch][end] = {"irj": joint, "end": "left"}
    yard["section"][section]["a"] = {"irj": joint, "end": "right"}
for switch in ("1", "3", "5"):
    yard["switch"][switch]["track circuits"] = ["769T1"]
FILE.write_text(json.dumps(design, indent=1) + "\n")
