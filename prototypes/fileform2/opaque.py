"""It gives the example file opaque IDs. Throwaway, beside corporal.py.

A switch that states a distance, its followers, its signal and the controlled masts of that signal have names that the
deriver gives (docs/DataModel.md 3.4). This script took the names out of their IDs, once: each such thing of
docs/examples/corporal.design.json got an ID that says nothing, `SW1`, `D1`, `SG1`, `M1`, a follower got its letter as
`switch.letter`, and every reference followed. Run tools/derive_model.py and corporal.py after it.

    uv run python prototypes/fileform2/opaque.py
"""

import json
import re
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "docs/examples/corporal.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
PREFIX = {"switch": "SW", "derail": "D", "signal": "SG", "mast": "M"}
CONTROLS = {"switch control": ("switch", "derail"), "signal control": ("signal",), "lock control": ("switch",)}

renames = {}                                            # (place, kind, old ID) -> new ID
for place, rec in design["places"].items():
    for kind, prefix in PREFIX.items():
        n = 0
        for name, r in rec.get(kind, {}).items():
            named = ("switch.distance" in r or "follows" in r) if kind in ("switch", "derail") else \
                kind == "signal" or r.get("kind") == "CONTROLLED"
            if named:
                n += 1
                renames[(place, kind, name)] = f"{prefix}{n}"
                if "follows" in r:
                    r["switch.letter"] = re.sub(r"^\d+", "", name)


def follow(v, here):
    """The value with every reference to a renamed thing changed. `here` is the place that an ID is read in."""
    if isinstance(v, list):
        return [renames.get((here, "mast", x), x) if isinstance(x, str) else follow(x, here) for x in v]
    if not isinstance(v, dict):
        return v
    at, out = v.get("at", here), {}
    for k, x in v.items():
        if isinstance(x, str) and k in PREFIX:
            out[k] = renames.get((at, k, x), x)
        elif isinstance(x, str) and k in CONTROLS:        # a control is named by the thing that it works
            out[k] = next((renames[(at, kind, x)] for kind in CONTROLS[k] if (at, kind, x) in renames), x)
        elif k == "follows" and isinstance(x, str):
            out[k] = renames.get((here, "switch", x), x)
        elif k in PREFIX and isinstance(x, dict) and here is not None and all(isinstance(r, dict) for r in x.values()) \
                and v is design["places"].get(here):
            out[k] = {renames.get((here, k, name), name): follow(r, here) for name, r in x.items()}
        else:
            out[k] = follow(x, here)
    return out


design["places"] = {place: follow(rec, place) for place, rec in design["places"].items()}
for part in design:
    if part != "places":
        design[part] = follow(design[part], None)
FILE.write_text(json.dumps(design))
print(f"{len(renames)} things have opaque IDs")
