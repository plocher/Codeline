"""It makes the automatic block signals of the Coast those of the single track (owner, 2026-12-30).

Between Corporal and Sargent, a third of a mile, the two pairs of permissive masts and their optical detectors
go, and one block is left. Four stretches of single track get intermediate signals: four between Coyote and
Morgan Hill North, two between Morgan Hill South and Gilroy Caltrain Yard, two between Sargent and Logan, and
three between Watsonville Junction and Castroville. Each is an insulated joint with a permissive mast for each
direction, in the nearer of the two places, and it is named by its milepost: at 61.5 the masts are 615WA and
616EA, and the block east of the joint is 616T. Throwaway. Run once; then tools/derive_model.py.

    uv run python prototypes/fileform2/abs.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
assert "831WA" in places["Corporal"]["mast"], "already run"

# Corporal to Sargent: one block, Corporal's 832T, from joint J3 of Corporal to joint J2 of Sargent.
c, s = places["Corporal"], places["Sargent"]
for kind, ids in (("irj", ["J6"]), ("section", ["S4"]), ("mast", ["831WA", "832EA"]), ("track circuit", ["833T", "834T"]),
                  ("block", ["834T"])):
    for i in ids:
        del c[kind][i]
for kind, ids in (("irj", ["J1"]), ("section", ["S1"]), ("mast", ["833WA", "834EA"]), ("track circuit", ["835T", "836T"]),
                  ("block", ["836T"])):
    for i in ids:
        del s[kind][i]
c["section"]["S1"]["b"] = {"at": "Sargent", "irj": "J2", "end": "left"}
c["block"]["832T"]["track circuits"] = ["832T"]
s["irj"]["J2"]["left"] = {"at": "Corporal", "section": "S1", "end": "b"}


def free(things, letter):
    n = 1 + max(int(k[len(letter):]) for k in things if k.startswith(letter) and k[len(letter):].isdigit())
    return f"{letter}{n}"


def ref(here, place, **what):
    return what if place == here else {"at": place, **what}


def signals(west, section, east, joint, posts):
    """The section `section` of the place `west` runs to the joint `joint` of the place `east`. `posts` is the
    intermediate signals from the west: (milepost in tenths, the place that holds it)."""
    first = places[west]["section"][section]
    far = next(k for k in "ab" if first[k].get("at") == east and first[k].get("irj") == joint)
    tags = first["tags"]
    at, sec, end = west, section, far                    # the open east end of the last section made
    for tenths, host in posts:
        p = places[host]
        j, new = free(p["irj"], "J"), free(p["section"], "S")
        w, e, t = f"{tenths}WA", f"{tenths + 1}EA", f"{tenths + 1}T"
        places[at]["section"][sec][end] = ref(at, host, irj=j, end="left")
        p["irj"][j] = {"left": ref(host, at, section=sec, end=end), "right": {"section": new, "end": "a"}, "masts": [w, e]}
        p["mast"][w] = {"kind": "PERMISSIVE", "direction": "left", "heads": 1}
        p["mast"][e] = {"kind": "PERMISSIVE", "direction": "right", "heads": 1}
        p["section"][new] = {"a": {"irj": j, "end": "right"}, "b": None, "tags": list(tags)}
        p["track circuit"][t] = {"on": {"section": new}, "detector": "current-sensing"}
        p["block"][t] = {"track circuits": [t]}
        at, sec, end = host, new, "b"
    places[at]["section"][sec][end] = ref(at, east, irj=joint, end="left")
    places[east]["irj"][joint]["left"] = ref(east, at, section=sec, end=end)
    return at, sec


signals("Coyote", "S1", "Morgan Hill North", "J1",
        [(615, "Coyote"), (631, "Coyote"), (647, "Morgan Hill North"), (665, "Morgan Hill North")])
signals("Morgan Hill South", "S1", "Gilroy Caltrain Yard", "J1", [(723, "Morgan Hill South"), (745, "Gilroy Caltrain Yard")])
signals("Sargent", "S2", "Logan", "J1", [(855, "Sargent"), (875, "Logan")])
signals("Watsonville Junction", "S1", "Castroville", "J1",
        [(1001, "Watsonville Junction"), (1023, "Watsonville Junction"), (1045, "Castroville")])

# The platform of Morgan Hill, at 67.5, is in the last block before Morgan Hill North.
mh = places["Morgan Hill North"]
east = next(k for k, v in mh["section"].items() if v["b"] == {"irj": "J1", "end": "left"})
line = design["layout"]["subdivision"]["Coast"]["line"]["Coast"]
line["stations"]["Morgan Hill"]["platforms"]["P14"]["sections"] = [{"at": "Morgan Hill North", "section": east}]
FILE.write_text(json.dumps(design, indent=1) + "\n")
