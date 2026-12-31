"""It makes the platforms of San Jose those of the owner's sheet (2026-12-30).

The platform of Track 1, 1150 feet, stands above it: on the left, looking toward rising distance. Four island
platforms each serve the two tracks beside them: 740 feet for Tracks 2 and 3, 1200 for 4 and 5, 1255 for 6 and 7,
1255 for 8 and 9. A platform of two sections states no side. Throwaway. Run once; then tools/derive_model.py.

    uv run python prototypes/fileform2/sanjose.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
station = design["layout"]["subdivision"]["Coast"]["line"]["Coast"]["stations"]["San Jose"]
old = station["platforms"]
assert "P2" in old, "already run"
new = {}
for upper, lower in (("P1", "P2"), ("P3", "P4"), ("P5", "P6"), ("P7", "P8")):
    assert old[upper]["length"] == old[lower]["length"]
    new[upper] = {"sections": old[upper]["sections"] + old[lower]["sections"], "length": old[upper]["length"]}
new["P9"] = {**old["P9"], "side": "left"}
station["platforms"] = new
FILE.write_text(json.dumps(design, indent=1) + "\n")
