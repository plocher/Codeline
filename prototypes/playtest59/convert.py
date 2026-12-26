"""The converter. Throwaway, beside the playtest of issue 59 (plocher/Codeline).

It reads the imported SPCoast (tools/spcoast.layout.json, schema layout-model
v0.0.1) and writes the stated part of the trial form (docs/FileForm.md) for
whole interlockings. The hand-written example was wrong four times where SPCoast
was right; this replaces the hand.

The result that matters is the list it prints last: what SPCoast states that
the trial form has no place for, and what the trial form expects that SPCoast
does not state. took() records each at the line that met it.

    uv run python prototypes/playtest59/convert.py [PLACE ...] > out.design.json
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
SRC = json.loads((ROOT / "tools/spcoast.layout.json").read_text())
ILS = SRC["interlockings"]
WANT = sys.argv[1:] or ["Corporal", "Sargent"]

_took = {}
NO_PLACE = "SPCoast states it, and the trial form has no place for it"
MISSING = "the trial form expects it, and SPCoast does not state it"
READING = "a reading that could go two ways"


def took(kind, fact):
    _took.setdefault(kind, [])
    if fact not in _took[kind]:
        _took[kind].append(fact)


# ------------------------------------------------------------ the track graph
# SPCoast's track is a netlist: each port lists the other ports on its net.

parent = {}


def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(a, b):
    parent[find(a)] = find(b)


JOINTS = {}     # joint id -> (interlocking, record)
POLICIES = {}   # marker id -> its given
INDUSTRY = set()
END_BY_ID = {}  # an end of track with no name: id -> (interlocking, record)
for il, rec in ILS.items():
    for name, a in rec["appliances"].items():
        for port, others in (a.get("relations") or {}).items():
            if isinstance(others, list):
                for o in others:
                    union(f"{il}:{name}.{port}", o)
    for group in ("joints", "ends", "policies"):
        for t in rec["track"].get(group, []):
            me = t.get("name") or t["id"]
            if group == "joints":
                JOINTS[t["id"]] = (il, t)
            if group == "policies":
                POLICIES[t["id"]] = t["given"]
            if group == "ends" and t["given"].get("Kind") == "INDUSTRY":
                INDUSTRY.add(t["name"])
            if group == "ends" and "name" not in t:
                END_BY_ID[t["id"]] = (il, t)
            for port, others in t["relations"].items():
                if isinstance(others, list):
                    for o in others:
                        union(f"{me}.{port}", o)

NETS = {}
for node in list(parent):
    NETS.setdefault(find(node), set()).add(node)


def split(node):
    """A port as (owner, port). The owner is `Place:name` or a uuid."""
    owner, _, port = node.rpartition(".")
    return owner, port


def kind_of_owner(owner):
    """What a port belongs to: (kind, place, name)."""
    if owner in JOINTS:
        return ("irj", JOINTS[owner][0], owner)
    if owner in END_BY_ID:
        il, e = END_BY_ID[owner]
        if e["given"]["Kind"] == "NEXT_CP":
            return ("next", il, e["given"]["Interlocking"])
        return ("bumper", il, end_name(e))
    if ":" not in owner:
        return ("policy", None, owner)
    place, name = owner.split(":", 1)
    a = ILS[place]["appliances"].get(name)
    if a is None:
        return ("bumper", place, name)
    if a["given"]["Appliance"] == "switch":
        return ("derail" if "derail" in a["given"].get("Style", "") else "switch", place, name)
    return (a["given"]["Appliance"], place, name)


def end_name(e):
    """An end's name, or for one without, the name of the track circuit it stands in."""
    if "name" in e:
        return e["name"].split(":", 1)[1]
    return next(iter(e["derived"]["circuits"].values())).split(":", 1)[1]


ENDS = {"C": "common", "N": "normal", "R": "reverse"}


class Net:
    def __init__(self, nodes):
        self.conns, self.track, self.track_place, self.boundary = [], None, None, set()
        self.policies, self.industry = [], False
        for node in sorted(nodes):
            owner, port = split(node)
            kind, place, name = kind_of_owner(owner)
            if kind in ("switch", "derail"):
                self.conns.append((kind, place, name, ENDS[port]))
            elif kind == "irj":
                self.conns.append(("irj", place, name, port))
            elif kind == "policy":
                self.policies.append(POLICIES.get(owner, {}))
            elif kind == "next":
                took(NO_PLACE, f"An end of the layout that names the next interlocking beyond it ({name}, "
                     f"off the layout, at {place}).")
            elif kind == "bumper":
                self.industry = self.industry or owner in INDUSTRY
                self.conns.append(("bumper", place, name, None))
                self.track, self.track_place = self.track or name, self.track_place or place
            elif kind == "track_circuit" and port == "TC":
                self.track, self.track_place = name, place
            elif kind == "track_circuit":
                self.boundary.add((place, name))
        bumpers = [c for c in self.conns if c[0] == "bumper"]
        if bumpers and len(self.conns) - len(bumpers) >= 2:
            # the "end" joins two sheets: one named track from one place to the next, and no bumper
            took(READING, "An end of track that two sheets both draw (Beet Loader 1, between switch 1 of "
                 "Corporal and switch 1 of Sargent) is where the sheets join, and no bumper. It became one "
                 "track with that name, given to the first of the two places by name.")
            self.conns = [c for c in self.conns if c[0] != "bumper"]
            self.track_place = min(c[1] for c in bumpers)


NET_OF = {}
for root, nodes in NETS.items():
    net = Net(nodes)
    for node in nodes:
        NET_OF[node] = net


# ------------------------------------------------------------------ a place

def x_of(place, kind, name):
    g = ILS[place]["geometry"]
    if kind == "irj":
        return next((m["at"]["x"] for m in g["markers"] if m.get("row") == name), None)
    return g["appliances"].get(name, {}).get("at", {}).get("x")


def joint_names(place):
    """SPCoast's joints have no names. J1, J2, ... from left to right on the sheet."""
    took(MISSING, "The name of an insulated joint. SPCoast's joints are rows with an id. The converter "
         "names them J1, J2, ... from left to right on the sheet of their interlocking.")
    mine = [jid for jid, (il, _) in JOINTS.items() if il == place]
    mine.sort(key=lambda j: (x_of(place, "irj", j) is None, x_of(place, "irj", j) or 0, j))
    return {jid: f"J{i + 1}" for i, jid in enumerate(mine)}


NAMES = {}


def jname(jid):
    place = JOINTS[jid][0]
    if place not in NAMES:
        NAMES[place] = joint_names(place)
    return NAMES[place][jid]


def connection(here, me, net):
    """What a record at `here` writes for the thing on the other side of one of its ends."""
    def at(place, ref):
        return ref if place == here else {"at": place, **ref}

    if net.track:
        if net.track_place == here:
            return net.track
        return {"at": net.track_place, "track": net.track}
    others = [c for c in net.conns if c != me]
    if len(others) != 1:
        if others:
            took(READING, f"A net with {len(net.conns)} ends and no track circuit to name it "
                 f"({', '.join(str(c[2])[:12] for c in net.conns)}). Nothing was written for it.")
        return None
    kind, place, name, end = others[0]
    if kind == "irj":
        return at(place, {"irj": jname(name)})
    if kind == "bumper":
        return at(place, {"bumper": name})
    return at(place, {kind: name, "end": end})


def hand_of(place, name):
    """LH or RH, standing at the points and looking toward the frog (Data Model 3.4), and whether the
    switch is facing for a reader who goes from left to right. From the glyph's ports as it is placed:
    a mirror changes the hand, a rotation does not."""
    g = ILS[place]["geometry"]["appliances"].get(name)
    ports = SRC["layout"]["glyphs"].get((g or {}).get("glyph"), {}).get("ports")
    if not ports or not {"C", "N", "R"} <= set(ports):
        return None, None
    def placed(p):
        x, y = p["x"], p["y"]
        if g.get("mirror") == "x":
            y = -y
        if g.get("mirror") == "y":
            x = -x
        for _ in range(int(g.get("rotation", 0)) // 90 % 4):
            x, y = y, -x
        return x, y
    c, n, r = placed(ports["C"]), placed(ports["N"]), placed(ports["R"])
    cross = (n[0] - c[0]) * (r[1] - c[1]) - (n[1] - c[1]) * (r[0] - c[0])     # y grows downward
    return ("RH" if cross > 0 else "LH"), n[0] > c[0]


STYLES = {"powered": ("DISPATCHER", "POWER"), "powered, spring": ("DISPATCHER", "SPRING"),
          "dual": ("DUAL", "POWER"), "lock": ("LOCKED", "POWER"), "local": ("CREW", "POWER"),
          "manual": ("CREW", "MANUAL")}


def convert_place(place):
    rec = ILS[place]
    out = {k: {} for k in ("block", "bumper", "derail", "house", "irj", "maintainer call", "mast",
                           "signal", "switch", "track", "train order", "ladder")}
    field, office = {"lever": {}, "lamp": {}}, {"lever": {}, "lamp": {}}

    for name, a in sorted(rec["appliances"].items()):
        g, kind = a["given"], a["given"]["Appliance"]
        if kind == "switch":
            r = {}
            for port, end in ENDS.items():
                node = f"{place}:{name}.{port}"
                if node in NET_OF:
                    c = connection(place, (kind_of_owner(f"{place}:{name}")[0], place, name, end), NET_OF[node])
                    if c is not None:
                        r[end] = c
            style = g.get("Style", "")
            if "derail" in style:
                if a["relations"].get("switch"):
                    r["follows"] = a["relations"]["switch"].split(":", 1)[1]
                if "powered" in style:
                    r["switch.operation"] = "POWER"
                out["derail"][name] = r
            else:
                took(READING, "A switch's Style is one word for two facts. Read by the table of "
                     "tools/station_file.py: powered, powered+spring, dual, lock, local, manual.")
                auth, oper = STYLES.get(style, (None, None))
                if auth is None:
                    took(READING, f"Switch {place}:{name} has the Style {style!r}, which the table does not have.")
                else:
                    r["switch.authorization"], r["switch.operation"] = auth, oper
                took(READING, "`switch.hand`. Worked out from the ports of the switch's glyph as it is placed "
                     "(its `rotation` and `mirror`): the side of the reverse leg, standing at the points and "
                     "looking toward the frog.")
                hand, _ = hand_of(place, name)
                if hand:
                    r["switch.hand"] = hand
                out["switch"][name] = r
            if "IndicationCeiling" in g:
                n, _, rv = g["IndicationCeiling"].partition("/")
                r["switch.ceiling.normal"], r["switch.ceiling.reverse"] = n, rv
            if g.get("TC"):
                out["block"].setdefault(g["TC"], {"sections": []})["sections"].append({"switch": name})
                if g.get("Indication") not in (None, g["TC"] + "K"):
                    took(NO_PLACE, f"An indication name that is not the track circuit's with K: {g['Indication']}.")
        elif kind == "track_circuit":
            if g.get("Style") == "boundary":
                continue        # a detector at a joint: written on the joint
            out["block"][name] = {}
            out["track"][name] = {}
            net = NET_OF.get(f"{place}:{name}.TC")
            for pol in (net.policies if net else []):
                if pol.get("Kind") == "GCOR_RULE_9_14" and "Direction" in pol:
                    took(READING, "A marker of GCOR rule 9.14 with a Direction, on a track: written as the "
                         "`direction` of that track, its current of traffic. The name of the main track (`main`) "
                         "was not written.")
                    out["track"][name]["direction"] = pol["Direction"].lower()
            if g.get("Indication") not in (None, name + "K"):
                took(NO_PLACE, f"An indication name that is not the track circuit's with K: {g['Indication']}.")
        elif kind == "mast":
            m = {"kind": g["Kind"]}
            if g["Kind"] == "CONTROLLED":
                m["signal"] = g["signal"]
                out["signal"].setdefault(g["signal"], {})
            else:
                took(NO_PLACE, "The `signal` of a permissive mast (831 on 831WA). The trial form has the "
                     "loader make an automatic signal with the mast's own name.")
            m["direction"] = a["relations"]["facing"].lower()
            m["heads"] = g["heads"].split(",")
            took(NO_PLACE, "A mast's Style: single, double, dwarf. `form` could hold it; whether a dwarf "
                 "is a form is not stated.")
            out["mast"][name] = m
        elif kind == "lamp" and g.get("Style") == "maintainer_call":
            house = a["relations"]["house"].split(":", 1)[1]
            out["maintainer call"][name] = {"house": house}
        elif kind == "contact":
            field["lever"][name] = {}
            took(NO_PLACE, f"The milepost of a contact ({name} at {g.get('Milepost')}): a lever of a place's "
                 "`field` section has no fields.")
            if g.get("Indication"):
                took(READING, f"A contact with an indication ({name}, {g['Indication']}): written as a lever in "
                     "the `field` section; the office's lamp that shows it is stated where the machine has one.")
        elif kind == "train_order":
            out["train order"][name] = {"faces": sorted(a["derived"]["faces"])}
            took(NO_PLACE, "The Style of a train order board (single, double) and its Station; the faces and "
                 "the place say both.")
        else:
            took(NO_PLACE, f"An appliance of kind {kind!r} ({place}:{name}).")

    took(MISSING, "`signal.time` of a controlled signal. The owner: there is no default; 10 seconds was assumed.")
    for sig in out["signal"].values():
        sig["signal.time"] = 10000

    for hname, h in rec["houses"].items():
        out["house"][hname] = {}
        took(NO_PLACE, "A house's Kind (CONTROL_POINT) and its Milepost. The converter used the milepost "
             "for the station of the line.")

    for jid, (il, j) in JOINTS.items():
        if il != place:
            continue
        r, rel, kindj = {}, j["relations"], j["given"]["Kind"]
        sides = [p for p in rel if isinstance(rel[p], list)]
        masts = []
        if kindj == "IRJ_SIGNAL":
            mast = rel["mast"].split(":", 1)[1]
            masts = [mast]
            facing = rec["appliances"][mast]["relations"]["facing"]
            left, right = ("approach", "governed") if facing == "RIGHT" else ("governed", "approach")
        else:
            a_x = [x_of(c[1], c[0], c[2]) for c in NET_OF[f"{jid}.A"].conns if c[1] == place and c[2] != jid]
            b_x = [x_of(c[1], c[0], c[2]) for c in NET_OF[f"{jid}.B"].conns if c[1] == place and c[2] != jid]
            a_x, b_x = [x for x in a_x if x is not None], [x for x in b_x if x is not None]
            took(READING, "Which side of a joint is left. SPCoast's joints have sides A and B. Taken from "
                 "the sheet: the side whose neighbours lie at the lesser x is left; A where that fails.")
            a_left = not (a_x and b_x) or sum(a_x) / len(a_x) <= sum(b_x) / len(b_x)
            if not a_x and b_x:
                mex = x_of(place, "irj", jid)
                a_left = mex is None or mex <= sum(b_x) / len(b_x)
            if a_x and not b_x:
                mex = x_of(place, "irj", jid)
                a_left = mex is not None and sum(a_x) / len(a_x) <= mex
            left, right = ("A", "B") if a_left else ("B", "A")
            if "masts" in rel:
                masts = sorted(m.split(":", 1)[1] for m in rel["masts"].values())
        for word, side in (("left", left), ("right", right)):
            c = connection(place, ("irj", place, jid, side), NET_OF[f"{jid}.{side}"])
            if c is not None:
                r[word] = c
        if masts:
            r["masts"] = masts
        both = NET_OF[f"{jid}.{sides[0]}"].boundary & NET_OF[f"{jid}.{sides[1]}"].boundary
        if both:
            r["track circuits"] = sorted(n for _, n in both)
        out["irj"][jname(jid)] = r

    for e in rec["track"].get("ends", []):
        if e["given"]["Kind"] == "NEXT_CP":
            continue
        ename = end_name(e)
        net = NET_OF[f"{e.get('name') or e['id']}.EoT"]
        took(NO_PLACE, f"The Kind of an end of track ({e['given']['Kind']}).")
        if any(c[0] == "bumper" for c in net.conns):
            took(READING, "An end of track has a name in SPCoast. The name was given to the track that leads "
                 "to it, and the bumper took the same name.")
            out["bumper"][ename] = {"track": ename}
        if net.track_place == place:
            out["track"][ename] = {}
    for p in rec["track"].get("policies", []):
        if p["given"]["Kind"] == "LADDER":      # File Form 3.27: a ladder states the track where it starts
            out["ladder"][p["name"].split(":", 1)[1]] = {"start": p["derived"]["circuits"]["track"].split(":", 1)[1]}
            took(READING, "A LADDER marker states the track that it is placed on. SPCoast also holds the leg of "
                 "the switch behind it as its start (837.N) and its switches; the trial form derives the switches.")
        elif p["given"]["Kind"] != "GCOR_RULE_9_14":
            took(NO_PLACE, f"A marker on the track of kind {p['given']['Kind']}. It states the method on that "
                 "track; the trial form states the method as a band of the line, between stations.")

    for dv in rec["devices"]:
        g = dv["given"]
        if g["Appliance"] == "lamp" and g.get("Name") not in out["maintainer call"] \
                and not any(g.get("Name", "").startswith(bd + ".") for bd in out["train order"]):
            field["lamp"][g["Name"]] = {"shows": {"track circuit": g["Name"]}}
            took(READING, f"A lamp on the field unit's processor named after a track circuit ({g['Name']}). "
                 "Written as a lamp in the place's `field` section that shows that track circuit.")

    result = {k: v for k, v in out.items() if v}
    for word, section in (("field", field), ("office", office)):
        section = {k: v for k, v in section.items() if v}
        if section:
            result = {word: section, **result}
    return result


# -------------------------------------------------------------- level 4

def bit(route):
    """`Corporal/0x21/B1` as `0x21/8`. SPCoast counts A1 to A8 and B1 to B8."""
    _, chip, pin = route.split("/")
    m = re.fullmatch(r"([AB])(\d)", pin)
    if chip.startswith("D"):
        return chip             # a pin of the processor itself
    if not m:
        took(NO_PLACE, f"A pin that is not A1 to B8 on a chip ({route}).")
        return f"{chip}/{pin}"
    return f"{chip}/{(8 if m.group(1) == 'B' else 0) + int(m.group(2)) - 1}"


def wiring(bindings, chips):
    w = {}
    for t, b in sorted(bindings.items()):
        chips.add(b["route"].split("/")[1])
        if "sense" not in b:
            took(NO_PLACE, f"A binding with no sense: a {b.get('direction')} on {b['route']} (terminal {t}).")
        w[t] = bit(b["route"]) if b.get("sense", "low") == "low" else {"bit": bit(b["route"]), "sense": b["sense"]}
    return w


def field_processor(place):
    rec, chips, devices, elements = ILS[place], set(), [], []
    heads = {}
    for e in rec["encoders"]:
        mast = e["relations"]["appliance"].split(":", 1)[1]
        if rec["appliances"][mast]["given"]["Appliance"] == "train_order":
            elements.append({"type": "HEAD_" + e["given"]["Kind"],
                             "serves": {"at": place, "train order": mast, "face": e["relations"]["part"]},
                             "wiring": wiring(e["relations"]["bindings"], chips)})
            continue
        heads.setdefault(mast, []).append({"type": "HEAD_" + e["given"]["Kind"], "head": e["relations"]["part"],
                                           "wiring": wiring(e["relations"]["bindings"], chips)})
    for mast, els in sorted(heads.items()):
        devices.append({"type": "MAST", "serves": {"at": place, "mast": mast}, "elements": els})
    for dv in rec["devices"]:
        g, b = dv["given"], (dv.get("relations") or {}).get("bindings", {})
        kind, name = g["Appliance"], g.get("Name")
        if kind == "head":
            took(NO_PLACE, f"The Style of a head ({g['Style']}), a product name. The trial form states "
                 "the number of heads and the mast family.")
        elif kind == "mast":
            if b:
                took(NO_PLACE, f"A mast device with bindings of its own ({place}:{name}).")
        elif kind == "switch":
            a = rec["appliances"][name]["given"]
            if g.get("Style") != a.get("Style"):
                took(NO_PLACE, f"A switch's device has its own Style ({g.get('Style')!r}), which differs from "
                     f"the Style of the switch on the track plan ({a.get('Style')!r}).")
            w = wiring(b, chips)
            what = "derail" if "derail" in a.get("Style", "") else "switch"
            if "OCC" in w:
                devices.append({"type": "SWITCH_OS", "serves": [{"at": place, what: name},
                                {"at": place, "track circuit": a["TC"]}], "wiring": w})
            else:
                devices.append({"type": "SWITCH", "serves": {"at": place, what: name}, "wiring": w})
        elif kind == "track_circuit":
            e = {"type": "SENSOR", "serves": {"at": place, "track circuit": name}, "wiring": wiring(b, chips)}
            if "hold_ms" in g:
                e["holdoff.dropout_ms"] = int(g["hold_ms"])
            elements.append(e)
        elif kind == "lever" and g["Style"] == "train_order":
            board = dv["relations"]["appliance"].split(":", 1)[1]
            devices.append({"type": "TRAIN_ORDER_LEVER",
                            "serves": {"at": place, "train order control": board, "face": dv["relations"]["part"]},
                            "wiring": wiring(b, chips)})
        elif kind == "train_order_mast":
            pass        # the board itself: its faces are on the heads, the levers and the arms
        elif kind == "lamp" and any(name == f"{bd}.{f}" for bd, br in rec["appliances"].items()
                                    if br["given"]["Appliance"] == "train_order" for f in br["derived"]["faces"]):
            board, face = name.rsplit(".", 1)
            took(READING, f"A lamp named after a face of a train order board ({name}): written as a lamp of that "
                 "face's lever. SPCoast draws one lamp for a lever and does not say which colour it is.")
            elements.append({"type": "LAMP", "serves": {"at": place, "train order control": board, "face": face},
                             "wiring": wiring(b, chips)})
        elif kind == "lever":
            t = {"switch": ("SWITCH_LEVER", "switch control"), "lock": ("LOCK_LEVER", "lock control")}.get(g["Style"])
            if t is None:
                took(NO_PLACE, f"A lever of Style {g['Style']!r} on a field unit's processor.")
                continue
            if "Invert" in g:
                took(NO_PLACE, f"`Invert: {g['Invert']}` on a lever.")
            devices.append({"type": t[0], "serves": {"at": place, t[1]: name}, "wiring": wiring(b, chips)})
        elif kind == "lamp":
            ref = {"maintainer call": name} if rec["appliances"].get(name, {}).get("given", {}).get("Style") \
                == "maintainer_call" else {"lamp": name}
            elements.append({"type": "LAMP", "serves": {"at": place, **ref}, "wiring": wiring(b, chips)})
        elif kind == "contact":
            elements.append({"type": "CONTACT", "serves": {"at": place, "lever": name}, "wiring": wiring(b, chips)})
        else:
            took(NO_PLACE, f"A device of kind {kind!r} on a field unit's processor ({place}:{name}).")
    took(READING, "A terminal's sense. SPCoast states high or low on every binding. The converter wrote "
         "`sense` only on those that are high.")
    p = {"board": board_of(rec["relations"]["processor"]), "runs": [{"field unit": place}],
         "chips": chips_of(rec["relations"]["processor"])}
    if devices:
        p["devices"] = devices
    if elements:
        p["elements"] = elements
    return p


def board_of(pname):
    return SRC["layout"]["processors"][pname]["given"]["Board"]


def chips_of(pname):
    out = {}
    for addr, drv in sorted(SRC["layout"]["processors"][pname]["drivers"].items()):
        g = drv["given"]
        if g["IC"] == "GPIO":
            took(NO_PLACE, f"A pin of the processor stated as a driver with a Kind ({addr}: {g.get('Kind')}).")
            continue
        if "Kind" in g:
            took(NO_PLACE, f"The Kind of a chip ({g['IC']} as {g['Kind']}).")
        out[addr] = {"type": g["IC"]}
    return out


LEVERS = {"switch": ("SWITCH_LEVER", "switch control"), "lock": ("LOCK_LEVER", "lock control"),
          "signal": ("SIGNAL_LEVER", "signal control")}


def office_processors():
    out = {}
    for oname, o in SRC["officeUnits"].items():
        chips, devices, elements = set(), [], []
        col_place = {f"{oname}:{k}": v["derived"]["interlocking"] for k, v in o["columns"].items()}
        took(NO_PLACE, "The columns of a machine, and the column that each lever stands in.")
        for dv in o["devices"]:
            g, rel = dv["given"], dv.get("relations") or {}
            place = col_place.get(rel.get("column")) or rel.get("interlocking")
            if place not in WANT:
                continue
            b, name, style = rel.get("bindings", {}), g.get("Name"), g.get("Style")
            if g["Appliance"] == "lever" and style in LEVERS:
                if "UNUSED" in b:
                    took(NO_PLACE, "The UNUSED terminal of a lock lever.")
                    b = {k: v for k, v in b.items() if k != "UNUSED"}
                if any(str(v).startswith("!") for v in g.values()):
                    took(NO_PLACE, "An inverted indication on a lever (`!827WLK`).")
                devices.append({"type": LEVERS[style][0], "serves": {"at": place, LEVERS[style][1]: name},
                                "wiring": wiring(b, chips)})
            elif g["Appliance"] == "lever" and style == "maintainer_call":
                w = wiring(b, chips)
                elements.append({"type": "CONTACT", "serves": {"at": place, "maintainer call": name},
                                 "wiring": {"CONTACT": w["MCS"]}})
                elements.append({"type": "LAMP", "serves": {"at": place, "maintainer call": name},
                                 "wiring": {"LAMP": w["MCK"]}})
            elif g["Appliance"] == "lamp":
                took(NO_PLACE, "The colour of a lamp of the model board, and its Name (OS, TRACK, HBD).")
                src_place, _, ind = g["Indication"].partition(":")
                if src_place == place and ind.endswith("T1K"):
                    ref = {"at": place, "track lamp": ind[:-1]}
                elif re.fullmatch(r"\d+[A-Z]?TK", ind):
                    took(READING, "A lamp of the machine that shows a track circuit outside an OS section "
                         f"({g['Indication']}): written as the track lamp of the stretch of that name, at the line.")
                    ref = {"line": "Coast", "track lamp": ind[:-1]}
                else:
                    took(NO_PLACE, f"A lamp in the column of {place} that shows {g['Indication']}: an indication "
                         "of another interlocking, a traffic lamp by its own name, or an alarm. The converter "
                         "wrote it as a lamp of the place's `office` section, named by its indication.")
                    ref = {"at": place, "lamp": ind}
                elements.append({"type": "LAMP", "serves": ref, "wiring": wiring(b, chips)})
            elif g["Appliance"] == "selector":   # Parts 4: a knob and its pushbutton
                w = wiring({"BUTTON": b["BUTTON"]}, chips)
                chip = b["VALUE"]["route"].split("/")[1]
                chips.add(chip)
                w["VALUE"] = f"{chip}/VALUE"
                devices.append({"type": "SELECTOR_KNOB", "serves": {"at": place, "selector": name}, "wiring": w})
                took(NO_PLACE, "The range of a selector's knob (1 to 7). The trial form takes the upper limit "
                     "from the number of positions that the ladder gives.")
            elif g["Appliance"] == "button" or style == "code":
                elements.append({"type": "CONTACT", "serves": {"code": place}, "wiring": wiring(b, chips)})
            else:
                took(NO_PLACE, f"A device of a machine: {g['Appliance']} of Style {style!r} ({name}).")
        for e in o.get("encoders", []):
            if e["relations"]["appliance"].split(":", 1)[0] not in WANT:
                continue
            took(NO_PLACE, f"The three colours of a selector's knob ({e['relations']['appliance']}: "
                 f"{', '.join(sorted(e['relations']['bindings']))}), and what they show.")
        pname = o["relations"]["processor"]
        p = {"board": board_of(pname), "runs": [{"office": oname}],
             "chips": {c: t for c, t in chips_of(pname).items() if c in chips}}
        took(READING, "The chips of a machine: the converter wrote only those that the chosen places' devices use.")
        for cname, cl in SRC["layout"]["codelines"].items():
            if cl["relations"]["processor"] == pname:
                t = cl["relations"]["transport"]
                tr = SRC["layout"]["transports"][t]["given"]
                took(NO_PLACE, f"The name of a code line ({cname!r}); the trial form has the encoding's kind.")
                p["transports"] = {t: {"kind": tr["Kind"], "broker": tr["Broker"],
                                       "encodings": {cl["given"]["Kind"]: {"topic": cl["given"]["Topic"]}}}}
        if devices:
            p["devices"] = devices
        if elements:
            p["elements"] = elements
        out[oname] = p
    return out


def convert():
    lg = SRC["layout"]["given"]
    took(NO_PLACE, f"An era that is not a year ({lg['Era']!r}).")
    took(MISSING, "The subdivision and the line, the method of operation and the direction words. From the owner, "
         "not from the file: the Coast Division, CTC, left is West and right is East. The file's `stations` holds "
         "only Gilroy; the converter took the stations from the houses of the chosen places, at their mileposts.")
    took(NO_PLACE, "The labels of the main tracks where a sheet ends (SMT, SMT1, SMT2, NMT).")
    stations = []
    for place in WANT:
        mp = next((float(h["given"]["Milepost"]) for h in ILS[place]["houses"].values() if "Milepost" in h["given"]),
                  None)
        for st in SRC["layout"]["stations"].values():
            if st["relations"].get("interlocking") == place:
                mp = float(st["given"]["Milepost"])
        stations.append({"name": place, **({"milepost": mp} if mp is not None else {})})
    stations.sort(key=lambda s: s.get("milepost", 0))
    places = {p: convert_place(p) for p in WANT}
    line = {"stations": stations}
    mains, main_track = [], None
    took(READING, "Main track. The owner: the mains are the lines that run between interlockings, except the beet "
         "loader. Read as: a track with an end in each of two places, and no industry end. One between two "
         "stations is MT; two are Double where they carry a marker of GCOR rule 9.14 with a direction, else 2MT.")
    for a, b in zip(stations, stations[1:]):
        between = [n for n in set(NET_OF.values()) if n.track and not n.industry
                   and {c[1] for c in n.conns} == {a["name"], b["name"]}]
        if not between:
            continue
        current = any("Direction" in p for n in between for p in n.policies)
        kind = "MT" if len(between) == 1 else ("Double" if current else "2MT") if len(between) == 2 else None
        if kind is None:
            took(READING, f"{len(between)} tracks run between {a['name']} and {b['name']}; no band was written.")
            continue
        if mains and mains[-1]["is"] == kind and mains[-1]["to"] == {"station": a["name"]}:
            mains[-1]["to"] = {"station": b["name"]}
        else:
            mains.append({"from": {"station": a["name"]}, "to": {"station": b["name"]}, "is": kind})
        first = sorted(between, key=lambda n: n.track)[0]
        main_track = main_track or {"at": first.track_place, "track": first.track}
    if main_track:
        line["main track"] = main_track
    if mains:
        line["mains"] = mains
    for place, rec in places.items():       # office lamps that the machine has and no rule gives
        pass
    procs = {ILS[p]["relations"]["processor"]: field_processor(p) for p in WANT}
    procs.update(office_processors())
    for pname, p in procs.items():
        for part in p.get("elements", []):
            s = part["serves"]
            if "lamp" in s and "at" in s and {"office": pname} in p.get("runs", []):
                places[s["at"]].setdefault("office", {}).setdefault("lamp", {})[s["lamp"]] = {}
    return {
        "version": "0.1",
        "layout": {"name": SRC["layout"]["name"], "railroad": lg["Railroad"], "region": lg["Region"],
                   "era": lg["Era"], "rulebook": lg["Rulebook"], "directions": {"left": "West", "right": "East"},
                   "subdivision": {"Coast": {"method": {"is": "CTC"}, "line": {"Coast": line}}}},
        "places": places,
        "offices": {o: {} for o in SRC["officeUnits"]},
        "field units": {p: {"interlockings": [p]} for p in WANT},
        "processors": procs,
    }


if __name__ == "__main__":
    print(json.dumps(convert(), indent=1, ensure_ascii=False))
    print("\nWhat the converter could not carry from SPCoast to the trial form:\n", file=sys.stderr)
    for kind in (NO_PLACE, MISSING, READING):
        print(f"== {kind} ==", file=sys.stderr)
        for fact in _took.get(kind, []):
            print(f"  - {fact}", file=sys.stderr)
        print(file=sys.stderr)
