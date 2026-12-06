#!/usr/bin/env python3
"""Write one station's flat station file: its chart and its plant, read from the project file.

The C++ host (src/codeline_host.cpp) and the in-process scenarios read this file instead of the
project file. Why a generated flat file rather than JSON in C++:

- The chart must come from the one deriver (tools/codeline_chart.py, Python). A Python step is
  therefore needed anyway; doing the plant extraction beside it keeps one JSON reader.
- The C++ side then needs only "split a line on spaces": no vendored JSON library, nothing with
  its own project to maintain.

The file is a cache of the project file, like `derived`: rebuild it (the Makefile does) whenever
the project file or these tools change. It names the project file and the SHA-256 prefix of its
bytes on its `source` line.

Usage:

    python3 tools/station_file.py [project.json] --station NAME     # writes to stdout

Exits 1, writing nothing, if the station has problems.

Record grammar (one record per line, fields separated by spaces, `#` starts a comment line):

    station <name>
    source <project path> <sha256 first 8 hex>
    chart <chart id>
    control <class> <appliance> <word> <aar token> <group>      in chart order
    indication <class> <appliance> <word> <aar token> <group>   in chart order
    channel <appliances|codeline|simulation> <topic prefix>
    circuit <name> <role> <id>
    switch <name> <authorization> <operation> <role> <id> os=<circuit|-> travel_timeout_ms=<n>
    follower <name> <role> <id> follows=<switch> os=<circuit|-> travel_timeout_ms=<n>
                                        a member of a gang (XXX[A-Z] with XXX): its own turnout,
                                        driven and proven together with its switch (after that switch)
    switchlever <switch> <role> <id> nv=<path:value,...>
                                        the crew's lever for a switch: a CONTROL
    lock <name> <role> <id> switches=<s1,s2,...> nv=<path:value,...>
    lever <name> time_locking_ms=<n>
    mast <name> <role> <id> nv=mast.heads:<n>
    call <name> <role> <id>             a maintainer call and the lamp it lights
    call <name>                         a maintainer call with no lamp in the project file
    contact <name> <role> <id>          a field contact shown to the office as a lamp
    lamp <name>                         a chart lamp with no source in the project file: dark
    chip <processor> <address> <ic> [servo|led]    an I/O chip of a processor (address: I2C, or a processor pin);
                                        a PCA9685 board with the flavor its given.Kind states
    appliance <role> <id> driver=<name> pins=<KEY:processor/chip/pin,...|-> nv=<path:value,...|->
                                        what stands below an appliance: its driver and its pins.
                                        An appliance with no such record has its simulated driver.
    route <name> mast=<mast> presents=<i1,...> caps=<i1,...|-> levers=<lever:DIR,...>
          align=<switch:POSITION:releasing circuit,...> clears=<c1,...> approach=<circuit|->
          next=<-|fact>                                         (all on one line)

<group> numbers a positive-control group within the station (0: the function is in none). The
groups and the chart order are both from tools/codeline_chart.py; the C++ side restates neither.

Plant rules (what this tool derives, and how):

- Signal levers: the signal functions of the chart. Masts: the CONTROLLED masts of the
  interlocking; each mast belongs to the lever named by its given.signal; its head count
  (given.heads) is stored as the appliance's mast.heads (`nv=` is NV for the simulated core).
- Switches: every switch and derail that carries this CP name. Everything associated with the
  field unit's processor is its plant, inside or outside the interlocking limits, and whether
  or not a signal protects a route over it (Corporal's switch 1 lies past the last signal,
  beyond 827 reverse and its derail). Each states who may ask for its points
  (authorization: controlled, dual, locked, uncontrolled) and how they move (operation: power,
  spring, automatic, variable, manual). A switch that states given.Authorization and
  given.Operation is taken at its word, and its Style is not read; both must be stated, in those
  words, and controlled or dual with manual is refused. A switch that states neither is read
  from given.Style, as the drawings still are (STOPGAP switch.taxonomy). The field unit drives every switch that has
  a motor, whoever asks. A switch has switch controls in the chart exactly when the dispatcher
  may ask (controlled, dual); anything else is a problem.
- Gangs: the file states them. A follower states the switch of its interlocking it follows,
  relations.switch (815A follows 815, the derail 827D follows 827), whatever the two are
  named. Where a switch states none, its name is still read (STOPGAP switch.gang): XXX[A-Z]
  follows switch XXX of the same interlocking. The field unit drives each machine from the
  one demand made of the leader, and the leader is proven only when every member agrees. A
  member is written as a `follower` of its leader. A follower with switch controls of its
  own is a problem. A switch or derail that follows none is a switch of its own: it needs
  its own controls, in the chart or as a crew lever.
- Crew levers: a switch the crew works (locked, or uncontrolled with a motor) has the one lever
  device of Style `switch` that serves it (contacts NWS, RWS; lamps NWK, RWK), a CONTROL with id
  <interlocking>:lever:<name> (STOPGAP id.lever). A locked switch with no such lever is a
  problem: nothing could ever ask for its points.
- Electric locks: a switch with given.Style `lock` is locked by the lever device of Style `lock`
  with the same Name; the lock covers the switch and its derived.derails.
- Routes: one walk of the track graph from each controlled mast's signal joint, through its
  governed port, switch by switch (C -> N/R, N/R -> C), across plain insulated joints, until it
  leaves through another signal joint (a walk that ends anywhere else gives no route). Then:
    * a route whose exit circuit carries a GCOR rule 9.14 policy for the other direction is
      dropped (no signal leads against the current of traffic). The sign's Direction is a
      direction on the drawing, so it is compared with the way the route leaves on the drawn
      track beyond its exit joint (left or up the sheet is LEFT), never with a mast's facing;
    * levers: the mast's own lever in the mast's facing direction, then the lever of every other
      controlled mast whose signal joint governs a circuit the route crosses (there is no home
      signal between them, Walkthrough section 1). That lever's direction is its own: a
      mast's facing is a label within its signal and need not agree with another signal's
      (round a wye it cannot). It is the other mast's facing where the route meets a switch the
      way that mast's walks meet it (both facing or both trailing: they move the same way), and
      the other direction where they meet it the opposite way. A lever whose direction the
      track does not determine is a problem, never a guess;
    * align: each switch crossed at the position crossed, releasing with its own circuit; a
      crossed switch's derived.derails not otherwise crossed are required NORMAL (derailing);
    * clears: the circuits crossed in order, then the exit circuit when this interlocking has it;
    * approach: the signal joint's approach circuit, when this interlocking has it;
    * presents / caps: the indications every head of the mast presents, and each crossed
      switch's IndicationCeiling for its position (C++ takes the least of the most permissive
      presented indication and the caps);
    * a route whose ceiling (that least) is not an indication its mast presents is no route and
      is dropped: the engine would line and lock it, and the mast could never show it.
- Circuits: the circuits any route or switch uses.
- The project file is layout-model/v3.7.0; a file of another version is refused by name.
- Bindings: a switch's machine is the one field device of Appliance `switch` that serves it
  (derived.serves); its relations.bindings give the pins M (the motor output), N and R (the
  point contacts). A binding is an object: `route` is processor/chip/pin, where the chip is one
  of layout.processors' drivers; `direction` must be what the turnout does with the pin (M an
  output, N and R inputs). `sense` is not read and no level is written: a station file says
  which pin carries the motor's command and which carry the point contacts. Which level of a
  wire means NORMAL or REVERSE is how a driver and its board are built (an I/O board that
  inverts its outputs, a machine driver that turns a level into a polarity), not a fact of
  the layout (the owner, 2026-12-04). Its OCC pin is the OS circuit's, not the turnout's. The turnout is declared with
  driver `bit`. A switch with no machine device gets no record, so it is simulated whole.
  A `chip` record is written for every chip of every processor a declaration names.
- Checks on the bindings, over every device of the interlocking (problems; nothing is written):
  a binding that is not processor/chip/pin; a processor or chip layout.processors does not
  have; a pin its IC does not have; a pin bound twice. A motor pin on a servo board (a
  PCA9685 channel) declares the `servo` driver; on a chip that gives bits, the `bit` driver.
  A PCA9685 states which board it is in given.Kind (SERVO, PWM; case is not compared): a
  switch motor on a board that is not SERVO, anything else on one that is not PWM, and a
  board that states neither are problems.
- Not read yet: the interlocking's `encoders` rows (a mast's heads and the pins that drive
  them), so every mast is simulated (plocher/Codeline issue 6).
- Maintainer calls: the maintainer_call functions of the chart. A call is bound to a lamp when a
  house of the interlocking names it (relations.maintainerCall) and exactly one field device of
  Appliance `lamp` serves it (derived.serves); the lamp's id is <interlocking>:<given.Name>
  (STOPGAP id.lamp).

Everything the engine needs that the project file does not state is in STOPGAPS below, and only
there. Each stopgap is repeated as a comment in the file it writes.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import codeline_chart  # noqa: E402  (the one chart deriver)
from tools.railroad import office  # noqa: E402  (codeline_chart puts the repository root on sys.path)

WRITER = "station_file/1"

# ------------------------------------------------------------------------------------ STOPGAPS
# Facts the engine or host needs that tools/spcoast.layout.json does not contain. Each
# entry: value used, and why it is a stopgap. Nothing else in this file or in C++ invents a fact.
STOPGAPS = {
    "switch.gang": (
        True,
        "A gang is stated: a follower's relations.switch names its leader (Codeline issue 13). The "
        "KiCad importer states it for a derail only, so a follower switch that states none is still "
        "read from its name, XXX[A-Z] following XXX, until the importer states every follower."),
    "channel.appliances": (
        "/layout/SPCoast/appliances",
        "The project file names no Smart Appliance channel; docs/bindings/MQTT.md uses this one."),
    "channel.simulation": (
        "/layout/SPCoast/simulation",
        "The simulated physical world (a train shunting a circuit, a crew throwing a hand switch, "
        "opening a lock) has no place in the project file or the docs; the host and every script "
        "and tool that drives it read it from the station file."),
    "role": (
        {"track_circuit": "sensor", "switch": "turnout", "mast": "signalmast", "lock": "control",
         "contact": "sensor", "lamp": "lamp"},
        "The project file gives an appliance kind (given.Appliance), not its Smart Appliance role; "
        "this mapping follows docs/appliances/README.Appliances.md."),
    "id": (
        "{interlocking}:{name}",
        "The project file states no appliance id, and a name is unique only within its "
        "interlocking (Christopher and Sargent each have a track circuit 01T). On the appliance "
        "channel every appliance is fully qualified (owner ruling): its id is its interlocking and "
        "its name (Corporal:829T1). The station keeps the bare name for its own records and for the "
        "code line."),
    "id.lock": (
        "{interlocking}:lock:{name}",
        "The lock lever device has Name 827; lock:827 is the CONTROL id of docs/bindings/MQTT.md "
        "section 5a, not a project-file fact. Qualified by the interlocking like every id."),
    "id.lamp": (
        "{interlocking}:{name}",
        "The maintainer call lamp device has Name 1MC in every interlocking; each station has its "
        "own lamp, so its LAMP id is qualified by the interlocking (Corporal:1MC), like every id."),
    "lock.nv": (
        "lever.inputs:1,lever.outputs:1,button.inputs:1,button.mode:LEVEL",
        "MQTT.md section 5a's lock:827 profile (SW1 lock open, BTN1 request, LAMP1 release lamp). "
        "The project file's lock device instead binds an input WLQ and two outputs WLK, WLQK, and "
        "no lock contact. The host stores it in the simulated CONTROL core's NV."),
    "time_locking_ms": (
        15000,
        "No time-locking (TER) duration in the project file; 15 s is the layout default of "
        "docs/Codeline.md section 4 (and SignalLever.h). The host may override it (--time-locking-ms)."),
    "travel_timeout_ms": (
        2000,
        "No switch travel limit in the project file; 2 s is the layout default of docs/Codeline.md "
        "section 4 (and Switch.h). How "
        "long a signal demand waits for the switches of its frame (README.CodeLine 5.1 rule 1)."),
    "turnout.nv": (
        "turnout.motor_control:CONSTANT",
        "The project file binds one motor output per switch machine and does not say how it is "
        "driven. One held output (a stall motor) is what the drawings show; the host stores it in "
        "the turnout core's NV, as a maintainer would. turnout.feedback_bits is not a stopgap: it is "
        "the number of point contacts bound."),
    "switch.taxonomy": (
        {"powered": "controlled power", "powered, spring": "controlled spring", "dual": "dual power",
         "lock": "locked power", "local": "uncontrolled power", "manual": "uncontrolled manual",
         "manual_sensed": "uncontrolled manual"},
        "The drawings still say one word, given.Style, where the railroad asks two questions: who may "
        "ask for the points (Authorization) and how they move (Operation). A switch that states the "
        "two properties is taken at its word; one that does not is read from Style by this table."),
    "id.lever": (
        "{interlocking}:lever:{name}",
        "The crew's switch lever device has the switch's Name; the project file states no appliance "
        "id for it. Qualified by the interlocking like every id."),
    "servo.nv": (
        "position.speed:5000",
        "A servo's ramp is its appliance's setting, and the project file gives none. The factory "
        "value (25 % per second) takes 2 s between the default ends, which is the whole travel "
        "timeout; 50 % per second takes 1 s."),
    "lever.nv": (
        "lever.inputs:2,lever.outputs:2",
        "The crew's switch lever as a CONTROL: SW1 the lever at NORMAL (NWS), SW2 at REVERSE (RWS), "
        "LAMP1 the switch proven NORMAL (NWK), LAMP2 proven REVERSE (RWK). The device's bindings "
        "name those four pins; no CONTROL driver reads pins yet, so the host simulates it."),
    "next": (
        "-",
        "No route says which signal is next beyond its exit, nor gives a way to read it (the next "
        "westward signal is at Christopher, outside this file). Every route reads its next signal "
        "as not proven proceed (the DR term), so it shows no better than APPROACH."),
}


# Permissiveness of the Cluster:MAST indications, least first: the engine's ranking
# (src/codeline/engine/Types.h permissiveness). The host checks every route's ceiling again with
# the engine's own ranking and refuses a station file that disagrees.
PERMISSIVENESS = {"STOP": 0, "RESTRICTING": 1, "DIVERGING_RESTRICTING": 1, "APPROACH": 2,
                  "DIVERGING_APPROACH": 2, "APPROACH_MEDIUM": 3, "ADVANCE_APPROACH": 4,
                  "DIVERGING_CLEAR": 5, "CLEAR": 6}


def route_ceiling(presents: list[str], caps: list[str]) -> str:
    """The least of the most permissive presented indication and the caps, as the host computes it."""
    ceiling = "STOP"
    for p in presents:
        if PERMISSIVENESS[p] >= PERMISSIVENESS[ceiling]:
            ceiling = p
    for c in caps:
        if PERMISSIVENESS[c] < PERMISSIVENESS[ceiling]:
            ceiling = c
    return ceiling


def stopgap(key: str):
    return STOPGAPS[key][0]


def codeline_channel(line: dict) -> str:
    """The code line channel a layout.codelines entry states (given.Topic), without a final '/'."""
    return line.get("given", {}).get("Topic", "").rstrip("/")


def project_codeline_channel(project: Path | str = codeline_chart.DEFAULT_PROJECT) -> str:
    """The one code line channel of a project file, for tools that are not given a station."""
    import json
    lines = json.loads(Path(project).read_text()).get("layout", {}).get("codelines", {})
    found = sorted({codeline_channel(line) for line in lines.values()} - {""})
    if len(found) != 1:
        raise SystemExit(f"station_file: {project} states {len(found)} code line channels; need exactly one")
    return found[0]


# ------------------------------------------------------------------------------------- helpers

# The pins each IC has, as the project file names them.
_AB = {f"{port}{n}" for port in "AB" for n in range(1, 9)}
IC_PINS = {"MCP23017": _AB, "MAX7313": _AB, "PCA9685": _AB, "GPIO": {"D"},
           "KnobEncoderRGB": {"BUTTON", "VALUE"}}
AUTHORIZATIONS = ("controlled", "dual", "locked", "uncontrolled")     # engine/Types.h
OPERATIONS = ("power", "spring", "automatic", "variable", "manual")
SERVO_ICS = {"PCA9685"}                       # each channel positions one servo, on a board built for servos
BIT_ICS = {"MCP23017", "MAX7313", "GPIO"}     # the others give no plain bits
# A PCA9685 is built as one of two boards (same IC, another output stage and frequency). The layout file states
# which in the chip's given.Kind; the station file's word for each.
FLAVORS = {"SERVO": "servo", "PWM": "led"}
# What a turnout's driver does with each pin, which the binding's direction must agree with.
TURNOUT_PINS = {"M": "output", "N": "input", "R": "input"}


SCHEMA = "layout-model/v3.7.0"                # the one layout file version this tool reads


def route(binding) -> str:
    """The processor/chip/pin a binding names: its `route`. A binding is an object; one that is not
    is reported as it stands. Its `sense` is not read: which level of a wire means NORMAL or REVERSE
    is how a driver and its board are built, not a fact of the layout."""
    return binding.get("route", "") if isinstance(binding, dict) else str(binding)


def _split(qualified: str) -> tuple[str, str]:
    ix, _, name = qualified.partition(":")
    return ix, name


def _local(ix_name: str, qualified: str | None) -> str | None:
    """The bare name of a qualified name of this interlocking, else None."""
    if not qualified:
        return None
    ix, name = _split(qualified)
    return name if ix == ix_name else None


class Station:
    def __init__(self, model: dict, chart: dict):
        self.model = model
        self.processors = model.get("layout", {}).get("processors", {})
        self.chart = chart
        self.ix_name = chart["interlocking"]
        self.ix = model["interlockings"][self.ix_name]
        line = model.get("layout", {}).get("codelines", {}).get(chart.get("codeline") or "", {})
        self.codeline_channel = codeline_channel(line)
        self.apps = self.ix.get("appliances", {})
        self.joints = {j["id"]: j for j in self.ix.get("track", {}).get("joints", [])}
        self.policies = self.ix.get("track", {}).get("policies", [])
        self.problems: list[str] = []
        self.dropped: list[str] = []
        self.undriven: dict[str, str] = {}
        self.unused: list[str] = []

    # -- what the interlocking has

    def circuit_names(self) -> set[str]:
        out = {n for n, a in self.apps.items() if a.get("given", {}).get("Appliance") == "track_circuit"}
        for a in self.apps.values():
            if a.get("given", {}).get("Appliance") == "switch":
                c = self.switch_circuit(a)
                if c:
                    out.add(c)
        return out

    def switch_circuit(self, a: dict) -> str | None:
        """The circuit that detects a train on a switch: its own OS circuit where it states one
        (derived.osCircuit), else the circuit of the track it lies in (derived.circuits.track), as
        a derail lies in its switch's OS circuit (827D in 827T1). For a switch of its own that
        states none, the engine treats that covering circuit as an OS circuit; that it should
        lock the office's demand and not the crew's lever is not built (plocher/Codeline issue 7)."""
        d = a.get("derived", {})
        return _local(self.ix_name, d.get("osCircuit") or d.get("circuits", {}).get("track"))

    def controlled_masts(self) -> dict[str, dict]:
        return {n: a for n, a in self.apps.items()
                if a.get("given", {}).get("Appliance") == "mast" and a["given"].get("Kind") == "CONTROLLED"
                and _split(a.get("derived", {}).get("controlPoint", ""))[0] == self.ix_name}

    def signal_joint(self, mast: str) -> dict | None:
        found = [j for j in self.joints.values() if j.get("given", {}).get("Kind") == "IRJ_SIGNAL"
                 and _local(self.ix_name, j.get("relations", {}).get("mast")) == mast]
        if len(found) != 1:
            self.problems.append(f"mast {mast}: {len(found)} signal joints name it; need exactly one")
            return None
        return found[0]

    def call_lamp(self, call: str) -> str | None:
        """The id of the lamp a maintainer call lights: <interlocking>:<Name> of the one field
        device of Appliance lamp that serves it, when a house of the interlocking names the call
        as its maintainer call. None: the project file gives the call no lamp."""
        qualified = f"{self.ix_name}:{call}"
        houses = [h for h in self.ix.get("houses", {}).values()
                  if h.get("relations", {}).get("maintainerCall") == qualified]
        if not houses:
            return None
        devices = [d for d in self.ix.get("devices", []) if d.get("given", {}).get("Appliance") == "lamp"
                   and d.get("derived", {}).get("serves") == qualified]
        if len(devices) > 1:
            self.problems.append(f"call {call}: {len(devices)} lamp devices serve it; need at most one")
            return None
        name = devices[0].get("given", {}).get("Name") if devices else None
        if devices and (not name or " " in name or "/" in name or " " in self.ix_name or "/" in self.ix_name):
            self.problems.append(f"call {call}: its lamp device has no usable Name ({name!r})")
            return None
        return stopgap("id.lamp").format(interlocking=self.ix_name, name=name) if name else None

    # -- bindings

    def chip(self, ref: str) -> dict:
        """What the chip a processor/chip/pin binding is on states (its given); empty if it is not declared."""
        parts = ref.split("/")
        if len(parts) != 3:
            return {}
        return self.processors.get(parts[0], {}).get("drivers", {}).get(parts[1], {}).get("given", {})

    def chip_ic(self, ref: str) -> str | None:
        """The IC of the chip a processor/chip/pin binding is on; None if it is not declared."""
        return self.chip(ref).get("IC")

    def flavor(self, given: dict) -> str | None:
        """The station file's word for a PCA9685 board's given.Kind (`servo`, `led`); None for a
        chip that has no flavor or states none this tool knows. Case is not compared."""
        return FLAVORS.get((given.get("Kind") or "").strip().upper()) if given.get("IC") in SERVO_ICS else None

    def check_bindings(self) -> None:
        """What can be seen on paper, over every device of the interlocking."""
        claimed: dict[str, str] = {}
        for d in self.ix.get("devices", []):
            g = d.get("given", {})
            what = f"{g.get('Appliance')} device {g.get('Name') or d.get('derived', {}).get('serves') or '?'}"
            for key, binding in (d.get("relations", {}).get("bindings") or {}).items():
                who = f"{what} {key}"
                ref = route(binding)
                parts = ref.split("/")
                if len(parts) != 3 or not all(parts) or " " in ref or "," in ref:
                    self.problems.append(f"{who}: {ref!r} is not processor/chip/pin")
                    continue
                proc, chip, pin = parts
                if proc not in self.processors:
                    self.problems.append(f"{who}: {ref}: layout.processors has no {proc}")
                    continue
                ic = self.chip_ic(ref)
                if ic is None:
                    self.problems.append(f"{who}: {ref}: processor {proc} has no chip {chip}")
                    continue
                if ic not in IC_PINS:
                    self.problems.append(f"{who}: {ref}: {ic} is not an IC this tool knows")
                elif pin not in IC_PINS[ic]:
                    self.problems.append(f"{who}: {ref}: a {ic} has no pin {pin}")
                if ref in claimed:
                    self.problems.append(f"{who}: {ref} is already bound to {claimed[ref]}")
                claimed.setdefault(ref, who)
                if ic in SERVO_ICS:
                    # A PCA9685 board is built to drive servos or to drive LEDs, and states which.
                    flavor = self.flavor(self.chip(ref))
                    wants = "servo" if g.get("Appliance") == "switch" and key == "M" else "led"
                    if flavor is None:
                        self.problems.append(f"{who}: {ref}: the {ic} states no Kind this tool knows "
                                             f"({self.chip(ref).get('Kind')!r}); it is {' or '.join(FLAVORS)}")
                    elif flavor != wants:
                        self.problems.append(f"{who}: {ref}: a PCA9685 drives servos or LEDs, not both: this board is "
                                             f"Kind {self.chip(ref).get('Kind')}, and {who} is "
                                             f"{'a servo' if wants == 'servo' else 'not a servo'}")

    def taxonomy(self, sw: str) -> tuple[str, str] | None:
        """(authorization, operation) of a switch; None, with the problem written, when the file does
        not say. given.Authorization and given.Operation are taken at their word when either is
        stated; otherwise the two are read from given.Style (STOPGAP switch.taxonomy). A derail that
        leads its own name (it is in no gang) is a switch like any other: the dispatcher works it
        if the chart has switch controls for it, otherwise its crew does."""
        given = self.apps[sw].get("given", {})
        if "Authorization" in given or "Operation" in given:      # the file states them: Style is not read
            authorization, operation = given.get("Authorization"), given.get("Operation")
            if authorization not in AUTHORIZATIONS or operation not in OPERATIONS:
                self.problems.append(f"switch {sw}: Authorization {authorization!r} and Operation {operation!r} must be "
                                     f"one of {', '.join(AUTHORIZATIONS)} and one of {', '.join(OPERATIONS)}")
                return None
            if operation == "manual" and authorization in ("controlled", "dual"):
                self.problems.append(f"switch {sw}: it is {authorization} and manual: the dispatcher could ask for "
                                     f"points that no motor moves")
                return None
            return authorization, operation
        style = given.get("Style", "")
        words = [w.strip() for w in style.split(",")]
        if "derail" in words:
            return ("controlled" if sw in self.commanded else "uncontrolled",
                    "power" if "powered" in words else "manual")
        words = stopgap("switch.taxonomy").get(style)
        if not words:
            self.problems.append(f"switch {sw}: Style {style!r} says neither who may ask for its points nor how they "
                                 f"move")
            return None
        return tuple(words.split())

    def follows(self, sw: str) -> str | None:
        """The leader of the gang a switch or derail is in; None where it is in none. The file
        states it: relations.switch, the switch of this interlocking it follows (Codeline issue
        13). Stated, the name is not read; a stated leader that is no switch here is a problem.
        Where nothing is stated the name is still read (STOPGAP switch.gang): XXX of XXX[A-Z],
        when the interlocking has a switch XXX."""
        stated = self.apps[sw].get("relations", {}).get("switch")
        if stated:
            ix, _, leader = stated.rpartition(":")
            if ix in ("", self.ix_name) and leader != sw and \
                    self.apps.get(leader, {}).get("given", {}).get("Appliance") == "switch":
                return leader
            self.problems.append(f"switch {sw}: it states that it follows {stated}, which is no switch of "
                                 f"{self.ix_name}")
            return None
        if not stopgap("switch.gang"):
            return None
        m = re.fullmatch(r"(\d+)[A-Z]", sw)
        if m and self.apps.get(m.group(1), {}).get("given", {}).get("Appliance") == "switch":
            return m.group(1)
        return None

    def crew_lever(self, sw: str) -> str | None:
        """The id of the crew's lever for a switch, when exactly one lever device serves it."""
        qualified = f"{self.ix_name}:{sw}"
        devices = [d for d in self.ix.get("devices", []) if d.get("given", {}).get("Appliance") == "lever"
                   and d["given"].get("Style") == "switch" and d.get("derived", {}).get("serves") == qualified]
        if len(devices) > 1:
            self.problems.append(f"switch {sw}: {len(devices)} crew lever devices serve it; need at most one")
        if len(devices) != 1:
            return None
        return stopgap("id.lever").format(interlocking=self.ix_name, name=sw)

    def turnout_declaration(self, sw: str) -> tuple[str, list[str]] | None:
        """(the `appliance` record's tail, the chips it names) for a switch's turnout, from its
        machine device; None where the project file binds nothing for it."""
        qualified = f"{self.ix_name}:{sw}"
        devices = [d for d in self.ix.get("devices", []) if d.get("given", {}).get("Appliance") == "switch"
                   and d.get("derived", {}).get("serves") == qualified and d.get("relations", {}).get("bindings")]
        if not devices:
            return None
        if len(devices) > 1:
            self.problems.append(f"switch {sw}: {len(devices)} machine devices serve it; need at most one")
            return None
        b = devices[0]["relations"]["bindings"]
        pins = {k: route(b[k]) for k in TURNOUT_PINS if k in b}
        if not pins:
            return None
        ok = True
        for k in pins:                                # the file states which way the pin goes
            direction = b[k].get("direction")
            if direction != TURNOUT_PINS[k]:
                self.problems.append(f"switch {sw}: its pin {k} ({pins[k]}) is {direction or 'of no direction'}; a "
                                     f"turnout's {k} is an {TURNOUT_PINS[k]}")
                ok = False
        if not ok:
            return None
        # A motor on a servo board is a servo; on a chip that gives bits it is one held output.
        servo = "M" in pins and self.chip_ic(pins["M"]) in SERVO_ICS
        if "M" in pins and not servo and self.chip_ic(pins["M"]) not in BIT_ICS:
            self.problems.append(f"switch {sw}: its motor pin {pins['M']} is on a {self.chip_ic(pins['M'])}, "
                                 f"which neither gives bits nor positions a servo")
            return None
        nv = [f"turnout.feedback_bits:{sum(k in pins for k in 'NR')}"]
        if "M" in pins:
            nv.append(stopgap("turnout.nv"))
        if servo:
            nv.append(stopgap("servo.nv"))
        chips = sorted({ref.rsplit("/", 1)[0] for ref in pins.values()})
        tail = f"driver={'servo' if servo else 'bit'} pins={','.join(f'{k}:{v}' for k, v in pins.items())} nv={','.join(nv)}"
        return tail, chips

    # -- the track graph

    def _targets(self, refs: list[str], came_from: str | None = None) -> list[tuple]:
        """Followable targets of a port's references: ('port', appliance, port) of this
        interlocking's switches, or ('joint', id, side). Anything else is not followed."""
        out = []
        for r in refs:
            if r == came_from:
                continue
            ix, rest = _split(r) if ":" in r else (None, r)
            if ix == self.ix_name:
                name, _, port = rest.rpartition(".")
                if self.apps.get(name, {}).get("given", {}).get("Appliance") == "switch":
                    out.append(("port", name, port))
            elif ix is None:
                jid, _, side = r.rpartition(".")
                if jid in self.joints:
                    out.append(("joint", jid, side))
        return out

    def _walk(self, sw: str, port_in: str, path: list, results: list, depth: int = 0) -> None:
        if depth > 20:
            self.problems.append(f"route walk through {sw} does not end")
            return
        rel = self.apps[sw].get("relations", {})
        if port_in == "C":
            exits = [(p, w) for p, w in (("N", "NORMAL"), ("R", "REVERSE")) if p in rel]
        else:
            exits = [("C", "NORMAL" if port_in == "N" else "REVERSE")]
        # The third item is how the points are met: facing (entered at C) or trailing.
        sense = "facing" if port_in == "C" else "trailing"
        for port_out, word in exits:
            self._follow(sw, port_out, path + [(sw, word, sense)], results, depth)

    def _follow(self, sw: str, port: str, path: list, results: list, depth: int) -> None:
        refs = self.apps[sw].get("relations", {}).get(port, [])
        targets = self._targets(refs)
        if len(targets) != 1:
            results.append((path, None, None))      # the track ends here (or is not followable)
            if len(targets) > 1:
                self.problems.append(f"{sw}.{port}: {len(targets)} followable connections; need at most one")
            return
        kind, a, b = targets[0]
        if kind == "port":
            self._walk(a, b, path, results, depth + 1)
            return
        self._cross(a, b, path, results, depth)

    def _cross(self, jid: str, side: str, path: list, results: list, depth: int) -> None:
        """Arrive at joint jid on its given side. A plain insulated joint is crossed: to the switch
        port beyond it, or, where a track circuit with no switch lies beyond it (between two
        switches), through that circuit to its far joint. Any other joint is the route's exit."""
        joint = self.joints[jid]
        if joint.get("given", {}).get("Kind") != "IRJ":
            results.append((path, joint, side))     # a signal joint (or other): the route's exit
            return
        if depth > 20:
            self.problems.append(f"route walk through joint {jid} does not end")
            return
        other = [s for s in joint.get("relations", {}) if s != side and s in ("A", "B")]
        nxt = self._targets(joint["relations"].get(other[0], [])) if other else []
        ports = [t for t in nxt if t[0] == "port"]
        if len(ports) == 1:
            self._walk(ports[0][1], ports[0][2], path, results, depth + 1)
            return
        far = [t for t in nxt if t[0] == "joint"]
        circuit = _local(self.ix_name, joint.get("derived", {}).get("circuits", {}).get(other[0])) if other else None
        if ports or len(far) != 1 or not circuit:
            self.problems.append(f"joint {jid}: no single switch port or intermediate circuit beyond side {side}")
            return
        # An entry with no word is a track circuit the route runs through between two switches.
        self._cross(far[0][1], far[0][2], path + [(circuit, "", "")], results, depth + 1)

    # -- routes

    def exit_circuit(self, joint: dict | None, side: str | None) -> str | None:
        if joint is None:
            return None
        circuits = joint.get("derived", {}).get("circuits", {})
        if joint.get("given", {}).get("Kind") == "IRJ_SIGNAL":
            other = "approach" if side == "governed" else "governed"
        else:
            other = "B" if side == "A" else "A"
        return circuits.get(other)

    def leaves(self, joint: dict, side: str) -> str | None:
        """Which way on the drawing a route leaves through a joint it arrived at on `side`:
        LEFT or RIGHT, read from the drawn run of track beyond the joint. Along the sheet, left
        is LEFT; up the sheet, up is LEFT (north goes with west, south with east; the sheet is
        drawn north up, y growing downward). None where no run is drawn there, or the runs
        there disagree."""
        if joint.get("given", {}).get("Kind") == "IRJ_SIGNAL":
            other = "approach" if side == "governed" else "governed"
        else:
            other = "B" if side == "A" else "A"
        ref, ways = f"{joint.get('id')}.{other}", set()
        for run in self.ix.get("geometry", {}).get("track", []):
            ends = run.get("relations", {})
            if ref not in (ends.get("from"), ends.get("to")):
                continue
            pts = [tuple(float(v) for v in xy.split(",")) for xy in run.get("points", "").split()]
            if len(pts) < 2:
                continue
            if ends.get("to") == ref:
                pts.reverse()
            dx, dy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
            ways.add(("LEFT" if dx < 0 else "RIGHT") if abs(dx) >= abs(dy) else ("LEFT" if dy < 0 else "RIGHT"))
        return ways.pop() if len(ways) == 1 else None

    def against_traffic(self, desc: str, circuit: str | None, joint: dict, side: str) -> bool:
        """A route leaves into a circuit whose GCOR rule 9.14 sign states the other direction. The
        sign's Direction is a direction on the drawing, so it is compared with the way the
        route leaves on the drawing, never with a mast's facing, which is a label of its signal."""
        currents = {p["given"].get("Direction") for p in self.policies
                    if p.get("given", {}).get("Kind") == "GCOR_RULE_9_14"
                    and p.get("derived", {}).get("circuits", {}).get("track") == circuit} - {None}
        if not currents:
            return False
        way = self.leaves(joint, side)
        if way is None:
            self.problems.append(f"route {desc}: it exits into {circuit}, which has a current of traffic (GCOR rule "
                                 f"9.14), and the drawing does not say which way the route leaves there")
            return False
        return way not in currents

    def governing_masts(self, circuit: str, masts: dict[str, dict]) -> list[str]:
        out = []
        for name in masts:
            j = self.signal_joint(name)
            if j and _local(self.ix_name, j.get("derived", {}).get("circuits", {}).get("governed")) == circuit:
                out.append(name)
        return out

    def walks(self, mast_name: str) -> list:
        """Every walk of the track from a mast's signal joint: (path, exit joint, its side)."""
        results: list = []
        joint = self.signal_joint(mast_name)
        if joint is not None:
            for t in self._targets(joint.get("relations", {}).get("governed", [])):
                if t[0] == "port":
                    self._walk(t[1], t[2], [], results)
        return results

    def lever_direction(self, desc: str, path: list, other: str, masts: dict[str, dict],
                        met: dict[str, dict[str, set]]) -> str | None:
        """The direction of another mast's lever that a route depends on. A mast's facing is a
        label of its own signal: it says nothing of another signal (round a wye two signals
        cannot agree). So the direction is found from the track. Where the route meets a switch
        the way the other mast's own walks meet it (both facing, or both trailing), the two
        move the same way and the lever is asked in that mast's facing; where they meet it the
        opposite way, in the other direction. Anything else is reported: the levers of a route
        are stated, never guessed."""
        facing = masts[other].get("relations", {}).get("facing")
        if facing not in ("LEFT", "RIGHT"):
            self.problems.append(f"route {desc}: mast {other} states no facing, so the direction of lever "
                                 f"{masts[other]['given']['signal']} is not known")
            return None
        # One verdict for each switch the route and the other mast's walks both meet.
        verdicts = {"same" if met[other][sw] == {sense} else "opposite" if sense not in met[other][sw] else "both"
                    for sw, word, sense in path if word and sw in met[other]}
        if verdicts == {"same"}:
            return facing
        if verdicts == {"opposite"}:
            return "RIGHT" if facing == "LEFT" else "LEFT"
        self.problems.append(f"route {desc}: it shares no switch with mast {other}, or meets one both ways, so the "
                             f"direction of lever {masts[other]['given']['signal']} is not determined")
        return None

    def routes(self, masts: dict[str, dict], circuits: set[str]) -> list[dict]:
        out = []
        # How each mast's walks meet each switch: mast -> switch -> {"facing", "trailing"}.
        walked = {name: self.walks(name) for name in masts}
        met: dict[str, dict[str, set]] = {}
        for name, results in walked.items():
            for path, _, _ in results:
                for sw, word, sense in path:
                    if word:
                        met.setdefault(name, {}).setdefault(sw, set()).add(sense)
            met.setdefault(name, {})
        for mast_name in sorted(masts, key=codeline_chart._natural):
            mast = masts[mast_name]
            facing = mast.get("relations", {}).get("facing")
            lever = mast["given"].get("signal")
            joint = self.signal_joint(mast_name)
            if joint is None or facing not in ("LEFT", "RIGHT"):
                continue
            results = walked[mast_name]
            heads = [p.get("presents", []) for p in mast.get("derived", {}).get("positions", {}).values()]
            presents = sorted(set.intersection(*map(set, heads)) - {"DARK"}) if heads else []
            for path, exit_joint, side in results:
                exit_c = self.exit_circuit(exit_joint, side)
                desc = "-".join([mast_name] + [f"{s}{w[0]}" for s, w, _ in path if w])
                if exit_joint is None:
                    self.dropped.append(f"{desc} because the track ends without a signal joint")
                    continue
                if self.against_traffic(desc, exit_c, exit_joint, side):
                    self.dropped.append(f"{desc} because it exits into {exit_c}, GCOR rule 9.14 for the "
                                        f"other direction")
                    continue
                align, crossed, caps = [], [], []
                for sw, word, _ in path:
                    if not word:                    # an intermediate track circuit
                        if sw not in crossed:
                            crossed.append(sw)
                        continue
                    a = self.apps[sw]
                    c = self.switch_circuit(a)
                    align.append((sw, word, c))
                    if c and c not in crossed:
                        crossed.append(c)
                    ceiling = a.get("given", {}).get("IndicationCeiling", "")
                    if ceiling:
                        n, _, r = ceiling.partition("/")
                        caps.append(n if word == "NORMAL" else r)
                for sw, word, _ in path:
                    if not word:
                        continue
                    for d in self.apps[sw].get("derived", {}).get("derails", []):
                        dn = _local(self.ix_name, d)
                        if dn and dn not in {s for s, _, _ in align}:
                            align.append((dn, "NORMAL", self.switch_circuit(self.apps[dn])))
                levers = [(lever, facing)]
                for c in crossed:
                    for other in self.governing_masts(c, masts):
                        other_lever = masts[other]["given"]["signal"]
                        if other_lever == lever:    # the route's own signal: its own lever, already asked
                            continue
                        way = self.lever_direction(desc, path, other, masts, met)
                        if way and (other_lever, way) not in levers:
                            levers.append((other_lever, way))
                clears = list(crossed)
                exit_local = _local(self.ix_name, exit_c)
                if exit_local in circuits and exit_local not in clears:
                    clears.append(exit_local)
                ceiling = route_ceiling(presents, caps)
                if ceiling not in presents:
                    self.dropped.append(f"{desc} because its ceiling {ceiling} (caps {','.join(caps)}) is no "
                                        f"indication mast {mast_name} presents ({','.join(presents) or 'none'})")
                    continue
                approach = _local(self.ix_name, joint.get("derived", {}).get("circuits", {}).get("approach"))
                out.append({
                    "name": desc, "mast": mast_name, "presents": presents, "caps": caps,
                    "levers": levers, "align": align, "clears": clears,
                    "approach": approach if approach in circuits else None,
                })
        return out

    # -- the station file

    def lines(self, source: str, digest: str) -> list[str]:
        ch = self.chart
        roles = stopgap("role")
        out = [f"# Generated by tools/station_file.py ({WRITER}) from {source}. Do not edit.",
               f"# Chart from tools/codeline_chart.py ({codeline_chart.DERIVER}).",
               "#"]
        for key, (value, why) in STOPGAPS.items():
            out.append(f"# STOPGAP {key} = {value}: {why}")
        out += ["#", f"station {ch['station']}", f"source {source} {digest}", f"chart {ch['chartId']}"]

        group_ids: dict[tuple, int] = {}
        for direction, bucket in (("control", "controls"), ("indication", "indications")):
            for f in ch[bucket]:
                gid = 0
                for gi, group in enumerate(codeline_chart.GROUPS.get((direction, f["class"]), [])):
                    if f["word"] in group:
                        key = (direction, f["class"], f["appliance"], gi)
                        gid = group_ids.setdefault(key, len(group_ids) + 1)
                out.append(f"{direction} {f['class']} {f['appliance']} {f['word']} {f['aar']} {gid}")

        out.append(f"channel appliances {stopgap('channel.appliances')}")
        if not self.codeline_channel:
            self.problems.append(f"code line {ch.get('codeline')!r}: no given.Topic for the code line channel")
        out.append(f"channel codeline {self.codeline_channel}")
        out.append(f"channel simulation {stopgap('channel.simulation')}")

        controls = ch["controls"]
        levers = sorted({f["appliance"] for f in controls if f["class"] == "signal"}, key=codeline_chart._natural)
        commanded = self.commanded = {f["appliance"] for f in controls if f["class"] == "switch"}
        calls = [f["appliance"] for f in controls if f["class"] == "maintainer_call"]

        all_masts = self.controlled_masts()
        masts = {n: m for n, m in all_masts.items() if m["given"].get("signal") in levers}
        for n, m in all_masts.items():
            if n not in masts:
                self.problems.append(f"mast {n}: its signal {m['given'].get('signal')} has no lever in the chart")
        # The chart's controls come from the field (Codeline issue 14). On a lever machine the
        # dispatcher has only what a lever or a selector gives, so a control that no office
        # device reflects cannot be worked yet: what works it is not drawn.
        if office.lever_machine_works(self.model, self.ix_name):
            unworked = sorted({(f["class"], f["appliance"]) for f in controls
                               if not any(s.startswith("officeUnits/") for s in f["sources"])})
            for cls, name in unworked:
                self.problems.append(f"{cls} {name}: the dispatcher controls it, and the lever machine that works "
                                     f"{self.ix_name} has no lever or selector for it")
        circuits = self.circuit_names()
        routes = self.routes(masts, circuits)

        switches: list[str] = []
        for r in routes:
            for sw, _, _ in r["align"]:
                if sw not in switches:
                    switches.append(sw)
        for sw in commanded:
            if sw not in switches:
                switches.append(sw)
        # Everything associated with the field unit's processor is its plant, inside or outside
        # the interlocking limits: every switch that carries this CP name, whether or not a
        # signal protects a route over it.
        for sw in sorted(self.apps, key=codeline_chart._natural):
            if self.apps[sw].get("given", {}).get("Appliance") == "switch" and sw not in switches:
                switches.append(sw)
        used = set()
        for r in routes:
            used.update(r["clears"])
            if r["approach"]:
                used.add(r["approach"])
        for sw in switches:
            c = self.switch_circuit(self.apps[sw])
            if c:
                used.add(c)

        # A circuit the chart indicates is in the plant even where no route runs over it.
        used.update(f["appliance"] for f in ch["indications"]
                    if f["class"] == "track_circuit" and f["appliance"] in circuits)
        def wire(name: str) -> str:
            return stopgap("id").format(interlocking=self.ix_name, name=name)

        for c in sorted(used, key=codeline_chart._natural):
            out.append(f"circuit {c} {roles['track_circuit']} {wire(c)}")
        self.check_bindings()
        declarations: list[str] = []
        processors: list[str] = []
        # A follower is written after the switch it follows.
        switches = [s for s in switches if not self.follows(s)] + [s for s in switches if self.follows(s)]
        levers_of: list[str] = []
        for sw in switches:
            os = self.switch_circuit(self.apps[sw]) or "-"
            tail = f"os={os} travel_timeout_ms={stopgap('travel_timeout_ms')}"
            leader = self.follows(sw)
            if leader:
                if leader not in switches:
                    self.problems.append(f"switch {sw}: its name gangs it with {leader}, which is no switch of "
                                         f"{self.ix_name}")
                if sw in commanded:
                    self.problems.append(f"follower {sw}: it follows {leader} and has switch controls of its own")
                out.append(f"follower {sw} {roles['switch']} {wire(sw)} follows={leader} {tail}")
            else:
                words = self.taxonomy(sw)
                if words is None:
                    continue
                authorization, operation = words
                if (authorization in ("controlled", "dual")) != (sw in commanded):
                    self.problems.append(f"switch {sw}: it is {authorization}, and the chart has "
                                         f"{'' if sw in commanded else 'no '}switch controls for it")
                out.append(f"switch {sw} {authorization} {operation} {roles['switch']} {wire(sw)} {tail}")
                crew = authorization == "locked" or (authorization == "uncontrolled" and operation != "manual")
                lever = self.crew_lever(sw) if crew else None
                if lever:
                    levers_of.append(f"switchlever {sw} {roles['lock']} {lever} nv={stopgap('lever.nv')}")
                elif authorization == "locked" and operation != "manual":
                    self.problems.append(f"switch {sw}: it is locked and has a motor, and no crew lever device "
                                         f"serves it: nothing could ask for its points")
            decl = self.turnout_declaration(sw)
            if decl is None:
                why = self.undriven.get(sw)
                declarations.append(f"# STOPGAP {roles['switch']} {wire(sw)}: {why}: simulated" if why else
                                    f"# no binding for {roles['switch']} {wire(sw)}: simulated")
                continue
            declarations.append(f"appliance {roles['switch']} {wire(sw)} {decl[0]}")
            for chip in decl[1]:
                if chip.split("/")[0] not in processors:
                    processors.append(chip.split("/")[0])
        for proc in processors:
            for address, chip in sorted(self.processors[proc].get("drivers", {}).items()):
                flavor = self.flavor(chip.get("given", {}))
                out.append(f"chip {proc} {address} {chip.get('given', {}).get('IC')}{' ' + flavor if flavor else ''}")
        out += declarations
        out += levers_of
        lock_fns = sorted({f["appliance"] for f in controls if f["class"] == "lock"})
        for name in lock_fns:
            a = self.apps.get(name, {})
            if a.get("given", {}).get("Style") != "lock":
                self.problems.append(f"lock {name}: no switch {name} of Style lock in the interlocking")
                continue
            devices = [d for d in self.ix.get("devices", []) if d.get("given", {}).get("Appliance") == "lever"
                       and d["given"].get("Style") == "lock" and d["given"].get("Name") == name]
            if len(devices) != 1:
                self.problems.append(f"lock {name}: {len(devices)} lock lever devices; need exactly one")
                continue
            covered = [name] + [_local(self.ix_name, d) for d in a.get("derived", {}).get("derails", [])]
            for sw in covered:
                if sw not in switches:
                    self.problems.append(f"lock {name}: covers {sw}, which is no switch of {self.ix_name}")
            out.append(f"lock {name} {roles['lock']} {stopgap('id.lock').format(interlocking=self.ix_name, name=name)} switches={','.join(covered)} "
                       f"nv={stopgap('lock.nv')}")
        for lever in levers:
            out.append(f"lever {lever} time_locking_ms={stopgap('time_locking_ms')}")
        for n in sorted(masts, key=codeline_chart._natural):
            heads = [h for h in masts[n]["given"].get("heads", "").split(",") if h]
            out.append(f"mast {n} {roles['mast']} {wire(n)} nv=mast.heads:{len(heads)}")
        for c in calls:
            lamp = self.call_lamp(c)
            out.append(f"call {c} {roles['lamp']} {lamp}" if lamp else f"call {c}")
        lamp_fns = [f["appliance"] for f in ch["indications"] if f["class"] == "lamp"]
        for n in lamp_fns:
            kind = self.apps.get(n, {}).get("given", {}).get("Appliance")
            if kind == "contact":
                out.append(f"contact {n} {roles['contact']} {wire(n)}")
            else:
                out.append(f"# STOPGAP lamp {n}: the project file names no source for this lamp; it reads dark")
                out.append(f"lamp {n}")
        for r in routes:
            out.append(
                f"route {r['name']} mast={r['mast']} presents={','.join(r['presents']) or '-'} "
                f"caps={','.join(r['caps']) or '-'} "
                f"levers={','.join(f'{l}:{d}' for l, d in r['levers'])} "
                f"align={','.join(f'{s}:{w}:{c or chr(45)}' for s, w, c in r['align'])} "
                f"clears={','.join(r['clears'])} approach={r['approach'] or '-'} next={stopgap('next')}")
        for d in self.dropped:
            out.append(f"# no route {d}")
        listed = set(switches) | used | set(masts) | set(lock_fns) | set(calls) | set(lamp_fns)
        for n, a in sorted(self.apps.items()):
            if n not in listed:
                out.append(f"# not in the plant: {a.get('given', {}).get('Appliance')} {n}")
        return out


def build(project: Path, station: str) -> tuple[list[str], list[str]]:
    raw = project.read_bytes()
    model = codeline_chart.load(project)
    if model.get("schema") != SCHEMA:
        return [], [f"{project} is {model.get('schema') or 'of no schema'}; this tool reads {SCHEMA}"]
    result = codeline_chart.derive(model)
    charts = [s for s in result["stations"] if s["station"] == station]
    if len(charts) != 1:
        return [], [f"no station named {station!r}"]
    st = Station(model, charts[0])
    # A chart problem is the whole project's (it is located by office unit, not by station), and
    # the deriver itself exits 1 on any: no station file is written from a chart with problems.
    problems = [f"{p['where']}: {p['text']}" for p in result["problems"]]
    try:
        source = str(project.resolve().relative_to(Path.cwd()))
    except ValueError:
        source = str(project)
    lines = st.lines(source, hashlib.sha256(raw).hexdigest()[:8])
    return lines, problems + st.problems


USAGE = "usage: station_file.py [project.json] --station NAME"


def main(argv: list[str]) -> int:
    args = list(argv)
    if "--station" not in args or args.index("--station") + 1 >= len(args):
        print(USAGE, file=sys.stderr)
        return 2
    i = args.index("--station")
    station = args[i + 1]
    del args[i:i + 2]
    project = Path(args[0]) if args else codeline_chart.DEFAULT_PROJECT
    lines, problems = build(project, station)
    if problems:
        for p in problems:
            print(f"station_file: {p}", file=sys.stderr)
        return 1
    sys.stdout.write("".join(line + "\n" for line in lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
