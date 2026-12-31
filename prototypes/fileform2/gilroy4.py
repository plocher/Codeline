"""It makes the crossover from TK1 to TK3 in Gilroy Caltrain Yard one lever (owner, 2026-12-30). Throwaway.

Switch 4 follows switch 2 and is 2A. Run once, after gilroy3.py; then tools/derive_model.py.

    uv run python prototypes/fileform2/gilroy4.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
yard = design["places"]["Gilroy Caltrain Yard"]
assert "2A" not in yard["switch"], "already run"


def refs(value):
    if isinstance(value, list):
        return [refs(v) for v in value]
    if not isinstance(value, dict):
        return value
    out = {k: refs(v) for k, v in value.items()}
    if value.get("switch") == "4" and "at" not in value:
        out["switch"] = "2A"
    return out


for kind in [k for k, v in yard.items() if isinstance(v, dict) and k != "location"]:
    yard[kind] = refs(yard[kind])
switches = {}
for key, sw in yard["switch"].items():
    if key == "4":
        sw.pop("switch.authorization")
        key, sw = "2A", {**sw, "follows": "2", "switch.letter": "A"}
    switches[key] = sw
yard["switch"] = switches
FILE.write_text(json.dumps(design, indent=1) + "\n")
