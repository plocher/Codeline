#!/usr/bin/env python3
"""tools/derive_model.py refuses a file with an error of form, and writes the findings of one that has
none (File Form 5).

Each case runs the public command, `derive_model.py FILE -o FILE`, on a small design with exactly one
thing changed:

  * both design files, tools/coast.design.json and tools/spcoast.design.json, derive, and each is what
    the deriver writes from it, with the findings listed here and no other; the example file of CP Corporal
    holds what the deriver gives for it; the small design derives with no finding;
  * a file with an error of form (File Form 5.2, and where sections 2 to 4 name one) is refused: the
    deriver exits with an error, prints every error with its path in the file, and writes nothing;
  * a file with only a finding (File Form 5.3) derives, and its derived part holds that finding and no
    other, on each of the objects that it is about;
  * a route that leaves against the current of traffic of a main track says so, by the ID that the track's
    sections carry, also where a main track beside it has none, and whatever the order of the bands in the file;
  * a route that leaves signaled track ends where the dark track begins or at an edge that says where it leads, and a way that ends at a joint with
    nothing beyond, or at an edge that does not say where it leads, is a finding on its mast;
  * a switch that the dispatcher works or releases has an OS section of its own where it states nothing, whatever the method of
    operation; one that states an empty list is a finding, and so is a derail that no track circuit covers, and no route goes over it
    or to it; a crew's switch has none;
  * a switch or a derail that follows no other and states no authorization is a finding, and nothing is presumed about it: no route goes over it;
    one that states no operation is a finding as well, also where it follows another, and is not taken as one with no motor;
    a follower that is MANUAL is a finding;
  * a layout, a subdivision and a line have no field for a dispatcher;
  * a disabled check gives no finding, and an ignored finding is told apart in the deriver's summary;
  * a file with a warning (File Form 5.4) derives with no finding, and the deriver prints the warning.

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


def run(text: str):
    """`derive_model.py FILE -o FILE` on a file of this text: (exit status, the file's text afterward, stderr
    without the list of what was taken)."""
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "design.json"
        f.write_text(text)
        r = subprocess.run([sys.executable, str(DERIVER), str(f), "-o", str(f)], capture_output=True, text=True)
        after = f.read_text()
    err = r.stderr.split("\nWhat the deriver could not take")[0]
    return r.returncode, after, [line for line in err.splitlines() if line.strip()]


def derived(design: dict):
    """(exit status, findings, errors of form, warnings, whether the file is as it was) of a design. A finding is
    written as `place: check: item: text`, with the place left out where it has none."""
    text = json.dumps(design)
    code, after, err = run(text)
    errors = [e for e in err if ": error of form: " in e]
    warnings = [e for e in err if ": warning: " in e]
    if code != 0:
        return code, None, errors, warnings, after == text
    return code, findings(json.loads(after)["derived"]), errors, warnings, after == text


def findings(d: dict):
    def said(f):
        item = " ".join(str(v) for v in f["item"].values())
        return f"{f['check']}: {item}: {f['text']}"
    return [said(f) for f in d.get("findings", [])] + [f"{p}: {said(f)}" for p, r in d["places"].items()
                                                       for f in r.get("findings", [])]


MAIN = ["L", "main track"]
GOOD = {
    "version": "0.1",
    "layout": {
        "name": "Small",
        "preferences": {"speed limits": "track class"},
        "subdivision": {"S": {
            "method": {"is": "CTC"},
            "preferences": {"speed limits": "stated"},
            "line": {"L": {
                "locations": [{"id": "A", "distance": 1.0}, {"id": "Points", "distance": 1.5},
                              {"id": "Yard limit", "distance": 2.0}, {"id": "Creek", "distance": 2.5},
                              {"id": "B", "distance": 3.0}, {"id": "Tunnel west", "distance": 10.5},
                              {"id": "Limit 1", "distance": 11.0}, {"id": "Tunnel east", "distance": 11.5},
                              {"id": "C", "distance": 12.0}],
                "stations": {"A": {"service": "passenger",
                                   "platforms": {"P1": {"sections": [{"at": "A", "section": "S2"}], "length": 600,
                                                        "side": "left"}}},
                             "B": {}, "C": {}},
                "equations": [{"after": "B", "left": 4.0, "right": 10.0}],
                "mains": {"M1": {"from": {"at": "A", "edge": "B1"}, "to": {"at": "A", "switch": "1"},
                                 "main tracks": [{"id": "T1"}]},
                          "M2": {"from": {"at": "A", "switch": "1"}, "to": {"at": "A", "edge": "E1"},
                                 "main tracks": [{"id": "T2", "name": "Main 1"}, {"id": "T3", "name": "Main 2"}]}},
                "method": {"A1": {"from": {"station": "A"}, "to": {"location": "Yard limit"}, "is": "Yard Limits"},
                           "A2": {"from": {"location": "Limit 1"}, "to": {"station": "C"}, "is": "DTC",
                                  "DTC blocks": [{"name": "C", "from": {"location": "Limit 1"}}]}},
                "passenger speed": {"V1": {"from": {"at": "A", "edge": "B1"}, "to": {"at": "A", "switch": "1"}, "limit": 30},
                                    "V2": {"from": {"at": "A", "switch": "1"}, "to": {"at": "A", "edge": "E1"}, "limit": 60}},
                "freight speed": {"V3": {"from": {"at": "A", "edge": "B1"}, "to": {"at": "A", "switch": "1"}, "limit": 25},
                                  "V4": {"from": {"at": "A", "switch": "1"}, "to": {"at": "A", "edge": "E1"},
                                         "tracks": [{"track": "T2", "limit": 40}]},
                                  "V5": {"from": {"at": "A", "switch": "1"}, "to": {"at": "A", "edge": "E2"},
                                         "tracks": [{"track": "T3", "limit": 30}]}},
                "annotations": {"N1": {"kind": "river", "name": "Creek", "at": {"location": "Creek"}},
                                "N2": {"kind": "tunnel", "name": "Tunnel", "from": {"location": "Tunnel west"},
                                       "to": {"location": "Tunnel east"}}}}}}}},
    "places": {"A": {
        "control point": True,
        "section": {"S1": {"a": {"edge": "B1"}, "b": {"irj": "J1", "end": "left"}, "tags": MAIN},
                    "S2": {"a": {"switch": "1", "end": "normal"}, "b": {"edge": "E1"}, "length": 900, "tags": [*MAIN, "T2"]},
                    "S3": {"a": {"switch": "1", "end": "reverse"}, "b": {"edge": "E2"}, "tags": [*MAIN, "T3"]}},
        "irj": {"J1": {"left": {"section": "S1", "end": "b"}, "right": {"switch": "1", "end": "common"}, "location": "Points"}},
        "switch": {"1": {"common": {"irj": "J1", "end": "right"}, "normal": {"section": "S2", "end": "a"},
                         "reverse": {"section": "S3", "end": "a"}, "location": "Points",
                         "switch.authorization": "CREW", "switch.operation": "MANUAL", "switch.speed.normal": 60, "switch.speed.reverse": 25, "switch.freight.reverse": 20,
                         "tags": MAIN}},
        "edge": {"B1": {"track": {"section": "S1", "end": "a"}, "leads to": None, "tags": MAIN},
                 "E1": {"track": {"section": "S2", "end": "b"}, "location": "C", "tags": MAIN},
                 "E2": {"track": {"section": "S3", "end": "b"}, "location": "C", "tags": MAIN}}}},
}

LAYOUT = ("layout",)
LINE = ("layout", "subdivision", "S", "line", "L")
A = ("places", "A")
SWITCH = A + ("switch", "1")
S1 = A + ("section", "S1")
STAND_IN = json.loads((ROOT / "tools" / "spcoast.design.json").read_text())
COAST = json.loads((ROOT / "tools" / "coast.design.json").read_text())
EXAMPLE = json.loads((ROOT / "docs" / "examples" / "corporal.design.json").read_text())


def at(d, path):
    for k in path:
        d = d[k]
    return d


def broken(path, change, design=GOOD):
    """A design with one change at `path`: change(record) edits the record in place."""
    d = copy.deepcopy(design)
    change(at(d, path))
    return d


def setter(key, value):
    return lambda r: r.__setitem__(key, value)


def dropper(key):
    return lambda r: r.pop(key)


def band(listname, i, change):
    return broken(LINE + (listname, i), change)


def current(**ways):
    """It states these currents of traffic on the main tracks of a band, by their IDs."""
    def change(r):
        for track in r["main tracks"]:
            if track["id"] in ways:
                track["current of traffic"] = ways[track["id"]]
    return change


def double(change=lambda d: None, **ways):
    """GOOD with these currents of traffic on the main tracks of band M2: change(design) edits it."""
    d = band("mains", "M2", current(**ways))
    change(d)
    return d


def one_track(way):
    """Band M1 lists T2 of band M2 as well, with this current of traffic, or with none."""
    def change(d):
        t2 = {"id": "T2"} | ({"current of traffic": way} if way else {})
        at(d, LINE + ("mains", "M1"))["main tracks"] = [{"id": "T1"}, t2]
    return change


def under_ctc(sw, change=lambda d: None):
    """GOOD with no band of method at A, so that the subdivision's CTC holds there, and with these fields of switch 1."""
    d = broken(LINE + ("method",), dropper("A1"))
    at(d, SWITCH).update(sw)
    change(d)
    return d


def one_main(d):
    """The track beyond the normal end of switch 1 is no main track, and one main track goes on by its reverse end."""
    for thing in (at(d, A + ("section", "S2")), at(d, A + ("edge", "E1"))):
        thing["tags"] = ["L"]
    at(d, LINE + ("mains", "M2")).update({"main tracks": [{"id": "T3"}]})
    at(d, LINE + ("freight speed",)).pop("V4")


def gang(follows, **own):
    """Under CTC, switch 1 is the dispatcher's, and switch 5 at the far end of its normal leg follows it."""
    def change(d):
        a = d["places"]["A"]
        a["section"]["S2"]["b"] = {"switch": "5", "end": "normal"}
        a["switch"]["5"] = {"normal": {"section": "S2", "end": "b"}, "common": {"section": "S4", "end": "a"},
                            "reverse": {"section": "S5", "end": "a"}, "follows": follows, "switch.operation": "POWER", "tags": MAIN, **own}
        a["section"]["S4"] = {"a": {"switch": "5", "end": "common"}, "b": {"edge": "E1"}, "tags": MAIN}
        a["section"]["S5"] = {"a": {"switch": "5", "end": "reverse"}, "b": {"edge": "E5"}, "tags": MAIN}
        a["edge"]["E1"]["track"] = {"section": "S4", "end": "b"}
        a["edge"]["E5"] = {"track": {"section": "S5", "end": "b"}, "tags": MAIN}
    return under_ctc({"switch.authorization": "DISPATCHER", "switch.operation": "POWER"}, change)


def derail_follows(d, operation):
    """Derail 8D, on the track past the normal end of switch 1, follows it."""
    a = d["places"]["A"]
    a["section"]["S2"]["b"] = {"derail": "8D", "end": "common"}
    a["derail"] = {"8D": {"common": {"section": "S2", "end": "b"}, "reverse": {"section": "S4", "end": "a"}, "follows": "1",
                          "switch.operation": operation, "tags": ["L"]}}
    a["section"]["S4"] = {"a": {"derail": "8D", "end": "reverse"}, "b": {"edge": "E1"}, "tags": ["L"]}
    a["edge"]["E1"]["track"] = {"section": "S4", "end": "b"}


def methods(*bands):
    """GOOD with switch 1 at B, in the middle of the line, and with these bands of method: (from, to, method)."""
    d = broken(LINE, setter("method", {f"A{i}": {"from": {"station": f}, "to": {"station": t}, "is": m} |
                                       ({"DTC blocks": [{"name": "X", "from": {"location": f}}]} if m == "DTC" else {})
                                       for i, (f, t, m) in enumerate(bands, 1)}))
    at(d, SWITCH)["location"] = "B"
    return d


def detected(change=lambda a: None):
    """GOOD with a track circuit on S1, one at switch 1, and a block for each: change(places' A) edits it."""
    d = copy.deepcopy(GOOD)
    a = d["places"]["A"]
    a["track circuit"] = {"1T": {"on": {"section": "S1"}, "detector": "current-sensing"}, "2T": {"detector": "current-sensing"}}
    a["switch"]["1"]["track circuits"] = ["2T"]
    a["block"] = {"1T": {"track circuits": ["1T"]}, "2T": {"track circuits": ["2T"]}}
    change(a)
    return d


def signaled(change=lambda a: None):
    """detected() with a permissive mast at joint J1 that faces edge B1."""
    def add(a):
        a["mast"] = {"1W": {"kind": "PERMISSIVE", "direction": "left", "heads": 1}}
        a["irj"]["J1"]["masts"] = ["1W"]
        change(a)
    return detected(add)


def sign(fields, name="L1"):
    """GOOD with a speed sign L1 at location C, with these fields changed or left out, and band V2 of passenger speed that ends at `name`."""
    d = band("passenger speed", "V2", setter("to", {"at": "A", "sign": name}))
    r = {"kind": "SPEED_LIMIT", "direction": "right", "location": "C", **fields}
    d["places"]["A"]["sign"] = {"L1": {k: v for k, v in r.items() if v is not None}}
    return d


def second_line(change=lambda d: None):
    """GOOD with a second line M in its subdivision: change(design) edits it."""
    d = broken(LINE[:-1], setter("M", {}))
    change(d)
    return d


def prototype(era, *entries, **layout):
    """GOOD of a railroad R in an era, with these entries of R: (from, rulebook, mast family)."""
    d = broken(LAYOUT, lambda r: r.update({"railroad": "R", "era": era, **layout}))
    d["railroads"] = {"R": {"entries": [{"from": f, "rulebook": b, "mast family": m} for f, b, m in entries]}}
    d["rulebooks"] = {"Book 1": {"from": 1950}, "Book 2": {"from": 1985}}
    return d


def branch(**subdivision):
    """GOOD with a line M of its own subdivision T, which has main track of its own at D."""
    d = copy.deepcopy(GOOD)
    d["layout"]["subdivision"]["T"] = {**subdivision, "line": {"M": {"locations": [{"id": "D", "distance": 0.5}], "stations": {"D": {}}}}}
    main = ["M", "main track"]
    d["places"]["D"] = {"section": {"S1": {"a": {"edge": "E1"}, "b": {"edge": "B1"}, "tags": main}},
                        "edge": {"E1": {"track": {"section": "S1", "end": "a"}, "tags": main},
                                 "B1": {"track": {"section": "S1", "end": "b"}, "leads to": None, "tags": main}}}
    return d


def one_point(first_ends, second_begins, second_ends="Creek"):
    """GOOD with a location Post at the distance of Yard limit, after it in the list. Band A1 of `method` ends at one of the two,
    and band A3 begins at `second_begins`."""
    d = copy.deepcopy(GOOD)
    at(d, LINE)["locations"].insert(3, {"id": "Post", "distance": 2.0})
    m = at(d, LINE)["method"]
    m["A1"]["to"] = {"location": first_ends}
    m["A3"] = {"from": {"location": second_begins}, "to": {"location": second_ends}, "is": "TWC"}
    return d


def joined(start, change=lambda d: None):
    """The branch under DTC, with a band of main tracks from `start` to its edge B1. Edge E2 of A, on line L, leads to it."""
    d = branch(method={"is": "DTC"})
    d["places"]["A"]["edge"]["E2"]["leads to"] = "T"
    at(d, ("layout", "subdivision", "T", "line", "M"))["mains"] = {
        "M3": {"from": start, "to": {"at": "D", "edge": "B1"}, "main tracks": [{"id": "T4"}]}}
    change(d)
    return d


# ------------------------------------------------------------ the design files
KNOWN = {
    # What the Coast of 1992 does not say yet. The subdivisions that two of its edges lead to are not designed.
    "coast.design.json": [
        *(f"expected field: P{n}: serves one section, and states no `side`" for n in range(1, 17)),
        "equation: Coast MP 51.63: its distance 51.63 falls on neither side of the equation after Lick, 50.94 = 51.64",
        "Bird: edge: E1: it names the subdivision \"Vasona Industrial Lead\", which the layout does not define",
        "Carnadero: edge: E1: it names the subdivision \"Hollister Subdivision\", which the layout does not define",
    ],
    # What SPCoast as built has.
    "spcoast.design.json": [
        "reference: SouthCTC: " + "; ".join(f"an element serves {lamp}, which does not exist" for lamp in (
            '{"line": "Coast", "track lamp": "771T"}',
            '{"line": "Coast", "track lamp": "772AT"}',
            '{"line": "Coast", "track lamp": "772BT"}',
            '{"line": "Coast", "track lamp": "772CT"}',
            '{"at": "GCaltrain", "track lamp": "773T1K | GCaltrain:775T1"}',
            '{"line": "Coast", "track lamp": "780T"}',
            '{"at": "Luchessa", "track lamp": "795T1K | Luchessa:793TK | Luchessa:799T1"}',
            '{"line": "Coast", "track lamp": "839BT"}',
            '{"line": "Coast", "track lamp": "841T"}',
            '{"line": "Coast", "track lamp": "843T"}',
        )),
        "Gilroy: expected field: EFLK office: states no `shows`",
        "Gilroy: expected field: WFLK office: states no `shows`",
        "Gilroy: signal name: 778: its masts face the points of switch 777 and switch 781, and a train reaches each through the other: "
        "each is the switch of a signal of its own",
        "Gilroy: train order method: Gilroy: its station is under CTC, and a train order signal belongs to TT&TO",
        "Corporal: expected field: EFLK office: states no `shows`",
        "Corporal: expected field: WFLK office: states no `shows`",
        "Corporal: track circuit overlap: 1T1: it is current-sensing, and so is 1T1 of Sargent, between the same insulated joints",
        "Sargent: expected field: 837T1K office: states no `shows`",
        "Sargent: expected field: HBAK office: states no `shows`",
        "Sargent: track circuit overlap: 1T1: it is current-sensing, and so is 1T1 of Corporal, between the same insulated joints",
        "Watsonville: track circuit placement: 841T: it is placed nowhere: it states no `on`, and no switch, derail or insulated joint lists it",
        "Watsonville: track circuit placement: 843T: it is placed nowhere: it states no `on`, and no switch, derail or insulated joint lists it",
    ]}
for name, design in (("coast.design.json", COAST), ("spcoast.design.json", STAND_IN)):
    text = (ROOT / "tools" / name).read_text()
    code, after, err = run(text)
    check(code == 0 and after == text and not any(": error of form: " in e for e in err),
          f"tools/{name} derives, with no error of form, and holds what the deriver writes from it")
    got = findings(design["derived"])
    odd = sorted(set(got) ^ set(KNOWN[name]))
    check(not odd and len(got) == len(KNOWN[name]),
          f"tools/{name} has the findings that are listed, word for word, and no other{f'; they differ in {odd}' if odd else ''}")
ladder = STAND_IN["derived"]["places"]["GCaltrain"]["names"]
check(ladder == {"signal": {"774": "772"}, "mast": {"774EAB": "772EAB", "774WAB": "772WAB", "774WC": "772WC", "774WD": "772WD",
                                                     "774WE": "772WE"}},
      "the signal of a yard ladder is named by its first switch, 771, and its masts are lettered across the tracks from the "
      f"normal route{'' if len(ladder.get('mast', {})) == 5 else f'; got {ladder}'}")
end = STAND_IN["derived"]["places"]["Luchessa"]["names"]
check(end == {"mast": {"784WBC": "784WAB", "784WD": "784WC", "784WA": "784WD"}},
      "where tracks lie on both sides of the normal route, the letters start on it, go outward away from the reverse leg of the "
      f"signal's switch, and end on that leg{'' if 'mast' in end else f'; got {end}'}")
names = {p: r["names"] for p, r in EXAMPLE["derived"]["places"].items() if "names" in r}
check(names == {"Corporal": {"derail": {"D1": "827D"}, "mast": {"M1": "828EA", "M2": "828WA", "M3": "830EAB", "M4": "830WAB"},
                             "signal": {"SG1": "828", "SG2": "830"}, "switch": {"SW1": "827", "SW2": "829"}},
                "Sargent": {"mast": {"M1": "836EA", "M2": "836WA", "M3": "836EB"}, "signal": {"SG1": "836"}, "switch": {"SW1": "835"}}},
      "the example's switches are named by their distances, the derail by its letter, each signal by its switch and one more, "
      "and each mast by its signal, its direction and its heads")
code, after, err = run(json.dumps(EXAMPLE))
check(code == 0 and json.loads(after) == EXAMPLE, "docs/examples/corporal.design.json holds the derived part that the deriver gives")
check(findings(EXAMPLE["derived"]) == [],
      "the example has no finding: its track ends at edges, and each of its two field units runs on a processor")
code, found, errors, warnings, _ = derived(GOOD)
check(code == 0 and found == [] and not warnings,
      f"a small design that states levels 0 and 1 well derives with no finding and no warning{found or errors or ''}")

# ------------------------------------------------------------ errors of form (File Form 5.2)
ERRORS = [
    # File Form 2.1, 6.3: the version
    (broken((), dropper("version")), "version: the file states no version", "a file that states no version"),
    (broken((), setter("version", "design/0.0.1")), "version: \"design/0.0.1\" is not a version",
     "a version that is not two whole numbers with a point between them"),
    (broken((), setter("version", 0.1)), "version: 0.1 is not a version", "a version written as a number"),
    # File Form 3.1: preferences
    (broken(("layout", "preferences"), setter("speed limits", "posted")),
     "layout, preferences, speed limits: \"posted\" is not one of",
     "a preference `speed limits` that is not stated, track class or none"),
    (broken(("layout", "subdivision", "S", "preferences"), setter("speed limits", "Stated")),
     "layout, subdivision, S, preferences, speed limits: \"Stated\"",
     "a subdivision's preference `speed limits` whose word is in the wrong case"),
    (band("mains", "M2", setter("main tracks", [{"name": "Main 1"}, {"id": "T2"}, {"id": "T3"}])),
     "mains, M2, main tracks, 0: the main track states no `id`", "a main track that states a name and no ID"),
    (broken(LAYOUT, setter("tag table", {"Main 1": {"names": "track"}})), "tag table, Main 1, names: a tag has no field `names`",
     "a tag that says what it names"),
    (broken(LAYOUT, setter("ignored findings", [{"check": "edge"}])), "layout, ignored findings, 0: the ignored finding states no `item`",
     "an ignored finding with no item"),
    (broken(LAYOUT, setter("ignored findings", [{"check": "edge", "item": {"edge": "E1"}}])),
     "ignored findings, 0, item: {\"edge\": \"E1\"} names edge E1 and no `at`", "an ignored finding on a thing of a place, without `at`"),
    # File Form 3.2, 3.3: locations, stations, equations
    (broken(LINE + ("stations", "A"), setter("service", "express")),
     "stations, A, service: \"express\" is not one of \"passenger\", \"freight\", \"both\"", "a station's `service` that is not one of its words"),
    (broken(LINE + ("locations", 1), dropper("id")), "locations, 1: the location states no `id`", "a location with no ID"),
    (broken(LINE + ("stations", "B"), setter("name", "Bee")), "stations, B, name: a station has no field `name`",
     "a station that states a name of its own"),
    (broken(LINE + ("locations", 1), setter("distance", "1.5")), "locations, 1, distance: \"1.5\" is not a distance",
     "a distance written as a string"),
    (broken(LINE + ("equations", 0), dropper("right")), "equations, 0: the equation states no `right`",
     "an equation with no `right`"),
    (broken(LAYOUT, setter("dispatchers", {"D1": {"name": "Coast"}})), "layout, dispatchers: a layout has no field `dispatchers`", "a layout with dispatchers"),
    (broken(("layout", "subdivision", "S"), setter("dispatcher", "D1")), "S, dispatcher: a subdivision has no field `dispatcher`", "a subdivision with a dispatcher"),
    (broken(LINE, setter("dispatcher", [{"from": "A", "to": "B", "is": "D1"}])), "line, L, dispatcher: a line has no field `dispatcher`",
     "a line that assigns its stations to a dispatcher"),
    (broken(LINE, setter("begins at", {"at": "A", "edge": "B1"})), "line, L, begins at: a line has no field `begins at`",
     "a line that states where it begins"),
    (broken(LINE, setter("ends at", {"at": "A", "edge": "E1"})), "line, L, ends at: a line has no field `ends at`",
     "a line that states where it ends"),
    (broken(LINE, setter("main track", {"at": "A", "switch": "1"})), "line, L, main track: a line has no field `main track`",
     "a line that states its main track as a spot"),
    # File Form 3.4: bands
    (broken(LINE, setter("mains", [])), "line, L, mains: it is not an object of records", "bands in a list, with no IDs"),
    (band("mains", "M1", setter("is", "MT")), "mains, M1, is: a band of `mains` has no field `is`", "a band of `mains` that states a kind"),
    (band("mains", "M2", setter("current of traffic", {"T2": "left", "T3": "right"})),
     "mains, M2, current of traffic: a band of `mains` has no field `current of traffic`", "a band of `mains` with a table of currents of traffic"),
    (double(T2="west"), "mains, M2, main tracks, 0, current of traffic: \"west\" is not one of", "a main track whose current of traffic is a direction word"),
    (band("mains", "M1", setter("tracks", [])), "mains, M1, tracks: a band of `mains` has no field `tracks`",
     "a band of `mains` that lists `tracks`"),
    (band("method", "A1", setter("tracks", [])), "method, A1, tracks: a band of `method` has no field `tracks`",
     "a band of `method` that lists main tracks"),
    (band("method", "A1", setter("main tracks", [])), "method, A1, main tracks: a band of `method` has no field `main tracks`",
     "a band of `method` that states `main tracks`"),
    (band("mains", "M1", dropper("to")), "mains, M1: the band of `mains` states no `to`", "a band with no `to`"),
    (band("mains", "M1", dropper("from")), "mains, M1: the band of `mains` states no `from`", "a band with no `from`"),
    (band("freight speed", "V3", setter("DTC blocks", [])),
     "freight speed, V3, DTC blocks: a band of `freight speed` has no field `DTC blocks`", "a speed band that states `DTC blocks`"),
    (band("passenger speed", "V2", setter("is", "fast")),
     "passenger speed, V2, is: a band of `passenger speed` has no field `is`", "a speed band that states `is`"),
    (band("passenger speed", "V2", setter("freight", 40)),
     "passenger speed, V2, freight: a band of `passenger speed` has no field `freight`",
     "a band of `passenger speed` that states a freight limit"),
    (band("passenger speed", "V2", setter("limit", 60.5)), "passenger speed, V2, limit: 60.5 is not a whole number of mph",
     "a speed limit that is not a whole number"),
    (band("freight speed", "V4", setter("tracks", "T2")), "freight speed, V4, tracks: it is not a list",
     "a speed band whose `tracks` is not a list"),
    (band("freight speed", "V4", setter("tracks", [{"track": 2, "limit": 40}])), "freight speed, V4, tracks, 0, track: 2 is no track",
     "a speed band that lists a main track by a number"),
    (broken(LINE, setter("speed", {})), "line, L, speed: a line has no field `speed`",
     "a line with one list `speed` for both kinds of train"),
    # File Form 4.4: points
    (band("freight speed", "V4", setter("from", {"switch": "1"})), "freight speed, V4, from: {\"switch\": \"1\"} names switch 1 and no `at`",
     "a point at a thing without `at`"),
    (band("mains", "M1", setter("from", {"end": "left"})), "mains, M1, from: {\"end\": \"left\"} is no point: it writes no kind",
     "a band of `mains` that begins at an end of the line, and names no thing there"),
    (band("freight speed", "V3", setter("from", {"end": "left"})), "freight speed, V3, from: {\"end\": \"left\"} is no point: it writes no kind",
     "a speed band that begins at an end of the line, and names no thing there"),
    (band("passenger speed", "V2", setter("to", {"milepost": 3.0})), "passenger speed, V2, to: {\"milepost\": 3.0} is no point",
     "a point given by a milepost"),
    # File Form 3.5: annotations
    (broken(LINE + ("annotations", "N1"), lambda r: r.update({"from": {"station": "A"}, "to": {"station": "B"}})),
     "annotations, N1: the annotation states `at` together with `from`", "an annotation with `at` and `from`"),
    (broken(LINE + ("annotations", "N2"), dropper("to")),
     "annotations, N2: the annotation states `from` without the other end", "an annotation with `from` and no `to`"),
    # File Form 3.6 to 3.15: a place and its things
    (broken(A, setter("control point", "yes")),
     "places, A, control point: \"yes\" is not true or false", "a `control point` that is not true or false"),
    (broken(LINE + ("stations", "A", "platforms", "P1"), setter("length", "long")),
     "platforms, P1, length: \"long\" is not a whole number of scale feet", "a platform's length that is not a whole number"),
    (broken(A + ("section", "S1"), setter("length", 10.5)), "places, A, section, S1, length: 10.5 is not a whole number of scale feet",
     "a section's length that is not a whole number"),
    (broken(A, setter("track", [])), "places, A, track: a place has no field `track`", "a place with a list of facts at spots of its track"),
    (broken(A, setter("swich", {})), "places, A, swich: a place has no field `swich`", "a kind that the form does not have"),
    (broken(SWITCH, setter("switch.authorisation", "CREW")), "switch, 1, switch.authorisation: a switch has no field",
     "an attribute that the form does not have"),
    (broken(SWITCH, setter("switch.speed.reverse", "25")),
     "places, A, switch, 1, switch.speed.reverse: \"25\" is not a whole number of mph",
     "a switch speed that is not a whole number"),
    (broken(SWITCH, setter("switch.freight.normal", 45.5)),
     "places, A, switch, 1, switch.freight.normal: 45.5", "a switch's freight speed that is not a whole number"),
    (broken(SWITCH, setter("beyond", {"reverse": "other track"})), "places, A, switch, 1, beyond: a switch has no field `beyond`",
     "a switch that states what is beyond its ends"),
    (broken(SWITCH, setter("tags", "L")), "places, A, switch, 1, tags: it is not a list", "`tags` that is not a list"),
    (broken(A, setter("derail", {"D": {"normal": {"section": "S1", "end": "a"}}})),
     "places, A, derail, D, normal: a derail has no `normal` end", "a derail that states a `normal` end"),
    (signaled(lambda a: a["mast"]["1W"].update(heads=["A"])), "mast, 1W, heads: [\"A\"] is not a count of heads",
     "a mast whose `heads` is a list"),
    (signaled(lambda a: a["mast"]["1W"].update(direction="west")), "mast, 1W, direction: \"west\" is not one of",
     "a mast whose direction is not left or right"),
    (detected(lambda a: a["block"]["1T"].update(sections=[])), "block, 1T, sections: a block has no field `sections`",
     "a block that states spots on the track"),
    (detected(lambda a: a["track circuit"]["1T"].update(on={"switch": "1"})), "track circuit, 1T, on: {\"switch\": \"1\"} is no spot",
     "a track circuit that is `on` a switch"),
    # File Form 3.12: an edge
    *((broken(A + ("edge", "E1"), setter("leads to", v)),
       f"places, A, edge, E1, leads to: {json.dumps(v)} is not the ID of a subdivision, and is not null",
       f"an edge whose `leads to` is {what}")
      for v, what in ((2, "a number"), (["S"], "a list"), ("", "an empty string"), (False, "false"),
                      ({"subdivision": "S"}, "an object that names a subdivision"))),
    (broken(A, setter("bumper", {"B2": {"track": {"section": "S1", "end": "a"}, "tags": MAIN}})),
     "places, A, bumper: a place has no field `bumper`", "a place with a list `bumper`"),
    (broken(S1, setter("a", {"bumper": "B1"})), "places, A, section, S1, a: {\"bumper\": \"B1\"} is no connection: it writes no kind",
     "a section that meets a bumper"),
    # File Form 3.29
    (sign({"kind": "MILEPOST"}), "A, sign, L1, kind: \"MILEPOST\" is not", "a sign of a kind that the form does not have"),
    # File Form 4.1: the forms of a reference
    (broken(A, setter("ladder", {"Y": {"start": {"switch": "1", "end": "zz"}}})), "ladder, Y, start: {\"switch\": \"1\", \"end\": \"zz\"} is no spot: "
     "a switch has no end \"zz\"", "a ladder that starts at an end that a switch does not have"),
    (broken(A, setter("ladder", {"Y": {"start": {"switch": "1", "end": []}}})), "ladder, Y, start: {\"switch\": \"1\", \"end\": []} is no spot: "
     "a switch has no end []", "a ladder that starts at an end that is a list"),
    (band("passenger speed", "V2", setter("from", {"at": "A", "switch": "1", "end": "zz", "direction": 7, "face": [1]})),
     "passenger speed, V2, from: {\"at\": \"A\", \"switch\": \"1\", \"end\": \"zz\", \"direction\": 7, \"face\": [1]} is no point: ",
     "a limit of a band with an end, a direction and a face"),
    (band("passenger speed", "V2", setter("from", {"at": "A", "switch": "1", "in": "field"})), "is no point: it writes \"in\"",
     "a limit of a band that says where it is used"),
    (band("method", "A1", setter("from", {"line": "L", "station": "A"})), "is no point: it writes \"line\"",
     "a limit of a band that names its line"),
    (broken(LAYOUT, setter("ignored findings", [{"check": "x", "item": {"location": "B"}}])), "names location B and no `line`",
     "an ignored finding on a location, without its line"),
    # File Form 4.2: what may join what
    (broken(A + ("irj", "J1"), setter("right", {"switch": "1"})),
     "places, A, irj, J1, right: {\"switch\": \"1\"} names switch 1 and no `end`",
     "a connection to a switch without its `end`"),
    (broken(A + ("edge", "B1"), setter("track", {"edge": "E1"})),
     "places, A, edge, B1, track: an edge meets edge E1", "an edge whose track meets an edge"),
    (broken(SWITCH, setter("normal", {"switch": "2", "end": "normal"})),
     "places, A, switch, 1, normal: a switch meets switch 2", "a switch that meets another with no section between them"),
    (broken(A + ("irj", "J1"), setter("left", {"irj": "J2", "end": "right"})),
     "places, A, irj, J1, left: an irj meets irj J2", "a joint that meets another with no section between them"),
    (broken(A + ("irj", "J1"), setter("left", {"name": "B1"})),
     "places, A, irj, J1, left: {\"name\": \"B1\"} is no connection: it writes no kind",
     "a connection that writes no kind"),
]

for design, expected, rule in ERRORS:
    code, found, errors, warnings, unchanged = derived(design)
    ok = code != 0 and unchanged and len(errors) == 1 and expected in errors[0]
    check(ok, f"{rule}: refused, and nothing is written{'' if ok else f'; got {code}, {errors or found}'}")

code, after, err = run('{"version": "0.1", "places": {}, }')
check(code != 0 and after == '{"version": "0.1", "places": {}, }' and any("the text is not JSON" in e for e in err),
      "text that is not JSON: refused, and nothing is written")
code, after, err = run('[1, 2]')
check(code != 0 and after == "[1, 2]" and any("the whole is not an object" in e for e in err),
      "a file whose whole is not an object: refused, and nothing is written")
twice = json.dumps(GOOD).replace('"edge": {"B1"', '"edge": {"B1": {"track": {"section": "S1", "end": "a"}}, "B1"')
code, after, err = run(twice)
check(code != 0 and after == twice and any("places, A, edge, B1: the key is written twice" in e for e in err),
      "a key written twice in one object: refused, and nothing is written")
d = broken(LINE + ("stations", "A"), setter("service", "express"))
d["places"]["A"]["control point"] = "yes"
d["places"]["A"]["irj"]["J1"]["right"] = {"switch": "1"}
d["layout"]["subdivision"]["S"]["line"]["L"]["mains"]["M1"].pop("to")
d.pop("version")
code, found, errors, warnings, unchanged = derived(d)
check(code != 0 and unchanged and len(errors) == 5,
      "five errors of form, in the version, the line and the places: the deriver reports each, and writes nothing")

TEXTS = json.dumps(GOOD)
for number_ in ("NaN", "Infinity", "-Infinity", "1e999"):
    text = TEXTS.replace('"distance": 1.5', f'"distance": {number_}')
    code, after, err = run(text)
    check(code != 0 and after == text and any("locations, 1, distance: " in e and "is not a number" in e for e in err),
          f"a distance of {number_}: refused, and nothing is written")

# ------------------------------------------------------------ findings (File Form 5.3)
FINDINGS = [
    # File Form 3.4: two bands of one list that share a stretch on one track. The finding is on each.
    (band("freight speed", "V5", setter("tracks", [{"track": "T2", "limit": 30}, {"track": "T3", "limit": 30}])),
     ["band overlap: V4: it shares a stretch with band V5 of `freight speed` on main track T2",
      "band overlap: V5: it shares a stretch with band V4 of `freight speed` on main track T2"],
     "two bands of `freight speed` that share a stretch and list one main track in common"),
    (band("freight speed", "V4", lambda r: (r.pop("tracks"), r.update(limit=40))),
     ["band overlap: V4: it shares a stretch with band V5 of `freight speed` on main track T3",
      "band overlap: V5: it shares a stretch with band V4 of `freight speed` on main track T3"],
     "a speed band for every main track that shares a stretch with one for a single main track"),
    (band("passenger speed", "V2", setter("from", {"at": "A", "edge": "B1"})),
     ["band overlap: V1: it shares a stretch with band V2 of `passenger speed` on every main track",
      "band overlap: V2: it shares a stretch with band V1 of `passenger speed` on every main track"],
     "two speed bands for every main track that share a stretch"),
    (band("mains", "M1", setter("to", {"at": "A", "edge": "E1"})),
     ["band overlap: M1: it shares a stretch with band M2 of `mains` on every main track",
      "band overlap: M2: it shares a stretch with band M1 of `mains` on every main track"],
     "two bands of `mains` that share a stretch"),
    (band("method", "A1", setter("to", {"location": "Tunnel east"})),
     ["band overlap: A1: it shares a stretch with band A2 of `method` on every main track",
      "band overlap: A2: it shares a stretch with band A1 of `method` on every main track"],
     "two bands of `method` that share a stretch"),
    # File Form 3.2, 3.3
    (broken(LINE + ("locations", 3), setter("distance", 0.5)),
     ["distance order: L Creek: its distance 0.5 is less than 2.0, that of Yard limit before it"],
     "locations whose distances fall along the list"),
    (broken(LINE + ("locations", 5), setter("distance", 7.0)),
     ["equation: L Tunnel west: its distance 7.0 falls on neither side of the equation after B, 4.0 = 10.0"],
     "a location whose distance falls between the two counts of an equation"),
    (broken(LINE + ("equations", 0), setter("after", "Z")),
     ["reference: L: the equation after Z is after no station of the line"], "an equation after a station that the line does not list"),
    (broken(LINE + ("stations",), setter("Q", {})), ["station location: L Q: line L has no location Q"],
     "a station with the ID of no location"),
    (broken(LINE + ("stations", "A", "platforms", "P1"), dropper("sections")), ["expected field: P1: states no `sections`"],
     "a platform that states no section"),
    (broken(LINE + ("stations", "A", "platforms", "P1"), setter("sections", [{"at": "A", "section": s} for s in ("S1", "S2", "S3")])),
     ["platform sections: P1: it serves 3 sections"], "a platform that serves three sections"),
    (broken(LINE + ("stations", "A", "platforms", "P1"), setter("sections", [{"at": "A", "section": "S9"}])),
     ["reference: P1: its `sections` name section S9 of A, which does not exist"], "a platform at a section that the file does not hold"),
    (broken(LINE + ("stations", "A", "platforms", "P1"), dropper("side")), ["expected field: P1: serves one section, and states no `side`"],
     "a platform at one section that states no side"),
    # File Form 3.4
    (band("mains", "M1", lambda r: r.update({"from": r["to"], "to": {"at": "A", "edge": "B1"}})),
     ["band backward: M1: its `from`, switch 1 of A, lies past its `to`, edge B1 of A"], "a band whose `from` is past its `to`"),
    (band("method", "A2", setter("to", {"station": "Q"})),
     ["reference: A2: its `to` names station Q, which line L does not have"], "a band that ends at a station that the line does not list"),
    (band("passenger speed", "V2", setter("to", {"station": "C"})),
     ["band limit: V2: `to` station C: a band of `passenger speed` begins and ends at a switch, an edge, a location, a mast or a sign"],
     "a speed band that ends at a station"),
    *((band(ls, i, setter("to", {"location": "Nowhere"})), [f"reference: {i}: its `to` names location Nowhere, which line L does not have"],
       f"a band of `{ls}` that ends at a location that the line does not have")
      for ls, i in (("mains", "M2"), ("method", "A2"), ("freight speed", "V5"))),
    *((band(ls, i, setter("to", {"at": "A", "edge": "E9"})), [f"reference: {i}: its `to` names edge E9 of A, which does not exist"],
       f"a band of `{ls}` that ends at an edge that the file does not hold")
      for ls, i in (("mains", "M2"), ("method", "A2"), ("freight speed", "V5"))),
    (sign({}, "L9"), ["reference: V2: its `to` names sign L9 of A, which does not exist"], "a speed band that ends at a sign that the place does not have"),
    (sign({"kind": None}), ["A: expected field: L1: states no `kind`"], "a sign that does not say what it is for"),
    (broken(LINE + ("mains", "M1"), setter("to", {"at": "A", "sign": "L1"}), sign({"location": "Points"})),
     ["band limit: M1: `to` sign L1 of A: a band of `mains` begins and ends at a switch, an edge or a location"],
     "a band of main tracks that ends at a sign"),
    (band("method", "A2", dropper("DTC blocks")), ["expected field: A2: is DTC, and lists no `DTC blocks`"], "a DTC band that lists no blocks"),
    (band("freight speed", "V5", setter("tracks", [{"track": "T9", "limit": 30}])),
     ["reference: V5: its `tracks` name main track T9, which no `mains` band of line L has"],
     "a speed band for a main track that no band of `mains` has"),
    (band("freight speed", "V4", setter("from", {"at": "A", "switch": "7"})),
     ["reference: V4: its `from` names switch 7 of A, which does not exist"], "a point at a thing that the file does not hold"),
    (band("mains", "M2", setter("main tracks", [{"id": "T2"}])),
     ["reference: V5: its `tracks` name main track T3, which no `mains` band of line L has"],
     "a band that lists one of two main tracks, with a speed band for the other"),
    *((double(one_track(first), T3="right", **({"T2": second} if second else {})),
       [f"current of traffic: M1: its main track T2 states {one}, and band M2 states {two} for the same track",
        f"current of traffic: M2: its main track T2 states {two}, and band M1 states {one} for the same track"],
       f"a main track for which one band states {one} and another {two}")
      for first, one, second, two in (("right", "the current of traffic right", "left", "the current of traffic left"),
                                      ("left", "the current of traffic left", None, "no current of traffic"),
                                      (None, "no current of traffic", "left", "the current of traffic left"))),
    (broken(A + ("section", "S2"), setter("tags", [*MAIN, "T2", "T3"])),
     ["A: main track section: S2: it carries the IDs of 2 main tracks: T2 and T3"], "a section that carries the IDs of two main tracks"),
    (band("mains", "M2", setter("main tracks", [{"id": "T2", "name": "Main 1"}, {"id": "T2", "name": "Main 2"}, {"id": "T3"}])),
     ["unique ID: L T2: band M2 lists two main tracks with the ID T2"], "two main tracks of one band with one ID"),
    (second_line(lambda d: at(d, LINE[:-1])["M"].update(locations=[{"id": "X", "distance": 0.0}, {"id": "Y", "distance": 1.0}], mains={
        "M9": {"from": {"location": "X"}, "to": {"location": "Y"}, "main tracks": [{"id": "T1"}]}})),
     ["unique ID: M T1: main tracks of two lines have the ID T1"], "main tracks of two lines with one ID"),
    # File Form 4.4: a point is somewhere along its line
    (second_line(lambda d: (at(d, LINE[:-1])["M"].update(locations=[{"id": "Away", "distance": 0.0}]),
                            at(d, A + ("edge", "E2")).update(location={"line": "M", "location": "Away"}))),
     ["reference: V5: its `to` names edge E2 of A, which is on line M, and not on line L"], "a band that ends at a thing on another line"),
    (joined({"at": "A", "edge": "E2"}), ["reference: M3: its `from` names edge E2 of A, which is on line L, and not on line M"],
     "a band of a branch that begins at the edge of the other line that leads to its subdivision"),
    (joined({"location": "Creek"}), ["reference: M3: its `from` names location Creek, which line M does not have"],
     "a band that begins at a location of another line"),
    (joined({"location": "D"}, lambda d: at(d, ("layout", "subdivision", "T", "line", "M")).update(
        annotations={"N3": {"kind": "river", "name": "River", "at": {"at": "A", "edge": "E2"}}})),
     ["reference: N3: its `at` names edge E2 of A, which is on line L, and not on line M"], "an annotation at a thing of another line"),
    (broken(A + ("edge", "E2"), setter("location", "Nowhere")),
     ["point: V5: its `to` is edge E2 of A, which is at no location of line L, so its order along the line is unknown",
      "A: reference: E2: its `location` names Nowhere of line L, which does not exist"],
     "a band that ends at a thing whose location the line does not have"),
    # Data Model 4.3: a DTC block, a station
    (band("method", "A2", setter("DTC blocks", [{"name": "C", "from": {"location": "Creek"}}])),
     ["DTC block: A2: DTC block C reaches outside the band"], "a DTC block that begins before its band"),
    (band("method", "A2", setter("DTC blocks", [{"name": "C", "from": {"location": "Limit 1"}, "to": {"location": "C"}},
                                                {"name": "D", "from": {"location": "Tunnel east"}}])),
     ["DTC block: A2: DTC blocks C and D share a stretch"], "two DTC blocks that share a stretch"),
    (broken(LINE + ("locations", 4), setter("name", "A")),
     ["station name: L A: station B has its name, A", "station name: L B: station A has its name, A"], "two stations with one name"),
    # File Form 3.5
    (broken(LINE + ("annotations", "N1"), dropper("kind")), ["expected field: N1: states no `kind`"], "an annotation with no kind"),
    (broken(LINE + ("annotations", "N1"), dropper("at")),
     ["expected field: N1: states neither `at` nor `from` and `to`"], "an annotation with no position"),
    (broken(LINE + ("annotations", "N1"), setter("at", {"station": "Q"})),
     ["reference: N1: its `at` names station Q, which line L does not have"], "an annotation at a station that the line does not list"),
    # File Form 4.2 to 4.4: connections and locations
    (broken(A + ("irj", "J1"), dropper("left")),
     ["A: expected field: J1: nothing on its left", "A: connection: S1: its b end names irj J1 (left) of A, which names nothing back"],
     "a joint with nothing on its left, which a section names"),
    (broken(A + ("edge", "E1"), setter("track", {"section": "S3", "end": "b"})),
     ["A: connection: E1: its track is named by section S2 (b) of A, and names section S3 (b) of A; its track names section S3 (b) of A, which names edge E2 of A",
      "A: connection: S2: its b end names edge E1 of A, which names section S3 (b) of A",
      "A: connection: S3: its b end is named by edge E1 of A, and names edge E2 of A"],
     "an edge that names a section which ends at another edge, and is named by a third: on each of the three"),
    (broken(S1, setter("a", {"edge": "B9"})),
     ["A: reference: S1: its a end names edge B9, which does not exist",
      "A: connection: B1: its track names section S1 (a) of A, which names nothing back"],
     "a section that names an edge that the file does not hold, where another edge names the section"),
    (broken(("places",), setter("X", {"house": {"H": {}}})),
     ["X: location: H: it refers to no location, and neither does its place"], "a thing with no location, at a place with none"),
    (broken(A + ("irj", "J1"), setter("location", "Nowhere")),
     ["A: reference: J1: its `location` names Nowhere of line L, which does not exist"], "a thing at a location that the line does not have"),
    (broken(A + ("edge", "E1"), setter("leads to", "Yard")),
     ["A: edge: E1: it names the subdivision \"Yard\", which the layout does not define"], "an edge that leads to no subdivision of the layout"),
    # File Form 3.0: the tags of a thing of track
    (broken(S1, dropper("tags")), ["A: line tag: S1: it carries no line's tag"], "a section with no tag"),
    (broken(S1, setter("tags", ["main track"])), ["A: line tag: S1: it carries no line's tag"],
     "a section with the tag `main track` and no line's tag"),
    (broken(A + ("edge", "B1"), setter("tags", ["main track", "Yard"])), ["A: line tag: B1: it carries no line's tag"],
     "an edge with a tag that is no line's"),
    (second_line(lambda d: at(d, S1).update(tags=["L", "M", "main track"])), ["A: line tag: S1: it carries the tags of 2 lines: L and M"],
     "a section with the tags of two lines"),
    (second_line(lambda d: at(d, SWITCH).update({"tags": ["L", "M", "main track"], "switch.authorization": "LOCKED", "switch.operation": "POWER"})),
     ["A: line tag: 1: it carries the tags of 2 lines: L and M"], "a switch with the tags of two lines"),
    (broken(A, setter("house", {"H": {"tags": ["main track"]}})), ["A: factory tag: H: it carries the factory tag `main track`, and a house is no track"], "a house with the tag `main track`"),
    # File Form 3.8: a gang
    (broken(SWITCH, lambda r: r.update({"follows": "9", "switch.operation": "POWER"})),
     ["A: reference: 1: its `follows` names switch 9, which does not exist"], "a switch that follows one that the file does not hold"),
    (gang("5"), ["A: gang: 5: it follows itself"], "a switch that follows itself, and so has no authorization: nothing is presumed about it"),
    (broken(SWITCH, dropper("switch.authorization")), ["A: expected field: 1: states no `switch.authorization`"], "a switch that follows no other and states no authorization"),
    (broken(LINE + ("method",), dropper("A1"), broken(SWITCH, dropper("switch.authorization"))), ["A: expected field: 1: states no `switch.authorization`"],
     "the same on main track under CTC: it is not read as a crew's"),
    (broken(SWITCH, dropper("switch.operation")), ["A: expected field: 1: states no `switch.operation`"], "a switch that follows no other and states no operation"),
    (broken(SWITCH, dropper("switch.operation"), broken(SWITCH, setter("switch.authorization", "DISPATCHER"))), ["A: expected field: 1: states no `switch.operation`"],
     "a dispatcher's switch that states no operation: it is not taken as one with no motor"),
    (broken(SWITCH, dropper("switch.operation"), broken(SWITCH, dropper("switch.authorization"))),
     ["A: expected field: 1: states no `switch.authorization`; states no `switch.operation`"], "a switch that states neither"),
    (gang("1", **{"switch.operation": "MANUAL"}), ["A: switch operation: 5: it follows another, and is MANUAL: it has no motor"], "a follower with no motor"),
    (broken(A, lambda a: a["switch"]["5"].pop("switch.operation"), gang("1")), ["A: expected field: 5: states no `switch.operation`"],
     "a follower that states no operation"),
    (broken((), lambda d: (one_main(d), derail_follows(d, "MANUAL"))),
     ["A: switch operation: 8D: it follows another, and is MANUAL: it has no motor"], "a derail with no motor that follows a crew's switch"),
    (gang("1", **{"switch.authorization": "LOCKED"}), ["A: gang: 5: it states `switch.authorization`, which its leader 1 states"],
     "a follower that states an authorization of its own"),
    (broken(SWITCH, setter("switch.authorization", "DISPATCHER")), ["A: switch operation: 1: it is DISPATCHER, and MANUAL: it has no motor"],
     "a dispatcher's switch with no motor"),
    (broken(SWITCH, setter("switch.authorization", "LOCKED")), ["A: switch operation: 1: it is LOCKED, and MANUAL: it has no motor"],
     "a locked switch with no motor: points thrown by hand cannot be kept locked at normal"),
    (broken(SWITCH, lambda r: r.update({"follows": "9", "switch.authorization": "DUAL"})),
     ["A: reference: 1: its `follows` names switch 9, which does not exist",
      "A: switch operation: 1: it is DUAL, and MANUAL: it has no motor"],
     "a dual switch with no motor, which follows one that the file does not hold"),
    # File Form 3.13: track circuits and blocks
    (detected(lambda a: a["block"]["1T"].pop("track circuits")),
     ["A: empty block: 1T: it lists no track circuit", "A: track circuit block: 1T: it is in no block"],
     "a block that lists no track circuit, and a track circuit in no block"),
    (detected(lambda a: a["block"]["2T"]["track circuits"].append("1T")), ["A: track circuit block: 1T: it is in the blocks 1T and 2T, and is no optical detector at the insulated joint between them"],
     "a track circuit in two blocks"),
    (detected(lambda a: a["track circuit"]["1T"].pop("on")), ["A: track circuit placement: 1T: it is placed nowhere: it states no `on`, and no switch, derail or insulated joint lists it"],
     "a track circuit that is placed nowhere"),
    (detected(lambda a: a["track circuit"]["2T"].update(on={"section": "S2"})), ["A: track circuit placement: 2T: it is placed twice: at section S2 of A and at switch 1 of A"],
     "a track circuit that a switch lists and that states a section"),
    (detected(lambda a: (a["track circuit"].update({"3T": {"on": {"section": "S2"}, "detector": "current-sensing"}}),
                         a["block"].update({"3T": {"track circuits": ["3T"]}}))),
     ["A: track circuit overlap: 2T: it is current-sensing, and so is 3T of A, between the same insulated joints",
      "A: track circuit overlap: 3T: it is current-sensing, and so is 2T of A, between the same insulated joints"],
     "two current-sensing track circuits with no insulated joint between them: on each"),
    (detected(lambda a: a["block"]["1T"]["track circuits"].append("9T")),
     ["A: reference: 1T: its `track circuits` names track circuit 9T, which does not exist"],
     "a block that lists a track circuit that the file does not hold"),
    # File Form 3.15: masts
    (signaled(lambda a: a["irj"]["J1"].pop("masts")), ["A: mast placement: 1W: no joint lists it"], "a mast that no joint lists"),
    (signaled(lambda a: a["mast"]["1W"].update(signal="2")), ["A: reference: 1W: its `signal` names signal 2, which does not exist"],
     "a mast whose signal has no record"),
    (signaled(lambda a: a["mast"]["1W"].pop("heads")), ["A: expected field: 1W: states no `heads`"], "a mast that states no heads"),
    # File Form 3.1, 3.24, 3.25: the railroad and its era
    (prototype("1902", (1990, "Book 1", "COLOR_LIGHT")), ["era: Small: its era 1902 is earlier than the first entry of railroad R"],
     "an era earlier than the first entry of the railroad"),
    (prototype("1960", (1950, "Book 2", "COLOR_LIGHT")), ["era: Small: its era 1960 is earlier than rulebook Book 2, of 1985"],
     "an era earlier than the rulebook"),
    (prototype("1990", (1950, "Book 1", "POSITION_LIGHT"), (1985, "Book 2", "COLOR_LIGHT")),
     [], "a railroad that has had two families of mast, and a layout that states neither and has no mast: the check waits for a mast"),
    (prototype("1960", (1950, "Book 1", "POSITION_LIGHT"), (1985, "Book 2", "COLOR_LIGHT"), **{"mast family": "COLOR_LIGHT"}),
     ["mast family: Small: its `mast family` is COLOR_LIGHT, which railroad R has not had by 1960"],
     "a family of mast that the railroad has not had by the era"),
    (broken(LAYOUT, setter("railroad", "Q")), ["reference: Small: its `railroad` names Q, which does not exist"],
     "a railroad that the file does not hold"),
    (broken(LAYOUT, setter("disabled checks", ["no such check"])), ["reference: Small: its `disabled checks` name check \"no such check\", which does not exist"],
     "a disabled check that does not exist"),
    # Data Model 4.3: a crew's switch on main track
    (under_ctc({}), ["A: crew switch on CTC main track: 1: it is CREW, and its common, normal and reverse ends are on main track under CTC"],
     "a crew's switch on main track under CTC"),
    (under_ctc({}, one_main), ["A: crew switch on CTC main track: 1: it is CREW, and its common and reverse ends are on main track under CTC"],
     "a crew's switch under CTC with two of its ends on main track"),
    (methods(("A", "B", "CTC"), ("B", "C", "DTC")), ["A: crew switch on CTC main track: 1: it is CREW, and its common, normal and reverse ends are on main track under CTC"],
     "a crew's switch on main track where a CTC band and a DTC band meet"),
    (methods(("A", "B", "DTC")), ["A: crew switch on CTC main track: 1: it is CREW, and its common, normal and reverse ends are on main track under CTC"],
     "a crew's switch on main track where a DTC band ends and the subdivision's CTC goes on"),
]

for design, expected, rule in FINDINGS:
    code, found, errors, warnings, _ = derived(design)
    ok = code == 0 and not errors and found is not None and sorted(found) == sorted(expected)
    n = "one finding" if len(expected) == 1 else f"{len(expected)} findings"
    check(ok, f"{rule}: derives, with {n}{'' if ok else f'; got {code}, {errors or found}'}")


def new_findings(change):
    """What the stand-in finds after a change, beside what it finds without."""
    d = copy.deepcopy(STAND_IN)
    d.pop("derived")
    change(d)
    code, found, *_ = derived(d)
    return sorted(set(found or [f"exit {code}"]) - set(findings(STAND_IN["derived"])))


STAND_IN_CASES = [
    (lambda d: d["railroads"]["SP"]["entries"].insert(0, {"from": 1950, "rulebook": "SP-1990", "mast family": "POSITION_LIGHT"}),
     ["mast family: SPCoast: railroad SP has had COLOR_LIGHT and POSITION_LIGHT by 1992, and none is stated"],
     "a railroad that has had two families of mast, and a layout with masts that states neither"),
    (lambda d: (d.pop("field units"), [p.update(runs=[r for r in p["runs"] if "field unit" not in r]) for p in d["processors"].values()]),
     [], "a design that states no field unit: no interlocking is asked for one"),
    (lambda d: d.pop("processors"), [], "a design that states no processor: no office and no field unit is asked for one"),
    (lambda d: d["field units"]["Gilroy"]["interlockings"].append("Sargent"),
     ["interlocking field unit: Sargent: 2 field units hold its interlocking: Gilroy and Sargent"], "an interlocking that two field units hold"),
    (lambda d: d["field units"]["Gilroy"]["interlockings"].clear(),
     ["interlocking field unit: Gilroy: no field unit holds its interlocking"], "an interlocking that no field unit holds"),
    (lambda d: d["processors"]["Gilroy"]["runs"].append({"office": "SouthCTC"}),
     ["processor: SouthCTC: it runs on 2 processors: Gilroy and SouthCTC"], "an office that two processors run"),
    (lambda d: d["processors"]["SouthCTC"]["transports"]["MQTT"]["encodings"].update(USS506={"topic": "/x"}),
     ["encoding: SouthCTC: encoding USS506 is on transport MQTT, of the kind MQTT"], "an encoding on another kind of transport than its own"),
    (lambda d: d["places"]["Gilroy"]["train order"]["Gilroy"].update(faces=["E", "W", "N"]),
     ["Gilroy: train order face: Gilroy: its face N is the letter of no direction word"],
     "a face of a train order signal that is no direction word of the layout"),
    (lambda d: d["places"]["Watsonville"]["switch"]["5"].pop("switch.hand"),
     ["Watsonville: ladder hand: 5: it is on a ladder and states no hand, so its legs are taken normal first"], "a switch on a ladder that states no hand"),
    (lambda d: d["places"]["Watsonville"]["ladder"].update(Second={"start": {"switch": "3", "end": "common"}}),
     ["Watsonville: ladder overlap: 11: it is on the ladders Departure and Second",
      "Watsonville: ladder overlap: 13: it is on the ladders Departure and Second",
      "Watsonville: ladder overlap: 3: it is on the ladders Departure and Second",
      "Watsonville: ladder overlap: 5: it is on the ladders Departure and Second",
      "Watsonville: ladder overlap: 7: it is on the ladders Departure and Second",
      "Watsonville: ladder overlap: 9: it is on the ladders Departure and Second"], "two ladders with the same switches"),
    (lambda d: d["places"]["Watsonville"]["ladder"]["Arrival"].update(start={"irj": "J17", "end": "right"}),
     ["Watsonville: ladder start: Arrival: from its start the track meets no dispatcher's switch at its points"],
     "a ladder whose start leads to no points"),
    (lambda d: d["processors"]["Gilroy"]["elements"].append({"type": "SENSOR", "serves": {"at": "Corporal", "track circuit": "832T"}}),
     ["Corporal: two processors: 832T: elements of processors Gilroy and Corporal serve it"], "a track circuit that elements of two processors serve"),
    (lambda d: d["places"]["Gilroy"]["mast"]["778EC"].update(form="2 heads with lunar"),
     ["Gilroy: mast aspects: 778EC: rulebook SP-1990 has no entry for COLOR_LIGHT, 2 heads with lunar"], "a form of mast that the rulebook does not have"),
    (lambda d: [d["places"]["Corporal"]["switch"][s].update({"switch.distance": 82.9}) for s in ("827", "829")],
     ["Corporal: name: 829: its name is 829, which is that of switch 827",
      "Corporal: name: 830: its name is 830, which is that of signal 828"], "two switches of a place with one distance, and so one name, and their signals with them"),
    (lambda d: d["places"]["Christopher"]["switch"]["815A"].update({"switch.distance": 81.5}),
     ["Christopher: switch distance: 815A: it follows 815, and states a distance of its own"], "a follower that states a distance"),
    (lambda d: (d["layout"].update(preferences={"switch names": "milepost"}),
                d["places"]["Corporal"]["switch"]["829"].update({"switch.distance": 83.0})),
     ["Corporal: switch number: 829: its distance 83 gives 830, and the layout's switches are odd"], "a switch whose distance gives an even number on a layout of odd ones"),
    (lambda d: d["places"]["Corporal"]["irj"]["J2"]["masts"].append("830EAB"),
     ["Corporal: mast placement: 830EAB: two joints list it: J2 of Corporal and J1 of Corporal",
      "Corporal: signal name: 830: its masts face the points of switch 827 and switch 829, and a train reaches each through the other: "
      "each is the switch of a signal of its own"], "a mast that two joints list, and so a signal at the points of two switches"),
    (lambda d: d["places"]["Christopher"]["switch"]["815A"].update({"switch.authorization": "DISPATCHER"}),
     ["Christopher: gang: 815A: it states `switch.authorization`, which its leader 815 states"],
     "a crossover whose second switch states the authorization that its leader states"),
    (lambda d: (d["offices"].update(NorthCTC={}), d["processors"]["SouthCTC"]["runs"].append({"office": "NorthCTC"}),
                at(d, ("layout", "subdivision", "Coast", "line", "Coast")).update(
                    office=[{"from": "San Jose", "to": "Luchessa", "is": "NorthCTC"},
                            {"from": "Carnadero", "to": "Corporal", "is": "SouthCTC"},
                            {"from": "Logan", "to": "Watsonville Junction", "is": "SouthCTC"}])),
     ["station office: Coast Sargent: its interlocking Sargent has no office: no assignment gives it one, and subdivision Coast states none"],
     "two offices, and a station with an interlocking that is assigned to neither"),
    (lambda d: (d["offices"].update(NorthCTC={}), d["processors"]["SouthCTC"]["runs"].append({"office": "NorthCTC"}),
                d["places"]["Sargent"].update(operator="TOWER"),
                at(d, ("layout", "subdivision", "Coast", "line", "Coast")).update(
                    office=[{"from": "San Jose", "to": "Luchessa", "is": "NorthCTC"},
                            {"from": "Carnadero", "to": "Corporal", "is": "SouthCTC"},
                            {"from": "Logan", "to": "Watsonville Junction", "is": "SouthCTC"}])),
     [], "two offices, and a station whose interlocking is worked from a tower and is assigned to neither"),
    (lambda d: (d["processors"]["SouthCTC"]["elements"].clear(), d["places"]["Corporal"]["irj"]["J2"]["masts"].clear(),
                d["places"]["Christopher"]["irj"]["J8"]["masts"].clear()),
     ["Christopher: mast placement: 816WAB: no joint lists it",
      "Corporal: mast placement: 828EA: no joint lists it",
      "interlocking track: Christopher: its masts and those of Corporal cover the same track: derail 827D of Corporal, section S1 of Corporal, section S2 of Christopher, switch 813 of Christopher, switch 815 of Christopher, switch 815A of Christopher, switch 827 of Corporal, switch 829 of Corporal",
      "interlocking track: Corporal: its masts and those of Christopher cover the same track: derail 827D of Corporal, section S1 of Corporal, section S2 of Christopher, switch 813 of Christopher, switch 815 of Christopher, switch 815A of Christopher, switch 827 of Corporal, switch 829 of Corporal"],
     "two interlockings whose home signals on the track between them stand at no joint: a finding on each of the two, and on each mast"),
]
for change, expected, rule in STAND_IN_CASES:
    found = new_findings(change)
    ok = found == sorted(expected)
    check(ok, f"SPCoast with {rule}: a finding{'' if ok else f'; got {found}'}")

# Main track with no method of operation.
d = broken(("layout", "subdivision", "S"), dropper("method"))
at(d, LINE)["method"].pop("A1")
code, found, *_ = derived(d)
check(code == 0 and sorted(found) == sorted(f"A: method of operation: {name}: it is main track with no method of operation: no `method` band of line L "
                                           "covers it, and subdivision S states no method" for name in ("S1", "S2", "S3", "1")),
      f"main track that no band of `method` covers, in a subdivision that states no method: a finding on each piece of it")
d = broken(("layout", "subdivision", "S"), dropper("method"))
at(d, LINE).pop("method")
code, found, *_ = derived(d)
check(code == 0 and found == ["method of operation: L: its main track has no method of operation: the line has no `method` band, "
                              "and subdivision S states no method"],
      "a line with main track and no band of `method`, in a subdivision that states no method: one finding, on the line")
for path in (A + (k, n) for k in ("section", "switch", "edge") for n in GOOD["places"]["A"][k]):
    at(d, path)["tags"] = ["L"]
at(d, LINE).update(mains={}, **{"freight speed": {}})
code, found, *_ = derived(d)
check(code == 0 and found == [], "the same line with no track that is tagged `main track`: it has no main track, and no finding")

code, found, *_ = derived(branch())
check(code == 0 and found == ["method of operation: M: its main track has no method of operation: the line has no `method` band, "
                              "and subdivision T states no method"],
      f"a branch with main track, in a subdivision that states no method: one finding, on the branch{'' if found and len(found) == 1 else found}")
code, found, *_ = derived(branch(method={"is": "DTC"}))
check(code == 0 and found == [], "the same branch in a subdivision that states its method: no finding")
d = branch()
for things in d["places"]["D"].values():
    for thing in things.values():
        thing["tags"] = ["M"]
code, found, *_ = derived(d)
check(code == 0 and found == [], "the same branch with no track that is tagged `main track`: no finding about its method")
d = second_line(lambda d: (at(d, LINE[:-2]).pop("method"), at(d, S1).update(tags=["M", "main track"]),
                           at(d, LINE)["method"].update(A1={"from": {"station": "A"}, "to": {"location": "Limit 1"}, "is": "TWC"})))
code, found, *_ = derived(d)
check(code == 0 and found == ["method of operation: M: its main track has no method of operation: the line has no `method` band, "
                              "and subdivision S states no method"],
      f"a second line of a subdivision that states no method, where bands cover the first: one finding, on the second line{'' if found and len(found) == 1 else found}")

# A check that is disabled, and a finding that is ignored (File Form 3.1, 5.3).
nowhere = broken(A + ("edge", "E1"), setter("leads to", "Yard"))
at(nowhere, S1)["tags"] = ["main track"]
code, found, *_ = derived(broken(LAYOUT, setter("disabled checks", ["edge"]), nowhere))
check(code == 0 and found == ["A: line tag: S1: it carries no line's tag"],
      "a disabled check gives no finding, and every other check runs")
ignored = broken(LAYOUT, setter("ignored findings", [{"check": "edge", "item": {"at": "A", "edge": "E1"}, "reason": "Later"}]), nowhere)
code, after, err = run(json.dumps(ignored))
after = json.loads(after)
check(code == 0 and after["layout"]["ignored findings"] == ignored["layout"]["ignored findings"]
      and any("2 findings, 1 of them ignored by the layout" in e for e in err) and len(findings(after["derived"])) == 2,
      "an ignored finding: the layout keeps the ignore, and the deriver counts the finding as ignored")
code, after, err = run(json.dumps(broken(A + ("edge", "E1"), dropper("leads to"), ignored)))
check(code == 0 and len(json.loads(after)["layout"]["ignored findings"]) == 1 and any("an ignore whose finding does not arise: edge" in e for e in err),
      "an ignore whose finding does not arise: the deriver says so, and leaves the list to the designer")

# Designs that are well stated.
for design, rule in [
    (under_ctc({"switch.authorization": "LOCKED", "switch.operation": "POWER"}, one_main),
     "a track that is not tagged `main track`, past a locked switch that is"),
    (broken(LINE, lambda r: (r.pop("mains"), r.pop("freight speed"))), "a line that states no band of main tracks"),
    (band("passenger speed", "V2", dropper("limit")), "a speed band that states no limit, which the track class gives"),
    (broken(("layout", "subdivision", "S"), lambda r: r.update({"method": {"is": "TWC"}})),
     "a crew's switch on main track under track warrants"),
    (broken(("layout", "subdivision", "S"), lambda r: (r.pop("method"), at({"S": r}, ("S", "line", "L")).update(
        method={"A1": {"from": {"station": "A"}, "to": {"station": "C"}, "is": "TWC"}}))),
     "bands that cover all the main track of a subdivision that states no method"),
    (under_ctc({"switch.authorization": "DISPATCHER", "switch.operation": "POWER"}), "a dispatcher's switch on main track under CTC"),
    (under_ctc({"switch.authorization": "DUAL", "switch.operation": "POWER"}), "a dual switch on main track under CTC"),
    (under_ctc({"switch.authorization": "LOCKED", "switch.operation": "POWER"}), "a locked switch on main track under CTC"),
    (gang("1"), "a switch on main track under CTC that follows a dispatcher's switch"),
    (gang({"at": "A", "switch": "1"}), "a switch that names the dispatcher's switch that it follows with its place"),
    (second_line(lambda d: at(d, A + ("edge", "B1")).update(tags=["L", "M", "main track"])), "an edge with the tags of two lines"),
    (detected(), "a design with a track circuit and a block on each side of a joint"),
    (detected(lambda a: (a["track circuit"].update(OPT={"detector": "optical"}), a["irj"]["J1"].update({"track circuits": ["OPT"]}),
                         a["block"]["1T"]["track circuits"].append("OPT"), a["block"]["2T"]["track circuits"].insert(0, "OPT"))),
     "an optical detector at the joint between two blocks, in both"),
    (signaled(), "a permissive mast that a joint lists"),
    (sign({}), "a speed band that ends at a speed sign"),
    (broken(("layout", "subdivision", "S"), setter("kind", "branch")), "a subdivision with a label that says what the railroad calls it"),
    (broken(A + ("edge", "E1"), setter("leads to", "S")), "an edge that leads to a subdivision of the layout"),
    (broken(A + ("edge", "E1"), setter("leads to", None)), "an edge whose `leads to` is null, where the track ends"),
    (broken(A + ("edge", "E1"), setter("name", "Santa Clara")), "an edge with a name that states no `leads to`"),
    (joined({"location": "D"}), "a band of a branch that begins at a location of its own line, where the edge of the other line leads to it"),
    *((one_point(*names), f"two bands of `method` that meet at two locations of one distance, where the first ends at the {which}")
      for names, which in ((("Yard limit", "Post"), "earlier of the two in the list"), (("Post", "Yard limit"), "later"))),
    (one_point("Yard limit", "Post", "Yard limit"), "a band whose `from` is the later in the list of two locations of one distance, and its `to` the earlier"),
    *((band(ls, i, setter("to", {"location": "C"})), f"a band of `{ls}` that ends at a location of the line")
      for ls, i in (("mains", "M2"), ("method", "A2"), ("passenger speed", "V2"), ("freight speed", "V5"))),
    (broken(LAYOUT, setter("tag table", {"beet trains": {"meaning": "x"}})), "a layout with a tag of the designer's"),
    (band("mains", "M1", dropper("main tracks")), "a band of `mains` with no list of main tracks"),
    (band("mains", "M1", setter("main tracks", [])), "a band of `mains` with an empty list: no main track"),
    (band("mains", "M2", setter("main tracks", [{"id": i} for i in ("T2", "T3", "T4")])), "a band that lists three main tracks"),
    (band("mains", "M1", setter("main tracks", [{"id": "T2", "name": "Main 1"}])), "a main track that two bands list under its one ID"),
    (band("mains", "M1", setter("main tracks", [{"id": "T2", "name": "Caltrain"}])), "a main track that two bands list under its one ID with two names"),
    (band("mains", "M1", setter("main tracks", [{"id": "T1"}, {"id": "T4"}])), "a band that lists two main tracks on one: the number is the designer's statement"),
    (band("mains", "M1", setter("main tracks", [{"id": "T1", "name": "Main 1"}])), "main tracks of two bands with one name"),
    (broken(A + ("section", "S2"), setter("tags", MAIN)), "a main track with no current of traffic whose ID no section carries"),
    (double(lambda d: at(d, A + ("section", "S3")).update(tags=MAIN), T2="left", T3="right"), "a main track with a current of traffic whose ID no section carries"),
    (double(T2="left", T3="right"), "two main tracks with a current of traffic each way"),
    (double(T2="left", T3="left"), "two main tracks with one current of traffic"),
    (double(T2="left"), "a band where one main track has a current of traffic and one has none"),
    (double(one_track("left"), T2="left", T3="right"), "a main track that two bands list with one current of traffic"),
    (broken(SWITCH, setter("tags", [*MAIN, "T2"])), "a switch that carries the ID of a main track"),
]:
    code, found, errors, warnings, _ = derived(design)
    ok = code == 0 and found == [] and not warnings
    check(ok, f"{rule}: derives with no finding{'' if ok else f'; got {code}, {errors or found}'}")

# ------------------------------------------------------------ the current of traffic of a main track (File Form 3.4)
def routed(change=lambda d: None):
    """double() with a controlled mast at J1 and a mast at the far end of each route from it: J2 on T2 over switch 1 normal,
    whose current is left, and J3 on T3 over switch 1 reversed, whose current is right. The routes run to the right."""
    d = double(T2="left", T3="right")
    a = d["places"]["A"]
    for near, far, joint, edge, t in (("S2", "S4", "J2", "E1", "T2"), ("S3", "S5", "J3", "E2", "T3")):
        a["section"][near]["b"] = {"irj": joint, "end": "left"}
        a["section"][far] = {"a": {"irj": joint, "end": "right"}, "b": {"edge": edge}, "tags": [*MAIN, t]}
        a["irj"][joint] = {"left": {"section": near, "end": "b"}, "right": {"section": far, "end": "a"}, "masts": [joint + "E"]}
        a["edge"][edge]["track"] = {"section": far, "end": "b"}
    a["track circuit"] = {"1T": {"on": {"section": "S1"}, "detector": "current-sensing"}, "2T": {"detector": "current-sensing"},
                          **{i: {"on": {"section": s}, "detector": "current-sensing"} for i, s in (("4T", "S4"), ("5T", "S5"))}}
    a["switch"]["1"]["track circuits"] = ["2T"]
    a["block"] = {t: {"track circuits": [t]} for t in a["track circuit"]}
    a["irj"]["J1"]["masts"] = ["2E"]
    a["signal"] = {"2": {}}
    a["mast"] = {"2E": {"kind": "CONTROLLED", "signal": "2", "direction": "right", "heads": 1},
                 **{j + "E": {"kind": "PERMISSIVE", "direction": "right", "heads": 1} for j in ("J2", "J3")}}
    change(d)
    return d


def routes(design):
    """The routes of mast 2E: the position of switch 1 -> `against`, or None where the route has none."""
    code, after, err = run(json.dumps(design))
    if code:
        return err
    return {r["sections"][0]["switches"]["1"]: r.get("against") for r in json.loads(after)["derived"]["places"]["A"].get("route", {}).get("2E", [])}


def tagged(section, *tags):
    return lambda d: at(d, A + ("section", section)).update(tags=[*MAIN, *tags])


def longer(first, second):
    """Section S4 with these tags, and past it at a plain joint K a new section S6 with those, both between the same insulated joints."""
    def change(d):
        a = d["places"]["A"]
        a["section"]["S4"].update(b={"joint": "K", "end": "left"}, tags=[*MAIN, *first])
        a["joint"] = {"K": {"left": {"section": "S4", "end": "b"}, "right": {"section": "S6", "end": "a"}}}
        a["section"]["S6"] = {"a": {"joint": "K", "end": "right"}, "b": {"edge": "E1"}, "tags": [*MAIN, *second]}
        a["edge"]["E1"]["track"] = {"section": "S6", "end": "b"}
    return change


def points(d):
    """Switch 7, on T2 by its sections past it, meets joint J2 with no section between."""
    a = d["places"]["A"]
    a["switch"]["7"] = {"switch.authorization": "CREW", "switch.operation": "MANUAL", "common": {"irj": "J2", "end": "right"}, "normal": {"section": "S4", "end": "a"},
                        "reverse": {"section": "S6", "end": "a"}, "location": "C", "tags": MAIN}
    a["irj"]["J2"]["right"] = {"switch": "7", "end": "common"}
    a["section"]["S4"]["a"] = {"switch": "7", "end": "normal"}
    a["section"]["S6"] = {"a": {"switch": "7", "end": "reverse"}, "b": {"edge": "E6"}, "tags": [*MAIN, "T2"]}
    a["edge"]["E6"] = {"track": {"section": "S6", "end": "b"}, "location": "C", "tags": MAIN}


def renamed(d):
    one, two = at(d, LINE + ("mains", "M2", "main tracks"))
    one["name"], two["name"] = two["name"], one["name"]


def two_doubles(d):
    """Band M1, on the other side of switch 1, has main track T1 to the right and T4 to the left. Section S4,
    inside band M2, carries T1."""
    at(d, LINE + ("mains", "M1"))["main tracks"] = [{"id": "T1", "name": "Main 1", "current of traffic": "right"},
                                                     {"id": "T4", "name": "Main 2", "current of traffic": "left"}]
    tagged("S1", "T4")(d)
    tagged("S4", "T1")(d)


def three(d):
    """A third main track T4 without a current stands beside T2 to the left and T3 to the right: switch 9, past the reverse end of
    switch 1 and a plain joint, leads to T3 by its normal end and to T4 by its reverse end."""
    at(d, LINE + ("mains", "M2", "main tracks")).append({"id": "T4", "name": "Main 3"})
    a = d["places"]["A"]
    a["joint"] = {"K": {"left": {"switch": "1", "end": "reverse"}, "right": {"switch": "9", "end": "common"}}}
    a["switch"]["9"] = {"switch.authorization": "CREW", "switch.operation": "MANUAL", "common": {"joint": "K", "end": "right"}, "normal": {"section": "S3", "end": "a"},
                        "reverse": {"section": "S7", "end": "a"}, "location": "Points", "tags": MAIN}
    a["switch"]["1"]["reverse"], a["section"]["S3"]["a"] = {"joint": "K", "end": "left"}, {"switch": "9", "end": "normal"}
    a["section"]["S7"] = {"a": {"switch": "9", "end": "reverse"}, "b": {"irj": "J4", "end": "left"}, "tags": [*MAIN, "T4"]}
    a["irj"]["J4"] = {"left": {"section": "S7", "end": "b"}, "right": {"section": "S8", "end": "a"}, "masts": ["J4E"]}
    a["section"]["S8"] = {"a": {"irj": "J4", "end": "right"}, "b": {"edge": "E4"}, "tags": [*MAIN, "T4"]}
    a["edge"]["E4"] = {"track": {"section": "S8", "end": "b"}, "location": "C", "tags": MAIN}
    a["mast"]["J4E"] = {"kind": "PERMISSIVE", "direction": "right", "heads": 1}
    a["track circuit"]["8T"] = {"on": {"section": "S8"}, "detector": "current-sensing"}
    a["block"]["8T"] = {"track circuits": ["8T"]}


AGAINST_T2 = {"NORMAL": "4T", "REVERSE": None}
for change, expected, rule in [
    (lambda d: None, AGAINST_T2, "a route onto a main track whose current of traffic is the other way has `against`, and one with the current has none"),
    (lambda d: current(T2="right", T3="left")(at(d, LINE + ("mains", "M2"))), {"NORMAL": None, "REVERSE": "5T"},
     "with the two currents of traffic exchanged, the other route has `against`"),
    (renamed, AGAINST_T2, "with the names of the two main tracks exchanged, the routes are as they were"),
    (lambda d: at(d, LINE + ("mains", "M2", "main tracks")).reverse(), AGAINST_T2, "with the main tracks in the other order in the list, the routes are as they were"),
    (lambda d: at(d, LINE + ("mains", "M1")).update({"main tracks": [{"id": "T1", "name": "Main 1"}]}), AGAINST_T2,
     "with a main track of another band that has the same name, the routes are as they were"),
    (two_doubles, {"NORMAL": None, "REVERSE": None},
     "a section inside one band that carries the ID of a main track of another has the current of traffic of that main track alone"),
    (one_track("left"), AGAINST_T2, "a main track that two bands list with one current of traffic has that current"),
    (longer([], ["T2"]), {"NORMAL": None, "REVERSE": None},
     "a section that lacks the ID of its main track has no current of traffic, with a section that carries it past a plain joint"),
    (longer(["T2"], []), AGAINST_T2, "a section that carries the ID has the current of traffic, with a section that lacks it past a plain joint"),
    (longer(["T2"], ["T3"]), AGAINST_T2, "of two sections at a plain joint with opposite currents, the route has that of the one that it leaves onto"),
    (longer(["T3"], ["T2"]), {"NORMAL": None, "REVERSE": None}, "with the IDs of those two exchanged, the route has the other current"),
    # Not determined (Roadmap 6, item 26).
    (one_track("right"), {"NORMAL": None, "REVERSE": None}, "a route onto a main track for which two bands state opposite currents has no `against`"),
    (one_track(None), {"NORMAL": None, "REVERSE": None}, "a route onto a main track for which one band states a current and another none has no `against`"),
    (longer(["T2", "T3"], []), {"NORMAL": None, "REVERSE": None}, "a route onto a section with the IDs of two main tracks with opposite currents has no `against`"),
    (points, {"NORMAL": None, "REVERSE": None}, "a route that ends where a switch meets the joint, and no section, has no `against`"),
    (tagged("S4", "Main 1"), {"NORMAL": None, "REVERSE": None}, "a section with a tag that is the name of a main track has no current of traffic"),
]:
    got = routes(routed(change))
    check(got == expected, f"{rule}{'' if got == expected else f'; got {got}'}")

ways = [*({"switch.authorization": a, "switch.operation": o} for a, o in (
    ("DISPATCHER", "POWER"), ("DUAL", "POWER"), ("LOCKED", "POWER"), ("LOCKED", "MANUAL"), ("CREW", "POWER"), ("CREW", "MANUAL"), ("CREW", "SPRING")))]
got = [routes(routed(lambda d: at(d, SWITCH).update(w))) for w in ways]
check(all(g == AGAINST_T2 for g in got), f"a mast has the same routes over a switch whatever its authorization and operation{'' if all(g == AGAINST_T2 for g in got) else f'; got {got}'}")

for way, says in (("left", "the same current"), ("right", "opposite currents"), (None, "a current and none")):
    one, other = routed(one_track(way)), routed(one_track(way))
    at(other, LINE)["mains"] = dict(reversed(at(other, LINE)["mains"].items()))
    got = [(code, json.loads(after).get("derived")) for d in (one, other) for code, after, _ in [run(json.dumps(d))]]
    check(list(at(one, LINE)["mains"]) != list(at(other, LINE)["mains"]) and got[0] == got[1] and got[0][0] == 0,
          f"with two bands that state {says} for one main track, the derived part is the same in either order of the bands in the file")

for ways, expected in ((dict(T2="left", T3="left"), {"T2": "4T", "T3": "5T", "T4": None}), (dict(T2="left", T3="right"), {"T2": "4T", "T3": None, "T4": None})):
    design = routed(lambda d: (three(d), current(**ways)(at(d, LINE + ("mains", "M2")))))
    code, after, err = run(json.dumps(design))
    got = {} if code else {"T2" if at_["1"] == "NORMAL" else "T3" if at_["9"] == "NORMAL" else "T4": r.get("against")
                           for r, at_ in ((r, r["sections"][0]["switches"]) for r in json.loads(after)["derived"]["places"]["A"]["route"]["2E"])}
    check(got == expected and derived(design)[1] == derived(routed())[1], f"of three main tracks, two with a current of traffic, {ways['T2']} and {ways['T3']}, and one with "
          f"none, only a route against a current has `against`{'' if got == expected else f'; got {got}, {err}, {derived(design)[1]}'}")

# ------------------------------------------------------------ a route that leaves signaled track (File Form 6.4)
def leaving(change=lambda a: None, ctc=True):
    """routed() where the track past J3, on the reverse end of switch 1, is dark, and J3 has no mast: change(places' A) edits it.
    The subdivision's CTC holds on the whole line, or the bands of Yard Limits and DTC stand at the two switches."""
    def dark(d):
        a = d["places"]["A"]
        if ctc:
            del at(d, LINE)["method"]
        del a["irj"]["J3"]["masts"], a["mast"]["J3E"], a["track circuit"]["5T"], a["block"]["5T"]
        change(a)
    return routed(dark)


def branching(a):
    """Switch 8 stands in the dark track past J3, with an edge past each of its two legs."""
    a["section"]["S5"]["b"] = {"switch": "8", "end": "common"}
    a["switch"]["8"] = {"common": {"section": "S5", "end": "b"}, "normal": {"section": "S7", "end": "a"},
                        "reverse": {"section": "S8", "end": "a"}, "location": "C", "switch.authorization": "CREW", "switch.operation": "MANUAL", "tags": ["L"]}
    for end, s, edge in (("normal", "S7", "E2"), ("reverse", "S8", "E8")):
        a["section"][s] = {"a": {"switch": "8", "end": end}, "b": {"edge": edge}, "tags": ["L"]}
        a["edge"][edge] = {**a["edge"]["E2"], "track": {"section": s, "end": "b"}, "tags": ["L"]}


def mast_at_end(direction):
    def change(a):
        a["irj"]["J3"]["masts"] = ["J3M"]
        a["mast"]["J3M"] = {"kind": "ABSOLUTE", "direction": direction, "heads": 1}
    return change


def nothing_beyond(a):
    del a["irj"]["J3"]["right"], a["section"]["S5"], a["edge"]["E2"]


def seen_to_edge(a):
    a["track circuit"]["5T"] = {"on": {"section": "S5"}, "detector": "current-sensing"}
    a["block"]["5T"] = {"track circuits": ["5T"]}


def onto_dark(a):
    """Mast 2E turned to the left, onto section S1, which is dark and ends at an edge."""
    del a["track circuit"]["1T"], a["block"]["1T"]
    a["mast"]["2E"]["direction"] = "left"


def no_statement(a):
    """Switch 1, which the dispatcher works, states nothing of a track circuit."""
    a["switch"]["1"]["switch.authorization"] = "DISPATCHER"
    del a["track circuit"]["2T"], a["block"]["2T"], a["switch"]["1"]["track circuits"]


def no_os(a):
    """Switch 1, which the dispatcher works, states that it has no track circuit."""
    no_statement(a)
    a["switch"]["1"]["track circuits"] = []


def no_os_in_a_circuit(a):
    """The same, and a track circuit on the section past the switch reaches over it."""
    no_os(a)
    a["track circuit"]["2T"] = {"on": {"section": "S2"}, "detector": "current-sensing"}
    a["block"]["2T"] = {"track circuits": ["2T"]}


def on_the_leg(a):
    """Switch 1 states nothing, and track circuit 2T is on section S2 at its normal end."""
    no_statement(a)
    a["track circuit"]["2T"] = {"on": {"section": "S2"}, "detector": "current-sensing"}
    a["block"]["2T"] = {"track circuits": ["2T"]}


def id_in_use(a):
    no_statement(a)
    a["track circuit"]["1T1"] = {"on": {"section": "S4"}, "detector": "optical"}
    a["block"]["4T"]["track circuits"].append("1T1")


def no_detection(a):
    no_statement(a)
    del a["track circuit"], a["block"]


def no_authorization(a):
    """Switch 1, which track circuit 2T covers, states no authorization."""
    del a["switch"]["1"]["switch.authorization"]


def neither(a):
    no_statement(a)
    del a["switch"]["1"]["switch.authorization"]


def ungoverned(a):
    """Switch 8 in the dark track states no authorization."""
    branching(a)
    del a["switch"]["8"]["switch.authorization"]


def derail_alone(a):
    """Derail 8D follows no switch and states no authorization."""
    follower_covered(a)
    del a["derail"]["8D"]["follows"]


def crews(a):
    """No track circuit at switch 1, which is a crew's."""
    no_statement(a)
    a["switch"]["1"]["switch.authorization"] = "CREW"


NONE = {"track circuits": []}


def governed(authorization, **stated):
    """Switch 8 in the dark track is not a crew's."""
    def change(a):
        branching(a)
        a["switch"]["8"].update({"switch.authorization": authorization}, **stated)
    return change


def follower(a):
    """Derail 8D in the dark track follows switch 1, which the dispatcher works."""
    a["switch"]["1"]["switch.authorization"] = "DISPATCHER"
    a["section"]["S5"]["b"] = {"derail": "8D", "end": "common"}
    a["derail"] = {"8D": {"common": {"section": "S5", "end": "b"}, "reverse": {"section": "S7", "end": "a"}, "follows": "1", "switch.operation": "POWER",
                          "location": "C", "tags": ["L"]}}
    a["section"]["S7"] = {"a": {"derail": "8D", "end": "reverse"}, "b": {"edge": "E2"}, "tags": ["L"]}
    a["edge"]["E2"]["track"] = {"section": "S7", "end": "b"}


def follower_covered(a):
    """The same, and a track circuit on the section before the derail covers it."""
    follower(a)
    seen_to_edge(a)
    a["edge"]["E2"]["leads to"] = None


def behind_a_mast(a):
    governed("DISPATCHER", **NONE)(a)
    mast_at_end("left")(a)


def other_detector(**detector):
    def change(a):
        a["track circuit"]["5T"] = {"on": {"section": "S5"}, **detector}
        a["block"]["5T"] = {"track circuits": ["5T"]}
        a["edge"]["E2"]["leads to"] = None
    return change


def one(position, *tail):
    return ({"1": position}, ["2T"], *(tail or (None,)))


NORMAL, DARK = one("NORMAL"), one("REVERSE", "end of signaled track")
UNSTATED = "A: expected field: {}: states no `switch.authorization`"
OWN = [({"1": p}, ["1T1"], "end of signaled track") for p in ("NORMAL", "REVERSE")]
END = "A: route end: 2E: a way from it "
UNBLOCKED = "A: route detection: 2E: a route of it runs over track that is in no block"


def no_circuit(kind, name):
    return f"A: OS section: {name}: it states no track circuit: a {kind} that the dispatcher works or releases has OS detection"


for change, expected, about, rule in [
    (lambda a: None, [NORMAL, DARK], [], "a way onto dark track is a route whose tail is the end of signaled track"),
    (branching, [NORMAL, DARK], [], "dark track that branches is one route, and its switch is in no route"),
    (mast_at_end("left"), [NORMAL, DARK], [], "a mast that faces the other way where the dark track begins leaves the tail as it is"),
    (nothing_beyond, [NORMAL], [END + "leaves the file at irj J3 and at no signal; no route"],
     "a way that ends at a joint with nothing on its far side is no route and a finding on the mast"),
    (seen_to_edge, [NORMAL], [END + "ends at edge E2, which does not say where it leads, and at no signal; no route"],
     "a way that ends on detected track at an edge that states no `leads to` is no route and a finding on the mast"),
    *((lambda a, to=to: (seen_to_edge(a), a["edge"]["E2"].update({"leads to": to})),
       [NORMAL, ({"1": "REVERSE"}, ["2T", "5T"], "end of signaled track")], [],
       f"a way that ends on detected track at an edge {words} is a route whose tail is the end of signaled track")
      for to, words in ((None, "whose `leads to` is null"), ("S", "that leads to a subdivision"))),
    (onto_dark, [({}, [], "end of signaled track")], [], "a mast that leads onto plain dark track has one route, with no switch and no block"),
    (no_statement, OWN, [], "a dispatcher's switch that states nothing has an OS section of its own, and each route over it lists that as a block"),
    (no_detection, OWN, [], "the same in a design that states no track circuit: the track past the switch is dark"),
    (on_the_leg, [({"1": "NORMAL"}, ["1T1", "2T"], None), OWN[1]], [], "a route from the default OS section onto the track circuit beside it lists both"),
    (id_in_use, [(s, ["1T2"], tail) for s, _, tail in OWN], [], "where the ID of a default OS section is in use at the place, it has the next number"),
    (no_authorization, [], [UNSTATED.format("1")], "a switch that states no authorization is a finding, and the mast has no route over it, though a track circuit covers it"),
    (neither, [], [UNSTATED.format("1")], "a switch that states no authorization and no track circuit has no OS section, and the mast has no route over it"),
    (ungoverned, [NORMAL], [UNSTATED.format("8")], "a switch in the dark track that states no authorization is a finding, and no route goes there"),
    (derail_alone, [NORMAL], [UNSTATED.format("8D")], "a derail that follows no switch and states no authorization is a finding, and no route goes over it"),
    (crews, [({}, [], "end of signaled track")], [], "a crew's switch that states nothing has no track circuit, and is dark"),
    (no_os, [], [no_circuit("switch", "1")], "a dispatcher's switch that states an empty list is a finding on the switch, and the mast has no route over it"),
    (no_os_in_a_circuit, [], [no_circuit("switch", "1")], "the same, where a track circuit beside the switch reaches over it"),
    *((governed(a), [NORMAL, DARK], [], f"a {a} switch past the insulated joint that states nothing has no finding, and the route ends where the dark track before it begins")
      for a in ("DISPATCHER", "DUAL", "LOCKED")),
    *((governed(a, **NONE), [NORMAL], [no_circuit("switch", "8")],
       f"a {a} switch past the insulated joint that states an empty list is a finding on the switch, and no route goes there")
      for a in ("DISPATCHER", "DUAL", "LOCKED")),
    (follower, [NORMAL], ["A: OS section: 8D: no track circuit covers it: a derail that the dispatcher works or releases has OS detection"],
     "a derail that follows a dispatcher's switch and that no track circuit covers is a finding on the derail"),
    (follower_covered, [NORMAL, ({"1": "REVERSE"}, ["2T", "5T"], "end of signaled track")], [],
     "a derail that a track circuit beside it covers has no finding, and the route goes over it"),
    (behind_a_mast, [NORMAL], [no_circuit("switch", "8")], "a DISPATCHER switch that states an empty list, where a mast at the joint faces the other way: the same finding"),
    (mast_at_end("right"), [NORMAL, one("REVERSE")], [], "a route to a mast that faces dark track has no `tail`"),
    *((other_detector(**d), [NORMAL, one("REVERSE", "end of signaled track")], [UNBLOCKED], f"track with {words} is not taken as dark: it is in no block, and the way goes on over it")
      for d, words in (({"detector": "optical"}, "only an optical detector"), ({}, "a track circuit that states no detector"))),
]:
    for ctc, under in ((True, "under CTC"), (False, "under Yard Limits and DTC")):
        design = leaving(change, ctc)
        code, after, err = run(json.dumps(design))
        got = [(r["sections"][0]["switches"], r["sections"][0]["blocks"], r.get("tail"))
               for r in json.loads(after).get("derived", {"places": {"A": {}}})["places"]["A"].get("route", {}).get("2E", [])]
        found = [f for f in derived(design)[1] or [] if ": 2E: " in f or ": OS section: " in f or "states no `switch.authorization`" in f]
        check(code == 0 and got == expected and found == about,
              f"{rule}: {under}{'' if got == expected and found == about else f'; got {code}, {got}, {found}, {err}'}")

design = leaving()
current(T3="left")(at(design, LINE + ("mains", "M2")))
code, after, err = run(json.dumps(design))
got = json.loads(after)["derived"]["places"]["A"]["route"]["2E"]
check(["against" in r for r in got] == [True, False] and got[1]["tail"] == "end of signaled track",
      "a route onto dark track whose current of traffic is the other way has no `against`")

design = under_ctc({"switch.authorization": "DISPATCHER", "switch.operation": "POWER"})
check(derived(design)[1] == [], "under CTC, a design with no track circuit and no mast has no finding on its dispatcher's switch")

# ------------------------------------------------------------ the default OS section (File Form 3.8)
def covers(design, place, circuit):
    """What a track circuit covers, and the findings of the design that are about a track circuit or an OS section."""
    after = run(json.dumps(design))[1]
    d = json.loads(after)["derived"]
    return ([{k: v for k, v in c.items()} for c in d["places"][place].get("track circuit", {}).get(circuit, {}).get("covers", [])],
            [f for f in findings(d) if ": track circuit " in f or ": OS section: " in f])


got = covers(leaving(on_the_leg), "A", "2T")
check(got == ([{"section": "S2"}], []), f"a track circuit on the track beside a switch with the default OS section ends at the switch{'' if got == ([{'section': 'S2'}], []) else f'; got {got}'}")
got = covers(leaving(lambda a: (on_the_leg(a), a["switch"]["1"].update({"switch.authorization": "CREW"}))), "A", "2T")
check(got == ([{"section": "S2"}, {"section": "S3"}, {"switch": "1"}], []), f"where the switch is a crew's, the track circuit covers it and the track beyond{'' if len(got[0]) == 3 else f'; got {got}'}")

design = copy.deepcopy(EXAMPLE)
shared = ([{"derail": "D1"}, {"section": "S2"}, {"switch": "SW1"}], [])
check(covers(design, "Corporal", "827T1") == shared, "a derail that follows a LOCKED switch and states nothing lies in the track circuit of its leader")
design["places"]["Corporal"]["derail"]["D1"]["track circuits"] = ["827T1"]
got = covers(design, "Corporal", "827T1")
check(got == shared, "a derail that lists the track circuit of its leader shares it")
design["places"]["Corporal"]["switch"]["SW2"]["track circuits"] = ["827T1"]
got = covers(design, "Corporal", "827T1")[1]
check(len(got) == 2 and "track circuit placement: 827T1: it is placed twice" in got[1] + got[0],
      f"two switches with an insulated joint between them that list one track circuit: a finding on it{'' if len(got) == 2 else f'; got {got}'}")

SWITCHES = [(p, s) for p, r in COAST["places"].items() for s in r.get("switch", {})]
design = copy.deepcopy(COAST)
at(design, ("places", "Shark"))["track circuit"] = {"X": {"on": {"section": "S1"}, "detector": "current-sensing"}}
at(design, ("places", "Shark"))["block"] = {"X": {"track circuits": ["X"]}}
got = covers(design, "Shark", "X")
check(got == ([{"section": "S1"}], []), f"one track circuit on the Coast, on a section of Shark, ends at the nearest switch{'' if got == ([{'section': 'S1'}], []) else f'; got {got}'}")
design = copy.deepcopy(COAST)
for p, s in SWITCHES:
    at(design, ("places", p, "switch", s))["track circuits"] = []
for method in ("CTC", "TT&TO"):
    at(design, ("layout", "subdivision", "Coast", "method"))["is"] = method
    found = findings(json.loads(run(json.dumps(design))[1])["derived"])
    expected = sorted(f"{p}: OS section: {s}: it states no track circuit: a switch that the dispatcher works or releases has OS detection" for p, s in SWITCHES)
    check(sorted(f for f in found if ": OS section: " in f) == expected and set(KNOWN["coast.design.json"]) <= set(found),
          f"the Coast with an empty list on each of its {len(SWITCHES)} switches has a finding on each, under {method}")

# ------------------------------------------------------------ warnings (File Form 5.4)
WARNINGS = [
    (broken(("layout", "subdivision", "S", "method"), setter("is", "ABS")),
     "layout, subdivision, S, method, is: \"ABS\" is a method that this deriver does not know",
     "a subdivision's method that is no known method"),
    (band("method", "A1", setter("is", "Current of Traffic")),
     "method, A1, is: \"Current of Traffic\" is a method that this deriver does not know", "a band of `method` that says `Current of Traffic`"),
    (band("method", "A1", setter("is", "ABS")),
     "method, A1, is: \"ABS\" is a method that this deriver does not know", "a band of `method` whose method is not known"),
]
for design, expected, rule in WARNINGS:
    code, found, errors, warnings, _ = derived(design)
    ok = code == 0 and found == [] and len(warnings) == 1 and expected in warnings[0]
    check(ok, f"{rule}: derives with no finding, and the deriver prints a warning{'' if ok else f'; got {code}, {found}, {warnings}'}")

newer = json.dumps(broken((), lambda r: r.update({"version": "0.10", "signal bridges": {}})))
code, after, err = run(newer)
check(code != 0 and after == newer and any(": warning: version: the file is of version 0.10" in e for e in err)
      and not any(": error of form: " in e for e in err),
      "a file of a newer version (0.10 is newer than 0.9), with a part that the deriver does not know: a warning, no error, "
      "and the deriver does not save over it")

print("PASS" if not failures else f"FAIL ({failures})")
sys.exit(1 if failures else 0)
