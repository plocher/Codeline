"""It brings a design file to the form in which every end of the layout's track is an edge. Throwaway.

It runs after convert.py, on a file whose track still ends at a `bumper` and whose bands still name an end of the line,
and changes nothing in a file that is of the present form:

    uv run python prototypes/fileform2/edges.py tools/coast.design.json
    uv run python prototypes/fileform2/tracknames.py tools/coast.design.json
    uv run python prototypes/fileform2/threemains.py
    uv run python prototypes/fileform2/directions.py tools/coast.design.json
    uv run python tools/derive_model.py tools/coast.design.json -o tools/coast.design.json
    uv run python prototypes/fileform2/edges.py tools/spcoast.design.json
    uv run python prototypes/fileform2/tracknames.py tools/spcoast.design.json
    uv run python prototypes/fileform2/directions.py tools/spcoast.design.json
    uv run python tools/derive_model.py tools/spcoast.design.json -o tools/spcoast.design.json

  * A bumper becomes an edge with `leads to` null, under its own ID, or under the next free E<n> where its place has an
    edge of that ID. Every reference to it follows.
  * A line states neither `begins at` nor `ends at`. A band limit at an end of the line names what is there: LIMITS.
  * Of the Coast, what an edge says of the track beyond it is a label where it is no subdivision of the railroad: LABELS.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
ORDER = ("name", "track", "location", "leads to", "tags", "layer")      # the fields of an edge (File Form 6.1)
LABELS = ("Santa Clara", "Castroville", "Yard storage lead", "Watsonville Yard")
# (file, the end of its line) -> what a band names there: the one edge at Watsonville Junction, and the location at Shark,
# where three edges stand.
LIMITS = {("tools/coast.design.json", "left"): {"location": "Shark"},
          ("tools/coast.design.json", "right"): {"at": "Watsonville Junction", "edge": "E1"}}

name = sys.argv[1]
design = json.loads((ROOT / name).read_text())
places = design["places"]

# The ID of the edge that each bumper becomes.
NEW = {}
for place, rec in places.items():
    taken = set(rec.get("edge", {}))
    for old in rec.get("bumper", {}):
        new = old if old not in taken else next(f"E{n}" for n in range(1, len(taken) + 2) if f"E{n}" not in taken)
        taken.add(new)
        NEW[(place, old)] = new
        if new != old:
            print(f"{place}: bumper {old} is edge {new}")

for place, rec in places.items():
    edges = rec.get("edge", {}) | {NEW[(place, old)]: {**r, "leads to": None} for old, r in rec.pop("bumper", {}).items()}
    for r in edges.values():
        if name == "tools/coast.design.json" and r.get("leads to") in LABELS:
            r["name"] = r.pop("leads to")
    if edges:
        rec["edge"] = {k: {f: edges[k][f] for f in ORDER if f in edges[k]} for k in sorted(edges)}
        head = [k for k in rec if k in ("name", "location", "control point", "operator", "field", "office")]
        places[place] = {k: rec[k] for k in head + sorted(set(rec) - set(head))}


def follow(v, here):
    """Every reference to a bumper names its edge, in the same order of keys."""
    if isinstance(v, list):
        return [follow(x, here) for x in v]
    if not isinstance(v, dict):
        return v
    if isinstance(v.get("bumper"), str):
        return {"edge" if k == "bumper" else k: NEW[(v.get("at", here), x)] if k == "bumper" else x for k, x in v.items()}
    return {k: follow(x, here) for k, x in v.items()}


design = {k: follow(v, None) for k, v in design.items() if k not in ("places", "derived")} \
    | {"places": {p: follow(r, p) for p, r in places.items()}} | {k: design[k] for k in ("derived",) if k in design}
design = {k: design[k] for k in ("version", "layout", "railroads", "rulebooks", "places", "offices", "field units",
                                 "processors", "derived") if k in design}
for sub in design["layout"]["subdivision"].values():
    for line in sub["line"].values():
        line.pop("begins at", None)
        line.pop("ends at", None)
        for band in line.get("mains", {}).values():
            for end in ("from", "to"):
                if set(band[end]) == {"end"}:
                    band[end] = LIMITS[(name, band[end]["end"])]
(ROOT / name).write_text(json.dumps(design, indent=1, ensure_ascii=False) + "\n")
