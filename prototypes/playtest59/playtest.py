"""The simulator playtest of issue 59 (plocher/Codeline). Throwaway.

It reads docs/examples/corporal.design.json and parts.json (docs/Parts.md,
transcribed) and simulates, at the Smart Appliance seam, the appliances that
CP Corporal's elements make: the turnout of switch 829, the sensors of 829T1
and 832T, and the masts with their HEAD_3MUX2A heads.

The result is the list it prints last: every fact it could not take from those
two sources. Each is recorded by took() at the line that needed it.

    uv run python prototypes/playtest59/playtest.py
"""

import json
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
DESIGN = json.loads((ROOT / "docs/examples/corporal.design.json").read_text())
PARTS = json.loads((HERE / "parts.json").read_text())

CATALOG = "taken from the Smart Appliance catalog (schema/, docs/clusters)"
OTHER = "taken from another document"
INVENTED = "invented"
READING = "a reading of Parts or the file form that could go two ways"
_took = {}


def took(kind, fact):
    _took.setdefault(kind, [])
    if fact not in _took[kind]:
        _took[kind].append(fact)


def schema(path):
    return json.loads((ROOT / "schema" / path).read_text())


# ---------------------------------------------------------------- the file

def key(ref):
    """A reference as (place, kind, name)."""
    kind = next(k for k in ref if k not in ("at", "office"))
    return (ref.get("at"), kind, ref[kind])


def placed_elements(processor):
    """Every element of a processor, with what it takes from its device."""
    out = []
    for e in processor.get("elements", []):
        out.append({"type": e["type"], "serves": key(e["serves"]), "record": e, "device": {}})
    for d in processor.get("devices", []):
        serves = d.get("serves")
        if d["type"] == "MAST":
            for e in d["elements"]:
                out.append({"type": e["type"], "serves": key(serves), "head": e["head"], "record": e, "device": d})
            continue
        part = PARTS["devices"].get(d["type"])
        if part is None:
            continue  # an office's lever: not in this playtest
        refs = serves if isinstance(serves, list) else [serves]
        for etype in part["elements"]:
            if len(refs) == 1:
                took(READING, "A device with one `serves` gives it to every element. Parts states which "
                     "element takes which kind for SWITCH_OS only; for SWITCH it is read from 'It serves'.")
                ref = refs[0]
            else:
                ref = next(r for r in refs if etype in part["takes"][key(r)[1]])
            out.append({"type": etype, "serves": key(ref), "record": {}, "device": d})
    return out


def setting(name, element, processor):
    """File Form 3.23: the nearest statement holds."""
    for level in (element["record"], element["device"], processor.get("defaults", {}),
                  DESIGN["layout"].get("defaults", {})):
        if name in level:
            return level[name]
    default = PARTS["elements"][element["type"]]["settings"].get(name)
    if default is not None:
        return default
    cluster, attr = name.split(".")
    took(CATALOG, f"The default of `{name}`: Parts lists the setting on its element and states no "
         f"default, so the cluster's holds.")
    return next(a["default"] for a in schema(f"clusters/{cluster}.json")["attributes"] if a["name"] == attr)


# ------------------------------------------------------- the simulations

class Turnout:
    """Appliance:TURNOUT with simulated points behind it."""

    def __init__(self, name, elements, processor):
        self.name = name
        types = {e["type"]: e for e in elements}
        took(OTHER, "A switch or a derail is worked by Appliance:TURNOUT, a track circuit by "
             "Appliance:SENSOR, a mast by Appliance:SIGNALMAST. Parts says what an element serves and "
             "never names the appliance (AGENTS.md 5 and schema/appliances do).")
        self.motor = "MOTOR" in types
        took(READING, "`turnout.feedback_bits` is the number of terminals of the POINT_CONTACTS that are "
             "wired. Parts says 'two feedback bits' for the element; a POINT_CONTACTS with only `N` "
             "wired is not covered.")
        self.feedback_bits = len(types["POINT_CONTACTS"]["device"]["wiring"].keys() & {"N", "R"}) \
            if "POINT_CONTACTS" in types else 0
        self.motor_control = setting("turnout.motor_control", types["MOTOR"], processor) if self.motor else None
        took(INVENTED, "Where the simulated points lie when a run starts: NORMAL. (Appliance:TURNOUT's "
             "startup reads the contacts; the world behind them has no stated start.)")
        self.points = "NORMAL"
        self.target = None
        self.arrive_at = None
        took(INVENTED, "How long simulated points take to move with real feedback: 1000 ms, borrowed from "
             "`turnout.sim_transit_ms`, which the catalog defines only for a turnout that fakes an end.")
        self.transit_ms = 1000

    def setAlignment(self, cmd, now):
        if not self.motor or self.motor_control == "UNSET":
            return
        if cmd != self.points:
            self.points, self.target, self.arrive_at = None, cmd, now + self.transit_ms

    def tick(self, now):
        if self.target and now >= self.arrive_at:
            self.points, self.target = self.target, None

    def state(self):
        took(CATALOG, "What a turnout reports and how the contacts become it: `alignment` NORMAL, REVERSE, "
             "IN_TRANSIT, UNKNOWN (Cluster:TURNOUT). Parts gives N and R a direction and a value, not "
             "which end each proves.")
        return {"alignment": self.points or "IN_TRANSIT"}


class Sensor:
    """Appliance:SENSOR with a simulated shunt behind it."""

    def __init__(self, name, elements, processor):
        self.name = name
        self.dropout_ms = setting("holdoff.dropout_ms", elements[0], processor)
        took(CATALOG, "`holdoff.make_ms` (0): a SENSOR in Parts has the setting `holdoff.dropout_ms` only, "
             "and the appliance composes the whole of Cluster:HOLDOFF.")
        self.shunted = False
        self.active = False
        self.clear_since = None

    def shunt(self, on, now):
        self.shunted = on
        self.clear_since = None if on else now

    def tick(self, now):
        took(CATALOG, "What `holdoff.dropout_ms` does: `active` stays true until the detector has been clear "
             "for that long (Cluster:HOLDOFF). Parts names the setting and not its effect.")
        if self.shunted:
            self.active = True
        elif self.active and now - self.clear_since >= self.dropout_ms:
            self.active = False

    def state(self):
        return {"active": self.active}


class Mast:
    """Appliance:SIGNALMAST with simulated heads behind it."""

    def __init__(self, name, elements, processor, record):
        self.name = name
        self.heads = record["heads"]
        by_head = {e["head"]: e["type"] for e in elements}
        missing = [h for h in self.heads if h not in by_head]
        assert not missing, f"mast {name}: no element for head {missing}"
        self.elements = [by_head[h] for h in self.heads]
        wanted = DESIGN["layout"].get("rulebook", "none")
        took(OTHER, f"Which table turns an indication into head colours. The layout states the rulebook "
             f"`{wanted}`; the catalog has a table for `SP-1990` alone, and no document joins the "
             f"layout's `rulebook` to `mast.rulebook`. The playtest used SP-1990.")
        self.rows = schema("rulebooks/SP-1990.json")["rows"]
        took(INVENTED, "What a HEAD_3MUX2A can show: RED, YELLOW, GREEN and dark, steady. Parts says the "
             "head's model is a fact of the mast, and the mast record (File Form 3.15) has no model.")
        took(INVENTED, "A flashing colour on a HEAD_3MUX2A is the colour and dark in turn at "
             "`mast.flash_hz`, done by the appliance.")
        self.indication, self.lit = "STOP", True

    def setIndication(self, indication, now):
        self.indication = indication

    def tick(self, now):
        pass

    def state(self):
        took(CATALOG, "The colour of each head for an indication (schema/rulebooks). At the appliance seam "
             "nothing needs `S0` and `S1`: which pair of bits is which colour stays below the driver.")
        row = next((r for r in self.rows if r["indication"] == self.indication
                    and len(r["heads"]) == len(self.heads)), None)
        colours = row["heads"] if row else ["RED"] * len(self.heads)
        return {"indication": self.indication if row else "STOP", "lit": self.lit,
                "shows": dict(zip(self.heads, colours))}


# ---------------------------------------------------------------- the build

def build(processor_name):
    processor = DESIGN["processors"][processor_name]
    by_object = {}
    for e in placed_elements(processor):
        by_object.setdefault(e["serves"], []).append(e)
    appliances = {}
    for (at, kind, name), elements in by_object.items():
        place = DESIGN["places"].get(at, {})
        if kind in ("switch", "derail"):
            assert name in place[kind]
            appliances[name] = Turnout(name, elements, processor)
        elif kind == "track circuit":
            took(READING, "A `track circuit` reference resolves to the block of that name. The names of "
                 "track circuits are derived (File Form 3.13, 6.4) and the example's derived part "
                 "holds none, so the playtest applied 'a block of one section gives it the block's name'.")
            assert name in place["block"]
            appliances[name] = Sensor(name, elements, processor)
        elif kind == "mast":
            appliances[name] = Mast(name, elements, processor, place["mast"][name])
    return appliances


def run():
    a = build("Corporal")
    now = 0

    def show(what, *names):
        print(f"{now:6d} ms  {what}")
        for n in names:
            print(f"             {n}: {a[n].state()}")

    def wait(ms):
        nonlocal now
        took(INVENTED, "The simulation's clock: a tick of 100 ms.")
        for _ in range(ms // 100):
            now += 100
            for x in a.values():
                x.tick(now)

    print("Appliances made from the Corporal processor's elements:")
    for n, x in sorted(a.items()):
        print(f"  {type(x).__name__:8s} {n}")
    print()
    show("start", "829", "829T1", "832T", "830WAB")
    a["829"].setAlignment("REVERSE", now)
    wait(100); show("829 asked for REVERSE", "829")
    wait(1000); show("the points arrive", "829")
    a["832T"].shunt(True, now); wait(100); show("a train on 832T", "832T")
    a["829T1"].shunt(True, now); a["832T"].shunt(False, now)
    wait(100); show("the train moves onto 829T1", "832T", "829T1")
    wait(1500); show("1500 ms later", "832T")
    a["830WAB"].setIndication("CLEAR", now); wait(100); show("830WAB asked for CLEAR", "830WAB")
    a["830WAB"].setIndication("ADVANCE_APPROACH", now); wait(100)
    show("830WAB asked for ADVANCE_APPROACH", "830WAB")
    a["828EA"].setIndication("DIVERGING_CLEAR", now); wait(100)
    show("828EA, one head, asked for DIVERGING_CLEAR", "828EA")

    print("\nWhat the playtest could not take from the layout file and Parts:\n")
    for kind in (INVENTED, READING, OTHER, CATALOG):
        print(f"== {kind} ==")
        for fact in _took.get(kind, []):
            print(f"  - {fact}")
        print()


if __name__ == "__main__":
    run()
