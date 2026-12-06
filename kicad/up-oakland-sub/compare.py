#!/usr/bin/env python3
"""Compare the Radum wye as the KiCad importer reads it from this sheet with the same wye as tools/cats_import.py
reads it from the CATS files, row by row.

    uv run python kicad/up-oakland-sub/compare.py KICAD.layout.json CATS.layout.json --interlocking Radum
    uv run python kicad/up-oakland-sub/compare.py KICAD.layout.json CATS.layout.json --interlocking Hearst \
        --switches F039,F038 --circuits "OS.F039,OD.Hearst Main"

With no option it compares the Radum wye. For another segment, name its switches and its track circuits; its masts
are those of the switches' signals, heads AB, A and B.

Both files are Layout Data Model Files (given and relations; derived is not read). Row ids differ by source (a KiCad
UUID, a CATS grid cell), so every reference is first rewritten to a name both sides share:

    joint(F044.AB).governed     a signal joint, by its mast
    joint(Radum.Sand.R).A       a plain joint, by the switch leg it stands on
    end(...)                    an end of track, by what it stands on
    sign                        a regime sign (which one does not matter: see README.md)

and the interlocking's name is dropped. A mast is known by its signal and its head letters, never by its name
(the owner, 2026-12-05: nothing depends on a mast symbol's Value): `F043.AB` below means the mast of signal F043
with heads A and B, whatever each side calls it (F043.AB in the CATS import, F043WAB on the sheet). Then each item of the worksheet (docs/research/seth-cats-41/
KICAD-wye-worksheet.md, section 4) is printed once when the two sides agree and twice, marked, when they do not.
Exit status is 0 always: this is a report, and README.md explains each difference.
"""
import argparse
import json
import re

SWITCHES = ["F044", "NI020", "F043", "Radum.Sand", "Radum.Lead"]
MASTS = [f"{s}.{h}" for s in SWITCHES[:3] for h in ("AB", "A", "B")]
CIRCUITS = ["OS.F044", "OS.NI020", "OS.F043", "OD.South Leg Wye", "OD.East Leg Wye", "OD.West Leg Wye", "OD.Stockton",
            "OD.North Back", "OD.Pleasanton"]
OFF_SHEET = re.compile(r"^(STAGING|NCRY|F039|OS\.F039|SG\.)")        # the CATS file goes on where this sheet stops


class Side:
    def __init__(self, path, interlocking=None):
        model = json.load(open(path, encoding="utf-8"))
        self.others = [f"{n}:" for n in model["interlockings"]]            # track joined across sheets names the other's pins
        if interlocking:
            self.name, self.ix = interlocking, model["interlockings"][interlocking]
        else:
            (self.name, self.ix), = model["interlockings"].items()
        self.appliances = self.ix["appliances"]
        self.track = self.ix["track"]
        self.alias, self.actual = {}, {}                                 # a mast's own name <-> signal.heads
        for name, a in self.appliances.items():
            g = a.get("given", {})
            if g.get("Appliance") == "mast" and g.get("signal") and g.get("heads"):
                known = f"{g['signal']}.{g['heads'].replace(',', '')}"
                self.alias[name], self.actual[known] = known, name
        self.label = {}
        for row in self.track.get("joints", []):
            rel = row["relations"]
            if rel.get("mast"):
                self.label[row["id"]] = f"joint({self.bare(rel['mast'])})"
        for row in self.track.get("policies", []):
            self.label[row["id"]] = "sign"
        for row in self.track.get("joints", []):                         # a plain joint: by the switch leg on one side
            if row["id"] not in self.label:
                legs = sorted(self.bare(r) for side in ("A", "B") for r in row["relations"].get(side, []) if self.is_port(r))
                self.label[row["id"]] = f"joint({legs[0]})" if legs else f"joint({row['id']})"
        for row in self.track.get("ends", []):
            self.label[row["id"]] = "end"

    def bare(self, ref):
        ref = ref.split(":", 1)[1] if ref.startswith(tuple(self.others)) else ref
        return self.alias.get(ref, ref)

    def is_port(self, ref):
        return self.bare(ref).rsplit(".", 1)[0] in self.appliances and ref.rsplit(".", 1)[-1] in ("C", "N", "R")

    def ref(self, r):
        """A reference as both sides can say it; None for a sign (compared apart) and for what is off this sheet."""
        r = self.bare(r)
        head, _, pin = r.rpartition(".")
        if head in self.label:
            return None if self.label[head] == "sign" else f"{self.label[head]}.{pin}"
        return None if OFF_SHEET.match(r) else r

    def refs(self, rs):
        return sorted({x for r in rs or [] if (x := self.ref(r))})

    def relations(self, rel):
        return {k: (self.refs(v) if isinstance(v, list) else self.bare(v)) for k, v in rel.items()}


def show(title, kicad, cats):
    if kicad == cats:
        print(f"  same   {title}: {json.dumps(kicad, sort_keys=True)}")
    else:
        print(f"  DIFF   {title}")
        print(f"           KiCad: {json.dumps(kicad, sort_keys=True)}")
        print(f"           CATS:  {json.dumps(cats, sort_keys=True)}")
    return kicad == cats


def main():
    global SWITCHES, MASTS, CIRCUITS
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("kicad")
    ap.add_argument("cats")
    ap.add_argument("--switches", help="comma list; the first three of the wye have masts, here every one named has")
    ap.add_argument("--circuits", help="comma list")
    ap.add_argument("--placed", help="a JSON file of switches, masts and circuits, as kicad/draw_cats_segment.py --placed writes")
    ap.add_argument("--interlocking", help="the KiCad file's interlocking to compare, when it holds more than one")
    a = ap.parse_args()
    wye = not (a.switches or a.circuits or a.placed)
    if a.placed:
        placed = json.load(open(a.placed, encoding="utf-8"))
        SWITCHES, MASTS, CIRCUITS = placed["switches"], placed["masts"], placed["circuits"]
    elif not wye:
        SWITCHES = [s for s in (a.switches or "").split(",") if s]
        MASTS = [f"{s}.{h}" for s in SWITCHES for h in ("AB", "A", "B")]
        CIRCUITS = [s for s in (a.circuits or "").split(",") if s]
    k, c = Side(a.kicad, a.interlocking), Side(a.cats)
    same = total = 0

    def both(title, get):
        nonlocal same, total
        total += 1
        same += show(title, get(k), get(c))

    def appliance(side, name, part):
        a = side.appliances.get(side.actual.get(name, name))
        if a is None:
            return "no such appliance"
        return a.get("given", {}) if part == "given" else side.relations(a.get("relations", {}))

    print("Switches: the three legs")
    for s in SWITCHES:
        both(f"{s} legs", lambda side: appliance(side, s, "relations"))
    print("Switches: what is stated about them")
    for s in SWITCHES:
        both(f"{s} given", lambda side: appliance(side, s, "given"))
    print("Masts: Kind, Style, signal, heads")
    for m in MASTS:
        both(f"{m} given", lambda side: appliance(side, m, "given"))
    print("Masts: facing")
    for m in MASTS:
        both(f"{m} facing", lambda side: appliance(side, m, "relations"))
    print("Signal joints: governed side, approach side, mast")
    for m in MASTS:
        def joint(side):
            rows = [r for r in side.track["joints"] if side.bare(r["relations"].get("mast", "")) == m]
            return [{"Kind": r["given"].get("Kind"), **side.relations(r["relations"])} for r in rows]
        both(f"joint({m})", joint)
    print("Plain joints and ends on the spurs")
    for s in ("Radum.Sand", "Radum.Lead") if wye else ():
        def spur(side):
            out = []
            for r in side.track["joints"]:
                if side.label[r["id"]] == f"joint({s}.R)":
                    sides = sorted(json.dumps(v) for v in side.relations(r["relations"]).values())
                    out.append({"Kind": r["given"].get("Kind"), "faces": sides})
            for r in side.track.get("ends", []):
                if any(side.ref(x) and side.ref(x).startswith(f"joint({s}.R)") for v in r["relations"].values() for x in v):
                    out.append({"end": r["given"].get("Kind")})
            return out
        both(f"spur of {s}", spur)
    print("Track circuits: what each marker stands on")
    for t in CIRCUITS:
        both(f"{t}", lambda side: appliance(side, t, "relations"))
    print("Track circuits: what is stated about them")
    for t in CIRCUITS:
        both(f"{t} given", lambda side: appliance(side, t, "given"))
    print("Ends of the three tracks that leave the sheet")
    for t, at in (("Stockton", "OD.Stockton.TC"), ("North Back", "OD.North Back.TC"), ("Hearst", "Radum.Lead.C")) if wye else ():
        def end(side):
            return sorted(r["given"].get("Kind") for r in side.track.get("ends", [])
                          if any(side.bare(x) == at for v in r["relations"].values() for x in v))
        both(f"end toward {t}", end)
    print("Regime signs, houses, office")
    def signs(side):
        """The regime signs on the wye's own nets: a net that holds one of its circuits' markers or switches' legs."""
        here = {f"{c}.TC" for c in CIRCUITS} | {f"{s}.{leg}" for s in SWITCHES for leg in "CNR"}
        return sum(1 for r in side.track.get("policies", []) if r["given"].get("Kind") == "GCOR_RULE_10"
                   and any(side.bare(x) in here for x in r["relations"].get("track", [])))
    both("GCOR_RULE_10 signs on these nets", signs)
    both("houses", lambda side: sorted(side.ix.get("houses", {})))
    both("interlocking", lambda side: side.name)
    print(f"\n{same} of {total} comparisons agree.")


if __name__ == "__main__":
    main()
