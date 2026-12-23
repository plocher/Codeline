#!/usr/bin/env python3
"""Comparison of the two chains (docs/Roadmap.md, M4): the routes of each of SPCoast's seven places.

The as-built chain's routes are the `route` records of a place's station file
(tools/station_file.py, from tools/spcoast.layout.json). The new chain's are the routes of
the derived part of tools/spcoast.design.json (tools/derive_model.py, File Form 6.4).

A route is known by its mast and the position of each switch it runs over, a gang written as
its leader. Compared, for a route that both chains have:

  * its blocks: the as-built `clears` is the derived blocks, in order, and then at most the one
    circuit beyond the route's end, which in the data model is the route's tail;
  * its signals: the as-built `levers` are the signals of the derived sections;
  * its approach.

Every difference is in DIFFERENCES below with its kind: an improvement of the new chain, with
the ruling or the issue that makes it one, or a difference that waits for the owner's ruling,
with its issue. A difference that is not in the list fails, and so does an entry of the list
that is no longer a difference. A fault of the new chain is fixed, never listed.

Not compared, because the derived part does not hold it: the direction of each signal's lever,
the indications a mast presents, the indication ceilings.

Run from the repository root: uv run python scenarios/compare_routes.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import station_file  # noqa: E402

AS_BUILT = ROOT / "tools" / "spcoast.layout.json"
DESIGN = json.loads((ROOT / "tools" / "spcoast.design.json").read_text())
PLACES = ["Christopher", "Corporal", "GCaltrain", "Gilroy", "Luchessa", "Sargent", "Watsonville"]

AGAINST = ("improvement", "A way that leaves against a track's current of traffic is a route: trains can run against it "
           "(docs/DataModel.md 3.3, `Double`). The derived part names the block in `against`, for which "
           "docs/FileForm.md has no field. The as-built chain drops the route: issue 65.")
LOCKED = ("improvement", "A locked switch is locked only at normal, so a way over it from its common end to its "
          "reverse end can never hold and is no route (docs/FileForm.md 6.4, issue 67). The as-built chain "
          "writes the route.")
CEILING = ("waits", "The as-built chain drops a route whose indication ceiling (RESTRICTING, from a switch's "
           "IndicationCeiling) is no indication that its mast presents. The derived part holds no ceiling and "
           "has the route: issue 69.")
APPROACH = ("waits", "The block in rear of the mast is read by another place's field unit. The as-built chain "
            "gives the route no approach; the derived part names that block: issue 70.")

# (place, what differs, the route's mast, its switches) -> (kind, the ruling or the issue)
DIFFERENCES = {
    ("Christopher", "only derived", "814EABC", "813:NORMAL 815:REVERSE"): AGAINST,
    ("Christopher", "only derived", "814WA", "813:REVERSE"): AGAINST,
    ("Christopher", "only derived", "816EA", "815:NORMAL"): AGAINST,
    ("Christopher", "only derived", "816WAB", "813:NORMAL 815:REVERSE"): AGAINST,
    ("Christopher", "only derived", "818WAB", "813:NORMAL 815:NORMAL 817:NORMAL"): AGAINST,
    ("Corporal", "only derived", "830WAB", "829:REVERSE"): AGAINST,
    ("Luchessa", "only derived", "784EAB", "783:NORMAL 795:NORMAL 799:NORMAL"): AGAINST,
    ("Luchessa", "only derived", "784EC", "795:REVERSE 799:NORMAL"): AGAINST,
    ("Watsonville", "only derived", "838EAB", "837:NORMAL"): AGAINST,

    ("Christopher", "only as-built", "814EABC", "813:REVERSE"): LOCKED,
    ("Christopher", "only as-built", "818WAB", "817:REVERSE"): LOCKED,
    ("Sargent", "only as-built", "836WAB", "835:REVERSE"): LOCKED,

    ("Corporal", "only derived", "828WA", "827:REVERSE"): CEILING,
    ("Gilroy", "only derived", "778EC", "781:REVERSE"): CEILING,
    ("Gilroy", "only derived", "778WC", "777:REVERSE"): CEILING,
    ("Luchessa", "only derived", "784EC", "795:REVERSE 799:REVERSE"): CEILING,

    ("Christopher", "approach - / Luchessa:786T", "814EABC", "813:NORMAL 815:NORMAL 817:NORMAL"): APPROACH,
    ("Corporal", "approach - / Christopher:819T", "828EA", "827:NORMAL 829:NORMAL"): APPROACH,
    ("Corporal", "approach - / Christopher:820T", "830EAB", "829:REVERSE"): APPROACH,
    ("Gilroy", "approach - / GCaltrain:776T", "778EAB", "777:NORMAL 781:NORMAL"): APPROACH,
    ("Luchessa", "approach - / Gilroy:779T", "784EAB", "783:NORMAL 795:NORMAL 799:REVERSE"): APPROACH,
    ("Luchessa", "approach - / Gilroy:779T", "784EAB", "783:REVERSE"): APPROACH,
    ("Watsonville", "approach - / Sargent:838T", "838EAB", "837:REVERSE"): APPROACH,
}

failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


def key(mast: str, switches: dict) -> tuple:
    return mast, " ".join(f"{s}:{p}" for s, p in sorted(switches.items()))


def name(ref) -> str:
    return ref if isinstance(ref, str) else f"{ref['at']}:{ref['block']}"


def as_built(place: str) -> dict:
    """The station file's routes: (mast, switches) -> clears, levers, approach."""
    lines, problems = station_file.build(AS_BUILT, place)
    if problems:
        print(f"        {place}: {problems}")
    records = [l.split() for l in lines if not l.startswith("#")]
    leader = {r[1]: next(f.split("=")[1] for f in r if f.startswith("follows=")) for r in records if r[0] == "follower"}
    routes = {}
    for r in records:
        if r[0] != "route":
            continue
        f = dict(x.split("=", 1) for x in r[2:])
        switches = {}
        for a in f["align"].split(","):
            sw, position, _ = a.split(":")
            switches[leader.get(sw, sw)] = position
        routes[key(f["mast"], switches)] = {
            "blocks": f["clears"].split(","), "signals": [x.split(":")[0] for x in f["levers"].split(",")],
            "approach": f["approach"]}
    return routes


def derived(place: str) -> dict:
    routes = {}
    for mast, rs in DESIGN["derived"]["places"].get(place, {}).get("route", {}).items():
        for r in rs:
            switches = {s: p for sec in r["sections"] for s, p in sec["switches"].items()}
            routes[key(mast, switches)] = {
                "blocks": [name(b) for sec in r["sections"] for b in sec["blocks"]],
                "signals": [sec["signal"] for sec in r["sections"]],
                "approach": name(r["approach"]) if "approach" in r else "-"}
    return routes


found, both = set(), 0
for place in PLACES:
    old, new = as_built(place), derived(place)
    for k in old.keys() - new.keys():
        found.add((place, "only as-built", *k))
    for k in new.keys() - old.keys():
        found.add((place, "only derived", *k))
    for k in old.keys() & new.keys():
        both += 1
        o, n = old[k], new[k]
        if o["blocks"][:len(n["blocks"])] != n["blocks"] or len(o["blocks"]) - len(n["blocks"]) > 1:
            found.add((place, f"blocks {','.join(o['blocks'])} / {','.join(n['blocks'])}", *k))
        if o["signals"] != n["signals"]:
            found.add((place, f"signals {','.join(o['signals'])} / {','.join(n['signals'])}", *k))
        if o["approach"] != n["approach"]:
            found.add((place, f"approach {o['approach']} / {n['approach']}", *k))

for d in sorted(found - DIFFERENCES.keys()):
    check(False, f"{d[0]}: {d[1]}, route {d[2]} over {d[3]}: a difference that is not recorded")
for d in sorted(DIFFERENCES.keys() - found):
    check(False, f"{d[0]}: {d[1]}, route {d[2]} over {d[3]}: recorded, and no longer a difference")
check(both == 41, f"{both} routes are in both chains, with the same blocks, signals and approach but for the list")
for kind, why in (AGAINST, LOCKED, CEILING, APPROACH):
    n = sum(1 for d in found if DIFFERENCES.get(d) == (kind, why))
    print(f"        {n:2} {'improvements' if kind == 'improvement' else 'wait for a ruling'}: {why}")

if failures:
    print(f"\n{failures} failure(s)")
    sys.exit(1)
print("\ncompare_routes: PASS")
