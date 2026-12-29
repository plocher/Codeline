#!/usr/bin/env python3
"""The expander: every appliance of a layout file, printed in full.

It reads a layout file in the form of docs/FileForm.md, its stated part and its derived part,
and prints each appliance on a line of JSON: its place, where it is used (plant, office or
field), its reference, its id, its appliance role and the processor that builds it. The file
holds none of this (File Form 6.4): each line follows from the file by a rule of the documents,
and this program is those rules and adds no fact of its own (docs/Roadmap.md, M4, the seam).

A processor's element that serves something the rules give no appliance for is printed on
stderr as a finding. Wherever a rule is missing or can be read two ways, took() records it,
and that list goes to stderr too: each entry is a gap in the documents.

    uv run python tools/expand_layout.py [FILE]         # FILE: tools/spcoast.design.json
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tools/spcoast.design.json"
DESIGN = json.loads(PATH.read_text())

_took = []


def took(fact):
    if fact not in _took:
        _took.append(fact)


PLANT = {"switch": "turnout", "derail": "turnout", "track circuit": "sensor", "mast": "signalmast",
         "train order": "trainorder"}
CONTROLS = ("switch control", "signal control", "lock control", "maintainer call", "code", "lever",
            "train order control", "selector")
LAMPS = ("track lamp", "traffic lamp", "lamp")


def kind_of(ref):
    return next(k for k in ref if k not in ("at", "in", "direction", "line", "face"))


def appliance_id(place, where, ref):
    """MQTT Binding 1."""
    kind = kind_of(ref)
    face = f".{ref['face']}" if "face" in ref else ""
    if where == "plant":
        return f"{place}:{ref[kind]}{face}"
    if kind == "code":
        return f"{place}:{where}:code"
    tail = f":{ref['direction']}" if "direction" in ref else ""
    return f"{place}:{where}:{kind.replace(' ', '-')}:{ref[kind]}{face}{tail}"


def office_of(place):
    """The office that the station of a place is assigned to (File Form 3.4)."""
    offices = list(DESIGN.get("offices", {}))
    stated = DESIGN["places"][place].get("location")
    lines = [(sub, name, line) for sub in DESIGN["layout"].get("subdivision", {}).values()
             for name, line in sub.get("line", {}).items()]
    if stated is None:          # that of the station with its ID, where exactly one line has one (File Form 3.6)
        at = [(sub, line, place) for sub, _, line in lines if place in line.get("stations", {})]
        at = at if len(at) == 1 else []
    else:
        at = [(sub, line, stated["location"]) for sub, name, line in lines if name == stated["line"]]
    for sub, line, location in at:
        order = {loc["id"]: i for i, loc in enumerate(line.get("locations", []))}      # along the line
        for a in line.get("office", []):
            if location in order and order[a["from"]] <= order[location] <= order[a["to"]]:
                return a["is"]
        return sub.get("office") or (offices[0] if len(offices) == 1 else None)
    return None


def has_interlocking(record):
    return any(m.get("kind") == "CONTROLLED" for m in record.get("mast", {}).values())


def default_os(place, record):
    """The ID of the default OS section of each switch that has one (File Form 3.8)."""
    out = []
    for name, r in record.get("switch", {}).items():
        lead = r.get("follows")
        if isinstance(lead, dict):
            lead = DESIGN["places"].get(lead.get("at", place), {}).get("switch", {}).get(lead.get("switch"), {})
        elif lead is not None:
            lead = record.get("switch", {}).get(lead, {})
        if "track circuits" in r or (r if lead is None else lead).get("switch.authorization") not in ("DISPATCHER", "DUAL", "LOCKED"):
            continue
        used = {*record.get("track circuit", {}), *record.get("block", {}), *out}
        out.append(next(i for i in (f"{name}T{n}" for n in range(1, len(used) + 2)) if i not in used))
    return out


def expand_place(place, record, derived):
    """(where, reference) for each appliance of a place."""
    out = []
    for kind in ("switch", "derail", "mast"):
        for name in record.get(kind, {}):
            out.append(("plant", {kind: name}))
    default = default_os(place, record)
    for name in sorted({*record.get("track circuit", {}), *default}):
        out.append(("plant", {"track circuit": name}))
    for name, board in record.get("train order", {}).items():      # File Form 3.26: a face and its lever
        for face in board["faces"]:
            out.append(("plant", {"train order": name, "face": face}))
            out.append(("field", {"train order control": name, "face": face}))

    points = [(n, r) for kind in ("switch", "derail") for n, r in record.get(kind, {}).items() if "follows" not in r]
    locked = [n for n, r in record.get("switch", {}).items() if r.get("switch.authorization") in ("LOCKED", "DUAL")]

    if office_of(place) and has_interlocking(record):
        out.append(("office", {"code": place}))
        ladders = derived.get("ladder", {})      # File Form 3.18: a selector for each ladder
        laddered = {sw for lad in ladders.values() for pos in lad["positions"].values() for sw in pos["switches"]}
        for name, sw in points:
            if sw.get("switch.authorization") in ("DISPATCHER", "DUAL") and name not in laddered:
                out.append(("office", {"switch control": name}))
        for name in ladders:
            out.append(("office", {"selector": name}))
        for name in locked:
            out.append(("office", {"lock control": name}))
        for name in record.get("signal", {}):
            out.append(("office", {"signal control": name}))
        for name in record.get("maintainer call", {}):
            out.append(("office", {"maintainer call": name}))
        for name, circuit in derived.get("track circuit", {}).items():
            if any(kind_of(c) == "switch" for c in circuit["covers"]):      # an OS section (File Form 3.13)
                out.append(("office", {"track lamp": name}))
        for name in default:
            out.append(("office", {"track lamp": name}))

    for name, sw in points:  # File Form 3.19: a crew's control, at a place with an interlocking or without one
        auth, motor = sw.get("switch.authorization"), sw.get("switch.operation") not in (None, "MANUAL")
        if auth in ("LOCKED", "DUAL") or (auth == "CREW" and motor):
            out.append(("field", {"switch control": name}))
    for name in locked:
        out.append(("field", {"lock control": name}))
    for name in record.get("maintainer call", {}):      # File Form 3.16: the lamp at the house
        out.append(("field", {"maintainer call": name}))

    for where in ("office", "field"):
        for kind in ("lever", "lamp"):
            for name in record.get(where, {}).get(kind, {}):
                out.append((where, {kind: name}))
    return out


def served(processor):
    """(where, place, reference) for each object that the elements of a processor serve."""
    runs = {next(iter(r)) for r in processor.get("runs", [])}
    default = "office" if runs == {"office"} else "field" if runs == {"field unit"} else None
    refs = []
    for part in processor.get("devices", []) + processor.get("elements", []):
        s = part.get("serves")
        refs += s if isinstance(s, list) else [s] if s else []
    for ref in refs:
        kind = kind_of(ref)
        bare = {k: v for k, v in ref.items() if k not in ("at", "in")}
        if kind in PLANT:
            yield ("plant", ref["at"], bare)
        else:
            bare.pop("line", None)
            yield (ref.get("in", default), ref.get("at", ref.get("line", ref[kind] if kind == "code" else None)), bare)


def expand():
    built = {}
    for pname, processor in DESIGN.get("processors", {}).items():
        for where, place, ref in served(processor):
            built[(place, where, json.dumps(ref))] = pname
    out, used = [], set()
    for lname, line in sorted(DESIGN.get("derived", {}).get("lines", {}).items()):  # File Form 3.18
        for name, stretch in line.get("between", {}).items():
            ends = "-".join(e["at"] for e in stretch["ends"])
            refs = [{"track lamp": name}] + [{"traffic lamp": name, "direction": d} for d in ("left", "right")]
            for ref in refs:
                entry = {"line": lname, "in": "office", **ref, "id": appliance_id(ends, "office", ref),
                         "appliance": "lamp"}
                shown = sorted({p for (pl, where, r), p in built.items() if pl == lname and r == json.dumps(ref)})
                used.update(k for k in built if k[0] == lname and k[2] == json.dumps(ref))
                if shown:
                    entry["built on"] = shown
                out.append(entry)
    for place, record in sorted(DESIGN.get("places", {}).items()):
        derived = DESIGN.get("derived", {}).get("places", {}).get(place, {})
        for where, ref in expand_place(place, record, derived):
            kind = kind_of(ref)
            entry = {"at": place, "in": where, **ref, "id": appliance_id(place, where, ref),
                     "appliance": PLANT.get(kind) or ("lamp" if kind in LAMPS or (where, kind) == ("field", "maintainer call")
                                                       else "control")}
            k = (place, where, json.dumps(ref))
            if k in built:
                entry["built on"] = built[k]
                used.add(k)
            out.append(entry)
    for k in sorted(set(built) - used, key=str):
        print(f"finding: processor {built[k]} has an element that serves {k[2]} in {k[1]} at {k[0]}, "
              f"and the rules give no such appliance", file=sys.stderr)
    return out


if __name__ == "__main__":
    for entry in expand():
        print(json.dumps(entry, ensure_ascii=False))
    print("\nWhat the expander could not take from the file form's rules:", file=sys.stderr)
    for fact in _took:
        print(f"  - {fact}", file=sys.stderr)
