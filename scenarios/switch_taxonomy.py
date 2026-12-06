#!/usr/bin/env python3
"""Functional scenario: a switch that states who may ask for its points and how they move is
taken at its word.

tools/station_file.py reads given.Authorization and given.Operation of a switch when the layout
file states them, and does not read its Style. A switch that states neither is still read from
Style (STOPGAP switch.taxonomy), which is what the drawings carry today.

Run from the repository root: uv run python scenarios/switch_taxonomy.py
"""
import copy
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import station_file  # noqa: E402

PROJECT = ROOT / "tools" / "spcoast.layout.json"
MODEL = json.loads(PROJECT.read_text())
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


def build(given: dict, switch: str = "829", drop_style: bool = True):
    """Corporal's station file with `given` stated on one switch: (its switch line, the problems)."""
    model = copy.deepcopy(MODEL)
    g = model["interlockings"]["Corporal"]["appliances"][switch]["given"]
    if drop_style:
        g.pop("Style", None)
    g.update(given)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "project.json"
        path.write_text(json.dumps(model))
        lines, problems = station_file.build(path, "Corporal")
    return next((l for l in lines if l.startswith(f"switch {switch} ")), None), problems


def says(problems: list[str], text: str) -> bool:
    ok = any(text in p for p in problems)
    if not ok:
        print(f"        got: {problems}")
    return ok


today, problems = build({}, drop_style=False)
check(not problems and today.startswith("switch 829 controlled spring "),
      "829 as drawn (Style 'powered, spring') is controlled and spring, by the stopgap")

line, problems = build({"Authorization": "controlled", "Operation": "spring"})
check(not problems and line == today,
      "829 with the two properties stated and no Style gives the same switch record")

line, problems = build({"Authorization": "controlled", "Operation": "power"}, drop_style=False)
check(not problems and line.startswith("switch 829 controlled power "),
      "where both are stated, the two properties win and Style is not read")

line, problems = build({"Authorization": "uncontrolled", "Operation": "power"}, switch="1")
check(not problems and line.startswith("switch 1 uncontrolled power "),
      "switch 1 stated uncontrolled and power is the crew's, with its motor")

check(says(build({"Authorization": "controlled"})[1], "Authorization 'controlled' and Operation None must be one of"),
      "one property without the other is a problem")
check(says(build({"Authorization": "powered", "Operation": "power"})[1], "must be one of controlled, dual, locked, uncontrolled"),
      "a word that is not in the taxonomy is a problem")
check(says(build({"Authorization": "controlled", "Operation": "manual"})[1], "it is controlled and manual"),
      "controlled with manual is refused: no motor could answer the dispatcher")
check(says(build({"Authorization": "uncontrolled", "Operation": "power"})[1], "lever Corporal:829 (Style 'switch') serves nothing the dispatcher controls"),
      "829 stated uncontrolled has no switch controls in the chart, and its drawn desk lever is then a problem")
check(says(build({})[1], "Style '' says neither who may ask"),
      "a switch that states neither property nor a Style is a problem")

print("PASSED" if not failures else f"FAILED ({failures})")
sys.exit(1 if failures else 0)
