"""It states the current of traffic on each main track, and takes the kind from each band of main tracks. Throwaway.

It runs after tracknames.py and, for the Coast, threemains.py, and before the deriver. Those two refuse a file that this program
has written. A second run changes nothing:

    uv run python prototypes/fileform2/directions.py tools/coast.design.json
    uv run python tools/derive_model.py tools/coast.design.json -o tools/coast.design.json
    uv run python prototypes/fileform2/directions.py tools/spcoast.design.json
    uv run python tools/derive_model.py tools/spcoast.design.json -o tools/spcoast.design.json

  * A band of `mains` has no `is`, and its `current of traffic` table goes onto the entries of its main tracks.
  * On the Coast, from Luchessa and from Logan, the current is left on Main 2 and right on Main 1: CURRENTS (owner, 2026-12-25).
  * A band of `method` that says `Current of Traffic` goes, and the stretch is under the method of the subdivision.

A band of `Double` whose currents neither the file nor CURRENTS states stops the program.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
CURRENTS = {("tools/coast.design.json", "M3"): {"Main 2": "left", "Main 1": "right"},
            ("tools/coast.design.json", "M5"): {"Main 2": "left", "Main 1": "right"}}

name = sys.argv[1]
design = json.loads((ROOT / name).read_text())
for sub in design["layout"]["subdivision"].values():
    for line in sub["line"].values():
        for bid, band in line.get("mains", {}).items():
            kind, table = band.pop("is", None), band.pop("current of traffic", {})
            for track in band["main tracks"]:
                way = table.get(track["id"]) or CURRENTS.get((name, bid), {}).get(track.get("name"))
                if way:
                    track["current of traffic"] = way
                elif kind == "Double":
                    sys.exit(f"{name}: {bid} is `Double`, and nothing states the current of traffic of {track['id']}")
        methods = {a: b for a, b in line.pop("method", {}).items() if b["is"] != "Current of Traffic"}
        if methods:
            line["method"] = methods
(ROOT / name).write_text(json.dumps(design, indent=1, ensure_ascii=False) + "\n")
