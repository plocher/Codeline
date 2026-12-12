#!/usr/bin/env python3
"""Functional scenario: a route against the current of traffic is dropped by the way it leaves
on the drawing, not by its mast's facing.

A GCOR rule 9.14 sign states the current of traffic on a track as a direction on the drawing,
LEFT or RIGHT. A mast's facing is a label within its own signal and need not be the direction
its train moves on the drawing (round a wye it cannot always be). So tools/station_file.py
compares the sign with the drawn run of track beyond the route's exit joint.

Corporal as drawn drops the route from 830WAB over 829 reversed: it leaves to the left into
820T, whose current of traffic is RIGHT.

Run from the repository root: uv run python scenarios/route_current_of_traffic.py
"""
import copy
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import station_file  # noqa: E402

MODEL = json.loads((ROOT / "tools" / "spcoast.layout.json").read_text())
OTHER = {"LEFT": "RIGHT", "RIGHT": "LEFT"}
DROPPED = "no route 830WAB-829R because it exits into Christopher:820T"
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


def build(model: dict) -> tuple[set[str], list[str], list[str]]:
    """Corporal's station file: the names of its routes, its lines, and the problems."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "project.json"
        path.write_text(json.dumps(model))
        lines, problems = station_file.build(path, "Corporal")
    return {l.split()[1] for l in lines if l.startswith("route ")}, lines, problems


drawn, lines, problems = build(MODEL)
check(not problems and "830WAB-829R" not in drawn and any(DROPPED in l for l in lines),
      "as drawn, the route from 830WAB over 829 reversed is dropped: it leaves to the left into 820T, current RIGHT")
check("830WAB-829N-827N" in drawn,
      "as drawn, the route from 830WAB over 829 normal is kept: it leaves to the left into 819T, current LEFT")

model = copy.deepcopy(MODEL)
for a in model["interlockings"]["Corporal"]["appliances"].values():
    if a.get("given", {}).get("Appliance") == "mast" and a["given"].get("signal") == "830":
        a["relations"]["facing"] = OTHER[a["relations"]["facing"]]
turned, lines, problems = build(model)
if problems:
    print(f"        problems: {problems}")
check(not problems and turned == drawn and any(DROPPED in l for l in lines),
      "with LEFT and RIGHT exchanged on every mast of signal 830, the same routes are kept and dropped")

model = copy.deepcopy(MODEL)
for p in model["interlockings"]["Corporal"]["track"]["policies"]:
    if p["given"].get("Kind") == "GCOR_RULE_9_14":
        p["given"]["Direction"] = OTHER[p["given"]["Direction"]]
swapped, lines, problems = build(model)
check("830WAB-829R" in swapped and "830WAB-829N-827N" not in swapped,
      "with the two signs' directions exchanged, the other of the two routes from 830WAB is the one dropped")

model = copy.deepcopy(MODEL)
model["interlockings"]["Corporal"]["geometry"]["track"] = []
_, _, problems = build(model)
check(any("the drawing does not say which way the route leaves" in p for p in problems),
      "with no track drawn, a route into a track with a current of traffic is reported, not guessed")

print("PASS" if not failures else f"FAIL ({failures})")
sys.exit(1 if failures else 0)
