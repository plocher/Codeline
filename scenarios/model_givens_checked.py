#!/usr/bin/env python3
"""tools/derive_model.py refuses a file with an error of form, and writes the findings of one that has
none (File Form 5).

Each case runs the public command, `derive_model.py FILE -o FILE`, on a small design with exactly one
thing changed:

  * both design files, tools/coast.design.json and tools/spcoast.design.json, derive, and each is what
    the deriver writes from it; the small design and the Coast design derive with no finding;
  * a file with an error of form (File Form 5.2, and where sections 2 to 4 name one) is refused: the
    deriver exits with an error, prints the error with its path in the file, and writes nothing;
  * a file with only a finding (File Form 5.3) derives, and its derived part holds that one finding;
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
    """(exit status, findings, errors of form, warnings) of a design."""
    text = json.dumps(design)
    code, after, err = run(text)
    errors = [e for e in err if ": error of form: " in e]
    warnings = [e for e in err if ": warning: " in e]
    if code != 0:
        return code, None, errors, warnings, after == text
    d = json.loads(after)["derived"]
    found = d.get("findings", []) + [f"{p}: {t}" for p, r in d["places"].items() for t in r.get("findings", [])]
    return code, found, errors, warnings, after == text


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
                "passenger speed": [{"from": {"end": "left"}, "to": {"milepost": 1.0}, "limit": 30},
                                    {"from": {"milepost": 2.0}, "to": {"station": "C"}, "limit": 60}],
                "freight speed": [{"from": {"end": "left"}, "to": {"milepost": 1.0}, "limit": 25},
                                  {"from": {"milepost": 2.0}, "to": {"milepost": 11.0}, "limit": 40, "tracks": ["1"]},
                                  {"from": {"at": "A", "switch": "1"}, "to": {"milepost": 11.0}, "limit": 30,
                                   "tracks": ["2"]},
                                  {"from": {"milepost": 11.0}, "to": {"end": "right"}, "limit": 40,
                                   "tracks": ["1", "2"]}],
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
        "track": [{"on": {"switch": "1", "end": "normal"}, "main": "1", "station": "A", "platform": 600},
                  {"on": {"switch": "1", "end": "reverse"}, "main": "2"}]}},
}

LINE = ("layout", "subdivision", "S", "line", "L")
SWITCH = ("places", "A", "switch", "1")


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


def siding(change):
    """GOOD with a second switch at A, whose normal and reverse ends meet those of switch 1: change(places' A)."""
    d = copy.deepcopy(GOOD)
    a = d["places"]["A"]
    for end in ("normal", "reverse"):
        a["switch"]["1"][end] = {"switch": "2", "end": end}
    a["switch"]["2"] = {"common": {"edge": "E1", "end": "track"}, "normal": {"switch": "1", "end": "normal"},
                        "reverse": {"switch": "1", "end": "reverse"}}
    a["edge"] = {"E1": {"track": {"switch": "2", "end": "common"}}}
    change(a["switch"])
    return d


def branch(change=lambda d: None):
    """GOOD with a line M of its own subdivision T, whose place D has the track beyond the reverse end of switch 1.
    `beyond` names the line there, and M states no `main track`. change(design) edits it."""
    d = broken(SWITCH, lambda r: r.update({"beyond": {"reverse": {"line": "M"}}, "reverse": {"at": "D", "irj": "J9", "end": "left"}}))
    d["layout"]["subdivision"]["T"] = {"method": {"is": "DTC"}, "line": {"M": {"stations": [{"name": "D", "milepost": 0.0}]}}}
    d["places"]["A"]["edge"].pop("E2")
    d["places"]["D"] = {"irj": {"J9": {"left": {"at": "A", "switch": "1", "end": "reverse"}, "right": {"edge": "E9", "end": "track"}}},
                        "edge": {"E9": {"track": {"irj": "J9", "end": "right"}}}}
    change(d)
    return d


def under_ctc(sw, change=lambda d: None):
    """GOOD with no band of method at A, so that the subdivision's CTC holds there, and with these fields of switch 1."""
    d = broken(LINE + ("method",), lambda r: r.pop(0))
    at(d, SWITCH).update(sw)
    change(d)
    return d


def gang(follows):
    """Under CTC, switch 1 is the dispatcher's, and switch 5 at the far end of its normal leg follows it."""
    def change(d):
        a = d["places"]["A"]
        a["switch"]["1"]["normal"] = {"switch": "5", "end": "normal"}
        a["switch"]["5"] = {"normal": {"switch": "1", "end": "normal"}, "common": {"edge": "E1", "end": "track"},
                            "reverse": {"edge": "E5", "end": "track"}, "follows": follows}
        a["edge"]["E1"] = {"track": {"switch": "5", "end": "common"}}
        a["edge"]["E5"] = {"track": {"switch": "5", "end": "reverse"}}
    return under_ctc({"switch.authorization": "DISPATCHER"}, change)


def methods(*bands):
    """GOOD with switch 1 at B, in the middle of the line, and with these bands of method: (from, to, method)."""
    d = broken(LINE, setter("method", [{"from": {"station": f}, "to": {"station": t}, "is": m} |
                                       ({"DTC blocks": [{"name": "X", "from": {"milepost": 2.0}}]} if m == "DTC" else {})
                                       for f, t, m in bands]))
    d["places"]["A"]["location"] = {"line": "L", "milepost": 3.0}
    return d


def in_block(d):
    """The main track of line L is stated by a block that lies on both sides of the tagged end of switch 1."""
    d["places"]["A"]["block"] = {"1T": {"sections": [{"switch": "1"}]}}
    at(d, LINE)["main track"] = {"at": "A", "block": "1T"}


# ------------------------------------------------------------ the design files
for name in ("coast.design.json", "spcoast.design.json"):
    path = ROOT / "tools" / name
    text = path.read_text()
    code, after, err = run(text)
    check(code == 0 and after == text and not any(": error of form: " in e for e in err),
          f"tools/{name} derives, with no error of form, and holds what the deriver writes from it")
code, found, *_ = derived(json.loads((ROOT / "tools" / "coast.design.json").read_text()))
check(code == 0 and found == [], "tools/coast.design.json, which states every field of levels 0 and 1, has no finding")
code, found, errors, warnings, _ = derived(GOOD)
check(code == 0 and found == [] and not warnings,
      "a small design that states each field of levels 0 and 1 well derives with no finding and no warning")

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
    # File Form 3.2, 3.3: stations, equations, main track
    (broken(LINE + ("stations", 0), setter("passenger", "yes")),
     "stations, 0, passenger: \"yes\" is not true or false", "a station's `passenger` that is not true or false"),
    (broken(LINE + ("stations", 1), dropper("name")), "stations, 1: the station states no `name`",
     "a station with no name"),
    (broken(LINE + ("stations", 1), setter("milepost", "3.0")), "stations, 1, milepost: \"3.0\" is not a milepost",
     "a station's milepost written as a string"),
    (broken(LINE + ("equations", 0), dropper("right")), "equations, 0: the equation states no `right`",
     "an equation with no `right`"),
    (broken(LINE, setter("main track", {"switch": "1", "end": "common"})),
     "main track: {\"switch\": \"1\", \"end\": \"common\"} states no `at`", "a line's `main track` without `at`"),
    # File Form 3.4: bands
    (band("mains", 0, setter("is", "3MT")), "mains, 0, is: \"3MT\" is not one of",
     "a band of `mains` whose `is` is no value of mains"),
    (band("mains", 0, setter("tracks", ["1"])), "mains, 0, tracks: a band of `mains` has no field `tracks`",
     "a band of `mains` that lists main tracks"),
    (band("method", 0, setter("tracks", ["1"])), "method, 0, tracks: a band of `method` has no field `tracks`",
     "a band of `method` that lists main tracks"),
    (band("method", 0, setter("main", "1")), "method, 0, main: a band of `method` has no field `main`",
     "a band of `method` that states `main`"),
    (band("mains", 0, dropper("to")), "mains, 0: the mains band from station A states no `to`",
     "a band with no `to`"),
    (band("freight speed", 0, setter("DTC blocks", [])),
     "freight speed, 0, DTC blocks: a band of `freight speed` has no field `DTC blocks`", "a speed band that states `DTC blocks`"),
    (band("passenger speed", 1, setter("is", "fast")),
     "passenger speed, 1, is: a band of `passenger speed` has no field `is`", "a speed band that states `is`"),
    (band("passenger speed", 1, setter("freight", 40)),
     "passenger speed, 1, freight: a band of `passenger speed` has no field `freight`",
     "a band of `passenger speed` that states a freight limit"),
    (band("passenger speed", 1, setter("limit", 60.5)), "passenger speed, 1, limit: 60.5 is not a whole number of mph",
     "a speed limit that is not a whole number"),
    (band("freight speed", 1, setter("tracks", "1")), "freight speed, 1, tracks: it is not a list",
     "a speed band whose `tracks` is not a list"),
    (band("freight speed", 1, setter("tracks", [1])), "freight speed, 1, tracks, 0: 1 is not the ID of a main track",
     "a speed band that lists a main track by a number"),
    (broken(LINE, setter("speed", [])), "line, L, speed: a line has no field `speed`",
     "a line with one list `speed` for both kinds of train"),
    # File Form 4.4: locations
    (band("freight speed", 2, setter("from", {"switch": "1"})), "freight speed, 2, from: {\"switch\": \"1\"} names switch 1 and no `at`",
     "a location of a thing without `at`"),
    (band("freight speed", 0, setter("from", {"end": "west"})), "freight speed, 0, from, end: \"west\" is not `left` or `right`",
     "a location at an end that is not left or right"),
    (band("passenger speed", 1, setter("to", {"place": "C"})), "passenger speed, 1, to: {\"place\": \"C\"} is no location",
     "a location of no form that the File Form gives"),
    # File Form 3.5: annotations
    (broken(LINE + ("annotations", 0), setter("from", {"milepost": 2.0})),
     "annotations, 0: the annotation Creek states `at` together with `from`", "an annotation with `at` and `from`"),
    (broken(LINE + ("annotations", 1), dropper("to")),
     "annotations, 1: the annotation Tunnel states `from` without the other end", "an annotation with `from` and no `to`"),
    # File Form 3.6 to 3.9: a place
    (broken(("places", "A"), setter("control point", "yes")),
     "places, A, control point: \"yes\" is not true or false", "a `control point` that is not true or false"),
    (broken(("places", "A", "track", 0), setter("platform", "long")),
     "places, A, track, 0, platform: \"long\" is not a whole number of scale feet", "a platform that is not a whole number"),
    (broken(("places", "A", "track", 0), setter("main", 1)), "places, A, track, 0, main: 1 is not the ID of a main track",
     "a main track's ID written as a number"),
    (broken(("places", "A", "track", 0), dropper("on")), "places, A, track, 0: it states no `on`",
     "an entry of `track` with no `on`"),
    (broken(("places", "A", "switch", "1"), setter("switch.speed.reverse", "25")),
     "places, A, switch, 1, switch.speed.reverse: \"25\" is not a whole number of mph",
     "a switch speed that is not a whole number"),
    (broken(("places", "A", "switch", "1"), setter("switch.freight.normal", 45.5)),
     "places, A, switch, 1, switch.freight.normal: 45.5", "a switch's freight speed that is not a whole number"),
    (broken(("places", "A"), setter("derail", {"D": {"normal": {"edge": "E9"}}})),
     "places, A, derail, D, normal: a derail has no `normal` end", "a derail that states a `normal` end"),
    # File Form 3.8: what begins beyond an end of a switch
    (broken(SWITCH, setter("beyond", "other track")), "places, A, switch, 1, beyond: \"other track\" is not an object",
     "a `beyond` that is not an object"),
    (broken(SWITCH, setter("beyond", {"left": "other track"})),
     "places, A, switch, 1, beyond, left: a switch has no end \"left\"", "a `beyond` with a key that is no end of a switch"),
    (broken(SWITCH, setter("beyond", {"reverse": "yard"})),
     "places, A, switch, 1, beyond, reverse: \"yard\" is neither {\"line\": ID} nor \"other track\"",
     "a `beyond` whose value is neither a line nor other track"),
    (broken(SWITCH, setter("beyond", {"reverse": {"line": "Nowhere"}})),
     "places, A, switch, 1, beyond, reverse: it names line Nowhere, which this file does not have",
     "a `beyond` that names a line that the file does not have"),
    (broken(("places", "A"), setter("derail", {"D": {"beyond": {"reverse": "other track"}}})),
     "places, A, derail, D, beyond: a derail has no field `beyond`", "a derail that states `beyond`"),
    # File Form 4.2: what may join what
    (broken(("places", "A", "irj", "J1"), setter("right", {"switch": "1"})),
     "places, A, irj, J1, right: {\"switch\": \"1\"} names a switch without its `end`",
     "a connection to a switch without its `end`"),
    (broken(("places", "A", "bumper", "B1"), setter("track", {"edge": "E1"})),
     "places, A, bumper, B1, track: a bumper meets edge E1", "a bumper whose track meets an edge"),
    (broken(("places", "A", "irj", "J1"), setter("left", {"name": "B1"})),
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
twice = json.dumps(GOOD).replace('"bumper": {"B1"', '"bumper": {"B1": {"track": {"irj": "J1", "end": "left"}}, "B1"')
code, after, err = run(twice)
check(code != 0 and after == twice and any("places, A, bumper, B1: the key is written twice" in e for e in err),
      "a key written twice in one object: refused, and nothing is written")
d = broken(LINE + ("stations", 0), setter("passenger", "yes"))
d["places"]["A"]["control point"] = "yes"
code, found, errors, warnings, unchanged = derived(d)
check(code != 0 and unchanged and len(errors) == 2, "two errors of form: the deriver reports both, and writes nothing")

# ------------------------------------------------------------ findings (File Form 5.3)
FINDINGS = [
    # File Form 3.4: two bands of one list that share a stretch on one main track
    (band("freight speed", 2, setter("tracks", ["1", "2"])), "(freight speed, 1) share a stretch on main track 1",
     "two bands of `freight speed` that share a stretch and list one main track in common"),
    (band("freight speed", 1, dropper("tracks")), "(freight speed, 1) share a stretch on main track 2",
     "a speed band for every main track that shares a stretch with one for a single main track"),
    (band("passenger speed", 1, setter("from", {"milepost": 0.5})),
     "(passenger speed, 0) share a stretch on every main track", "two speed bands for every main track that share a stretch"),
    (broken(LINE + ("mains",), lambda r: r.append({"from": {"station": "B"}, "to": {"station": "C"}, "is": "2MT"})),
     "(mains, 0) share a stretch on every main track", "two bands of `mains` that share a stretch"),
    (band("method", 0, setter("to", {"milepost": 11.5})),
     "(method, 0) share a stretch on every main track", "two bands of `method` that share a stretch"),
    (broken(("layout", "subdivision", "S"), dropper("method")),
     "subdivision S: it states no `method`", "a subdivision that states no method"),
    (broken(LINE + ("stations", 1), setter("milepost", 0.5)),
     "line L: station B, at milepost 0.5, is listed after A, at milepost 1.0", "stations whose mileposts fall along the list"),
    (broken(LINE + ("equations", 0), setter("after", "Z")),
     "line L: the equation after Z is after no station of the line", "an equation after a station that the line does not list"),
    (broken(LINE, setter("main track", {"at": "A", "switch": "9", "end": "common"})),
     "is nothing of this file", "a line's `main track` that names nothing of the file"),
    (band("mains", 0, dropper("is")),
     "line L: mains band from station A to station C states no `is`", "a band of `mains` with no `is`"),
    (band("mains", 0, lambda r: r.update({"from": {"station": "C"}, "to": {"station": "A"}})),
     "line L: mains band from station C to station A: its `from` is past its `to`", "a band whose `from` is past its `to`"),
    (band("mains", 0, setter("to", {"station": "Q"})),
     "names station Q, which the line does not list", "a band that ends at a station that the line does not list"),
    (band("method", 1, dropper("DTC blocks")), "is DTC and lists no `DTC blocks`", "a DTC band that lists no blocks"),
    (band("passenger speed", 1, dropper("limit")), "states no `limit`", "a speed band that states no limit"),
    (band("freight speed", 1, setter("tracks", ["9"])),
     "is for main track \"9\", which no track of the line states", "a speed band for a main track that no track states"),
    (band("freight speed", 1, setter("to", {"milepost": 7.0})),
     "is at milepost 7.0, which falls on neither side of an equation", "a milepost that falls between the two counts of an equation"),
    (band("freight speed", 2, setter("from", {"at": "A", "switch": "7"})),
     "names switch 7 of A, which this file does not hold", "a location of a thing that the file does not hold"),
    (broken(("places", "A", "switch", "1"), dropper("milepost")),
     "is switch 1 of A, which states no milepost, so its order along the line is unknown",
     "a location of a thing that states no milepost"),
    (broken(LINE + ("annotations", 0), dropper("kind")), "annotation Creek states no `kind`", "an annotation with no kind"),
    (broken(LINE + ("annotations", 0), dropper("at")),
     "annotation Creek states neither `at` nor `from` and `to`", "an annotation with no position"),
    (broken(LINE + ("annotations", 0), setter("at", {"station": "Q"})),
     "names station Q, which the line does not list", "an annotation at a station that the line does not list"),
    (broken(("places", "A", "track", 0), setter("station", "Q")),
     "it states station Q, which line L does not list", "a track that states a station that the line does not list"),
    (broken(("places", "A", "track", 0), dropper("station")),
     "it states a platform and no station", "a platform without a station"),
    (broken(("places", "A", "irj", "J1"), dropper("left")), "A: irj J1: nothing on its left",
     "a joint with nothing on its left"),
    # Data Model 3.3, 4.3: where main track goes
    (siding(lambda sw: sw["1"].update(beyond={"reverse": "other track"})),
     "A: switch 1: beyond its reverse end is other track, and the main track of line L reaches that track another way",
     "a siding that is other track beyond the switch at one end, and main track by the switch at the other"),
    (under_ctc({}), "A: switch 1: it is CREW, and its common, normal and reverse ends are on main track under CTC",
     "a crew's switch on main track under CTC"),
    (under_ctc({"beyond": {"normal": "other track"}}),
     "A: switch 1: it is CREW, and its common and reverse ends are on main track under CTC",
     "a crew's switch under CTC with two of its ends on main track"),
    (methods(("A", "B", "CTC"), ("B", "C", "DTC")), "A: switch 1: it is CREW",
     "a crew's switch on main track where a CTC band and a DTC band meet"),
    (methods(("A", "B", "DTC")), "A: switch 1: it is CREW",
     "a crew's switch on main track where a DTC band ends and the subdivision's CTC goes on"),
    (broken(SWITCH, setter("beyond", {"reverse": {"line": "L"}})),
     "A: switch 1: beyond its reverse end begins line L, and the main track of line L already reaches the switch",
     "a switch that names the line that reaches it"),
    (broken((), lambda d: (at(d, LINE).update({"main track": {"at": "A", "switch": "1"}}),
                           at(d, SWITCH).update(beyond={e: "other track" for e in ("common", "normal", "reverse")}))),
     "is all beyond tagged ends, so the line has no main track",
     "a line whose `main track` is a switch with a tag on each of its ends"),
    (under_ctc({}, lambda d: (at(d, SWITCH).update({"follows": "9"}))),
     "A: switch 1: it follows \"9\", which this file does not hold", "a switch that follows one that the file does not hold"),
    (broken(SWITCH, setter("beyond", {"common": "other track", "normal": "other track", "reverse": "other track"})),
     "A: switch 1: main track reaches it, and `beyond` tags all three of its ends",
     "a switch that main track reaches and whose three ends are tagged"),
]

for design, expected, rule in FINDINGS:
    code, found, errors, warnings, _ = derived(design)
    ok = code == 0 and not errors and found is not None and len(found) == 1 and expected in found[0]
    check(ok, f"{rule}: derives, with one finding{'' if ok else f'; got {code}, {errors or found}'}")

# Main track with no method of operation. A subdivision that states none is a finding by itself.
d = broken(("layout", "subdivision", "S"), dropper("method"))
at(d, LINE)["method"].pop(0)
code, found, *_ = derived(d)
check(code == 0 and any("line L: its main track at A has no method of operation" in g for g in found or []) and len(found) == 2,
      "main track that no band of `method` covers, in a subdivision that states no method: derives, with a finding")

# Bands that cover all the main track leave nothing to find but the subdivision's own silence.
d = broken(("layout", "subdivision", "S"), dropper("method"))
at(d, LINE)["method"] = [{"from": {"end": "left"}, "to": {"end": "right"}, "is": "TWC"}]
code, found, *_ = derived(d)
check(code == 0 and found == ["subdivision S: it states no `method`"],
      "bands that cover all the main track of a subdivision that states no method: no finding about main track")

d = branch(lambda d: d["layout"]["subdivision"]["T"].pop("method"))
code, found, *_ = derived(d)
check(code == 0 and sorted(g.split(":")[0] for g in found or []) == ["line M", "subdivision T"]
      and any("line M: its main track has no method of operation" in g for g in found),
      "a branch that begins at a tag, in a subdivision that states no method: its main track gives a finding")

d["places"]["A"]["switch"]["1"]["beyond"] = {"reverse": "other track"}
code, found, *_ = derived(d)
check(code == 0 and len(found or []) == 1 and found[0].startswith("subdivision T:"),
      "the same line where no tag names it: it has no main track, and no finding about its method")

# Data Model 3.3: designs whose main track is well stated.
for design, rule in [
    (siding(lambda sw: [sw[n].update(beyond={"reverse": "other track"}) for n in ("1", "2")]),
     "a track that is other track beyond the switch at each end"),
    (broken(LINE, dropper("main track")), "a line with no main track"),
    (under_ctc({}, lambda d: at(d, LINE).pop("main track")), "a crew's switch under CTC on a line with no main track"),
    (branch(), "a line with track and no `main track`, whose main track begins beyond an end of a switch of another line"),
    (broken((), lambda d: (at(d, SWITCH).update(beyond={"reverse": "other track"}), in_block(d))),
     "a line whose `main track` is a block that lies on both sides of a tagged end"),
    (broken(("layout", "subdivision", "S"), lambda r: r.update({"method": {"is": "TWC"}})),
     "a crew's switch on main track under track warrants"),
    (broken(SWITCH, setter("beyond", {"normal": "other track", "reverse": "other track"})),
     "a switch where main track begins at the common end"),
    (under_ctc({"beyond": {"normal": "other track", "reverse": "other track"}}),
     "a crew's switch under CTC whose normal end is not on main track"),
    (under_ctc({"switch.authorization": "DISPATCHER"}), "a dispatcher's switch on main track under CTC"),
    (under_ctc({"switch.authorization": "DUAL"}), "a dual switch on main track under CTC"),
    (under_ctc({"switch.authorization": "LOCKED"}), "a locked switch on main track under CTC"),
    (gang("1"), "a switch on main track under CTC that follows a dispatcher's switch"),
    (gang({"at": "A", "switch": "1"}), "a switch that names the dispatcher's switch that it follows with its place"),
]:
    code, found, errors, warnings, _ = derived(design)
    ok = code == 0 and found == [] and not warnings
    check(ok, f"{rule}: derives with no finding{'' if ok else f'; got {code}, {errors or found}'}")

# A place on no line that states a station: the design is GOOD with the place's location on another line.
d = copy.deepcopy(GOOD)
d["places"]["A2"] = {"location": {"line": "Nowhere", "milepost": 1.0},
                     "track": [{"on": {"bumper": "B9"}, "station": "A"}]}
code, found, *_ = derived(d)
check(code == 0 and any("A2: track at" in g and "the place is on no line" in g for g in found or []),
      "a track of a place that is on no line, which states a station: derives, with a finding")

# ------------------------------------------------------------ warnings (File Form 5.4)
WARNINGS = [
    (broken(("layout", "subdivision", "S", "method"), setter("is", "ABS")),
     "layout, subdivision, S, method, is: \"ABS\" is a method that this deriver does not know",
     "a subdivision's method that is no known method"),
    (band("method", 0, setter("is", "ABS")),
     "method, 0, is: \"ABS\" is a method that this deriver does not know", "a band of `method` whose method is not known"),
]
for design, expected, rule in WARNINGS:
    code, found, errors, warnings, _ = derived(design)
    ok = code == 0 and found == [] and len(warnings) == 1 and expected in warnings[0]
    check(ok, f"{rule}: derives with no finding, and the deriver prints a warning{'' if ok else f'; got {code}, {found}, {warnings}'}")

newer = json.dumps(broken((), setter("version", "0.10")))
code, after, err = run(newer)
check(code != 0 and after == newer and any(": warning: version: the file is of version 0.10" in e for e in err),
      "a file of a newer version (0.10 is newer than 0.9): a warning, and the deriver does not save over it")

print("PASS" if not failures else f"FAIL ({failures})")
sys.exit(1 if failures else 0)
