"""It adds the two industry stubs at the west end of Shark to the Coast (2026-12-31).

The sheet draws them in grey, with no name: a stub off Track 1 to the upper side and one off the lowest main track to
the lower side, each through a switch at 10 mph whose common end is east. The owner has them as industry stubs with
dispatcher's switches. They stand west of the crossovers, so they take levers 1 and 3 and the crossovers become 5 and 7.
Throwaway. Run once; then tools/derive_model.py.

    uv run python prototypes/fileform2/shark2.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
HERE = "Shark"
NEW = {"1": "5", "1A": "5A", "3": "7", "3A": "7A"}
shark = places[HERE]
assert "5" not in shark["switch"], "already run"


def refs(value, here):
    if isinstance(value, list):
        return [refs(v, here) for v in value]
    if not isinstance(value, dict):
        return value
    out = {k: refs(v, here) for k, v in value.items()}
    if isinstance(value.get("switch"), str) and value.get("at", here) == HERE:
        out["switch"] = NEW.get(value["switch"], value["switch"])
    return out


for name in places:
    for kind, things in places[name].items():
        if name == HERE and kind == "switch":
            things = {NEW.get(k, k): {f: (NEW[v] if f == "follows" else refs(v, name)) for f, v in sw.items()}
                      for k, sw in things.items()}
        else:
            things = refs(things, name)
        places[name][kind] = things
design["layout"] = refs(design["layout"], None)
shark = places[HERE]


def stub(lever, hand, track, on, stub_section, bumper):
    """A switch in section `track`, common end east: `track` keeps the west part, `on` is the new east part."""
    sections, old = shark["section"], shark["section"][track]
    sections[on] = {"a": {"switch": lever, "end": "common"}, "b": old["b"], "tags": old["tags"]}
    far = old["b"]
    shark["switch"][far["switch"]][far["end"]] = {"section": on, "end": "b"}
    old["b"] = {"switch": lever, "end": "normal"}
    sections[stub_section] = {"a": {"edge": bumper}, "b": {"switch": lever, "end": "reverse"},
                              "tags": ["Coast", "industry"]}
    shark["edge"][bumper] = {"track": {"section": stub_section, "end": "a"}, "leads to": None,
                             "tags": ["Coast", "industry"]}
    return {"common": {"section": on, "end": "a"}, "normal": {"section": track, "end": "b"},
            "reverse": {"section": stub_section, "end": "b"}, "switch.authorization": "DISPATCHER",
            "switch.operation": "POWER", "switch.hand": hand, "switch.speed.reverse": 10,
            "switch.freight.reverse": 10, "tags": ["Coast", "main track"]}


new = {"1": stub("1", "RH", "S1", "S9", "S11", "B1"), "3": stub("3", "LH", "S3", "S10", "S12", "B2")}
shark["switch"] = {**new, **shark["switch"]}
FILE.write_text(json.dumps(design, indent=1) + "\n")
print(list(shark["switch"]), list(shark["section"]))
