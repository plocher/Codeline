"""It puts the Gilroy places where the owner has them on the line (2026-12-30). Throwaway.

Gilroy Yard, the Caltrain yard, is a bit after 76.3: 76.35 here. The siding Gilroy Interchange is one location at
77.46, and its two control points both name it. Lonoke is a station between Rucker and Gilroy; its distance is not
known yet. Run once, after gilroy.py; then tools/derive_model.py.

    uv run python prototypes/fileform2/gilroy2.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
line = design["layout"]["subdivision"]["Coast"]["line"]["Coast"]
assert "Lonoke" not in line["stations"], "already run"

GONE = ("Gilroy Interchange North", "Gilroy Interchange South", "Gilroy Yard")
locs = [l for l in line["locations"] if l["id"] not in GONE]
at = next(k for k, l in enumerate(locs) if l["id"] == "Gilroy")
locs[at:at] = [{"id": "Lonoke"}, {"id": "Gilroy Yard", "distance": 76.35}]
locs[at + 3:at + 3] = [{"id": "Gilroy Interchange", "distance": 77.46}]
line["locations"] = locs

stations = {}
for name, rec in line["stations"].items():
    if name == "Gilroy":
        stations["Lonoke"] = {}
    stations[name] = rec
line["stations"] = stations

for place in GONE[:2]:
    design["places"][place]["location"]["location"] = "Gilroy Interchange"

FILE.write_text(json.dumps(design, indent=1) + "\n")
