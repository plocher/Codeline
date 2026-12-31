"""It states the side of each platform of the Coast that serves one section (owner, 2026-12-30).

The plan drew each below its track, and the owner has them in the right places there: below the track is the
right side, looking toward rising distance. Throwaway. Run once; then tools/derive_model.py.

    uv run python prototypes/fileform2/sides.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
count = 0
for sub in design["layout"]["subdivision"].values():
    for line in sub["line"].values():
        for station in line["stations"].values():
            for p in station.get("platforms", {}).values():
                if len(p.get("sections", [])) == 1 and "side" not in p:
                    p["side"] = "right"
                    count += 1
assert count, "already run"
FILE.write_text(json.dumps(design, indent=1) + "\n")
print(count, "platforms")
