"""It makes each crossover of Shark, Alameda and Bird one lever, and numbers the levers odd (owner, 2026-12-30).

A crossover is two switches whose reverse ends one section joins. The first is the leader; the second follows it
and has the leader's number with the letter A. The levers of a place are numbered 1, 3, 5 and on, in the order
of their columns on the machine. Throwaway. Run once; then tools/derive_model.py.

    uv run python prototypes/fileform2/shark.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
PLACES = ("Shark", "Alameda", "Bird")
assert not any("follows" in s for p in PLACES for s in places[p]["switch"].values()), "already run"

NEW = {}                                             # (place, old ID) -> new ID
for place in PLACES:
    rec = places[place]
    follower = {}
    for s in rec["section"].values():
        a, b = s["a"], s["b"]
        if all("switch" in e and e["end"] == "reverse" and "at" not in e for e in (a, b)):
            lead, other = sorted((a["switch"], b["switch"]), key=int)
            follower[other] = lead
    number = 1
    for key in sorted(rec["switch"], key=int):
        if key not in follower:
            NEW[place, key] = str(number)
            number += 2
    for key, lead in follower.items():
        NEW[place, key] = NEW[place, lead] + "A"
    switches = {}
    for key in sorted(rec["switch"], key=lambda k: (int(NEW[place, k].rstrip("A")), NEW[place, k])):
        sw = rec["switch"][key]
        if key in follower:
            sw.pop("switch.authorization")
            sw = {**sw, "follows": NEW[place, follower[key]], "switch.letter": "A"}
        switches[NEW[place, key]] = sw
    rec["switch"] = switches


def refs(value, here):
    if isinstance(value, list):
        return [refs(v, here) for v in value]
    if not isinstance(value, dict):
        return value
    out = {k: refs(v, here) for k, v in value.items()}
    if isinstance(value.get("switch"), str):
        out["switch"] = NEW.get((value.get("at", here), value["switch"]), value["switch"])
    return out


# The levers are numbered in the order of their columns on the machine, from the left. This is that order, in the
# numbers that the order of the old IDs gave.
COLUMNS = {"Shark": [1, 3], "Alameda": [1, 5, 3, 11, 7, 15, 13, 9], "Bird": [1, 5, 7, 9, 17, 11, 3, 13, 15, 19, 21]}
for place, order in COLUMNS.items():
    again = {str(old): str(2 * k + 1) for k, old in enumerate(order)}
    again.update({old + "A": new + "A" for old, new in again.items()})
    for key, value in list(NEW.items()):
        if key[0] == place:
            NEW[key] = again[value]
    rec = places[place]
    for sw in rec["switch"].values():
        if "follows" in sw:
            sw["follows"] = again[sw["follows"]]
    rec["switch"] = {again[k]: rec["switch"][k] for k in sorted(rec["switch"], key=lambda k: (int(again[k].rstrip("A")), again[k]))}

for name in places:
    for kind, things in places[name].items():
        if kind != "switch" or name not in PLACES:
            places[name][kind] = refs(things, name)
        else:
            places[name][kind] = {k: {f: (v if f == "follows" else refs(v, name)) for f, v in sw.items()} for k, sw in things.items()}
design["layout"] = refs(design["layout"], None)
FILE.write_text(json.dumps(design, indent=1) + "\n")
print({p: [NEW[q, k] for (q, k) in NEW if q == p] for p in PLACES})
