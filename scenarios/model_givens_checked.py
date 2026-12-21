#!/usr/bin/env python3
"""tools/derive_model.py checks what a design states of levels 0 and 1, and reports each value that
the File Form rules out as a finding (File Form 3.1 to 3.8, 4.4).

  * tools/coast.design.json, which states every such field, derives with no finding;
  * a small design that states each of them well derives with no finding;
  * the same design, with exactly one rule broken, derives with exactly one finding, which names it.

Run from the repository root: uv run python scenarios/model_givens_checked.py
"""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DERIVER = ROOT / "tools" / "derive_model.py"
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


def findings(design: dict) -> list:
    """Every finding that the deriver gives for a design: those beside `places`, then each place's."""
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "design.json"
        f.write_text(json.dumps(design))
        run = subprocess.run([sys.executable, str(DERIVER), str(f)], capture_output=True, text=True)
    if run.returncode != 0:
        return [f"the deriver failed: {run.stderr.strip().splitlines()[-1:]}"]
    d = json.loads(run.stdout)["derived"]
    return d.get("findings", []) + [f"{p}: {t}" for p, r in d["places"].items() for t in r.get("findings", [])]


# A line of two stations with an equation between them, and one place on it: a bumper, a joint and a
# switch whose two legs leave the file at edges. Main track M1 is stated on its normal leg, where the
# passenger trains of station A stop.
GOOD = {
    "version": "0.1",
    "layout": {
        "name": "Small",
        "preferences": {"speed limits": "track class"},
        "subdivision": {"S": {
            "method": {"is": "CTC"},
            "preferences": {"speed limits": "stated"},
            "line": {"L": {
                "stations": [{"name": "A", "milepost": 1.0, "passenger": True},
                             {"name": "B", "milepost": 3.0},
                             {"name": "C", "milepost": 12.0}],
                "main track": {"at": "A", "switch": "1", "end": "common"},
                "equations": [{"after": "B", "left": 4.0, "right": 10.0}],
                "mains": [{"from": {"station": "A"}, "to": {"station": "C"}, "is": "MT"}],
                "method": [{"from": {"station": "A"}, "to": {"milepost": 2.0}, "is": "Yard Limits"},
                           {"from": {"milepost": 11.0}, "to": {"end": "right"}, "is": "DTC",
                            "DTC blocks": [{"name": "C", "from": {"milepost": 11.0}}]}],
                "speed": [{"from": {"end": "left"}, "to": {"milepost": 1.0}, "passenger": 30, "freight": 25},
                          {"from": {"milepost": 2.0}, "to": {"station": "C"}, "passenger": 60},
                          {"from": {"milepost": 2.0}, "to": {"milepost": 11.0}, "freight": 40, "main": "M1"},
                          {"from": {"at": "A", "switch": "1"}, "to": {"milepost": 11.0}, "freight": 30,
                           "main": "M2"}],
                "annotations": [{"kind": "river", "name": "Creek", "at": {"milepost": 2.5}},
                                {"kind": "tunnel", "name": "Tunnel", "from": {"milepost": 10.5},
                                 "to": {"milepost": 11.5}}]}}}}},
    "places": {"A": {
        "control point": True,
        "bumper": {"B1": {"track": {"irj": "J1", "end": "left"}}},
        "irj": {"J1": {"left": {"bumper": "B1", "end": "track"}, "right": {"switch": "1", "end": "common"}}},
        "switch": {"1": {"common": {"irj": "J1", "end": "right"},
                         "normal": {"edge": "E1", "end": "track"},
                         "reverse": {"edge": "E2", "end": "track"},
                         "milepost": 1.0,
                         "switch.speed.normal": 60, "switch.speed.reverse": 25, "switch.freight.reverse": 20}},
        "edge": {"E1": {"track": {"switch": "1", "end": "normal"}},
                 "E2": {"track": {"switch": "1", "end": "reverse"}}},
        "track": [{"on": {"switch": "1", "end": "normal"}, "main": "M1", "station": "A", "platform": 600},
                  {"on": {"switch": "1", "end": "reverse"}, "main": "M2"}]}},
}

LINE = ("layout", "subdivision", "S", "line", "L")


def at(d, path):
    for k in path:
        d = d[k]
    return d


def broken(path, change):
    """GOOD with one change at `path`: change(record) edits the record in place."""
    d = copy.deepcopy(GOOD)
    change(at(d, path))
    return d


def setter(key, value):
    return lambda r: r.__setitem__(key, value)


def dropper(key):
    return lambda r: r.pop(key)


def band(listname, i, change):
    return broken(LINE + (listname, i), change)


coast = json.loads((ROOT / "tools" / "coast.design.json").read_text())
check(findings(coast) == [], "tools/coast.design.json, which states every field of levels 0 and 1, derives with no finding")
check(findings(GOOD) == [], "a small design that states each field of levels 0 and 1 well derives with no finding")

CASES = [
    # File Form 3.1: preferences
    (broken(("layout", "preferences"), setter("speed limits", "posted")),
     "layout: its preference `speed limits` is \"posted\"",
     "a preference `speed limits` that is not stated, track class or none"),
    (broken(("layout", "subdivision", "S", "preferences"), setter("speed limits", "Stated")),
     "subdivision S: its preference `speed limits` is \"Stated\"",
     "a subdivision's preference `speed limits` whose word is in the wrong case"),
    (broken(("layout", "subdivision", "S"), dropper("method")),
     "subdivision S: it states no `method`", "a subdivision that states no method"),
    (broken(("layout", "subdivision", "S", "method"), setter("is", "ABS")),
     "subdivision S: its method is \"ABS\", a method that this reader does not know",
     "a subdivision's method that is no known method"),
    # File Form 3.2, 3.3: stations, equations, main track
    (broken(LINE + ("stations", 1), setter("milepost", 0.5)),
     "line L: station B, at milepost 0.5, is listed after A, at milepost 1.0",
     "stations whose mileposts fall along the list"),
    (broken(LINE + ("stations", 0), setter("passenger", "yes")),
     "line L: station A: `passenger` is \"yes\"", "a station's `passenger` that is not true or false"),
    (broken(LINE + ("equations", 0), setter("after", "Z")),
     "line L: equation", "an equation after a station that the line does not list"),
    (broken(LINE, dropper("main track")),
     "line L: it has track and states no `main track`", "a line with track and no `main track`"),
    (broken(LINE, setter("main track", {"switch": "1", "end": "common"})),
     "line L: its `main track` {\"switch\": \"1\", \"end\": \"common\"} states no `at`",
     "a line's `main track` without `at`"),
    (broken(LINE, setter("main track", {"at": "A", "switch": "9", "end": "common"})),
     "is nothing of this file", "a line's `main track` that names nothing of the file"),
    # File Form 3.4: bands
    (band("mains", 0, setter("is", "3MT")),
     "line L: mains band from station A to station C is \"3MT\"", "a band of `mains` whose `is` is no value of mains"),
    (band("mains", 0, dropper("is")),
     "line L: mains band from station A to station C states no `is`", "a band of `mains` with no `is`"),
    (band("mains", 0, setter("main", "M1")),
     "states `main`, which a band of `mains` has not", "a band of `mains` that states `main`"),
    (band("mains", 0, lambda r: r.update({"from": {"station": "C"}, "to": {"station": "A"}})),
     "line L: mains band from station C to station A: its `from` is past its `to`",
     "a band whose `from` is past its `to`"),
    (band("mains", 0, dropper("to")),
     "line L: mains band from station A: it has no `to`", "a band with no `to`"),
    (band("mains", 0, setter("to", {"station": "Q"})),
     "names station Q, which the line does not list", "a band that ends at a station that the line does not list"),
    (band("method", 0, setter("is", "ABS")),
     "a method that this reader does not know", "a band of `method` whose method is not known"),
    (band("method", 1, dropper("DTC blocks")),
     "is DTC and lists no `DTC blocks`", "a DTC band that lists no blocks"),
    (band("method", 0, setter("main", "M9")),
     "is for main \"M9\", which no track of the line states", "a band of `method` for a main that no track states"),
    (band("speed", 0, setter("DTC blocks", [])),
     "states `DTC blocks`, which belong to `method` alone", "a speed band that states `DTC blocks`"),
    (band("speed", 1, setter("is", "fast")),
     "states `is`, which a speed band has not", "a speed band that states `is`"),
    (band("speed", 1, dropper("passenger")),
     "states neither `passenger` nor `freight`", "a speed band that states no limit"),
    (band("speed", 1, setter("passenger", 60.5)),
     "its `passenger` is 60.5, which is not a whole number of mph", "a speed that is not a whole number"),
    (band("speed", 2, setter("main", "M9")),
     "is for main \"M9\", which no track of the line states", "a speed band for a main that no track states"),
    (band("speed", 3, setter("main", "M1")),
     "both state the freight limit of main M1 where they overlap",
     "two speed bands that state the freight limit of one main where they overlap"),
    (band("speed", 2, dropper("main")),
     "both state the freight limit of main M2 where they overlap",
     "a speed band for every main that overlaps one for a single main, both of freight"),
    (band("speed", 1, setter("from", {"milepost": 0.5})),
     "both state the passenger limit of every main track where they overlap",
     "two speed bands for every main that overlap"),
    # File Form 4.4: locations
    (band("speed", 2, setter("to", {"milepost": 7.0})),
     "is at milepost 7.0, which falls on neither side of an equation",
     "a milepost that falls between the two counts of an equation"),
    (band("speed", 3, setter("from", {"switch": "1"})),
     "names switch 1 and no `at`", "a location of a thing without `at`"),
    (band("speed", 3, setter("from", {"at": "A", "switch": "7"})),
     "names switch 7 of A, which this file does not hold", "a location of a thing that the file does not hold"),
    (broken(("places", "A", "switch", "1"), dropper("milepost")),
     "is switch 1 of A, which states no milepost, so its order along the line is unknown",
     "a location of a thing that states no milepost"),
    (band("speed", 0, setter("from", {"end": "west"})),
     "is the end \"west\", which is not `left` or `right`", "a location at an end that is not left or right"),
    (band("speed", 1, setter("to", {"place": "C"})),
     "is {\"place\": \"C\"}, which is no location", "a location of no form that the File Form gives"),
    # File Form 3.5: annotations
    (broken(LINE + ("annotations", 0), dropper("kind")),
     "annotation Creek states no `kind`", "an annotation with no kind"),
    (broken(LINE + ("annotations", 0), setter("from", {"milepost": 2.0})),
     "annotation Creek states `at` together with `from`", "an annotation with `at` and `from`"),
    (broken(LINE + ("annotations", 1), dropper("to")),
     "annotation Tunnel states `from` without the other end", "an annotation with `from` and no `to`"),
    (broken(LINE + ("annotations", 0), dropper("at")),
     "annotation Creek states neither `at` nor `from` and `to`", "an annotation with no position"),
    (broken(LINE + ("annotations", 0), setter("at", {"station": "Q"})),
     "names station Q, which the line does not list", "an annotation at a station that the line does not list"),
    # File Form 3.6, 3.7: a place's `control point` and `track`
    (broken(("places", "A"), setter("control point", "yes")),
     "A: control point: it is \"yes\", which is not true or false", "a `control point` that is not true or false"),
    (broken(("places", "A", "track", 0), setter("station", "Q")),
     "it states station Q, which line L does not list", "a track that states a station that the line does not list"),
    (broken(("places", "A", "track", 0), dropper("station")),
     "it states a platform and no station", "a platform without a station"),
    (broken(("places", "A", "track", 0), setter("platform", "long")),
     "its platform is \"long\", which is not a whole number of scale feet", "a platform that is not a whole number"),
    # File Form 3.8: a switch's speeds
    (broken(("places", "A", "switch", "1"), setter("switch.speed.reverse", "25")),
     "A: switch 1: its `switch.speed.reverse` is \"25\", which is not a whole number of mph",
     "a switch speed that is not a whole number"),
    (broken(("places", "A", "switch", "1"), setter("switch.freight.normal", 45.5)),
     "A: switch 1: its `switch.freight.normal` is 45.5", "a switch's freight speed that is not a whole number"),
]

for design, expected, rule in CASES:
    got = findings(design)
    check(len(got) == 1 and expected in got[0],
          f"{rule}: one finding{'' if len(got) == 1 and expected in got[0] else f'; got {got}'}")

# A place on no line that states a station: the design is GOOD with the place's location on another line.
d = copy.deepcopy(GOOD)
d["places"]["A2"] = {"location": {"line": "Nowhere", "milepost": 1.0},
                     "track": [{"on": {"bumper": "B9"}, "station": "A"}]}
got = findings(d)
check(any("A2: track at" in g and "the place is on no line" in g for g in got),
      "a track of a place that is on no line, which states a station: a finding")

print("PASS" if not failures else f"FAIL ({failures})")
sys.exit(1 if failures else 0)
