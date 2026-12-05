#!/usr/bin/env python3
"""Functional scenario: the track and the signals of a CATS layout are written as one interlocking
that states only what the CATS and JMRI files state.

tools/cats_import.py reads a CATS Designer file and the JMRI panel file it includes, and writes
the track and the signal masts as `given` and `relations` of a Layout Data Model File. The input is Seth's layout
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
masts = {n: a for n, a in appliances.items() if a["given"]["Appliance"] == "mast"}


def sides(row):
    """A track row's pins: its relations that are lists (a signal joint also names its mast)."""
    return {k: v for k, v in row["relations"].items() if isinstance(v, list)}


check((len(switches), len(circuits), len(track["joints"]), len(track["ends"])) == (31, 40, 58, 14),
      "31 switches, 40 track circuits, 58 joints and 14 track ends are written")

# every track pin names the pins its wire reaches, and each of them names it back
reach = {}
for name, a in appliances.items():
    for side, pins in sides(a).items():
        reach[f"{IX}:{name}.{side}"] = pins
for kind in ("joints", "ends", "policies"):
    for row in track[kind]:
        for side, pins in sides(row).items():
            reach[f"{row['id']}.{side}"] = pins
unknown = [(p, q) for p, pins in reach.items() for q in pins if q not in reach]
one_way = [(p, q) for p, pins in reach.items() for q in pins if q in reach and p not in reach[q]]
check(not unknown, "every pin a relation names is a pin of the file")
check(not one_way, "a pin that names another is named back by it")

text = json.dumps(ix)
check('"derived"' not in text and not any("Style" in a["given"] for a in switches.values()),
      "no derived map is written, and no switch states a Style")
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

joint = next(r for r in track["joints"] if any(f"{IX}:M010.R" in pins for pins in sides(r).values()))
check("M010" in switches and "M010A" in switches
      and any(f"{IX}:M010A.R" in pins for pins in sides(joint).values()),
      "the crossover M010 is the gang M010 and M010A, whose reverse legs meet at one joint between their OS circuits")
check(not any(n.startswith("sw-") for n in switches) and sum("not a switch" in n for n in notes) == 3,
      "three switch points with a single route are read as plain track, and reported")

# ---- signals
by_kind = collections.Counter(r["given"]["Kind"] for r in track["joints"])
check(len(masts) == 45 and by_kind == {"IRJ_SIGNAL": 43, "IRJ_SIGNALS": 1, "IRJ": 14},
      "each of the 45 signals is a mast at a joint: 43 joints have one signal, one has two back to back, 14 have none")
named = {r["relations"]["mast"] for r in track["joints"] if r["given"]["Kind"] == "IRJ_SIGNAL"}
double = next(r for r in track["joints"] if r["given"]["Kind"] == "IRJ_SIGNALS")
check(len(named) == 43 and set(double["relations"]["masts"].values()) == {f"{IX}:M005.AB", f"{IX}:M009.AB"}
      and named | set(double["relations"]["masts"].values()) == {f"{IX}:{n}" for n in masts},
      "every mast is named by exactly one joint; M005.AB and M009.AB share the double one")
check(all(a["given"].get("Kind") == "CONTROLLED" for a in masts.values()),
      "a signal with a panel icon is one the dispatcher works: all 45 are CONTROLLED")
check(masts["F044.AB"]["given"]["heads"] == "A,B" and masts["F044.AB"]["given"]["Style"] == "double"
      and masts["M010.BC"]["given"]["heads"] == "B,C" and masts["M010.D"]["given"]["heads"] == "D",
      "a mast's head letters are the letters of its name: F044.AB has A,B, M010.BC has B,C, M010.D has D")
check(masts["F044.AB"]["relations"]["facing"] == "RIGHT" and masts["F044.A"]["relations"]["facing"] == "LEFT",
      "a mast faces the way its trains move: F044.AB, on a left edge, faces RIGHT; F044.A faces LEFT")
entry = next(r for r in track["joints"] if r["relations"].get("mast") == f"{IX}:F044.A")
check(f"{IX}:F044.N" in entry["relations"]["governed"] and f"{IX}:F044.N" not in entry["relations"]["approach"],
      "a signal governs entry into its own section: F044.A's governed side reaches switch F044's normal leg")
check(masts["F044.B"]["relations"]["facing"] == "LEFT" and masts["NI020.B"]["relations"]["facing"] == "RIGHT"
      and sum("first step left or right" in n for n in notes) == 3,
      "a signal on vertical track faces the way the track first turns, and that is reported")
check("F043.A" in masts and "F043.AB" in masts and any("second signal named F043.A" in n for n in notes),
      "the second signal named F043.A takes its signal heads' name, F043.AB, and that is reported")
check(masts["F043.AB"]["relations"]["facing"] == "LEFT",
      "F043.AB, at the points of a wye switch whose legs go both ways, faces LEFT: its train comes up the stem from the right")
check(masts["F043.A"]["relations"]["facing"] == "RIGHT" and masts["F043.B"]["relations"]["facing"] == "RIGHT"
      and sum("East meets West" in n for n in notes) == 1 and any(n.startswith("signal F043.B: drawn facing LEFT") for n in notes),
      "the masts on the two legs of F043 both face RIGHT, against its points mast; F043.B is drawn facing LEFT, "
      "and that one turn of the wye is reported")
check(all("facing" in a["relations"] for a in masts.values()), "every mast states the way it faces")
check(masts["SG.STAGE.ENTRY"]["given"]["heads"] == "A,B"
      and any(n.startswith("signal SG.STAGE.ENTRY: no physical signal") for n in notes),
      "a signal that is only on the panel takes its heads from its icon, and that is reported")
by_signal = collections.Counter(a["given"]["signal"] for a in masts.values())
check(masts["F044.AB"]["given"]["signal"] == "F044" and by_signal["F044"] == 3 and by_signal["M010"] == 4,
      "a mast's signal is its name without the head letters: F044.AB, F044.A and F044.B are the three masts of "
      "signal F044, and M010 has four")
check(masts["Stage-Exit-4"]["given"]["signal"] == "Stage-Exit-4" and masts["SG.STAGE.ENTRY"]["given"]["signal"] == "SG.STAGE.ENTRY",
      "a signal whose name gives no head letters is its own signal, under its whole name")
check('"flash' not in text.lower() and "ASSISTANCE" not in text, "no flash rate and no ASSISTANCE is carried")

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
m005 = dx["appliances"]["M005.AB"]["derived"]
check(m005.get("circuits") == {"governed": f"{IX}:OS.M005", "approach": f"{IX}:OS.M009"}
      and m005.get("controlPoint") == f"{IX}:NUMI",
      "M005.AB on the double joint derives OS.M005 as governed and OS.M009 as approach, and NUMI as its control point")
check(model["officeUnits"] == {"CATS": {"given": {"Style": "Digicon"}}},
      "the office is stated as one unit, CATS, of Style Digicon: a screen office, with no columns and no levers")
check(model["schema"] == "layout-model/v3.7.0" and not report.by_code("mast.signal") and not report.by_code("mast.lever")
      and not report.by_code("mast.letters"),
      "the file names schema 3.7.0, where a signal may be a name; no mast is asked for a lever number or a desk lever, "
      "and no letter is on two masts of one signal facing one way")
check(len(report.by_code("switch.lever")) == 7 and len(report.by_code("switch.lock.local")) == 24,
      "under a screen office no desk lever is asked for: only the 7 locked switches still lack the crew's lever, "
      "and all 24 powered switches still lack the crew's lock")
check(len(report.by_code("mast.device")) == 45, "every mast is reported as having no field device yet")
check(len(report.by_code("switch.home")) == 14,
      "14 ways into a dispatcher's switch from an end of track pass no signal, and are reported")
check(f039.get("osCircuit") == f"{IX}:OS.F039", "F039, which states its OS circuit, derives it")
check("osCircuit" not in lead and lead.get("track") == f"{IX}:OD.Pleasanton",
      "Radum.Lead, which states none, derives no OS circuit, only the circuit it stands in")

print("PASSED" if not failures else f"FAILED ({failures})")
sys.exit(1 if failures else 0)
