"""Throwaway: for each switch point in a CATS file, walk outward along each leg and
say whether every way in is governed by a signal facing the switch, and whether the
track between the switch and those signals is detected.

    python3 cats_legs.py seth-cats-41.xml StagingLogix8.xml

A signal on a section edge governs entry into that section through that edge, so a
signal on our side of a crossing faces the switch we started from.
"""
import sys
from cats_topo import load, blocks, SEG, OPP, D

root, cells, user = load(sys.argv[1], sys.argv[2])
find, name, _ = blocks(cells)


def block_of(x, y, e):
    bs = name.get(find((x, y, e)))
    if not bs:
        return ("?", False)
    b = bs[0]
    return (b.get("NAME"), b.find("OCCUPIEDSPEC") is not None)


def neighbour(x, y, e):
    sh = cells[(x, y)]["edges"][e].find("SHARED")
    if sh is not None:
        n = (int(sh.get("X")), int(sh.get("Y")))
    else:
        n = (x + D[e][0], y + D[e][1])
    if n not in cells or OPP[e] not in cells[n]["edges"]:
        return None
    return n


def walk(x, y, e):
    """Returns (signals, ends, undetected block names) for one leg."""
    sigs, ends, dark = [], [], set()
    seen, todo = set(), [(x, y, e)]
    while todo:
        cx, cy, ce = todo.pop()
        if (cx, cy, ce) in seen:
            continue
        seen.add((cx, cy, ce))
        bn, det = block_of(cx, cy, ce)
        if not det:
            dark.add(bn)
        edge = cells[(cx, cy)]["edges"][ce]
        sig = edge.find("SECSIGNAL")
        n = neighbour(cx, cy, ce)
        if sig is not None:
            ab = block_of(n[0], n[1], OPP[ce]) if n else ("end", False)
            sigs.append(((sig.text or "").strip(), ab))
            continue
        if n is None:
            ends.append(bn)
            continue
        for t in cells[n]["tracks"]:
            a, b = SEG[t]
            if OPP[ce] in (a, b):
                todo.append((n[0], n[1], b if a == OPP[ce] else a))
    return sigs, ends, dark


def label(sp):
    for tag in ("ROUTECOMMAND", "ROUTEREQUEST", "SELECTEDREPORT"):
        for r in sp.iter(tag):
            i = r.find("IOSPEC")
            if i is not None:
                a = f'{i.get("JMRIPREFIX")}{i.get("DECADDR")}'
                return user.get(a, a)
    return "-"


rows = []
for (x, y), c in sorted(cells.items()):
    for en, e in c["edges"].items():
        sp = e.find("SWITCHPOINTS")
        if sp is None:
            continue
        motor = sp.find(".//ROUTECOMMAND") is not None
        fascia = sp.find(".//ROUTEREQUEST") is not None
        spur = sp.get("SPUR") == "true"
        kind = ("dual" if not spur else "locked") if motor and fascia else (
            "motor,no fascia" if motor else "no motor")
        legs = [("C", en)] + [("leg", r.get("ROUTEID")) for r in sp.findall("ROUTEINFO")]
        print(f"\n({x},{y}) {label(sp)}  [{kind}{', SPUR' if spur else ''}]  in {block_of(x, y, en)}")
        holes = 0
        for ln, le in legs:
            if le not in c["edges"]:
                print(f"   {ln:3} {le}: no such edge")
                continue
            sigs, ends, dark = walk(x, y, le)
            hole = bool(dark)  # a detected dead end is the switch's own covering circuit
            holes += hole
            print(f"   {ln:3} {le:6} signals={[s for s, _ in sigs]} "
                  f"approach={[('' if d else 'UNDETECTED ') + b for _, (b, d) in sigs]} "
                  f"ends={ends} undetected={sorted(dark)} {'OPEN' if hole else 'ok'}")
        rows.append((kind, spur, holes))

print("\nSummary: kind, switches, switches with at least one open leg")
for k in sorted(set(r[0] for r in rows)):
    rs = [r for r in rows if r[0] == k]
    print(f"  {k:16} {len(rs):3} {sum(1 for r in rs if r[2]):3}")
