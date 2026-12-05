#!/usr/bin/env python3
"""Functional scenario: the track of a CATS layout is written as one interlocking that states
only what the CATS and JMRI files state.

tools/cats_import.py reads a CATS Designer file and the JMRI panel file it includes, and writes
the track as `given` and `relations` of a Layout Data Model File. The input is Seth's layout
(UP-Oakland-Sub), committed under docs/research/seth-cats-41/. The file is then derived, as
tools/derive_layout.py does, to show that the derivation accepts it.

Run from the repository root: uv run python scenarios/cats_import.py
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools import cats_import, layout_model  # noqa: E402
from tools.layout_model import derive  # noqa: E402

SOURCE = ROOT / "docs" / "research" / "seth-cats-41"
IX = "UP-Oakland-Sub"
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


cells, user = cats_import.read(SOURCE / "seth-cats-41.xml", SOURCE / "StagingLogix8.xml")
ix, notes, counts = cats_import.build(cells, user, IX)
appliances, track = ix["appliances"], ix["track"]
switches = {n: a for n, a in appliances.items() if a["given"]["Appliance"] == "switch"}
circuits = {n: a for n, a in appliances.items() if a["given"]["Appliance"] == "track_circuit"}

check((len(switches), len(circuits), len(track["joints"]), len(track["ends"])) == (31, 40, 58, 14),
      "31 switches, 40 track circuits, 58 joints and 14 track ends are written")

# every track pin names the pins its wire reaches, and each of them names it back
reach = {}
for name, a in appliances.items():
    for side, pins in a["relations"].items():
        reach[f"{IX}:{name}.{side}"] = pins
for kind in ("joints", "ends", "policies"):
    for row in track[kind]:
        for side, pins in row["relations"].items():
            reach[f"{row['id']}.{side}"] = pins
unknown = [(p, q) for p, pins in reach.items() for q in pins if q not in reach]
one_way = [(p, q) for p, pins in reach.items() for q in pins if q in reach and p not in reach[q]]
check(not unknown, "every pin a relation names is a pin of the file")
check(not one_way, "a pin that names another is named back by it")

text = json.dumps(ix)
check('"derived"' not in text and '"Style"' not in text, "no derived map and no Style is written")
check(all("/" not in n and ":" not in n for n in appliances), "no name holds a slash or a colon")

kinds = collections.Counter((a["given"].get("Authorization"), a["given"].get("Operation")) for a in switches.values())
check(kinds == {("dual", "power"): 18, ("locked", "power"): 7, (None, None): 6},
      "a motor with a crew's lever is dual and power (18), or locked and power when marked SPUR (7); "
      "the 6 others state neither")
check(switches["Pabrico"]["given"].get("Authorization") == "locked", "the spur switch Pabrico is locked")

check(switches["F039"]["given"].get("TC") == "OS.F039", "switch F039 states its own OS circuit, OS.F039")
check("TC" not in switches["Radum.Lead"]["given"],
      "switch Radum.Lead, in the longer circuit OD.Pleasanton, states no OS circuit")
check("OS.F039" in circuits and "OD.Pleasanton" in circuits and "OS-E-Hearst" not in circuits,
      "the two blocks CATS both calls OS-E-Hearst are two track circuits, named from JMRI")

joint = next(r for r in track["joints"] if f"{IX}:M010.R" in r["relations"]["A"] + r["relations"]["B"])
check("M010" in switches and "M010A" in switches
      and f"{IX}:M010A.R" in joint["relations"]["A"] + joint["relations"]["B"],
      "the crossover M010 is the gang M010 and M010A, whose reverse legs meet at one joint between their OS circuits")
check(not any(n.startswith("sw-") for n in switches) and sum("not a switch" in n for n in notes) == 3,
      "three switch points with a single route are read as plain track, and reported")

rules = [r for r in track["policies"] if r["given"]["Kind"] == "GCOR_RULE_10"]
check(len(rules) == 45, "each of the 45 CTC blocks carries a GCOR Rule 10 sign")
check(sum("states no rule a sign can carry" in n for n in notes) == 3,
      "the three ABS blocks carry no sign, and that is reported")
check(any(n.startswith("14 track ends are written as Kind BUMPER") for n in notes),
      "the kind of the track ends is the importer's choice, and that is reported")
check(len(ix["geometry"]["track"]) == 301, "the grid's 301 track segments are written as geometry")

ix2, _, _ = cats_import.build(cells, user, IX, "NUMI")
check(list(ix2["houses"]) == ["NUMI"] and not any("CP Name" in a["given"] for a in ix2["appliances"].values())
      and "houses" not in ix,
      "with a control point named, the interlocking has that one house and no appliance repeats its name; "
      "with none, no house is written")

model, _, _ = cats_import.document(cells, user, IX, "NUMI")
derived, report = derive.derive(model)
counts = report.counts()
check(not layout_model.errors(derived), "the derived file is valid against the schema it names")
check(counts["error"] == 0 and counts["warning"] == 0, "the derivation finds no error and no warning in it")
dx = derived["interlockings"][IX]
check(len(dx["track"]["pieces"]) == 48, "the derivation finds 48 pieces of track")
check(len(report.by_code("regime.none")) == 3, "the three ABS blocks are reported as under no regime")
f039, lead = dx["appliances"]["F039"]["derived"], dx["appliances"]["Radum.Lead"]["derived"]
check(f039.get("osCircuit") == f"{IX}:OS.F039", "F039, which states its OS circuit, derives it")
check("osCircuit" not in lead and lead.get("track") == f"{IX}:OD.Pleasanton",
      "Radum.Lead, which states none, derives no OS circuit, only the circuit it stands in")

print("PASSED" if not failures else f"FAILED ({failures})")
sys.exit(1 if failures else 0)
