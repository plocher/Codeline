#!/usr/bin/env python3
"""The deriver of the Functional Data Model: a layout file's derived part from its stated part.

It reads a layout file in the form of docs/FileForm.md and writes the file again with its
derived part (File Form 6.4): the signaled track between home signals, the routes of each
controlled mast, the automatic signals, what each current-sensing track circuit covers, the
positions of each ladder, the code line bindings and the findings.

It sorts each problem as File Form 5 does:

  * An error of form (5.2) refuses the file. The tables of pass 2 are those of File Form 3: each record is
    checked against its table, an unknown part, kind or field is an error, and every error of the file is
    printed to stderr with its path. Nothing is written, and the exit status is 1.
  * A warning (5.4) is printed to stderr, and the deriver goes on.
  * A finding (5.3) is the result of a check, and has one item. CHECKS below lists the checks with their
    IDs. The layout's `disabled checks` are not run. A finding that is among its `ignored findings` is in the
    derived part as any other, since the layout's list alone says that it is ignored (6.4); the summary on
    stderr counts it apart. What one check says twice of one item is one finding.

A file of a newer version than 0.1 is derived with a warning, and the deriver does not save over it (6.3).

Each rule is the documents' rule. Where a rule is missing or can be read two ways, took()
records what was taken, and the list goes to stderr: each entry is a gap in the documents.

    uv run python tools/derive_model.py FILE            # the file with its derived part, to stdout
    uv run python tools/derive_model.py FILE -o OUT     # to OUT, which may be FILE itself

The design files are tools/coast.design.json and tools/spcoast.design.json. Derive each again in place
with every change to this program or to its stated part, and commit both: scenarios/model_derived_part.py
and scenarios/model_givens_checked.py fail while a derived part is not what this program gives.

Not built:
  * the line form and the order of File Form 6.1 (the output is indented JSON, and the fingerprint is taken
    over each list as the file has it), and the line number of an error (5.1);
  * of the derived part (6.4): the members of a gang and the limits of an interlocking are not written;
  * of the findings (5.3): those of the wiring (a terminal, a chip, a channel, a sense, a board against its
    type, a device whose sensor does not cover its switch, two elements that give one terminal), which need
    docs/Parts.md as data; the track circuits of one block at two field units; two code line encodings on the
    processor of one office; and an element that serves a control with no `in` on a processor that runs an office
    and a field unit;
  * the name and the type of a setting of an element, a device or a processor, such as `holdoff.dropout_ms` (3.22),
    which need the clusters' attributes as data: any field with a dot is taken as it is;
  * of the findings of Data Model 4.3: a dark siding, a dark crossover and a gap in the detection of main track
    under CTC (plocher/Codeline#43), a track that leads into an interlocking with no home signal, a crossing
    that no signal governs, a grade plate or a signal that does not agree with the kind of its mast, and the
    `method` of a joint against the bands beside it;
  * of the sections of a main track (3.4): a section that lacks the ID of its main track, such as a gap in the middle
    of the track, is not found and has no current of traffic; a section that carries the ID and lies outside the
    band of that main track, or on another line, is not found; a main track whose ID no section carries is no error and is
    not reported; a tag of a section that is the ID of no main track of a band is taken as a designer's label; an ID on anything other than a section is not read;
    the number of main tracks that a band lists is not compared with the track; and of one ID in two bands, which is
    one main track, neither that the bands meet nor that the track goes on from the one to the other is checked, nor that
    the two give it one name;
  * of the current of traffic of a route (`against`): a route is compared with the section that it leaves onto, the one
    that meets the far side of its last joint. The current is not determined where a switch, a derail, a crossing, an
    edge or a joint meets it there, nor where that section carries IDs with opposite currents, or an ID for which two bands
    state different currents or one a current and the other none, and the route then has no `against`. A section inside the
    route, or further along it to the next absolute signal, is not compared;
  * of the directions of the main tracks of a band (3.4): a band whose tracks state no current of traffic has no finding, so
    double track whose directions are left out is not told from two main tracks that have none; and two tracks of
    one band can state the same current.

Two bands that list one main track and state different currents of traffic for it, or one a current and the other none, are a finding on
each (owner, 2026-12-26).

Which checks run on a design is in Data Model 3.2. Each of CHECKS names the kind of thing that it validates. Validation profiles are not built.

A switch that the dispatcher works or releases has an OS section of its own by default (3.8), under any method of operation:
DEFAULT_OS. A derail has none of its own, and lies in the track circuit that covers it. It is taken as a block of its own with the same ID, a route lists it, and the derived part has no record of it, since it covers its switch and
nothing else. A switch that states an empty list, or whose stated track circuits do not cover it, and a derail that no track circuit covers
are findings (Object:SWITCH), and a mast gets no route over them.

A switch or a derail that follows no other and states no authorization is the finding `expected field`. Nothing is presumed about it: it is not read as a
crew's, has no default OS section, and no route goes over it. A switch or a derail that states no operation
is the same finding, also where it follows another. It is not read as one with no motor. A follower that states MANUAL is the finding `switch operation`.
"""

import hashlib
import json
import math
import re
import sys
from pathlib import Path

SOURCE = Path(sys.argv[1])
OWN_VERSION = (0, 1)        # the edition of the File Form that this program reads and writes (File Form 6.3)

# ---------------------------------------------------------------- problems

ERRORS, WARNINGS = [], []


def error(path, text):
    if (tuple(path), text) not in ERRORS:
        ERRORS.append((tuple(path), text))


def warning(path, text):
    if (tuple(path), text) not in WARNINGS:
        WARNINGS.append((tuple(path), text))


def report(word, items):
    for path, text in items:
        where_ = ", ".join(str(p) for p in path) if path else "the file"
        print(f"{SOURCE}: {word}: {where_}: {text}", file=sys.stderr)


def refuse():
    """File Form 5.1, 5.2: after an error of form the file is refused, and no derived part is written."""
    report("warning", WARNINGS)
    report("error of form", ERRORS)
    print(f"{SOURCE}: refused, with {len(ERRORS)} error{'s' if len(ERRORS) > 1 else ''} of form; "
          f"nothing was written", file=sys.stderr)
    sys.exit(1)


_took = []


def took(fact):
    if fact not in _took:
        _took.append(fact)


def show(v):
    return json.dumps(v, ensure_ascii=False)


# ---------------------------------------------------------------- pass 1: the text (File Form 5.1)

class Record(dict):
    """A JSON object, with the keys that its text writes twice."""

    def __init__(self, pairs):
        super().__init__()
        self.twice = []
        for k, v in pairs:
            if k in self and k not in self.twice:
                self.twice.append(k)
            self[k] = v


def written_twice(v, path=()):
    if isinstance(v, Record):
        for k in v.twice:
            error(path + (k,), "the key is written twice in one object")
        for k, x in v.items():
            written_twice(x, path + (k,))
    elif isinstance(v, list):
        for i, x in enumerate(v):
            written_twice(x, path + (i,))


def check_values(v, path=()):
    """What Python reads and JSON does not have (RFC 8259): NaN, an infinite number, half of a character."""
    if isinstance(v, float) and not math.isfinite(v):
        error(path, f"{v} is not a number")
    elif isinstance(v, str) and re.search("[\ud800-\udfff]", v):
        error(path, "the text holds half of a character")
    elif isinstance(v, (dict, list)):
        for k, x in v.items() if isinstance(v, dict) else enumerate(v):
            check_values(k)
            check_values(x, path + (k,))


def load():
    try:
        d = json.loads(SOURCE.read_text(encoding="utf-8"), object_pairs_hook=Record)
    except json.JSONDecodeError as e:
        error((), f"line {e.lineno}, column {e.colno}: the text is not JSON: {e.msg}")
        refuse()
    except (ValueError, RecursionError) as e:       # no UTF-8, a number of thousands of digits, endless brackets
        error((), f"the text cannot be read: {e}")
        refuse()
    if not isinstance(d, dict):
        error((), "the whole is not an object")
        refuse()
    check_values(d)
    if ERRORS:
        refuse()
    written_twice(d)
    return d


def check_version():
    """File Form 2.1, 6.3: `version` is two whole numbers with a point between them, compared as numbers."""
    v = DESIGN.get("version")
    if v is None:
        error(("version",), "the file states no version")
        return None
    m = re.fullmatch(r"(\d+)\.(\d+)", v) if isinstance(v, str) else None
    if m is None:
        error(("version",), f"{show(v)} is not a version: two whole numbers with a point between them")
        return None
    n = (int(m[1]), int(m[2]))
    if n > OWN_VERSION:
        warning(("version",), f"the file is of version {v}, which is newer than {'.'.join(map(str, OWN_VERSION))}, "
                              f"the version that this deriver knows")
    return n


DESIGN = load()
DESIGN.pop("derived", None)
VERSION = check_version()

# ---------------------------------------------------------------- pass 2: the form (File Form 3, 4)
# A checker is called with the path and the value of a field, and reports the errors of form in it. A table is
# {field: (checker, need)}, the need being R (required), E (expected) or O (optional), as File Form 3.0 says.
# An expected field that is absent goes to EXPECTED, and is a finding once the form is known to be good.

EXPECTED = []       # (place or None, item, what is missing)

ENDS = {"section": ("a", "b"), "switch": ("common", "normal", "reverse"), "derail": ("common", "reverse"),
        "irj": ("left", "right"), "joint": ("left", "right"), "edge": ("track",),
        "crossing": ((1, "left"), (1, "right"), (2, "left"), (2, "right"))}
TRACK = ("section", "switch", "derail", "crossing", "edge")       # a thing of track (File Form 3.0)
MEETS = {"section": ("irj", "joint", "switch", "derail", "crossing", "section", "edge"),   # File Form 4.2
         "switch": ("irj", "joint", "section"), "derail": ("irj", "joint", "section"),
         "crossing": ("irj", "joint", "section"), "edge": ("section",),
         "irj": ("section", "switch", "derail", "crossing"), "joint": ("section", "switch", "derail", "crossing")}
AT_PLACE = ("section", "switch", "derail", "crossing", "irj", "joint", "edge", "track circuit", "block",
            "signal", "mast", "maintainer call", "train order", "ladder", "house", "sign")
CONTROLS = {"switch control": ("switch", "derail"), "signal control": ("signal",), "lock control": ("switch",),
            "maintainer call": ("maintainer call",), "train order control": ("train order",), "selector": ("ladder",),
            "track lamp": ("track circuit",)}
NO_PLACE = ("subdivision", "line", "band", "annotation", "platform", "group", "recipe", "office", "field unit",
            "processor", "location", "station", "main track", "railroad", "rulebook", "place")
KINDS = AT_PLACE + NO_PLACE + tuple(CONTROLS) + ("traffic lamp", "code", "lamp", "lever")
PLACE_BOUND = AT_PLACE + tuple(CONTROLS) + ("traffic lamp", "lamp", "lever")     # a reference to one can write `at`
ON_LINE = ("location", "station", "main track")         # a reference to one writes `line`, where nothing else gives it
IN_USE = tuple(CONTROLS) + ("traffic lamp", "code", "lamp", "lever")        # it is used in the office or in the field
LOCATED = ("switch", "derail", "crossing", "irj", "joint", "edge", "house", "sign")   # it can state a `location`

METHODS = ("TT&TO", "DTC", "TWC", "CTC", "Yard Limits")
FAMILIES = ("COLOR_LIGHT", "POSITION_LIGHT")
AUTHORIZATIONS = ("DISPATCHER", "DUAL", "LOCKED", "CREW")
CEILINGS = ("CLEAR", "MEDIUM_CLEAR", "APPROACH", "RESTRICTING", "STOP")
ENCODINGS = {"MQTT": ("AAR", "BITS", "Smart Appliance", "JMRI"), "TIMECODE": ("USS506", "BITS"), "CMRI": ("CMRI",),
             "LOCAL": ("DIRECT",)}


def is_whole(v):
    return isinstance(v, int) and not isinstance(v, bool)


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def unknown_field(path, text):
    """File Form 5.2, 6.3: an unknown field or kind is an error of form, and a file of a newer version keeps it."""
    if VERSION is None or VERSION <= OWN_VERSION:
        error(path, text)


def a(article_and_word):
    return ("an " if article_and_word[0] in "aeiou" else "a ") + article_and_word


def text(path, v):
    if not isinstance(v, str):
        error(path, f"{show(v)} is not a string")


def an_id(path, v):
    if not isinstance(v, str) or not v:
        error(path, f"{show(v)} is not an ID")


def yes_no(path, v):
    if not isinstance(v, bool):
        error(path, f"{show(v)} is not true or false")


def number(what):
    def check(path, v):
        if not is_number(v):
            error(path, f"{show(v)} is not {what}")
    return check


def whole(what, lo=0, hi=None):
    def check(path, v):
        if not is_whole(v) or v < lo or (hi is not None and v > hi):
            error(path, f"{show(v)} is not {what}")
    return check


def word(*words):
    def check(path, v):
        if v not in words or isinstance(v, bool):
            error(path, f"{show(v)} is not one of {', '.join(show(w) for w in words)}")
    return check


def method_word(path, v):
    """File Form 3.4: a method that the reader does not know is kept, with a warning."""
    if not isinstance(v, str):
        error(path, f"{show(v)} is not a method of operation")
    elif v not in METHODS:
        warning(path, f"{show(v)} is a method that this deriver does not know; it is kept")


def list_of(check, least=0, most=None):
    def check_list(path, v):
        if not isinstance(v, list):
            error(path, "it is not a list")
            return
        if len(v) < least or (most is not None and len(v) > most):
            error(path, f"it has {len(v)} entries, and not {least}" + (f" to {most}" if most != least else ""))
        for i, x in enumerate(v):
            check(path + (i,), x)
    return check_list


def map_of(check):
    """An object whose keys are IDs or words."""
    def check_map(path, v):
        if not isinstance(v, dict):
            error(path, "it is not an object")
            return
        for k, x in v.items():
            an_id(path + (k,), k)
            check(path + (k,), x)
    return check_map


def record(path, v, table, what, place=None, item=None, dotted=False):
    """A record against its table. `item` says which object an expected field is missing of. True if it is an
    object."""
    if not isinstance(v, dict):
        error(path, f"{show(v)} is no {what}: it is not an object")
        return False
    for f, x in v.items():
        if f in table:
            table[f][0](path + (f,), x)
        elif not (dotted and "." in f):
            unknown_field(path + (f,), f"{a(what)} has no field `{f}`")
    for f, (_, need) in table.items():
        if f not in v:
            if need == "R":
                error(path, f"the {what} states no `{f}`")
            elif need == "E" and item is not None:
                EXPECTED.append((place, item, f"states no `{f}`"))
    return True


def fields(table, what, dotted=False):
    return lambda path, v: record(path, v, table, what, dotted=dotted)


def kind_in(v, kinds=KINDS):
    """The key of a reference that names a kind (File Form 4.1), or None. `line` and `subdivision` are the kind
    where nothing else is."""
    ks = [k for k in v if k in kinds]
    if len(ks) > 1:
        ks = [k for k in ks if k not in ("line", "subdivision")]
    return ks[0] if len(ks) == 1 else None


def a_reference(path, v, kinds, what, at=None, end=False, line=False, used=False):
    """An object that refers to a thing of one of `kinds`, in the forms of File Form 4.1: only the keys that the form
    has, each with a value that it allows. The kind, or None with an error.
      at      True: written wherever the thing is at a place. False: never. None: either way.
      end     True: an end of the thing is named. False: none is. None: either way.
      line    True: written for a location, a station and a main track. False: what states the reference gives it.
      used    whether it can say where a control or a lamp is used, with `in`, `face` and `direction`."""
    if not isinstance(v, dict):
        error(path, f"{show(v)} is no {what}")
        return None
    kind = kind_in(v)
    if kind is None:
        error(path, f"{show(v)} is no {what}: it writes {'two kinds' if sum(k in KINDS for k in v) > 1 else 'no kind'}")
        return None
    if kind not in kinds:
        error(path, f"{show(v)} is no {what}: it names {a(kind)}")
        return None

    def wrong(says):
        error(path, f"{show(v)} is no {what}: {says}")
    stretch = kind == "traffic lamp" or kind == "track lamp" and "line" in v       # at the line, and at neither end
    has_at = kind in PLACE_BOUND and not stretch and at is not False
    has_end = kind in ENDS and kind != "edge" and end is not False
    allowed = {kind: None}
    if has_at:
        allowed |= {"at": None} | ({"subdivision": None} if "at" in v else {})
    if stretch or line and kind in ON_LINE:
        allowed["line"] = None
    if has_end:
        allowed["end"] = ("left", "right") if kind == "crossing" else ENDS[kind]
        if kind == "crossing":
            allowed["track"] = (1, 2)
    if used and kind in ("train order", "train order control"):
        allowed["face"] = None
    if used and kind == "traffic lamp":
        allowed["direction"] = ("left", "right")
    if used and kind in IN_USE:
        allowed["in"] = ("office", "field")
    if "end" in v and not has_end and kind in ENDS:
        return wrong(f"{a(kind)} has no end here")
    for k, x in v.items():
        if k not in allowed:
            return wrong(f"{a(kind)} is at no place" if k == "at" and at is False else f"it writes {show(k)}")
        if allowed[k] is None and not (isinstance(x, str) and x):
            return wrong(f"its `{k}` {show(x)} is not {'the letter of a face' if k == 'face' else 'an ID'}")
        if allowed[k] is not None and (type(x) not in (str, int) or x not in allowed[k]):
            return wrong(f"{a(kind)} has no end {show(x)}" if k == "end" else
                         f"its `{k}` {show(x)} is not one of {', '.join(map(show, allowed[k]))}")
    needed = [k for k, need in (("at", has_at and at is True), ("line", "line" in allowed), ("direction", "direction" in allowed),
                                ("end", has_end and (end is True or "track" in v)),
                                ("track", kind == "crossing" and "end" in v)) if need and k not in v]
    if needed:
        error(path, f"{show(v)} names {kind} {v[kind]} and no `{needed[0]}`")
        return None
    return kind


def connection(owner):
    """File Form 4.2: what an end of `owner` meets."""
    def check(path, v):
        kind = a_reference(path, v, MEETS["section"], "connection", end=True)
        if kind is not None and kind not in MEETS[owner]:
            error(path, f"{a(owner)} meets {kind} {v[kind]}, and it can meet only {a_list(MEETS[owner])}")
    return check


def a_list(words):
    words = [a(w) for w in words]
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " or " + words[-1]


def to(kind):
    """A reference to a thing of the expected kind (File Form 4.1): its ID, or an object that writes the kind."""
    def check(path, v):
        if isinstance(v, str) and v:
            return
        a_reference(path, v, (kind,), f"reference to {a(kind)}", at=None if kind in AT_PLACE else False)
    return check


def location_ref(path, v):
    """File Form 4.4: the ID of a location on the line of the place, or an object with `line`."""
    if not (isinstance(v, str) and v):
        a_reference(path, v, ("location",), "reference to a location", at=False, line=True)


def place_location(path, v):
    if isinstance(v, str):
        error(path, f"{show(v)} names a location and no `line`")
    else:
        location_ref(path, v)


def spot_on(path, v):
    a_reference(path, v, ("section",), "spot on a section", end=None)


def spot_start(path, v):
    a_reference(path, v, tuple(k for k in ENDS if k != "edge") + ("block",), "spot",
                end=True if isinstance(v, dict) and ("irj" in v or "joint" in v) else None)


def a_point(path, v):
    """File Form 4.4: a point of a line."""
    a_reference(path, v, ("station", "location", "switch", "derail", "crossing", "irj", "mast", "sign", "edge"), "point", at=True)


def leads_to(path, v):
    """File Form 3.12: the ID of a subdivision, or null where the track ends."""
    if v is not None and not (isinstance(v, str) and v):
        error(path, f"{show(v)} is not the ID of a subdivision, and is not null")


def a_thing(path, v):
    """A reference that always writes its kind, and `at` where the thing is at a place."""
    a_reference(path, v, KINDS, "reference", at=True, line=True, used=True)


def serves(path, v):
    """File Form 3.22, 4.1: the object, the control or the lamp that an element serves."""
    kinds = ("switch", "derail", "track circuit", "mast", "train order", "traffic lamp", "code", "lamp", "lever") + tuple(CONTROLS)
    for i, r in enumerate(v if isinstance(v, list) else [v]):
        p = path + (i,) if isinstance(v, list) else path
        kind = a_reference(p, r, kinds, "object that an element serves", at=True, used=True)
        if kind in ("train order", "train order control") and "face" not in r:
            error(p, f"{show(r)} names {kind} {r[kind]} and no `face`")


DISTANCE = number("a distance")
MPH = whole("a whole number of mph")
FEET = whole("a whole number of scale feet")
CLASS = whole("a track class, a whole number from 1 to 9", 1, 9)
SIDE = word("left", "right")
NAMED = {"name": (text, "O"), "tags": (list_of(text), "O"), "layer": (an_id, "O")}     # every record with an ID (3.0)

MACHINE = {"follows": (to("switch"), "O"), "location": (location_ref, "O"),
           "track circuits": (list_of(to("track circuit")), "O"),
           "switch.authorization": (word(*AUTHORIZATIONS), "O"),
           "switch.operation": (word("POWER", "SPRING", "AUTOMATIC", "VARIABLE", "MANUAL"), "O"),
           "switch.retries": (whole("a whole number from 0 to 255", 0, 255), "O"),
           "switch.hand": (word("LH", "RH", "EQ", "LHC", "RHC"), "O"), "switch.size": (word("TINY", "SMALL", "DEFAULT", "MEDIUM", "LARGE"), "O"),
           "switch.distance": (number("a number of miles"), "O"), "switch.letter": (text, "O"),
           **{f"switch.{s}.{e}": (MPH, "O") for s in ("speed", "freight") for e in ("normal", "reverse")},
           **{f"switch.ceiling.{e}": (word(*CEILINGS), "O") for e in ("normal", "reverse")}}


def joint_ends(owner):
    return {e: (connection(owner), "E") for e in ENDS[owner]}


CROSSED = fields({"left": (connection("crossing"), "E"), "right": (connection("crossing"), "E")}, "track of a crossing")
PLACED = {       # the kinds of a place (File Form 3.7 to 3.17, 3.26, 3.27, 3.29)
    "section": {**joint_ends("section"), "length": (FEET, "O"), "track class": (CLASS, "O")},
    "switch": {**joint_ends("switch"), **MACHINE},
    "derail": {**joint_ends("derail"), **MACHINE},
    "crossing": {"tracks": (list_of(CROSSED, 2, 2), "E"), "location": (location_ref, "O")},
    "irj": {**joint_ends("irj"), "location": (location_ref, "O"), "masts": (list_of(to("mast")), "O"),
            "method": (fields({"left": (method_word, "O"), "right": (method_word, "O")}, "`method` of a joint"), "O"),
            "track circuits": (list_of(to("track circuit")), "O")},
    "joint": {**joint_ends("joint"), "location": (location_ref, "O")},
    "edge": {**joint_ends("edge"), "location": (location_ref, "O"), "leads to": (leads_to, "O")},
    "track circuit": {"on": (spot_on, "O"), "detector": (word("current-sensing", "optical"), "E")},
    "block": {"track circuits": (list_of(to("track circuit")), "O")},       # its absence: the check `empty block`
    "signal": {"signal.time": (whole("a whole number of milliseconds"), "E")},
    "mast": {"kind": (word("CONTROLLED", "ABSOLUTE", "PERMISSIVE"), "E"), "signal": (to("signal"), "O"),
             "direction": (SIDE, "E"), "heads": (whole("a count of heads, a whole number of 1 or more", 1), "E"),
             "mast family": (word(*FAMILIES), "O"), "form": (text, "O"), "grade plate": (yes_no, "O")},
    "maintainer call": {"house": (to("house"), "E")},
    "house": {"location": (location_ref, "O")},
    "sign": {"kind": (word("SPEED_LIMIT"), "E"), "direction": (SIDE, "E"), "location": (location_ref, "O")},
    "train order": {"faces": (list_of(text), "R")},
    "ladder": {"start": (spot_start, "R")},
}


def shown(path, v):
    a_reference(path, v, ("track circuit", "block", "lever"), "fact that a lamp shows")


SETTINGS = {"sense": (word("LOW", "HIGH"), "O")}
DEFAULTS = fields(SETTINGS, "`defaults`", dotted=True)
PREFERENCES = fields({
    "switch names": (word("milepost", "milepost, even"), "O"),
    "main track numbers": (word("top down", "bottom up"), "O"), "trains keep to": (SIDE, "O"),
    "new track": (word("detected", "dark"), "O"), "speed limits": (word("stated", "track class", "none"), "O")},
    "`preferences`")
DIRECTIONS = fields({"left": (text, "O"), "right": (text, "O")}, "`directions`")
METHOD_OF = fields({"is": (method_word, "O")}, "`method`")
WHOLE_RAILROAD = {"railroad": (to("railroad"), "O"), "region": (text, "O"), "era": (text, "O"),
                  "rulebook": (to("rulebook"), "O"), "mast family": (word(*FAMILIES), "O"),
                  "car length": (whole("a whole number of scale feet", 1), "O"), "directions": (DIRECTIONS, "O"),
                  "preferences": (PREFERENCES, "O")}
IGNORED = fields({"check": (an_id, "R"), "item": (a_thing, "R"), "reason": (text, "O")}, "ignored finding")
TAG = fields({"factory tag": (yes_no, "O"), "object types": (list_of(text), "O"), "meaning": (text, "O")}, "tag")
LAYER = fields({**NAMED, "description": (text, "O")}, "layer")
GROUP = fields({**NAMED, "members": (list_of(a_thing), "O")}, "group")
SELECTION = fields({k: (list_of(text), "O") for k in ("types", "tags", "layers", "groups", "places")}, "selection")


def expanded(path, v):
    a_reference(path, v, ("subdivision", "place"), "subdivision or place", at=False)


RECIPE = fields({**NAMED, "shows": (SELECTION, "O"), "hides": (SELECTION, "O"), "expands": (list_of(expanded), "O")}, "recipe")


def later(path, v):
    """A field whose records are checked by check_form, which knows the item of each."""
    if v is None:
        error(path, "it is null")


LAYOUT = {"name": (text, "E"), **WHOLE_RAILROAD, "defaults": (DEFAULTS, "O"),
          "tag table": (map_of(TAG), "O"),
          "layer table": (map_of(LAYER), "O"), "groups": (map_of(GROUP), "O"), "recipes": (map_of(RECIPE), "O"),
          "disabled checks": (list_of(an_id), "O"), "ignored findings": (list_of(IGNORED), "O"), "subdivision": (later, "O")}
SUBDIVISION = {**NAMED, "kind": (text, "O"), **WHOLE_RAILROAD, "method": (METHOD_OF, "O"), "office": (to("office"), "O"),
               "line": (later, "O")}
LISTS = ("mains", "method", "passenger speed", "freight speed")
LINE = {**NAMED, "distances rise to": (SIDE, "O"), "track class": (CLASS, "O"),
        **{f: (later, "O") for f in ("locations", "stations", "equations", *LISTS, "office", "annotations")}}
LOCATION = {"id": (an_id, "R"), **NAMED, "distance": (DISTANCE, "O")}
STATION = {"tags": NAMED["tags"], "layer": NAMED["layer"], "service": (word("passenger", "freight", "both"), "O"), "platforms": (later, "O")}


def platform_section(path, v):
    a_reference(path, v, ("section",), "section of a platform", at=True)


PLATFORM = {**NAMED, "sections": (list_of(platform_section), "E"), "length": (FEET, "O"), "side": (SIDE, "O"),
            "location": (location_ref, "O")}
EQUATION = {"after": (to("station"), "R"), "left": (DISTANCE, "R"), "right": (DISTANCE, "R")}
MAIN_TRACK = fields({"id": (an_id, "R"), **NAMED, "current of traffic": (SIDE, "O")}, "main track")


def speed_track(path, v):
    if not (isinstance(v, str) and v):
        a_reference(path, v, ("section", "main track"), "track of a speed band", at=True)


DTC_BLOCK = fields({"name": (text, "O"), "from": (a_point, "R"), "to": (a_point, "O")}, "DTC block")
STRETCH = {**NAMED, "from": (a_point, "R"), "to": (a_point, "R")}
SPEED_BAND = {**STRETCH, "limit": (MPH, "O"),
              "tracks": (list_of(fields({"track": (speed_track, "R"), "limit": (MPH, "R")}, "track of a speed band")), "O")}
BANDS = {"mains": {**NAMED, "from": (a_point, "R"), "to": (a_point, "R"), "main tracks": (list_of(MAIN_TRACK), "O")},
         "method": {**STRETCH, "is": (method_word, "E"), "DTC blocks": (list_of(DTC_BLOCK), "O")},
         "passenger speed": SPEED_BAND, "freight speed": SPEED_BAND}
ANNOTATION = {**NAMED, "kind": (text, "E"), "name": (text, "E"), "at": (a_point, "O"), "from": (a_point, "O"),
              "to": (a_point, "O")}
RAILROAD = {**NAMED, "entries": (list_of(fields({"from": (whole("a year"), "R"), "rulebook": (to("rulebook"), "O"),
                                                 "mast family": (word(*FAMILIES), "O")}, "entry of a railroad")), "E")}
RULEBOOK = {**NAMED, "from": (whole("a year"), "R"), "masts": (map_of(map_of(map_of(list_of(text)))), "O"),
            "switches": (fields({s: (MPH, "O") for s in ("TINY", "SMALL", "DEFAULT", "MEDIUM", "LARGE")}, "the switches of a rulebook"), "O")}
OFFICE = {**NAMED}
FIELD_UNIT = {**NAMED, "interlockings": (list_of(an_id), "E")}


def runs_one(path, v):
    a_reference(path, v, ("office", "field unit"), "office or field unit", at=False)


def terminal(path, v):
    if not isinstance(v, str):
        record(path, v, {"bit": (text, "R"), "sense": (word("LOW", "HIGH"), "O")}, "channel")


WIRED = {"serves": (serves, "O"), "wiring": (map_of(terminal), "O"), "note": (text, "O")}
ELEMENT = fields({"type": (text, "R"), "head": (an_id, "O"), **WIRED}, "element", dotted=True)
DEVICE = fields({"type": (text, "O"), **WIRED, "elements": (list_of(ELEMENT), "O")}, "device", dotted=True)
CHIP = fields({"type": (text, "R"), "defaults": (DEFAULTS, "O")}, "chip")
BOARD = fields({"type": (text, "R"), "chips": (map_of(CHIP), "O")}, "board")
ENCODING = fields({"topic": (text, "O")}, "encoding")
TRANSPORT = {**NAMED, "kind": (word(*ENCODINGS), "R"), "broker": (text, "O"), "port": (text, "O"),
             "baud": (whole("a whole number"), "O"), "nodes": (map_of(text), "O"), "encodings": (map_of(ENCODING), "E")}


def standing(path, v):
    """An element that stands alone says what it serves (File Form 3.22)."""
    ELEMENT(path, v)
    if isinstance(v, dict) and "serves" not in v:
        error(path, "the element stands alone and states no `serves`")


PROCESSOR = {**NAMED, "board": (text, "E"), "runs": (list_of(runs_one), "O"), "boards": (list_of(BOARD), "O"),
             "chips": (map_of(CHIP), "O"), "defaults": (DEFAULTS, "O"), "transports": (later, "O"),
             "devices": (list_of(DEVICE), "O"), "elements": (list_of(standing), "O")}
PARTS = ("version", "layout", "railroads", "rulebooks", "places", "offices", "field units", "processors")


def obj(v):
    return v if isinstance(v, dict) else {}


def listed(v):
    return v if isinstance(v, list) else []


def records(path, v, table, what, item=None, place=None):
    """An object of records by ID, each against one table."""
    if v is None:
        return
    if not isinstance(v, dict):
        error(path, "it is not an object of records")
        return
    for k, r in v.items():
        if not k:
            error(path + (k,), f"{show(k)} is not an ID")
        record(path + (k,), r, table, what, place, item(k) if item else None)


def check_line(sp, lname, rec):
    lp = sp + ("line", lname)
    if not record(lp, rec, LINE, "line"):
        return
    if not isinstance(rec.get("locations", []), list):
        error(lp + ("locations",), "it is not a list")
    for i, r in enumerate(listed(rec.get("locations"))):
        record(lp + ("locations", i), r, LOCATION, "location")
    records(lp + ("stations",), rec.get("stations"), STATION, "station")
    for sid, s in obj(rec.get("stations")).items():
        records(lp + ("stations", sid, "platforms"), obj(s).get("platforms"), PLATFORM, "platform", lambda k: {"platform": k})
    if not isinstance(rec.get("equations", []), list):
        error(lp + ("equations",), "it is not a list")
    for i, e in enumerate(listed(rec.get("equations"))):
        record(lp + ("equations", i), e, EQUATION, "equation")
    for listname in LISTS:
        records(lp + (listname,), rec.get(listname), BANDS[listname], f"band of `{listname}`", lambda k: {"band": k})
    list_of(fields({"from": (to("station"), "R"), "to": (to("station"), "R"), "is": (to("office"), "R")},
                   "assignment"))(lp + ("office",), rec.get("office", []))
    records(lp + ("annotations",), rec.get("annotations"), ANNOTATION, "annotation", lambda k: {"annotation": k})
    for k, note in obj(rec.get("annotations")).items():         # File Form 3.5
        ends = [f for f in ("from", "to") if f in obj(note)]
        if "at" in obj(note) and ends:
            error(lp + ("annotations", k), f"the annotation states `at` together with `{ends[0]}`")
        elif len(ends) == 1:
            error(lp + ("annotations", k), f"the annotation states `{ends[0]}` without the other end")


def check_form():
    """Pass 2 (File Form 5.1): the whole stated part against the tables of File Form 3."""
    for k in DESIGN:
        if k not in PARTS:
            unknown_field((k,), f"the file has no part `{k}`")
        elif k != "version":
            later((k,), DESIGN[k])
    layout = DESIGN.get("layout")
    if layout is not None and record(("layout",), layout, LAYOUT, "layout", None, {"layout": obj(layout).get("name", "")}):
        subs = layout.get("subdivision", {})
        records(("layout", "subdivision"), subs, SUBDIVISION, "subdivision", lambda k: {"subdivision": k})
        for sname, sub in obj(subs).items():
            lines = obj(sub).get("line", {})
            if not isinstance(lines, dict):
                error(("layout", "subdivision", sname, "line"), "it is not an object of records")
            for lname, rec in obj(lines).items():
                check_line(("layout", "subdivision", sname), lname, rec)
    places = DESIGN.get("places", {})
    if not isinstance(places, dict):
        error(("places",), "it is not an object of records")
    for p, rec in obj(places).items():
        pp = ("places", p)
        head = {**NAMED, "location": (place_location, "O"), "control point": (yes_no, "O"),
                "operator": (word("DISPATCHER", "TOWER"), "O"), "field": (later, "O"), "office": (later, "O"),
                **{k: (later, "O") for k in PLACED}}
        if not record(pp, rec, head, "place"):
            continue
        for kind, table in PLACED.items():
            table = {**NAMED, **{f: (c, "O" if f in ENDS.get(kind, ()) else need) for f, (c, need) in table.items()}}
            records(pp + (kind,), rec.get(kind), table, kind, lambda k, kind=kind: {kind: k}, p)
        for name in obj(rec.get("derail")):
            if "normal" in obj(rec["derail"][name]):        # said as File Form 3.9 says it
                ERRORS[:] = [e for e in ERRORS if e[0] != pp + ("derail", name, "normal")]
                error(pp + ("derail", name, "normal"), "a derail has no `normal` end")
        for used in ("field", "office"):
            section = rec.get(used)
            if section is not None and record(pp + (used,), section, {"lever": (later, "O"), "lamp": (later, "O")}, f"`{used}` section"):
                records(pp + (used, "lever"), section.get("lever"), NAMED, "lever")
                records(pp + (used, "lamp"), section.get("lamp"), {**NAMED, "shows": (shown, "E")}, "lamp",
                        lambda k, u=used: {"lamp": k, "in": u}, p)
    records(("railroads",), DESIGN.get("railroads"), RAILROAD, "railroad", lambda k: {"railroad": k})
    records(("rulebooks",), DESIGN.get("rulebooks"), RULEBOOK, "rulebook")
    records(("offices",), DESIGN.get("offices"), OFFICE, "office")
    records(("field units",), DESIGN.get("field units"), FIELD_UNIT, "field unit", lambda k: {"field unit": k})
    records(("processors",), DESIGN.get("processors"), PROCESSOR, "processor", lambda k: {"processor": k})
    for name, p in obj(DESIGN.get("processors")).items():
        records(("processors", name, "transports"), obj(p).get("transports"), TRANSPORT, "transport",
                lambda k, n=name: {"processor": n})


check_form()
if ERRORS:
    refuse()

# ---------------------------------------------------------------- the checks and their findings (File Form 5.3)

# Each check: the kind of thing it validates, and its rule. It runs on each thing of that kind that the design states, and a design
# that states none gets none of its findings (Data Model 3.2).
CHECKS = {
    "expected field": ("any record", "An expected field is missing."),
    "reference": ("any record that refers", "A reference names a thing that does not exist."),
    "unique ID": ("line, location, band, main track", "Two things of one kind have one ID where it has to be unique (File Form 2.2)."),
    "connection": ("thing of track, joint", "Two ends that meet name each other (File Form 4.2, 4.3)."),
    "location": ("thing of track, joint, house, sign", "A thing of the track, or its place, refers to a location (File Form 4.4)."),
    "line tag": ("thing of track", "A thing of track carries the tag of its line, and a section or a switch of one line only (3.0)."),
    "factory tag": ("thing at a place that is no track", "A factory tag is on a thing of a type that carries it (Object:TAG)."),
    "edge": ("edge", "An edge names a subdivision that the layout defines (3.12)."),
    "distance order": ("location", "The distances of the locations of a line rise, except across an equation (3.3)."),
    "equation": ("location, equation", "A distance is on one side of an equation (3.2)."),
    "station location": ("station", "A station has the ID of a location of its line (3.3)."),
    "station name": ("station", "No two stations of a line have one name (Data Model 4.3)."),
    "platform sections": ("platform", "A platform serves one section or two (3.3)."),
    "band limit": ("band", "A band begins and ends at a thing of the kinds that its list allows (3.4)."),
    "point": ("band, DTC block, annotation", "A point is somewhere along its line (4.4)."),
    "band backward": ("band", "The `from` of a band does not lie past its `to` (3.4)."),
    "band overlap": ("band", "Two bands of one list share no stretch on one track (3.4)."),
    "main track section": ("section", "A section is of one main track at most (3.4)."),
    "current of traffic": ("band of `mains`", "The bands that list one main track state one current of traffic for it, or none (3.4)."),
    "DTC block": ("DTC block", "A DTC block begins and ends at a location, or at a thing that is no station (3.4), lies in its band, and "
                               "shares no stretch with another (Data Model 4.3)."),
    "assignment": ("assignment", "An assignment runs forward, and a station is in one of each kind (3.4)."),
    "station office": ("station, with several offices", "A station with an interlocking that a dispatcher works has an office, where the layout has several (Data Model 4.3). A place that states the operator TOWER has none; the operator that a place leaves out is not read."),
    "interlocking track": ("controlled mast", "The masts of one place cover the track of an interlocking (Data Model 4.3)."),
    "method of operation": ("main track", "Main track has a method of operation (3.1)."),
    "crew switch on CTC main track": ("switch", "A switch with two ends or more on main track under CTC is not CREW."),
    "switch operation": ("switch, derail", "A switch that the dispatcher works or releases has a motor, and so has a follower (3.8, Data Model 4.3)."),
    "gang": ("follower", "A follower follows a leader, and states no authorization of its own (3.8)."),
    "track circuit placement": ("track circuit", "A track circuit is placed once (3.13)."),
    "track circuit overlap": ("track circuit", "One current-sensing detector stands between the same insulated joints (3.13)."),
    "track circuit block": ("track circuit", "A track circuit is in one block, or is an optical one at the joint between two (3.13)."),
    "empty block": ("block", "A block lists a track circuit (3.13)."),
    "mast placement": ("mast", "One joint lists a mast (3.15)."),
    "switch distance": ("follower", "A follower has the distance of its leader (3.8)."),
    "name": ("switch, derail, signal, controlled mast", "Two things of one kind at a place have two names (Data Model 3.4)."),
    "signal name": ("signal", "The masts of a signal face the points of one switch, which gives the signal its name (3.14)."),
    "switch number": ("switch", "The number that the distance of a switch gives is odd or even as the layout names its switches (3.1, 3.8)."),
    "mast aspects": ("mast", "The rulebook of a mast has an entry for its family and its form (3.25)."),
    "mast family": ("railroad of the layout or of a subdivision", "The family of the masts is one that the railroad has had by the era (3.1)."),
    "era": ("railroad or rulebook of the layout or of a subdivision", "The era is not earlier than the first entry of the railroad, nor than the rulebook (3.24, 3.25)."),
    "OS section": ("switch, derail", "A track circuit covers a switch or a derail that the dispatcher works or releases (3.13, Object:SWITCH)."),
    "route end": ("controlled mast", "Every way from a controlled mast ends at a signal or at the end of signaled track (6.4)."),
    "route detection": ("mast", "The track that a mast protects is in a block."),
    "ladder start": ("ladder", "The track from the start of a ladder meets the points of one dispatcher's switch (3.27)."),
    "ladder overlap": ("ladder", "A switch is on one ladder (Object:SELECTOR)."),
    "ladder hand": ("ladder", "A switch on a ladder states its hand."),
    "train order method": ("train order signal", "A train order signal stands at a station under TT&TO."),
    "train order face": ("train order signal", "A face is a direction word of the layout, stated once (3.26)."),
    "interlocking field unit": ("controlled mast", "One field unit holds an interlocking, in a design that states a field unit (3.19)."),
    "processor": ("office, field unit", "An office or a field unit runs on one processor, in a design that states a processor (3.20)."),
    "encoding": ("transport", "An encoding is on its own kind of transport (3.21)."),
    "two processors": ("element of a processor", "The elements that serve one object are on one processor (3.22)."),
}
LAYOUT_REC = DESIGN.get("layout", {})
DISABLED = set(LAYOUT_REC.get("disabled checks", []))
FINDINGS = {}       # (place or None, check, the item's text) -> (item, [what the check says of it])


def finding(check, place, item, says):
    assert check in CHECKS, check
    if check in DISABLED:
        return
    _, said = FINDINGS.setdefault((place, check, show(item)), (item, []))
    if says not in said:
        said.append(says)


def findings_of(place):
    return sorted(({"check": check, "item": item, "text": "; ".join(said)}
                   for (p, check, _), (item, said) in FINDINGS.items() if p == place), key=show)


def item_key(item, place=None):
    """A reference as one key, for matching an ignore to its finding: `at` is written, and `subdivision` beside
    it left out."""
    r = dict(item)
    if place is not None:
        r.setdefault("at", place)
    if "at" in r:
        r.pop("subdivision", None)
    return tuple(sorted((k, str(v)) for k, v in r.items()))


PLACES = DESIGN.get("places", {})
SUBDIVISIONS = LAYOUT_REC.get("subdivision", {})
for place_, item_, says_ in EXPECTED:
    finding("expected field", place_, item_, says_)
for listname_ in ("disabled checks", "ignored findings"):
    for c_ in LAYOUT_REC.get(listname_, []):
        c_ = c_ if isinstance(c_, str) else c_["check"]
        if c_ not in CHECKS:
            finding("reference", None, {"layout": LAYOUT_REC.get("name", "")}, f"its `{listname_}` name check {show(c_)}, "
                                                                              f"which does not exist")

# ---------------------------------------------------------------- pass 3: resolving references (File Form 4.1)


def has(place, kind, name):
    return name in PLACES.get(place, {}).get(kind, {})


def split(here, value, kind=None):
    """(place, kind, ID) of a reference that is found at the place `here`."""
    if isinstance(value, str):
        return here, kind, value
    k = kind_in(value)
    return value.get("at", here), k, value[k]


def refers(here, value, kind, owner, name, field):
    """The (place, ID) that a field of a thing at `here` refers to, or None with a finding on that thing."""
    at, k, n = split(here, value, kind)
    if has(at, k, n):
        return at, n
    finding("reference", here, {owner: name}, f"its `{field}` names {k} {n}{'' if at == here else f' of {at}'}, "
                                              f"which does not exist")
    return None


def things(*kinds):
    """(place, kind, ID, record) of each thing of these kinds."""
    for place, rec in PLACES.items():
        for kind in kinds:
            for name, r in rec.get(kind, {}).items():
                yield place, kind, name, r


# ---------------------------------------------------------------- the lines and their locations

class Line:
    """One line: its locations are in order, and a position along it is an index in that list (File Form 3.3). Locations
    that follow each other with one distance are one point, and have the index of the first of them."""

    def __init__(self, sub, name, rec):
        self.sub, self.name, self.rec = sub, name, rec
        self.locations = [loc["id"] for loc in rec.get("locations", [])]
        self.index, before, at = {}, None, 0
        for i, loc in enumerate(rec.get("locations", [])):
            if before is None or loc.get("distance") != before:
                at = i
            before = loc.get("distance")
            self.index.setdefault(loc["id"], at)
        self.end = at           # the position of the last location
        self.stations = rec.get("stations", {})
        self.item = {"line": name}
        self.methods = []       # ((from, to), method) of each band of `method` that has a position
        self.method = SUBDIVISIONS[sub].get("method", {}).get("is")

    def low(self):
        return "left" if self.rec.get("distances rise to", "right") == "right" else "right"


LINES = {}
for sname_, sub_ in SUBDIVISIONS.items():
    for lname_, line_ in sub_.get("line", {}).items():
        if lname_ in LINES:
            finding("unique ID", None, {"line": lname_}, f"two lines have the ID {lname_}")
        LINES[lname_] = Line(sname_, lname_, line_)


def place_location_of(place):
    """(line, ID of the location) of a place: its `location`, or that of the station with its ID where exactly
    one line has one (File Form 3.6). None where it has neither."""
    loc = PLACES[place].get("location")
    if loc is not None:
        return loc["line"], loc["location"]
    of = [ln.name for ln in LINES.values() if place in ln.stations]
    return (of[0], place) if len(of) == 1 else None


def location_of(place, kind, name):
    """(line, ID of the location) of a thing of a place (File Form 4.4). A mast has that of its joint."""
    if kind == "mast":
        kind, name = next((("irj", j) for j, r in PLACES[place].get("irj", {}).items() if name in names_of(place, r, "masts")),
                          (kind, name))
    loc = PLACES[place].get(kind, {}).get(name, {}).get("location")
    home = place_location_of(place)
    if isinstance(loc, dict):
        return loc["line"], loc["location"]
    if loc is not None:
        return (home[0], loc) if home else None
    return home


def names_of(place, rec, field):
    """The IDs in a list of references that are of the same place."""
    return [n for at, _, n in (split(place, v) for v in rec.get(field, [])) if at == place]


def position_of(ln, place, kind, name):
    loc = location_of(place, kind, name)
    return ln.index.get(loc[1]) if loc and loc[0] == ln.name else None


def line_of_place(place):
    loc = place_location_of(place)
    return LINES.get(loc[0]) if loc else None


def tags_of(place, kind, name):
    return PLACES[place][kind][name].get("tags", [])


def is_main(node):
    return "main track" in tags_of(*node[:3])


def lines_of(node):
    return [LINES[t] for t in tags_of(*node[:3]) if t in LINES]


# ---------------------------------------------------------------- the track graph
# A port is (place, kind, ID, end). CONNECTED joins two ports that name each other, and an end that is not named
# back is open (File Form 4.3). A node is a thing of the graph, and each of the two tracks of a crossing is one.

STATED, CONNECTED = {}, {}


def said(port):
    kind, end = port[1], port[3]
    return f"end {end[1]} of its track {end[0]}" if kind == "crossing" else \
        "its track" if kind == "edge" else f"its {end}" if kind in ("irj", "joint") else f"its {end} end"


def port_text(port):
    return f"{port[1]} {port[2]}" + ("" if port[1] == "edge" else f" ({port[3] if port[1] != 'crossing' else ' '.join(map(str, port[3]))})")


def read_track():
    for place, kind, name, r in things(*ENDS):
        for end in ENDS[kind]:
            port = (place, kind, name, end)
            if kind == "crossing":
                value = r["tracks"][end[0] - 1].get(end[1]) if "tracks" in r else None
                if "tracks" not in r:
                    continue
            else:
                value = r.get(end)
            if value is None:
                finding("expected field", place, {kind: name}, f"nothing on {said(port)}" if kind in ("irj", "joint")
                        else f"nothing at {said(port)}")
                continue
            at, k, n = split(place, value)
            if not has(at, k, n):
                finding("reference", place, {kind: name}, f"{said(port)} names {k} {n}{'' if at == place else f' of {at}'}, "
                                                          f"which does not exist")
                continue
            STATED[port] = (at, k, n, (value["track"], value["end"]) if k == "crossing" else value.get("end", "track"))
    for port, other in STATED.items():
        if STATED.get(other) == port:
            CONNECTED[port] = other
            continue
        place, kind, name, _ = port
        back = STATED.get(other)
        finding("connection", place, {kind: name}, f"{said(port)} names {port_text(other)} of {other[0]}, which "
                + (f"names {port_text(back)} of {back[0]}" if back else "names nothing back"))
        if back:
            finding("connection", other[0], {other[1]: other[2]}, f"{said(other)} is named by {port_text(port)} of {place}, "
                                                                  f"and names {port_text(back)} of {back[0]}")


read_track()


def across(port):
    """The port at the other end of plain track: a section, a joint that is not insulated, a track of a crossing."""
    place, kind, name, end = port
    if kind in ("section", "joint"):
        return place, kind, name, next(e for e in ENDS[kind] if e != end)
    if kind == "crossing":
        return place, kind, name, (end[0], "left" if end[1] == "right" else "right")
    return None


def onward(port, passed=None):
    """From a port, along the track that it meets, the port of the next switch, derail, insulated joint or edge;
    None where the track is open. `passed` collects the things between."""
    seen = set()
    q = CONNECTED.get(port)
    while q is not None and q not in seen:
        seen.add(q)
        far = across(q)
        if far is None:
            return q
        if passed is not None:
            passed.append(node_of(q))
        q = CONNECTED.get(far)
    return None


def node_of(port):
    return port[:3] + ((port[3][0],) if port[1] == "crossing" else ())


def other_side(port):
    return port[0], "irj", port[2], "right" if port[3] == "left" else "left"


# ---------------------------------------------------------------- the gangs (File Form 3.8)

LEADER = {}         # (place, kind, ID) of a follower -> (place, ID) of the switch that it follows


def read_gangs():
    for place, kind, name, r in things("switch", "derail"):
        lead = refers(place, r["follows"], "switch", kind, name, "follows") if "follows" in r else None
        if lead is not None:
            LEADER[(place, kind, name)] = lead
            if (place, "switch", name) == (lead[0], "switch", lead[1]) and kind == "switch":
                finding("gang", place, {kind: name}, "it follows itself")
            elif "follows" in PLACES[lead[0]]["switch"][lead[1]]:
                finding("gang", place, {kind: name}, f"it follows switch {lead[1]}, which is a follower")
            if "switch.authorization" in r:
                finding("gang", place, {kind: name}, f"it states `switch.authorization`, which its leader {lead[1]} states")
        auth, operation = r.get("switch.authorization"), r.get("switch.operation")
        if auth is None and "follows" not in r:
            finding("expected field", place, {kind: name}, "states no `switch.authorization`")
        if operation is None:
            finding("expected field", place, {kind: name}, "states no `switch.operation`")
        if auth in ("DISPATCHER", "DUAL", "LOCKED") and operation == "MANUAL":
            finding("switch operation", place, {kind: name}, f"it is {auth}, and MANUAL: it has no motor")
        elif "follows" in r and operation == "MANUAL":
            finding("switch operation", place, {kind: name}, "it follows another, and is MANUAL: it has no motor")


read_gangs()


def leader(place, kind, name):
    """A gang is written as its leader (File Form 6.4)."""
    return LEADER.get((place, kind, name), (place, name))[1]


WORKED = ("DISPATCHER", "DUAL", "LOCKED")       # the authorizations of a switch that the dispatcher works or releases


def authorization(place, kind, name):
    """The authorization of a switch or a derail, its leader's where it follows one. None where it is not stated: nothing is presumed
    (File Form 3.8)."""
    at, lead = LEADER.get((place, kind, name), (place, None))
    r = PLACES[at]["switch"][lead] if lead else PLACES[place][kind][name]
    return r.get("switch.authorization")


# ---------------------------------------------------------------- the default OS section (File Form 3.8)

DEFAULT_OS = {}     # (place, kind, ID) of a switch that states no `track circuits` -> (place, the ID of its OS section)


def read_default_os():
    """A switch that the dispatcher works or releases, and that states nothing of its track circuits, has an OS section of its own;
    a derail has none of its own. Its ID is that of the switch with `T1`, or with the first number that is free at the place."""
    for place, kind, name, r in things("switch"):
        if "track circuits" in r or authorization(place, kind, name) not in WORKED:
            continue
        used = {n for k in ("track circuit", "block") for n in PLACES[place].get(k, {})} | {n for p, n in DEFAULT_OS.values() if p == place}
        DEFAULT_OS[(place, kind, name)] = (place, next(i for i in (f"{name}T{n}" for n in range(1, len(used) + 2)) if i not in used))


read_default_os()


# A region is the track that one train occupies as one: sections, switches, derails, crossings and joints that
# are joined, cut by the insulated joints. A side of an insulated joint is a boundary of the region that it meets,
# and one that meets nothing is a region of its own. A switch with the default OS section is a region of its own,
# cut at its ends as by insulated joints.

_root = {}


def region_root(x):
    _root.setdefault(x, x)
    while _root[x] != x:
        _root[x] = _root[_root[x]]
        x = _root[x]
    return x


for port_, other_ in CONNECTED.items():
    if port_[1] != "irj" and other_[1] != "irj" and node_of(port_) not in DEFAULT_OS and node_of(other_) not in DEFAULT_OS:
        _root[region_root(node_of(port_))] = region_root(node_of(other_))

# region -> the things in it; -> the sides of the insulated joints around it; -> the ends of switches with the default
# OS section around it
MEMBERS, JOINTS, CUTS = {}, {}, {}
for place_, kind_, name_, _ in things(*ENDS):
    for node_ in sorted({node_of((place_, kind_, name_, e)) for e in ENDS[kind_]} if kind_ != "irj" else ()):
        MEMBERS.setdefault(region_root(node_), []).append(node_)


def region(port):
    """The region of a port. At a side of an insulated joint it is that of the track that the port meets, and so it is at an end of a
    switch with the default OS section that meets no insulated joint."""
    other = CONNECTED.get(port)
    if port[1] != "irj" and (node_of(port) not in DEFAULT_OS or other is None or other[1] == "irj"):
        return region_root(node_of(port))
    return ("open", port) if other is None or other[1] == "irj" else region_root(node_of(other))


for place_, _, name_, _ in things("irj"):
    for side_ in ENDS["irj"]:
        JOINTS.setdefault(region((place_, "irj", name_, side_)), []).append((place_, "irj", name_, side_))


for node_ in DEFAULT_OS:
    for end_ in ENDS[node_[1]]:
        if region(node_ + (end_,)) != region_root(node_):
            CUTS.setdefault(region(node_ + (end_,)), []).append(node_ + (end_,))


def joints_of(rg):
    return JOINTS.get(rg, [])


def cuts_of(rg):
    return CUTS.get(rg, [])


# ---------------------------------------------------------------- detection (File Form 3.13)

PLACED_AT = {}      # (place, track circuit) -> the things where it stands
CIRCUIT = {(p, n): r for p, _, n, r in things("track circuit")}
IN_BLOCKS = {}      # (place, track circuit) -> [(place, block)]
CIRCUITS_IN = {}    # region -> its current-sensing track circuits that the design states
BLOCKS = {}         # region -> [(place, block)], by the current-sensing track circuits that cover it. A default OS section is a block of its ID
COVERED = set()     # the regions where a track circuit stands, whatever its detector. The rest is dark


def read_detection():
    for place, _, name, r in things("track circuit"):
        if "on" in r:
            at, _, n = split(place, r["on"])
            if has(at, "section", n):
                PLACED_AT.setdefault((place, name), []).append((at, "section", n))
            else:
                finding("reference", place, {"track circuit": name}, f"its `on` names section {n}, which does not exist")
    for place, kind, name, r in things("switch", "derail", "irj"):
        for v in r.get("track circuits", []):
            tc = refers(place, v, "track circuit", kind, name, "track circuits")
            if tc:
                PLACED_AT.setdefault(tc, []).append((place, kind, name))
    for place, _, name, r in things("block"):
        if not r.get("track circuits"):
            finding("empty block", place, {"block": name}, "it lists no track circuit")
        for v in r.get("track circuits", []):
            tc = refers(place, v, "track circuit", "block", name, "track circuits")
            if tc:
                IN_BLOCKS.setdefault(tc, []).append((place, name))
    for tc, r in CIRCUIT.items():
        at, item = PLACED_AT.get(tc, []), {"track circuit": tc[1]}
        if not at and "on" not in r:
            finding("track circuit placement", tc[0], item, "it is placed nowhere: it states no `on`, and no switch, derail or "
                                                            "insulated joint lists it")
        # Switches and derails with no insulated joint between them can share one: each lists it (File Form 3.13).
        if len(at) > 1 and not (all(k in ("switch", "derail") for _, k, _ in at) and len({region_root(a) for a in at}) == 1):
            finding("track circuit placement", tc[0], item, "it is placed twice: at " + " and at ".join(f"{k} {n} of {p}" for p, k, n in at))
        for a in at:
            if a[1] != "irj":
                COVERED.add(region_root(a))
            elif r.get("detector") != "current-sensing":
                COVERED.update(region(a + (side,)) for side in ENDS["irj"])
        if r.get("detector") == "current-sensing" and at:
            if at[0][1] == "irj":
                took("What a current-sensing detector covers that stands at an insulated joint, between two stretches: nothing.")
            else:
                CIRCUITS_IN.setdefault(region_root(at[0]), []).append(tc)
    for rg, tcs in CIRCUITS_IN.items():
        for tc in tcs:
            if len(tcs) > 1:
                others = ", ".join(f"{n} of {p}" for p, n in tcs if (p, n) != tc)
                finding("track circuit overlap", tc[0], {"track circuit": tc[1]},
                        f"it is current-sensing, and so is {others}, between the same insulated joints")
            for b in IN_BLOCKS.get(tc, []):
                if b not in BLOCKS.setdefault(rg, []):
                    BLOCKS[rg].append(b)
    order = {(p, n): i for i, (p, _, n, _) in enumerate(things("block"))}
    for bs in BLOCKS.values():
        bs.sort(key=order.get)
    for node, tc in DEFAULT_OS.items():
        COVERED.add(region_root(node))
        BLOCKS[region_root(node)] = [tc]
    for tc, r in CIRCUIT.items():
        bs, at, item = IN_BLOCKS.get(tc, []), PLACED_AT.get(tc, []), {"track circuit": tc[1]}
        if not bs:
            finding("track circuit block", tc[0], item, "it is in no block")
        elif len(bs) > 1:
            between = len(bs) == 2 and r.get("detector") == "optical" and at and at[0][1] == "irj" and all(
                any(b in BLOCKS.get(region((at[0][0], "irj", at[0][2], side)), []) for side in ENDS["irj"]) for b in bs)
            if not between:
                finding("track circuit block", tc[0], item, f"it is in the blocks {' and '.join(n for _, n in bs)}, and is no optical "
                                                            f"detector at the insulated joint between them")


read_detection()


def block_of(rg, place):
    """The block of a region, for a reader at `place`. Two places may each state a block of one region."""
    bs = BLOCKS.get(rg, [])
    return next((b for b in bs if b[0] == place), bs[0] if bs else None)


def dark(port):
    """Whether the track at `port` is dark: no track circuit covers it (Data Model 3.4), whatever its detector. Track that
    has only an optical detector, also one at an insulated joint at its end, is not taken as dark: whether it is, is open
    (Roadmap 6, item 25)."""
    return region(port) not in COVERED


def ref(here, at, kind, name):
    return name if at == here else {"at": at, kind: name}


# ---------------------------------------------------------------- the masts

MASTS_AT = {}       # (place, joint) -> {mast: its record}
SIGNAL_OF = {}      # (place, mast) -> its signal


def read_masts():
    joints = {}
    for place, _, name, r in things("irj"):
        for v in r.get("masts", []):
            mast = refers(place, v, "mast", "irj", name, "masts")
            if mast:
                joints.setdefault(mast, []).append((place, name))
                if mast[0] == place:
                    MASTS_AT.setdefault((place, name), {})[mast[1]] = PLACES[place]["mast"][mast[1]]
    for place, _, name, r in things("mast"):
        at = joints.get((place, name), [])
        if len(at) != 1:
            finding("mast placement", place, {"mast": name}, "no joint lists it" if not at else
                    "two joints list it: " + " and ".join(f"{j} of {p}" for p, j in at))
        if r.get("kind") == "CONTROLLED" and "signal" not in r:
            finding("expected field", place, {"mast": name}, "states no `signal`")
        if "signal" in r:
            sig = refers(place, r["signal"], "signal", "mast", name, "signal")
            if sig:
                SIGNAL_OF[(place, name)] = sig[1]


read_masts()


def masts_at(place, jname):
    return MASTS_AT.get((place, jname), {})


def mast_joints(*kinds):
    """(place, joint, mast, its record, the side of the joint ahead of it) of each mast of these kinds."""
    for (place, jname), masts in MASTS_AT.items():
        for mname, m in masts.items():
            if m.get("kind") in kinds and "direction" in m:
                yield place, jname, mname, m, (place, "irj", jname, m["direction"])


# ---------------------------------------------------------------- derived: track circuits, automatic signals, between

def derive_track_circuits(out):
    """File Form 6.4: what each current-sensing track circuit that the design states covers. A default OS section covers its switch
    (3.8), and is not written."""
    for rg, tcs in CIRCUITS_IN.items():
        for place, name in tcs:
            covers = {n[:3] for n in MEMBERS[rg] if n[1] in ("section", "switch", "derail", "crossing")}
            out[place].setdefault("track circuit", {})[name] = {"covers": sorted(
                (({} if p == place else {"at": p}) | {k: n} for p, k, n in covers), key=show)}


def derive_automatic(out):
    for place, _, mname, m, ahead in mast_joints("PERMISSIVE", "ABSOLUTE"):
        rear = block_of(region(other_side(ahead)), place)
        r = {"protects": []}
        if rear:
            r["approach"] = ref(place, rear[0], "block", rear[1])
        port, seen = ahead, set()
        while port not in seen:
            seen.add(port)
            if port not in CONNECTED:
                break
            rg = region(port)
            b = block_of(rg, port[0])
            if b is None:
                finding("route detection", place, {"mast": mname}, "the track that it protects is in no block")
                break
            r["protects"].append(ref(place, b[0], "block", b[1]))
            exits = [j for j in joints_of(rg) if j != port]
            if len(exits) != 1 or cuts_of(rg):
                if len(exits) + len(cuts_of(rg)) > 1:
                    took("An automatic signal whose block has a switch in it, and so more than one way out. "
                         "Its `next` was left out.")
                break
            nxt = [n for n, mm in masts_at(exits[0][0], exits[0][2]).items() if mm.get("direction") == m["direction"]]
            if nxt:
                r["next"] = ({} if exits[0][0] == place else {"at": exits[0][0]}) | {"mast": nxt[0]}
                break
            port = other_side(exits[0])
        out[place].setdefault("automatic", {})[mname] = r


def derive_between(lines):
    seen = set()
    for place, _, mname, m, ahead in mast_joints("CONTROLLED"):
        port, blocks, far, on, passed = other_side(ahead), [], None, set(), set()
        while port not in passed:
            passed.add(port)
            rg = region(port)
            b = block_of(rg, port[0])
            exits = [j for j in joints_of(rg) if j != port]
            if b is None or len(exits) != 1 or cuts_of(rg) or any(n[1] in ("switch", "derail", "edge") for n in MEMBERS[rg]):
                break
            blocks.append(b)
            on.update(ln.name for n in MEMBERS[rg] for ln in lines_of(n))
            ms = {n: mm for n, mm in masts_at(exits[0][0], exits[0][2]).items() if mm.get("kind") == "CONTROLLED"}
            if ms:
                # the home signal that faces the stretch governs the way this walk goes
                facing = [n for n, mm in ms.items() if exits[0][3] != mm.get("direction")]
                if not facing:
                    took("A stretch that ends at a joint whose controlled mast faces away from it. "
                         "No stretch was written.")
                    break
                far = (exits[0][0], facing[0])
                break
            port = other_side(exits[0])
        if far is None or not blocks or not on:
            continue
        key = frozenset(blocks)
        if key in seen:
            continue
        seen.add(key)
        ends, lname = [(place, mname), far], sorted(on)[0]

        def rank(e):         # along the line
            at = position_of(LINES[lname], e[0], "mast", e[1])
            return at if at is not None else float("inf")
        if rank(ends[0]) > rank(ends[1]) or (rank(ends[0]) == rank(ends[1]) and m["direction"] == "right"):
            ends, blocks = ends[::-1], blocks[::-1]
        between = lines.setdefault(lname, {}).setdefault("between", {})
        if blocks[0][1] in between:
            took(f"Two stretches of one line whose first blocks have one ID (`{blocks[0][1]}` of "
                 f"{between[blocks[0][1]]['blocks'][0]['at']} and of {blocks[0][0]}): `between` is by that ID alone, and the last one "
                 f"was written.")
        between[blocks[0][1]] = {"ends": [{"at": p, "mast": n} for p, n in ends],
                                 "blocks": [{"at": p, "block": n} for p, n in blocks]}


# ---------------------------------------------------------------- levels 0 and 1: the lines and their bands

SPEED_LISTS = ("passenger speed", "freight speed")
# What a band of each list begins and ends at (File Form 3.4).
LIMITS = {"mains": ("switch", "edge", "location"), **{s: ("switch", "edge", "location", "mast", "sign") for s in SPEED_LISTS},
          "method": ("station", "location", "switch", "derail", "crossing", "irj", "mast", "edge")}
SPANS = {}          # band -> (from, to), positions along its line
TRAFFIC = {}        # (place, section) -> the currents of traffic of the main tracks whose IDs it carries: none, one, or more where it is not determined


def point_text(p):
    if "station" in p:
        return f"station {p['station']}"
    if "location" in p:
        return f"location {p['location']}"
    kind = kind_in(p)
    return f"{kind} {p[kind]} of {p['at']}"


def other_line(ln, p, kind):
    """The name of the line that the thing of a point is of, where that is not `ln`: by its tags, or by its location."""
    node = (p["at"], kind, p[kind])
    of = [x.name for x in lines_of(node)] if kind in TRACK else []
    if of and ln.name not in of:
        return of[0]
    on = location_of(*node)
    return on[0] if on and on[0] != ln.name else None


def point_position(ln, p, item, what):
    """The position of a point along its line, or None with a finding. A point is a thing or a location of its own line."""
    kind = kind_in(p)
    if kind in ("station", "location"):
        if p[kind] not in (ln.stations if kind == "station" else ln.index):
            finding("reference", None, item, f"{what} names {kind} {p[kind]}, which line {ln.name} does not have")
            return None
        at = ln.index.get(p[kind])
    elif not has(p["at"], kind, p[kind]):
        finding("reference", None, item, f"{what} names {kind} {p[kind]} of {p['at']}, which does not exist")
        return None
    elif other := other_line(ln, p, kind):
        finding("reference", None, item, f"{what} names {point_text(p)}, which is on line {other}, and not on line {ln.name}")
        return None
    else:
        at = position_of(ln, p["at"], kind, p[kind])
    if at is None:
        finding("point", None, item, f"{what} is {point_text(p)}, which is at no location of line {ln.name}, "
                                     f"so its order along the line is unknown")
    return at


def check_station_names(ln):
    labels = {loc["id"]: loc.get("name", loc["id"]) for loc in ln.rec.get("locations", []) if loc["id"] in ln.stations}
    for sid, label in labels.items():
        same = [i for i, other in labels.items() if other == label and i != sid]
        if same:
            finding("station name", None, {"line": ln.name, "station": sid}, f"station {' and '.join(same)} has its name, {label}")


def check_locations(ln):
    seen = set()
    for loc in ln.locations:
        if loc in seen:
            finding("unique ID", None, {"line": ln.name, "location": loc}, f"two locations of line {ln.name} have the ID {loc}")
        seen.add(loc)
    crossed = []        # the locations that begin a new count
    equations = {}
    for e in ln.rec.get("equations", []):
        after = split(None, e["after"], "station")[2]
        if after not in ln.stations or after not in ln.index:
            finding("reference", None, ln.item, f"the equation after {after} is after no station of the line")
        else:
            equations[ln.locations.index(after)] = e
    equation, prev = None, None
    for i, loc in enumerate(ln.rec.get("locations", [])):
        d = loc.get("distance")
        item = {"line": ln.name, "location": loc["id"]}
        if d is not None:
            if equation:
                left, right = equation["left"], equation["right"]
                on_left = d <= left and (prev is None or d >= prev[1])
                if not on_left and d < right:
                    finding("equation", None, item, f"its distance {d} falls on neither side of the equation after "
                                                    f"{split(None, equation['after'], 'station')[2]}, {left} = {right}")
                elif not on_left:
                    crossed.append(loc["id"])
                    equation, prev = None, None
            if prev and d < prev[1]:
                finding("distance order", None, item, f"its distance {d} is less than {prev[1]}, that of {prev[0]} before it")
            if not equation or d <= equation["left"]:
                prev = (loc["id"], d)
        if i in equations:
            equation = equations[i]
    for sid, s in ln.stations.items():
        if sid not in ln.index:
            finding("station location", None, {"line": ln.name, "station": sid}, f"line {ln.name} has no location {sid}")
        for pid, p in s.get("platforms", {}).items():
            item = {"platform": pid}
            sections = p.get("sections", [])
            if "sections" in p and len(sections) not in (1, 2):
                finding("platform sections", None, item, f"it serves {len(sections)} sections")
            if len(sections) == 1 and "side" not in p:
                finding("expected field", None, item, "serves one section, and states no `side`")
            for v in sections:
                if not has(v["at"], "section", v["section"]):
                    finding("reference", None, item, f"its `sections` name section {v['section']} of {v['at']}, which does not exist")
            check_location_ref(p.get("location"), ln.name, None, item)


def check_location_ref(loc, lname, place, item):
    """A reference to a location (File Form 4.4) names one that exists."""
    if loc is None:
        return
    line, name = (lname, loc) if isinstance(loc, str) else (loc["line"], loc["location"])
    if line is not None and (line not in LINES or name not in LINES[line].index):
        finding("reference", place, item, f"its `location` names {name} of line {line}, which does not exist")


def speed_track_of(t):
    """What an entry of `tracks` is for: the ID of a main track, or (place, ID) of a section."""
    v = t["track"]
    return v if isinstance(v, str) else v["main track"] if "main track" in v else (v["at"], v["section"])


def tracks_of(ln, band):
    """The tracks that a speed band lists, or None where it holds for every main track of its stretch."""
    if "tracks" not in band:
        return None
    return {speed_track_of(t) for t in band["tracks"]}


def share(ta, tb):
    """The tracks that two bands of one list both hold for: None for every main track, or a set."""
    def on_main_track(ts):
        return {t for t in ts if isinstance(t, str) or (has(t[0], "section", t[1]) and is_main((t[0], "section", t[1])))}
    if ta is None and tb is None:
        return None
    return on_main_track(tb) if ta is None else on_main_track(ta) if tb is None else ta & tb


def track_text(t):
    return f"main track {t}" if isinstance(t, str) else f"section {t[1]} of {t[0]}"


def check_bands(ln):
    mains = {t["id"] for b in ln.rec.get("mains", {}).values() for t in b.get("main tracks", []) if "id" in t}
    for listname in LISTS:
        bands = ln.rec.get(listname, {})
        for bid, band in bands.items():
            item, pos, wrong = {"band": bid}, [], []
            for end in ("from", "to"):
                p = band[end]
                if kind_in(p) not in LIMITS[listname]:
                    wrong.append(f"`{end}` {point_text(p)}")
                pos.append(point_position(ln, p, item, f"its `{end}`"))
            if wrong:
                finding("band limit", None, item, f"{' and '.join(wrong)}: a band of `{listname}` begins and ends at "
                        + ("a switch, an edge or a location" if listname == "mains" else
                           "a switch, an edge, a location, a mast or a sign"))
            if None not in pos:
                SPANS[bid] = tuple(pos)
                if pos[0] > pos[1]:
                    finding("band backward", None, item, f"its `from`, {point_text(band['from'])}, lies past its `to`, {point_text(band['to'])}")
            if listname == "method":
                check_dtc(ln, band, item)
                if bid in SPANS and "is" in band:
                    ln.methods.append((SPANS[bid], band["is"]))
            for t in map(speed_track_of, band.get("tracks", [])):
                if isinstance(t, str) and t not in mains:
                    finding("reference", None, item, f"its `tracks` name main track {t}, which no `mains` band of line {ln.name} has")
                elif not isinstance(t, str) and not has(t[0], "section", t[1]):
                    finding("reference", None, item, f"its `tracks` name section {t[1]} of {t[0]}, which does not exist")
        placed = [(b, r) for b, r in bands.items() if b in SPANS]
        for i, (x, rx) in enumerate(placed):
            for y, ry in placed[i + 1:]:
                px, py = SPANS[x], SPANS[y]
                if not (px[0] < py[1] and py[0] < px[1]):
                    continue                # bands that meet at a point share no stretch
                both = share(tracks_of(ln, rx), tracks_of(ln, ry))
                if both is not None and not both:
                    continue
                on = "every main track" if both is None else " and ".join(sorted(map(track_text, both)))
                for one, other in ((x, y), (y, x)):
                    finding("band overlap", None, {"band": one}, f"it shares a stretch with band {other} of `{listname}` on {on}")
    check_mains(ln)


def check_dtc(ln, band, item):
    if band.get("is") == "DTC" and "DTC blocks" not in band:
        finding("expected field", None, item, "is DTC, and lists no `DTC blocks`")
    blocks, ends = band.get("DTC blocks", []), []
    for blk in blocks:
        what = f"DTC block {blk.get('name', '?')}"
        if "name" not in blk:
            finding("expected field", None, item, "a DTC block of it states no `name`")
        for end in ("from", "to"):
            if end in blk and "station" in blk[end]:
                finding("DTC block", None, item, f"{what}: its `{end}` is station {blk[end]['station']}")
        ends.append([point_position(ln, blk[e], item, f"the `{e}` of {what}") if e in blk else None for e in ("from", "to")])
    span = SPANS.get(item["band"])
    if span is None or any(e in blk and at is None for blk, pos in zip(blocks, ends) for e, at in zip(("from", "to"), pos)):
        return
    starts = sorted(lo for lo, _ in ends)
    spans = [(blk.get("name", "?"), lo, hi if hi is not None else next((x for x in starts if x > lo), max(lo, span[1])))
             for blk, (lo, hi) in zip(blocks, ends)]
    for i, (name, lo, hi) in enumerate(spans):
        if lo > hi:
            finding("DTC block", None, item, f"DTC block {name}: its `from` lies past its `to`")
        elif lo < span[0] or hi > span[1]:
            finding("DTC block", None, item, f"DTC block {name} reaches outside the band")
        for other, lo2, hi2 in spans[i + 1:]:
            if lo < hi2 and lo2 < hi:
                finding("DTC block", None, item, f"DTC blocks {name} and {other} share a stretch")


def meets_main(ln, port):
    q = CONNECTED.get(port)
    while q is not None and q[1] in ("irj", "joint"):
        q = CONNECTED.get(q[:3] + (("right" if q[3] == "left" else "left"),))
    return q is not None and is_main(q) and ln in lines_of(q)


def main_track_ids(band):
    return [t["id"] for t in band.get("main tracks", [])]


def way_text(way):
    return f"the current of traffic {way}" if way else "no current of traffic"


def check_mains(ln):
    """The bands that list one main track state one current of traffic for it, or none (File Form 3.4)."""
    stated = {}         # the ID of a main track -> each band that lists it, and what it states of the current of traffic
    for bid, band in sorted(ln.rec.get("mains", {}).items()):
        for track in band.get("main tracks", []):
            stated.setdefault(track["id"], {}).setdefault(bid, track.get("current of traffic"))
    for t, ways in sorted(stated.items()):
        for bid, way in ways.items():
            for other, theirs in ways.items():
                if theirs != way:
                    finding("current of traffic", None, {"band": bid}, f"its main track {t} states {way_text(way)}, and band {other} "
                            f"states {way_text(theirs)} for the same track")


def check_main_track_sections():
    """The main track of each section, by the ID that it carries as a tag, and its current of traffic (File Form 3.4)."""
    currents = {}       # the ID of a main track -> what the bands that list it state of its current of traffic, None among them
    for ln in LINES.values():
        for band in ln.rec.get("mains", {}).values():
            for t in band.get("main tracks", []):
                currents.setdefault(t["id"], set()).add(t.get("current of traffic"))
    for place, _, name, r in things("section"):
        of = [t for t in dict.fromkeys(r.get("tags", [])) if t in currents]
        if len(of) > 1:
            finding("main track section", place, {"section": name}, f"it carries the IDs of {len(of)} main tracks: {' and '.join(of)}")
        ways = set().union(*map(currents.get, of))
        differ = any(len(currents[t]) > 1 for t in of)      # two bands disagree: the current is not determined
        TRAFFIC[(place, name)] = ways if differ else ways - {None}


def current_beyond(side):
    """The current of traffic where a route ends: that of the section at the far side of its last joint, by the ID
    that the section itself carries. None where the section has none. None as well where it is not determined."""
    q = CONNECTED.get(side)
    if q is None or not any(TRAFFIC.values()):
        return None
    if q[1] != "section":
        took("The current of traffic of a route that ends where no section meets the joint: a switch, a derail, a crossing or "
             "an edge is there. The route was written with no `against`.")
        return None
    ways = TRAFFIC[(q[0], q[2])]
    if len(ways) > 1:
        took("The current of traffic of a section that carries the IDs of main tracks with opposite currents, or an ID for which two "
             "bands state different ones. A route onto it was "
             "written with no `against`.")
        return None
    return next(iter(ways), None)


def check_assignments(ln):
    known, taken = DESIGN.get("offices", {}), {}
    for one in ln.rec.get("office", []):
        who = split(None, one["is"], "office")[2]
        if who not in known:
            finding("reference", None, ln.item, f"an assignment names office {who}, which does not exist")
        ends = [split(None, one[e], "station")[2] for e in ("from", "to")]
        missing = [s for s in ends if s not in ln.stations]
        for s in missing:
            finding("reference", None, ln.item, f"an assignment of `office` names station {s}, which the line does not have")
        if missing or any(s not in ln.index for s in ends):
            continue
        lo, hi = (ln.index[s] for s in ends)
        if lo > hi:
            finding("assignment", None, ln.item, f"the assignment of `office` from {ends[0]} to {ends[1]} runs backward")
        for s in ln.stations:
            if lo <= ln.index.get(s, -1) <= hi:
                if s in taken:
                    finding("assignment", None, ln.item, f"station {s} is in two assignments of `office`")
                taken[s] = who
    if len(known) > 1 and "office" not in SUBDIVISIONS[ln.sub]:
        for place in PLACES:
            at = place_location_of(place)
            if (at and at[0] == ln.name and at[1] in ln.stations and at[1] not in taken and has_interlocking(place)
                    and PLACES[place].get("operator") != "TOWER"):
                finding("station office", None, {"line": ln.name, "station": at[1]}, f"its interlocking {place} has no office: "
                        f"no assignment gives it one, and subdivision {ln.sub} states none")


def span_of(ln, place, kind, name):
    """The positions between which a thing of track lies: that of the thing, or those of what stands at the ends of a
    section. None where none is known."""
    if kind != "section":
        at = position_of(ln, place, kind, name)
        return None if at is None else (at, at)
    found = []
    for end in ENDS["section"]:
        q = CONNECTED.get((place, kind, name, end))
        if q and q[1] != "section":
            found.append(position_of(ln, q[0], q[1], q[2]))
    found = [f for f in found if f is not None]
    return (min(found), max(found)) if found else None


def methods_at(ln, at):
    """The methods of operation that can hold at a position: those of the bands that reach it, and the
    subdivision's where no band covers the line on one side of it. None where its position decides it and is
    not known."""
    if at is None:
        every = {method for _, method in ln.methods} | {ln.method}
        return every if len({m == "CTC" for m in every}) == 1 else None
    here = [(lo, hi, method) for (lo, hi), method in ln.methods if lo <= at <= hi]
    before = at > 0 and not any(lo < at for lo, _, _ in here)
    after = at < ln.end and not any(hi > at for _, hi, _ in here)
    return {m for *_, m in here} | ({ln.method} if before or after or not here else set())


def check_methods(ln):
    """Main track with no method of operation: no band of the line covers it, and the subdivision states none."""
    if ln.method is not None:
        return
    none = f"no `method` band of line {ln.name} covers it, and subdivision {ln.sub} states no method"
    main = [(p, k, n) for p, k, n, _ in things("section", "switch") if is_main((p, k, n)) and ln in lines_of((p, k, n))]
    if main and not ln.methods:
        finding("method of operation", None, ln.item, "its main track has no method of operation: the line has no `method` band, "
                                                      f"and subdivision {ln.sub} states no method")
        return
    for place, kind, name in main:
        span = span_of(ln, place, kind, name)
        if span is None:
            continue
        lo, hi = span
        covered = False
        for begin, end in sorted(s for s, _ in ln.methods):
            if begin <= lo <= end:
                covered, lo = covered or end >= hi, end
        if not covered:
            finding("method of operation", place, {kind: name}, f"it is main track with no method of operation: {none}")


def check_crew_switches():
    for place, _, name, _ in things("switch"):
        node = (place, "switch", name)
        if authorization(*node) != "CREW":
            continue
        for ln in lines_of(node):
            if not is_main(node):
                continue
            ends = [e for e in ENDS["switch"] if meets_main(ln, node + (e,))]
            if len(ends) >= 2 and "CTC" in (methods_at(ln, position_of(ln, *node)) or ()):
                finding("crew switch on CTC main track", place, {"switch": name},
                        f"it is CREW, and its {', '.join(ends[:-1])} and {ends[-1]} ends are on main track under CTC")


NO_ROUTE = set()    # the switches and derails that no route goes over: with no OS section, or with no authorization stated


def check_os_sections():
    """Object:SWITCH: an OS section covers a switch or a derail that the dispatcher works or releases. A switch lacks it where it
    states that it has none, and either lacks it where no track circuit covers it."""
    for place, kind, name, r in things("switch", "derail"):
        node = (place, kind, name)
        if authorization(*node) is None:
            NO_ROUTE.add(node)
        if authorization(*node) not in WORKED or (region_root(node) in COVERED and (kind == "derail" or r.get("track circuits", True))):
            continue
        NO_ROUTE.add(node)
        finding("OS section", place, {kind: name},
                ("no track circuit covers it" if kind == "derail" or r["track circuits"] else "it states no track circuit")
                + f": a {kind} that the dispatcher works or releases has OS detection")


def check_lines():
    seen = {}
    for ln in LINES.values():
        for kind, ids in (("band", [b for listname in LISTS for b in ln.rec.get(listname, {})]),
                          ("annotation", ln.rec.get("annotations", {})),
                          ("platform", [p for s in ln.stations.values() for p in s.get("platforms", {})])):
            for i in ids:
                if (kind, i) in seen:
                    finding("unique ID", None, {kind: i}, f"two {kind}s have the ID {i}")
                seen[(kind, i)] = ln
        for bid, band in ln.rec.get("mains", {}).items():
            ids = main_track_ids(band)
            for i in dict.fromkeys(ids):        # one ID in two bands of a line is one main track (File Form 3.4)
                item = {"line": ln.name, "main track": i}
                if ids.count(i) > 1:
                    finding("unique ID", None, item, f"band {bid} lists two main tracks with the ID {i}")
                if seen.setdefault(("main track", i), ln) is not ln:
                    finding("unique ID", None, item, f"main tracks of two lines have the ID {i}")
        check_locations(ln)
        check_station_names(ln)
        check_bands(ln)
        check_assignments(ln)
        check_methods(ln)
        for nid, note in ln.rec.get("annotations", {}).items():
            item = {"annotation": nid}
            if not any(f in note for f in ("at", "from")):
                finding("expected field", None, item, "states neither `at` nor `from` and `to`")
            for f in ("at", "from", "to"):
                if f in note:
                    point_position(ln, note[f], item, f"its `{f}`")
    check_crew_switches()
    check_os_sections()
    check_main_track_sections()


# ---------------------------------------------------------------- the things of a place

def check_things():
    """The tags, the locations and the layers of the things of each place (File Form 3.0, 4.4)."""
    layers = LAYOUT_REC.get("layer table", {})
    for place, rec in PLACES.items():
        check_location_ref(rec.get("location"), None, None, {"place": place})
    for place, kind, name, r in things(*AT_PLACE):
        item, tags = {kind: name}, r.get("tags", [])
        if kind in TRACK:
            of = [t for t in dict.fromkeys(tags) if t in LINES]
            if not of:
                finding("line tag", place, item, "it carries no line's tag")
            elif len(of) > 1 and kind in ("section", "switch"):
                finding("line tag", place, item, f"it carries the tags of {len(of)} lines: {' and '.join(of)}")
        elif "main track" in tags and kind not in ("joint", "irj"):
            finding("factory tag", place, item, f"it carries the factory tag `main track`, and {a(kind)} is no track")
        if "layer" in r and r["layer"] not in layers:
            finding("reference", place, item, f"its `layer` names {r['layer']}, which the layout does not have")
        if kind in LOCATED:
            loc = r.get("location")
            if location_of(place, kind, name) is None:
                finding("location", place, item, "it refers to no location, and neither does its place")
            else:
                check_location_ref(loc, (place_location_of(place) or (None,))[0], place, item)
    names = LAYOUT_REC.get("preferences", {}).get("switch names")
    for place, rec in PLACES.items():                   # File Form 3.8: the distance that a switch is named by
        for kind in ("switch", "derail"):
            for name, r in rec.get(kind, {}).items():
                d = r.get("switch.distance")
                if d is None:
                    continue
                if "follows" in r:
                    finding("switch distance", place, {kind: name}, f"it follows {r['follows']}, and states a distance of its own")
                    continue
                n = round(d * 10)
                if names and n % 2 != (0 if names == "milepost, even" else 1):
                    finding("switch number", place, {kind: name},
                            f"its distance {d:g} gives {n}, and the layout's switches are {'even' if names == 'milepost, even' else 'odd'}")
    for place, _, name, r in things("edge"):
        sub = r.get("leads to")
        if sub is not None and sub not in SUBDIVISIONS:
            finding("edge", place, {"edge": name}, f"it names the subdivision {show(sub)}, which the layout does not define")
    for place, _, name, r in things("maintainer call"):
        if "house" in r:
            refers(place, r["house"], "house", "maintainer call", name, "house")
    for place, rec in PLACES.items():
        for used in ("field", "office"):
            for name, r in rec.get(used, {}).get("lamp", {}).items():
                if "shows" in r:
                    at, kind, n = split(place, r["shows"])
                    if not (n in rec[used].get("lever", {}) if kind == "lever" else has(at, kind, n)):
                        finding("reference", place, {"lamp": name, "in": used}, f"its `shows` names {kind} {n}, which does not exist")


def exists(r):
    """Whether the thing of a reference that writes its kind exists; True for a kind that is not looked up."""
    kind = kind_in(r)
    tables = {"subdivision": SUBDIVISIONS, "line": LINES, "group": LAYOUT_REC.get("groups", {}), "place": PLACES,
              "office": DESIGN.get("offices", {}), "field unit": DESIGN.get("field units", {}),
              "processor": DESIGN.get("processors", {})}
    if kind in tables:
        return r[kind] in tables[kind]
    return has(r["at"], kind, r[kind]) if kind in AT_PLACE else True


def check_layout():
    layers = LAYOUT_REC.get("layer table", {})
    for gid, g in LAYOUT_REC.get("groups", {}).items():
        for m in g.get("members", []):
            if not exists(m):
                finding("reference", None, {"group": gid}, f"its `members` name {show(m)}, which does not exist")
    for rid, r in LAYOUT_REC.get("recipes", {}).items():
        for m in r.get("expands", []):
            if not exists(m):
                finding("reference", None, {"recipe": rid}, f"its `expands` name {show(m)}, which does not exist")
        for field in ("shows", "hides"):
            for key, table in (("layers", layers), ("groups", LAYOUT_REC.get("groups", {})), ("places", PLACES)):
                for x in r.get(field, {}).get(key, []):
                    if x not in table:
                        finding("reference", None, {"recipe": rid}, f"its `{field}` name {x} in `{key}`, which does not exist")
    for sname, sub in SUBDIVISIONS.items():
        if "office" in sub and split(None, sub["office"], "office")[2] not in DESIGN.get("offices", {}):
            finding("reference", None, {"subdivision": sname}, f"its `office` names {show(sub['office'])}, which does not exist")


# ---------------------------------------------------------------- the railroad, its rulebook, its masts (3.24, 3.25)

class Practice:
    """The rulebook and the family of mast that hold in the layout, or in one of its subdivisions."""

    def __init__(self, rec, item):
        self.item = item
        railroads, rulebooks = DESIGN.get("railroads", {}), DESIGN.get("rulebooks", {})
        rail = rec.get("railroad")
        rail = None if rail is None else split(None, rail, "railroad")[2]
        year = re.search(r"\d{4}", rec.get("era", ""))
        year = int(year[0]) if year else None
        self.rulebook = rec.get("rulebook")
        self.rulebook = None if self.rulebook is None else split(None, self.rulebook, "rulebook")[2]
        self.family = rec.get("mast family")
        entries = []
        if rail is not None and rail not in railroads:
            finding("reference", None, item, f"its `railroad` names {rail}, which does not exist")
        elif rail is not None and year is not None:
            entries = [e for e in railroads[rail].get("entries", []) if e["from"] <= year]
            if not entries and railroads[rail].get("entries"):
                finding("era", None, item, f"its era {year} is earlier than the first entry of railroad {rail}")
        if entries and self.rulebook is None and "rulebook" in entries[-1]:
            self.rulebook = split(None, entries[-1]["rulebook"], "rulebook")[2]
        families = {e["mast family"] for e in entries if "mast family" in e}
        if self.family is not None and families and self.family not in families:
            finding("mast family", None, item, f"its `mast family` is {self.family}, which railroad {rail} has not had by {year}")
        if self.family is None and len(families) > 1 and any(r.get("mast") for r in DESIGN.get("places", {}).values()):
            finding("mast family", None, item, f"railroad {rail} has had {' and '.join(sorted(families))} by {year}, and none is stated")
        if self.family is None and len(families) == 1:
            self.family = next(iter(families))
        if self.rulebook is not None and self.rulebook not in rulebooks:
            finding("reference", None, item, f"its rulebook is {self.rulebook}, which does not exist")
            self.rulebook = None
        elif self.rulebook is not None and year is not None and rulebooks[self.rulebook]["from"] > year:
            finding("era", None, item, f"its era {year} is earlier than rulebook {self.rulebook}, of {rulebooks[self.rulebook]['from']}")
        self.table = None if self.rulebook is None else rulebooks[self.rulebook].get("masts", {})


def check_practice():
    for rid, r in DESIGN.get("railroads", {}).items():
        for e in r.get("entries", []):
            for f in ("rulebook", "mast family"):
                if f not in e:
                    finding("expected field", None, {"railroad": rid}, f"its entry from {e['from']} states no `{f}`")
    layout = Practice(LAYOUT_REC, {"layout": LAYOUT_REC.get("name", "")})
    own = {}
    for sname, sub in SUBDIVISIONS.items():
        if any(f in sub for f in ("railroad", "era", "rulebook", "mast family")):
            own[sname] = Practice({**LAYOUT_REC, **sub}, {"subdivision": sname})
    for place, _, name, m in things("mast"):
        ln = line_of_place(place)
        practice = own.get(ln.sub, layout) if ln else layout
        family = m.get("mast family", practice.family)
        n = m.get("heads")
        form = m.get("form", None if n is None else "1 head" if n == 1 else f"{n} heads")
        if practice.table is not None and family and form and form not in practice.table.get(family, {}):
            finding("mast aspects", place, {"mast": name}, f"rulebook {practice.rulebook} has no entry for {family}, {form}")


# ---------------------------------------------------------------- derived: the routes (Object:ROUTE)

def signals_into(rg):
    """The signals with a mast whose insulated joint leads into this track: the mast stands at a joint of it and
    faces it."""
    return sorted({SIGNAL_OF[(j[0], n)] for j in joints_of(rg) for n, mm in masts_at(j[0], j[2]).items()
                   if (j[0], n) in SIGNAL_OF and mm.get("direction") == j[3]})


def derive_routes(out):
    for place, _, mname, m, ahead in mast_joints("CONTROLLED"):
        item = {"mast": mname}
        rear = block_of(region(other_side(ahead)), place)
        routes = []

        def leaves_against(beyond):
            """The block of the track that a route leaves onto against its current of traffic, in a list; else none.
            Such a way is a route (the owner): the dispatcher has more to do before he authorizes it."""
            if (current_beyond(beyond) or beyond[3]) == beyond[3]:
                return []
            b = block_of(region(beyond), place)
            return [b[1]] if b else []

        def leaves_signaled_track(port, switches, blocks):
            """The route that ends where dark track begins, at `port`. None where a switch there is one of NO_ROUTE."""
            if not NO_ROUTE.intersection(MEMBERS.get(region(port), ())):
                routes.append((switches, blocks, [], True))

        def onto(rg, at, blocks):
            """The blocks of the route once it is on region `rg`, for a reader at `at`."""
            b = block_of(rg, at)
            if b is None:
                finding("route detection", place, item, "a route of it runs over track that is in no block")
            elif not blocks or blocks[-1][0] != b:
                sigs, last = signals_into(rg), blocks[-1][1] if blocks else SIGNAL_OF.get((place, mname))
                if not blocks or last in sigs:
                    sig = last                  # the mast's own signal, or the section runs on
                elif not sigs:
                    took("The section of a block of a route that no mast leads into: the section before it.")
                    sig = last
                else:
                    if len(sigs) > 1:
                        took("The section of a block of a route that masts of several signals lead into: "
                             "the first signal by ID.")
                    sig = sigs[0]
                return blocks + [(b, sig)]
            return blocks

        def walk(port, switches, blocks, seen):
            """`port` is where the route stands, having just come onto the track that it meets."""
            if port not in CONNECTED:
                return                  # the joint has nothing there, which is a finding on the joint
            if dark(port):              # the end of signaled track: what lies beyond is not followed
                leaves_signaled_track(port, switches, blocks)
                return
            blocks = onto(region(port), port[0], blocks)
            q = onward(port)
            if q is None or q in seen:
                return
            seen = seen | {q}
            if q[1] == "edge":
                if "leads to" in DESIGN["places"][q[0]]["edge"][q[2]]:      # none or a subdivision: signaled track ends there
                    routes.append((switches, blocks, [], True))
                else:
                    finding("route end", place, item, f"a way from it ends at edge {q[2]}, which does not say where it leads, "
                                                      "and at no signal; no route")
            elif q[1] == "irj":
                if masts_at(q[0], q[2]):        # the next signal, or the limit of the interlocking
                    beyond = other_side(q)
                    ahead_of_it = any(mm.get("direction") == beyond[3] for mm in masts_at(q[0], q[2]).values())
                    if not ahead_of_it and beyond in CONNECTED and dark(beyond):
                        leaves_signaled_track(beyond, switches, blocks)
                    else:
                        routes.append((switches, blocks, leaves_against(beyond), False))
                elif other_side(q) not in CONNECTED:
                    finding("route end", place, item, f"a way from it leaves the file at irj {q[2]} and at no signal; no route")
                else:
                    walk(other_side(q), switches, blocks, seen)
            elif q[:3] not in NO_ROUTE:            # the finding at the switch is the report
                lead = leader(*q[:3])
                if q[:3] in DEFAULT_OS:
                    blocks = onto(region_root(q[:3]), q[0], blocks)
                if q[3] == "common":
                    ways = [("normal", "NORMAL"), ("reverse", "REVERSE")] if q[1] == "switch" else [("reverse", "REVERSE")]
                else:
                    ways = [("common", q[3].upper())]
                if q[1] == "derail" and lead == q[2]:
                    took("The position of a derail that follows no switch, for a route over it. REVERSE was "
                         "written, since a derail's two ends are `common` and `reverse`.")
                for end, position in ways:
                    if switches.get(lead, position) != position:
                        continue                # a gang cannot be at both positions
                    walk(q[:3] + (end,), {**switches, lead: position}, blocks, seen)

        walk(ahead, {}, [], {ahead})
        written = []
        for switches, blocks, against, leaves_signaled in routes:
            sections = []
            for b, sig in blocks:
                if not sections or sections[-1].get("signal") != sig:
                    sections.append(({"signal": sig} if sig else {}) | {"switches": {}, "blocks": []})
                sections[-1]["blocks"].append(ref(place, b[0], "block", b[1]))
            if not sections:            # the mast stands at the end of signaled track
                sig = SIGNAL_OF.get((place, mname))
                sections.append(({"signal": sig} if sig else {}) | {"switches": {}, "blocks": []})
            took("Which signal of a route a switch is written under: the first of the route's signals whose "
                 "blocks cover that switch or one of its gang.")
            for lead, position in switches.items():
                home = next((s for s in sections for bb in s["blocks"]
                             if covers_gang(place, bb, lead)), sections[0] if sections else None)
                if home is not None:
                    home["switches"][lead] = position
            r = {"sections": sections}
            if leaves_signaled:
                r["tail"] = "end of signaled track"
            if against:
                took("A route that leaves onto a track against its current of traffic. The route was written "
                     "with `against`, the block of that track; the file form has no such field.")
                r["against"] = against[0]
            if rear:
                r["approach"] = ref(place, rear[0], "block", rear[1])
            written.append(r)
        if written:
            out[place].setdefault("route", {})[mname] = written


def covers_gang(place, bref, lead):
    at, bname = (place, bref) if isinstance(bref, str) else (bref["at"], bref["block"])
    return any(n[1] in ("switch", "derail") and n[0] == at and leader(*n[:3]) == lead
               for rg, bs in BLOCKS.items() if (at, bname) in bs for n in MEMBERS[rg])


# ---------------------------------------------------------------- levels 3 and 4

def derive_bindings():
    offices = list(DESIGN.get("offices", {}))
    runs = {}
    for pname, p in DESIGN.get("processors", {}).items():
        for r in p.get("runs", []):
            kind = kind_in(r)
            if r[kind] not in DESIGN.get(f"{kind}s", {}):
                finding("reference", None, {"processor": pname}, f"its `runs` name {kind} {r[kind]}, which does not exist")
            runs.setdefault((kind, r[kind]), []).append(pname)
        for tname, t in p.get("transports", {}).items():
            for enc in t.get("encodings", {}):
                if enc not in ENCODINGS[t["kind"]]:
                    finding("encoding", None, {"processor": pname}, f"encoding {enc} is on transport {tname}, of the kind {t['kind']}")
            for f, kind in (("broker", "MQTT"), ("port", "CMRI"), ("baud", "CMRI"), ("nodes", "CMRI")):
                if t["kind"] == kind and f not in t:
                    finding("expected field", None, {"processor": pname}, f"its transport {tname} states no `{f}`")
            if t["kind"] == "MQTT":
                for enc, e in t.get("encodings", {}).items():
                    if "topic" not in e:
                        finding("expected field", None, {"processor": pname}, f"encoding {enc} of its transport {tname} states no `topic`")
    out = {}
    took("The office of a field unit, for its code line: the only office of the file. Assignments were not read.")
    for kind in ("office", "field unit"):
        for name in DESIGN.get(f"{kind}s", {}):
            on = runs.get((kind, name), [])
            if len(on) != 1 and DESIGN.get("processors"):
                finding("processor", None, {kind: name}, "it runs on no processor" if not on else
                        f"it runs on {len(on)} processors: {' and '.join(on)}")
    for fu in DESIGN.get("field units", {}):
        if ("field unit", fu) not in runs:
            continue
        for o in offices[:1]:
            for op in runs.get(("office", o), [])[:1]:
                for tname, t in DESIGN["processors"][op].get("transports", {}).items():
                    for enc in t.get("encodings", {}):
                        out[fu] = {"code lines": {o: {"processor": op, "transport": tname, "encoding": enc}}}
    return out


def has_interlocking(place):
    return any(m.get("kind") == "CONTROLLED" for m in PLACES[place].get("mast", {}).values())


def check_limits():
    """Object:INTERLOCKING: from each controlled mast, by every path, to a joint with a controlled or an absolute mast."""
    covered = {}        # a thing of track -> the places whose masts cover it
    for place, _, _, _, ahead in mast_joints("CONTROLLED"):
        todo, seen = [ahead], set()
        while todo:
            port = todo.pop()
            if port in seen:
                continue
            seen.add(port)
            passed = []
            q = onward(port, passed)
            if q is not None and q[1] in ("switch", "derail"):
                passed.append(q[:3])
                todo += [q[:3] + (e,) for e in ENDS[q[1]] if e != q[3] and (q[1] == "derail" or "common" in (e, q[3]))]
            elif q is not None and q[1] == "irj" and not any(m.get("kind") in ("CONTROLLED", "ABSOLUTE")
                                                             for m in masts_at(q[0], q[2]).values()):
                todo.append(other_side(q))
            for n in passed:
                covered.setdefault(n, set()).add(place)
    both = {}
    for n, places in covered.items():
        for p in places:
            for other in places - {p}:
                both.setdefault((p, other), set()).add(f"{n[1]} {n[2]} of {n[0]}")
    for (p, other), track in sorted(both.items()):
        finding("interlocking track", None, {"place": p}, f"its masts and those of {other} cover the same track: {', '.join(sorted(track))}")


def check_interlockings():
    """File Form 3.19: each interlocking, a place with a controlled mast, is held by one field unit."""
    held = {}
    for fu, r in DESIGN.get("field units", {}).items():
        for i in r.get("interlockings", []):
            held.setdefault(i, []).append(fu)
            if i not in PLACES:
                finding("reference", None, {"field unit": fu}, f"its `interlockings` name {i}, which does not exist")
    for place in PLACES:
        on = held.get(place, [])
        if has_interlocking(place) and len(on) != 1 and DESIGN.get("field units"):
            finding("interlocking field unit", None, {"place": place}, "no field unit holds its interlocking" if not on else
                    f"{len(on)} field units hold its interlocking: {' and '.join(on)}")


def check_served(lines):
    """What the elements serve exists, and one processor serves each object (File Form 3.22)."""
    served = {}
    for pname, p in DESIGN.get("processors", {}).items():
        def of(part):
            s = part.get("serves", [])
            return (s if isinstance(s, list) else [s]) + [r for e in part.get("elements", []) for r in of(e)]
        for r in (r for part in p.get("devices", []) + p.get("elements", []) for r in of(part)):
            kind = kind_in(r)
            if "line" in r and "at" not in r:
                there = r[kind] in lines.get(r["line"], {}).get("between", {})
            elif kind == "code":
                there = r[kind] in PLACES
            elif kind in ("lamp", "lever"):
                there = any(r[kind] in PLACES.get(r["at"], {}).get(u, {}).get(kind, {}) for u in ("field", "office"))
            else:
                there = any(has(r["at"], k, r[kind]) for k in CONTROLS.get(kind, (kind,)))
            if not there:
                finding("reference", None, {"processor": pname}, f"an element serves {show(r)}, which does not exist")
            if kind in ("switch", "derail", "track circuit", "mast") and there:
                on = served.setdefault((r["at"], kind, r[kind]), [])
                if pname not in on:
                    on.append(pname)
    for (place, kind, name), on in served.items():
        if len(on) > 1:
            finding("two processors", place, {kind: name}, f"elements of processors {' and '.join(on)} serve it")


# ---------------------------------------------------------------- derived: the ladders (Object:SELECTOR)

def dispatchers_points(port):
    return (port[1] == "switch" and port[3] == "common"
            and PLACES[port[0]]["switch"][port[2]].get("switch.authorization") == "DISPATCHER")


def tracks_on(port, far):
    """The plain track between two ports, by its block. Dark track has none, and a switch is no plain track."""
    if any(p is not None and p[1] in ("switch", "derail") for p in (port, far)):
        return []
    b = block_of(region(port), port[0])
    return [b[1]] if b else []


def plain_track(port):
    """From a port, along plain track: (the tracks passed, the port that ends it). The end is a switch end, an
    edge, or None where the track stops."""
    tracks, seen = [], set()
    while port not in seen:
        seen.add(port)
        far = onward(port)
        tracks += [t for t in tracks_on(port, far) if t not in tracks]
        if far is None or far[1] != "irj":
            return tracks, far
        port = other_side(far)
    return tracks, None


def ladder_legs(port, path, legs):
    """Every dispatcher's switch that is met at its points, both legs, left leg first by its hand."""
    place, _, name, _ = port
    hand = PLACES[place]["switch"][name].get("switch.hand")
    if hand not in ("LH", "RH"):
        finding("ladder hand", place, {"switch": name}, "it is on a ladder and states no hand, so its legs are taken normal first")
    order = (("reverse", "REVERSE"), ("normal", "NORMAL")) if hand == "LH" else \
        (("normal", "NORMAL"), ("reverse", "REVERSE"))
    for end, position in order:
        here = {**path, name: position}
        tracks, stop = plain_track((place, "switch", name, end))
        if stop and dispatchers_points(stop) and stop[2] not in here:
            ladder_legs(stop, here, legs)
        else:
            legs.append({"track": tracks[0] if tracks else None, "tracks": tracks, "switches": here})


def start_ports(place, start):
    """The switch ends and the joints that the start of a ladder meets, on each side of it; None where it names
    nothing."""
    if "block" in start:
        at = start.get("at", place)
        regions = [rg for rg, bs in BLOCKS.items() if (at, start["block"]) in bs]
        return sorted(p for rg in regions for p in
                      joints_of(rg) + cuts_of(rg) + [n[:3] + (e,) for n in MEMBERS[rg] if n[1] == "switch" for e in ENDS["switch"]]) or None
    at, kind, name = split(place, start)
    if not has(at, kind, name):
        return None
    ends = [(start["track"], start["end"]) if kind == "crossing" else start["end"]] if "end" in start else ENDS[kind]
    found = set()
    for port in ((at, kind, name, e) for e in ends):
        found |= {port, onward(port)} if kind in ("irj", "switch", "derail") else {onward(port), onward(across(port))}
    return sorted(p for p in found if p is not None)


def derive_ladders(out):
    """Object:SELECTOR: the positions of a selector follow from its ladder (File Form 3.27, 6.4)."""
    for place, rec in PLACES.items():
        ladders, behind, on = {}, {}, {}
        for name, lad in rec.get("ladder", {}).items():
            item = {"ladder": name}
            starts = start_ports(place, lad["start"])
            if starts is None:
                finding("reference", place, item, f"its `start` {show(lad['start'])} is nothing of this file")
                continue
            first = None
            for port in starts:
                stop = plain_track(other_side(port))[1] if port[1] == "irj" else port
                if stop and dispatchers_points(stop):
                    if first is not None and first != stop:
                        finding("ladder start", place, item, f"from its start the track meets the points of {first[2]} and of {stop[2]}")
                    first = stop
                elif stop and stop[1] == "switch":
                    behind[name] = (stop[2], stop[3])
            if first is None:
                finding("ladder start", place, item, "from its start the track meets no dispatcher's switch at its points")
                continue
            legs = []
            ladder_legs(first, {}, legs)
            if len(legs[-1]["switches"]) < len(legs[0]["switches"]):   # begin beside the start
                legs.reverse()
            ladders[name] = legs
            for sw in {s for leg in legs for s in leg["switches"]}:
                on.setdefault(sw, []).append(name)
        for sw, names in sorted(on.items()):
            if len(names) > 1:
                finding("ladder overlap", place, {"switch": sw}, f"it is on the ladders {' and '.join(sorted(names))}")
        # Two ladders that reach the same tracks from opposite ends give a track one number.
        names = sorted(ladders)
        for i, x in enumerate(names):
            for y in names[i + 1:]:
                reach = {leg["track"]: set(leg["tracks"]) for leg in ladders[y]}
                pair = {}
                for n, leg in enumerate(ladders[x]):
                    far = [t for t, along in reach.items() if along & set(leg["tracks"])]
                    if len(far) == 1:
                        pair[n] = far[0]
                if len(pair) != len(ladders[x]) or len(set(pair.values())) != len(ladders[y]):
                    continue
                sx, sy = behind.get(x), behind.get(y)
                parted = sx and sy and sx[0] == sy[0] and {sx[1], sy[1]} == {"normal", "reverse"}
                if parted and sy[1] == "normal":       # the ladder on the normal leg leads
                    order = {t: n for n, t in enumerate(leg["track"] for leg in ladders[y])}
                    ladders[x].sort(key=lambda leg, o=order, pr={l2["track"]: pair[n] for n, l2 in
                                                                 enumerate(ladders[x])}: o[pr[leg["track"]]])
                else:
                    if not parted:
                        took("Which of two ladders that face each other leads, where they do not part at one "
                             "switch; the first by ID was taken.")
                    order = {pair[n]: n for n in pair}
                    ladders[y].sort(key=lambda leg, o=order: o[leg["track"]])
        for name, legs in ladders.items():
            out[place].setdefault("ladder", {})[name] = {"positions": {
                str(n): ({"block": leg["track"]} if leg["track"] else {}) | {"switches": leg["switches"]}
                for n, leg in enumerate(legs, 1)}}


def check_train_orders():
    """File Form 5.3: a train order signal at a station whose method of operation is other than TT&TO."""
    words = {**LAYOUT_REC.get("directions", {})}
    for place, _, name, r in things("train order"):
        ln, item = line_of_place(place), {"train order": name}
        loc = place_location_of(place)
        methods = methods_at(ln, ln.index.get(loc[1])) or {ln.method} if ln else {None}
        if "TT&TO" not in methods:
            finding("train order method", place, item, f"its station is under {' and '.join(sorted(map(str, methods)))}, and a train "
                                                       f"order signal belongs to TT&TO")
        letters = {w[:1] for w in {**words, **(SUBDIVISIONS[ln.sub].get("directions", {}) if ln else {})}.values()}
        for face in dict.fromkeys(r["faces"]):
            if letters and face not in letters:
                finding("train order face", place, item, f"its face {face} is the letter of no direction word")
            if r["faces"].count(face) > 1:
                finding("train order face", place, item, f"its face {face} is stated twice")


# ---------------------------------------------------------------- pass 4 and 5

def fingerprint():
    text_ = json.dumps(DESIGN, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(text_.encode()).hexdigest()[:16]


def derive():
    check_layout()
    check_things()
    check_practice()
    check_lines()
    places = {p: {} for p in PLACES}
    lines = {}
    derive_track_circuits(places)
    derive_between(lines)
    derive_routes(places)
    derive_automatic(places)
    derive_names(places)
    bindings = derive_bindings()
    check_interlockings()
    check_limits()
    check_served(lines)
    check_train_orders()
    derive_ladders(places)
    for place, rec in places.items():
        ordered = {k: dict(sorted(rec[k].items())) for k in ("route", "automatic", "track circuit") if k in rec}
        if "names" in rec:
            ordered["names"] = rec["names"]
        if "ladder" in rec:
            ordered["ladder"] = rec["ladder"]
        if findings_of(place):
            ordered["findings"] = findings_of(place)
        places[place] = ordered
    d = {"of": fingerprint(), "lines": lines, "places": {p: r for p, r in places.items() if r}}
    if bindings:
        d["field units"] = bindings
    if findings_of(None):
        d["findings"] = findings_of(None)
    return d


def derive_names(out):
    """Data Model 3.4: the name of a switch that states a distance, of its followers, of the signal whose masts face its
    points, and of the controlled masts of that signal. Any other thing is named by its ID, and has no entry."""
    names = {}

    def leader(place, kind, name):
        r = PLACES[place].get(kind, {}).get(name, {})
        if isinstance(r.get("follows"), (str, dict)):
            at, _, lead = split(place, r["follows"], "switch")
            if isinstance(lead, str) and lead in PLACES.get(at, {}).get("switch", {}):
                return at, "switch", lead
        return place, kind, name

    def number(place, kind, name):
        d = PLACES[place].get(kind, {}).get(name, {}).get("switch.distance")
        return round(d * 10) if is_number(d) else None

    for place, kind, name, r in things("switch", "derail"):
        lead = leader(place, kind, name)
        n = number(*lead)
        if lead == (place, kind, name):
            if n is not None:
                names[(place, kind, name)] = str(n)
        elif "switch.letter" in r:                          # a follower that states no letter is called by its ID
            names[(place, kind, name)] = (str(n) if n is not None else lead[2]) + r["switch.letter"]
    def beyond(place, mname):
        """The switches that the routes of a mast run over, each as its leader."""
        found = set()
        for route in out.get(place, {}).get("route", {}).get(mname, []):
            for part in route.get("sections", []):
                for sw in part.get("switches", {}):
                    kind = "switch" if sw in PLACES[place].get("switch", {}) else "derail"
                    found.add(leader(place, kind, sw))
        return found

    def first_of(place, switches):
        """Of the switches whose points the masts of one signal face, the one that a train passes to reach the others: no
        route from the points of another runs over it. Two that reach each other, as the two ends of a siding do, have
        no first: each is a control point of its own, with its own signal (owner, 2026-12-28)."""
        reached = {sw: set().union(*(beyond(place, m) for _, m in ms)) - {sw} for sw, ms in switches.items()}
        firsts = [sw for sw in switches if not any(sw in reached[o] for o in switches if o != sw)]
        return firsts[0] if len(firsts) == 1 else None

    def from_normal(place, sig, first, way):
        """The masts of a signal for trains toward its switch, in their order across the tracks: the one on the normal
        route first, and on from there (owner, 2026-12-28): outward on the side away from the reverse leg of the switch,
        then outward on the side of that leg. `way` is the direction from the points to the legs. The hand
        of each switch says which of its legs lies on which side."""
        back = "left" if way == "right" else "right"

        def reverse_above(sw):                              # as the plan is read, with `right` to the right
            return (PLACES[sw[0]]["switch"][sw[2]].get("switch.hand") in ("LH", "LHC")) == (way == "right")

        def along(port, seen):
            q = onward(port)
            while q is not None and q not in seen:
                seen.add(q)
                at, kind, name, end = q
                if kind == "irj":
                    here = sorted(m for m, mm in masts_at(at, name).items()
                                  if at == place and mm.get("direction") == back and SIGNAL_OF.get((at, m)) == sig)
                    if here:
                        return here, here[0]
                    q = onward(other_side(q))
                elif kind == "derail":
                    q = onward((at, kind, name, "reverse" if end == "common" else "common"))
                elif kind == "switch" and end == "common":
                    return legs((at, kind, name), seen)
                elif kind == "switch":
                    q = onward((at, kind, name, "common"))
                else:
                    break
            return [], None

        def legs(sw, seen):                                 # the masts from the top of the plan down, and the normal one
            (normal, at), (reverse, _) = along(sw + ("normal",), seen), along(sw + ("reverse",), seen)
            return (reverse + normal if reverse_above(sw) else normal + reverse), at

        if first[1] != "switch":
            return []
        found, at = legs(first, set())
        if at is None:
            return found
        i = found.index(at)
        up, down = found[:i][::-1], found[i + 1:]           # outward from the normal route, on each side of it
        return [at] + (down + up if reverse_above(first) else up + down)

    faced, masts, across = {}, {}, {}
    for place, jname, mname, m, _ in mast_joints("CONTROLLED"):
        sig = SIGNAL_OF.get((place, mname))
        if sig is None:
            continue
        ahead = PLACES[place]["irj"][jname].get(m["direction"])
        end = ahead.get("end") if isinstance(ahead, dict) else None
        kind = kind_in(ahead) if isinstance(ahead, dict) else None
        if end == "common" and kind in ("switch", "derail"):
            at, _, sw = split(place, ahead)
            if sw in PLACES.get(at, {}).get(kind, {}):
                faced.setdefault((place, sig), {}).setdefault(leader(at, kind, sw), []).append((m["direction"], mname))
        masts.setdefault((place, sig, m["direction"]), []).append((1 if end == "reverse" else 0, mname, m.get("heads", 1)))
    for (place, sig), switches in sorted(faced.items()):
        if len(switches) > 1:                               # the first of them (owner, 2026-12-28)
            first = first_of(place, switches)
            if first is None:
                if any(number(*sw) is not None for sw in switches):
                    finding("signal name", place, {"signal": sig}, "its masts face the points of "
                            + " and ".join(f"switch {names.get(s, s[2])}" for s in sorted(switches))
                            + ", and a train reaches each through the other: each is the switch of a signal of its own")
                continue
            switches = [first]
        first = next(iter(switches))
        n = number(*first)
        if n is not None:
            names[(place, "signal", sig)] = str(n + 1)
            for way in {d for d, _ in faced[(place, sig)][first]}:
                across[(place, sig, "left" if way == "right" else "right")] = from_normal(place, sig, first, way)
    for (place, sig, direction), ms in masts.items():       # a letter a head, from the normal route on
        if (place, "signal", sig) not in names:
            continue
        ln = line_of_place(place)
        words = {**LAYOUT_REC.get("directions", {}), **(SUBDIVISIONS.get(ln.sub, {}).get("directions", {}) if ln else {})}
        letter = str(words.get(direction) or direction)[:1].upper()
        at = 0
        order = across.get((place, sig, direction), [])     # across the tracks where they were found, then the rest
        ms = sorted(ms, key=lambda m: (order.index(m[1]) if m[1] in order else len(order), m))
        for _, mname, heads in ms:
            heads = heads if is_whole(heads) and heads > 0 else 1
            names[(place, "mast", mname)] = names[(place, "signal", sig)] + letter + "".join(chr(65 + at + i) for i in range(heads))
            at += heads
    for place, rec in PLACES.items():
        for kind in ("switch", "derail", "signal", "mast"):
            seen = {}
            for name in rec.get(kind, {}):
                shown = names.get((place, kind, name), name)
                if shown in seen and ((place, kind, name) in names or (place, kind, seen[shown]) in names):
                    finding("name", place, {kind: name}, f"its name is {shown}, which is that of {kind} {seen[shown]}")
                seen.setdefault(shown, name)
    for (place, kind, name), shown in sorted(names.items()):
        if shown != name:                               # a thing with no entry is called by its ID
                out[place].setdefault("names", {}).setdefault(kind, {})[name] = shown


def summary():
    """How many findings there are, and how many of them the layout ignores. An ignore whose finding does not arise is
    for Studio to delete (File Form 5.3), and this program leaves the stated part as it is."""
    ignores = {(i["check"], item_key(i["item"])) for i in LAYOUT_REC.get("ignored findings", [])}
    found = {(check, item_key(item, place)) for (place, check, _), (item, _) in FINDINGS.items()}
    print(f"{SOURCE}: {len(found)} finding{'' if len(found) == 1 else 's'}, {len(found & ignores)} of them ignored by the layout",
          file=sys.stderr)
    for check, item in sorted(ignores - found):
        if check not in DISABLED:
            print(f"{SOURCE}: an ignore whose finding does not arise: {check}: {dict(item)}", file=sys.stderr)


if __name__ == "__main__":
    if VERSION is not None and VERSION < OWN_VERSION:        # an older file is written in this version (6.3)
        DESIGN["version"] = ".".join(map(str, OWN_VERSION))
    derived = derive()
    report("warning", WARNINGS)
    out_ = Path(sys.argv[sys.argv.index("-o") + 1]) if "-o" in sys.argv else None
    if out_ is not None and VERSION is not None and VERSION > OWN_VERSION and out_.resolve() == SOURCE.resolve():
        print(f"{SOURCE}: the file is newer than this deriver, which does not save over it; nothing was written",
              file=sys.stderr)
        sys.exit(1)
    whole_ = json.dumps({**DESIGN, "derived": derived}, indent=1, ensure_ascii=False) + "\n"
    if out_ is not None:
        out_.write_text(whole_)
    else:
        sys.stdout.write(whole_)
    summary()
    print("\nWhat the deriver could not take from the documents' rules:", file=sys.stderr)
    for fact in _took:
        print(f"  - {fact}", file=sys.stderr)
