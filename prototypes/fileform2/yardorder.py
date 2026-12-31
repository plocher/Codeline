"""It numbers the levers of Gilroy Caltrain Yard again, in the order of their columns on the ladder (2026-12-30).

Drawn as a ladder, the yard has the switch to TK1 and TK2 before the switch to TK3 and TK4: 5 becomes 3 with its
follower 3A, and 3 becomes 5. The place keeps the order in which it lists its switches. Throwaway. Run once after
yardsignals.py; then tools/derive_model.py.

    uv run python prototypes/fileform2/yardorder.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
YARD = "Gilroy Caltrain Yard"
NEW = {"5": "3", "5A": "3A", "3": "5"}
assert "5A" in places[YARD]["switch"], "already run"


def refs(value, here):
    if isinstance(value, list):
        return [refs(v, here) for v in value]
    if not isinstance(value, dict):
        return value
    out = {k: refs(v, here) for k, v in value.items()}
    if isinstance(value.get("switch"), str) and value.get("at", here) == YARD:
        out["switch"] = NEW.get(value["switch"], value["switch"])
    return out


for name in places:
    for kind, things in places[name].items():
        if name == YARD and kind == "switch":
            things = {NEW.get(k, k): {f: (NEW[v] if f == "follows" else refs(v, name)) for f, v in sw.items()}
                      for k, sw in things.items()}
        else:
            things = refs(things, name)
        places[name][kind] = things
design["layout"] = refs(design["layout"], None)
FILE.write_text(json.dumps(design, indent=1) + "\n")
print(list(places[YARD]["switch"]))
