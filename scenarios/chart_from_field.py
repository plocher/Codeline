#!/usr/bin/env python3
"""Functional scenario: a station's chart is the same with its levers drawn and with none.

The office's functions follow from the plant as the data model states it (Codeline issue 14): what the dispatcher controls is a
fact of the switches, signals and maintainer calls, not of the levers someone drew. So
tools/codeline_chart.py gives a lever machine and an office with no levers the same chart, with
the same identity.

Run from the repository root: uv run python scenarios/chart_from_field.py
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import codeline_chart  # noqa: E402

MODEL = json.loads((ROOT / "tools" / "spcoast.layout.json").read_text())
STATIONS = ("Christopher", "Corporal", "GCaltrain", "Gilroy", "Luchessa", "Sargent")
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


def charts(model: dict) -> tuple[dict[str, dict], list[dict]]:
    out = codeline_chart.derive(model)
    return {st["station"]: st for st in out["stations"]}, out["problems"]


def words(chart: dict, bucket: str) -> list[tuple[str, str, str]]:
    return [(f["class"], f["appliance"], f["word"]) for f in chart[bucket]]


drawn, problems = charts(MODEL)
check(not problems, "SPCoast as drawn, a lever machine, gives its charts with no problem")

model = copy.deepcopy(MODEL)
removed = 0
for unit in model["officeUnits"].values():
    keep = [d for d in unit.get("devices", []) if d.get("given", {}).get("Appliance") != "lever"]
    removed += len(unit.get("devices", [])) - len(keep)
    unit["devices"] = keep
bare, problems = charts(model)
check(removed > 0 and not problems, f"with all {removed} desk levers removed, the charts still derive with no problem")
for name in STATIONS:
    same = all(words(bare[name], b) == words(drawn[name], b) for b in ("controls", "indications"))
    check(same and bare[name]["chartId"] == drawn[name]["chartId"],
          f"{name}: the same controls and indications, and the same chart identity {drawn[name]['chartId']}")
check(all(f["column"] is None for f in bare["Corporal"]["controls"]),
      "with no lever drawn, a control has no column")

model = copy.deepcopy(MODEL)
for a in model["interlockings"]["Corporal"]["appliances"].values():
    if a.get("given", {}).get("Appliance") == "mast" and a["given"].get("signal") == "828":
        a["given"]["Kind"] = "ABSOLUTE"
_, problems = charts(model)
check(any("Corporal:828" in p["text"] and "serves nothing the dispatcher controls" in p["text"] for p in problems),
      "a drawn lever for a signal the dispatcher does not control is a problem")

print("PASS" if not failures else f"FAIL ({failures})")
sys.exit(1 if failures else 0)
