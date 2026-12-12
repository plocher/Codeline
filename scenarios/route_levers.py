#!/usr/bin/env python3
"""Functional scenario: a route asks another signal's lever in that signal's own direction.

A mast's facing (LEFT or RIGHT) is a label within its own signal, as a lever's L and R are. Two
signals need not agree, and round a wye they cannot. So where a route depends on the lever of
another signal (no home signal stands between them), tools/station_file.py does not copy the
route's own direction: it finds the other lever's direction from the track.

Corporal as drawn has signals 828 and 830 agreeing. The scenario exchanges LEFT and RIGHT on
every mast of signal 828 (still consistent within 828) and expects the routes to follow.

Run from the repository root: uv run python scenarios/route_levers.py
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
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


def routes(model: dict) -> tuple[dict[str, str], list[str]]:
    """Corporal's routes: route name -> its levers= value; and the problems."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "project.json"
        path.write_text(json.dumps(model))
        lines, problems = station_file.build(path, "Corporal")
    out = {}
    for line in lines:
        if line.startswith("route "):
            words = line.split()
            out[words[1]] = next(w[len("levers="):] for w in words if w.startswith("levers="))
    return out, problems


drawn, problems = routes(MODEL)
check(not problems and drawn.get("828EA-827N-829N") == "828:RIGHT,830:RIGHT",
      "as drawn, the route from 828EA asks its own lever 828 RIGHT and lever 830 RIGHT")
check(drawn.get("830WAB-829N-827N") == "830:LEFT,828:LEFT",
      "as drawn, the route from 830WAB asks its own lever 830 LEFT and lever 828 LEFT")

model = copy.deepcopy(MODEL)
for a in model["interlockings"]["Corporal"]["appliances"].values():
    if a.get("given", {}).get("Appliance") == "mast" and a["given"].get("signal") == "828":
        a["relations"]["facing"] = OTHER[a["relations"]["facing"]]
turned, problems = routes(model)
if problems:
    print(f"        problems: {problems}")
check(not problems, "with LEFT and RIGHT exchanged on every mast of signal 828, the station file still derives")
check(turned.get("828EA-827N-829N") == "828:LEFT,830:RIGHT",
      "the route from 828EA then asks its own lever 828 LEFT, and lever 830 still RIGHT")
check(turned.get("830WAB-829N-827N") == "830:LEFT,828:RIGHT",
      "the route from 830WAB then asks its own lever 830 LEFT, and lever 828 RIGHT: the two levers disagree by design")
check({k: v for k, v in turned.items() if "828" not in v} == {k: v for k, v in drawn.items() if "828" not in v},
      "no route that does not depend on lever 828 changes")

model = copy.deepcopy(MODEL)
del model["interlockings"]["Corporal"]["appliances"]["830EAB"]["relations"]["facing"]
_, problems = routes(model)
check(any("830EAB states no facing" in p for p in problems),
      "a route that depends on the lever of a mast with no stated facing is reported, not guessed")

print("PASS" if not failures else f"FAIL ({failures})")
sys.exit(1 if failures else 0)
