"""It makes the switch at the east end of TK2 in Gilroy Caltrain Yard a switch with its own lever (2026-12-31).

TK2 is a yard track between two switches and no crossover: the follower 3A becomes switch 7, a dispatcher's switch,
and the two switches east of it become 9 and 11, so that the levers stay odd in the order of their columns.
Throwaway. Run once after yardorder.py; then tools/derive_model.py.

    uv run python prototypes/fileform2/yardlever.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
YARD = "Gilroy Caltrain Yard"
NEW = {"3A": "7", "7": "9", "9": "11"}
assert "3A" in places[YARD]["switch"], "already run"


def refs(value, here):
    if isinstance(value, list):
        return [refs(v, here) for v in value]
    if not isinstance(value, dict):
        return value
    out = {k: refs(v, here) for k, v in value.items()}
    if isinstance(value.get("switch"), str) and value.get("at", here) == YARD:
        out["switch"] = NEW.get(value["switch"], value["switch"])
    return out


def own(switch):
    if "follows" not in switch:
        return switch
    out = {}
    for field, value in switch.items():
        if field in ("follows", "switch.letter"):
            continue
        if field == "switch.operation":
            out["switch.authorization"] = "DISPATCHER"
        out[field] = value
    return out


for name in places:
    for kind, things in places[name].items():
        if name == YARD and kind == "switch":
            things = {NEW.get(k, k): own(refs(sw, name)) for k, sw in things.items()}
        else:
            things = refs(things, name)
        places[name][kind] = things
design["layout"] = refs(design["layout"], None)
FILE.write_text(json.dumps(design, indent=1) + "\n")
print(list(places[YARD]["switch"]))
