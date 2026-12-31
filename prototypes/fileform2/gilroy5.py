"""It numbers the levers of Gilroy Caltrain Yard odd, in the order of their columns on the machine (owner, 2026-12-30).

After switch 769, which its distance names, the columns are 1, 3, 2 with its follower 2A, 5 and 6. They become
1, 3, 5 with 5A, 7 and 9. The place keeps the order in which it lists its switches: the plan follows it.
Throwaway. Run once; then tools/derive_model.py.

    uv run python prototypes/fileform2/gilroy5.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
YARD = "Gilroy Caltrain Yard"
NEW = {"1": "1", "3": "3", "2": "5", "2A": "5A", "5": "7", "6": "9"}
assert "2A" in places[YARD]["switch"], "already run"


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
