"""The expander. Throwaway, beside the playtest of issue 59 (plocher/Codeline).

It reads a layout file in the trial form (docs/FileForm.md) and prints every
appliance of the layout in full: its place, where it is used (plant, office or
field), its reference, its id, its appliance role and the processor that builds
it. The file holds none of this (File Form 6.4): each line follows from the
stated part and the derived track circuits by a rule, and this program is those
rules.

Wherever a rule was missing or could be read two ways, took() records it, and
the list goes to stderr.

    uv run python prototypes/playtest59/expand.py [FILE]
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/examples/corporal.design.json"
DESIGN = json.loads(PATH.read_text())

_took = []


def took(fact):
    if fact not in _took:
        _took.append(fact)


PLANT = {"switch": "turnout", "derail": "turnout", "track circuit": "sensor", "mast": "signalmast"}
CONTROLS = ("switch control", "signal control", "lock control", "maintainer call", "code", "lever")
LAMPS = ("track lamp", "traffic lamp", "lamp")


def kind_of(ref):
    return next(k for k in ref if k not in ("at", "in"))


def appliance_id(place, where, ref):
    """MQTT Binding 1."""
    kind = kind_of(ref)
    if where == "plant":
        return f"{place}:{ref[kind]}"
    if kind == "code":
        return f"{place}:{where}:code"
    return f"{place}:{where}:{kind.replace(' ', '-')}:{ref[kind]}"


def office_of(place):
    """The office that works the interlocking of a place: that of the method that holds at its station."""
    for sub in DESIGN["layout"].get("subdivision", {}).values():
        for line in sub.get("line", {}).values():
            if any(s["name"] == place for s in line.get("stations", [])):
                took("Which office works a place. Read as: the `office` of the method of the subdivision "
                     "whose line has a station of the place's name. A band that changes the method along "
                     "the line (File Form 3.4) was not applied.")
                return (line.get("method") or sub.get("method") or {}).get("office")
    return None


def has_interlocking(record):
    return any(m.get("kind") == "CONTROLLED" for m in record.get("mast", {}).values())


def expand_place(place, record, derived):
    """(where, reference) for each appliance of a place."""
    out = []
    circuits = derived.get("track circuit", {})

    for kind in ("switch", "derail", "mast"):
        for name in record.get(kind, {}):
            out.append(("plant", {kind: name}))
    for name in circuits:
        out.append(("plant", {"track circuit": name}))

    if office_of(place) and has_interlocking(record):
        out.append(("office", {"code": place}))
        for name, sw in record.get("switch", {}).items():
            auth = sw.get("switch.authorization")
            if auth in ("DISPATCHER", "DUAL") and "follows" not in sw:
                out.append(("office", {"switch control": name}))
            if auth == "LOCKED":
                out.append(("office", {"lock control": name}))
        took("'A switch that the dispatcher works' (File Form 3.18). Read as: a switch whose "
             "authorization is DISPATCHER or DUAL and that follows no other. A derail was given none.")
        for name in record.get("signal", {}):
            out.append(("office", {"signal control": name}))
        for name in record.get("maintainer call", {}):
            out.append(("office", {"maintainer call": name}))
        for name, tc in circuits.items():
            if any(kind_of(c) == "switch" for c in tc["covers"]):
                out.append(("office", {"track lamp": name}))
        took("The track lamp and the two traffic lamps of 'the signaled track between two "
             "interlockings' (File Form 3.18). Nothing in the stated part or the derived part says "
             "which track circuits lie between this interlocking and the next, so none was given. "
             "At Corporal that leaves out the lamp of 832T.")

    took("Which controls and lamps a field unit has for its crew. No rule is written (issue 58), so "
         "the field has only what the place states. At Corporal that leaves out the crew's switch "
         "control and lock control of 827, which Codeline.md describes.")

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
        bare = {kind: ref[kind]}
        if kind in PLANT:
            yield ("plant", ref["at"], bare)
        else:
            yield (ref.get("in", default), ref.get("at", ref[kind] if kind == "code" else None), bare)


def expand():
    built = {}
    for pname, processor in DESIGN.get("processors", {}).items():
        for where, place, ref in served(processor):
            built[(place, where, json.dumps(ref))] = pname
    out, used = [], set()
    for place, record in sorted(DESIGN.get("places", {}).items()):
        derived = DESIGN.get("derived", {}).get("places", {}).get(place, {})
        for where, ref in expand_place(place, record, derived):
            kind = kind_of(ref)
            entry = {"at": place, "in": where, **ref, "id": appliance_id(place, where, ref),
                     "appliance": PLANT.get(kind) or ("lamp" if kind in LAMPS else "control")}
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
