#!/usr/bin/env python3
"""Functional scenario: the bindings a station file carries, and the checks made on paper.

tools/station_file.py reads relations.bindings of the field devices and layout.processors:

1. Every station that derives declares, for each of its switches with a machine device, a
   turnout with the device's M, N and R pins and nothing about their levels, whoever asks for
   its points (the field unit drives every machine); and a `chip` record for every chip of the
   processors it names, a PCA9685 with the flavor its Kind states.
2. A project file whose bindings are wrong on paper writes no station file, and says why:
   a pin bound twice, a chip its processor does not have, a pin its IC does not have, a binding
   that is not processor/chip/pin, a pin that goes the wrong way, a servo on a
   board that is not a servo driver.
3. A project file of another schema version is refused by name, with no traceback.

Run from the repository root: uv run python scenarios/station_bindings.py
"""
import copy
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import station_file  # noqa: E402

PROJECT = ROOT / "tools" / "spcoast.layout.json"
MODEL = json.loads(PROJECT.read_text())
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


def machine(model: dict, ix: str, name: str) -> dict:
    return next(d for d in model["interlockings"][ix]["devices"]
                if d["given"].get("Appliance") == "switch" and d.get("derived", {}).get("serves") == f"{ix}:{name}")


def problems_of(change) -> list[str]:
    model = copy.deepcopy(MODEL)
    change(model)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "project.json"
        path.write_text(json.dumps(model))
        lines, problems = station_file.build(path, "Corporal")
    return problems


def says(problems: list[str], text: str) -> bool:
    ok = any(text in p for p in problems)
    if not ok:
        print(f"        got: {problems}")
    return ok


# 1. what is declared
def pin(m: dict, ix: str, name: str, key: str) -> dict:
    return machine(m, ix, name)["relations"]["bindings"][key]


for station in ("Corporal", "Sargent", "Luchessa", "Christopher", "Gilroy", "GCaltrain"):
    lines, problems = station_file.build(PROJECT, station)
    check(not problems, f"{station}: the bindings have no problem on paper")
    switches = [l.split()[1] for l in lines if l.startswith(("switch ", "follower "))]
    decls = {l.split()[2].split(":", 1)[1]: l for l in lines if l.startswith("appliance turnout ")}
    chips = {f"{l.split()[1]}/{l.split()[2]}" for l in lines if l.startswith("chip ")}
    good = True
    for name in switches:
        try:
            bound = machine(MODEL, station, name)["relations"]["bindings"]
        except StopIteration:
            good &= name not in decls                     # no machine device: no record
            continue
        pins = dict(p.split(":", 1) for p in decls[name].split("pins=")[1].split()[0].split(","))
        want = {k: bound[k]["route"] for k in ("M", "N", "R") if k in bound}
        m = bound["M"]["route"].split("/") if "M" in bound else None
        ic = MODEL["layout"]["processors"][m[0]]["drivers"][m[1]]["given"]["IC"] if m else None
        good &= pins == want and f"driver={'servo' if ic == 'PCA9685' else 'bit'}" in decls[name]
        good &= ("turnout.motor_control:CONSTANT" in decls[name]) == ("M" in pins)
        good &= all(ref.rsplit("/", 1)[0] in chips for ref in pins.values())
    check(good and bool(decls), f"{station}: every switch with a machine device is declared from its bindings")

sargent, _ = station_file.build(PROJECT, "Sargent")
check("chip Sargent 0x27 PCA9685 servo" in sargent and "chip Sargent 0x26 PCA9685 led" in sargent,
      "Sargent: each PCA9685 board has the flavor its Kind states (SERVO, PWM)")
check(any(l.startswith("appliance turnout Sargent:1 driver=servo pins=M:Sargent/0x27/A1,") and "position.speed:5000" in l
          for l in sargent), "Sargent: switch 1, whose motor is a channel of the servo board, is declared on the servo driver")

# 2. what is refused on paper
check(says(problems_of(lambda m: pin(m, "Corporal", "829", "N").update(route=pin(m, "Corporal", "827", "N")["route"])),
           "is already bound to"), "a pin bound twice is a problem")
check(says(problems_of(lambda m: pin(m, "Corporal", "829", "M").update(route="Corporal/0x2F/A1")),
           "processor Corporal has no chip 0x2F"), "a chip its processor does not have is a problem")
check(says(problems_of(lambda m: pin(m, "Corporal", "829", "M").update(route="Nowhere/0x20/A1")),
           "layout.processors has no Nowhere"), "a processor the layout does not have is a problem")
check(says(problems_of(lambda m: pin(m, "Corporal", "829", "M").update(route="Corporal/0x21/A9")),
           "a MCP23017 has no pin A9"), "a pin its IC does not have is a problem")
check(says(problems_of(lambda m: pin(m, "Corporal", "829", "M").update(route="0x21/B5")),
           "is not processor/chip/pin"), "a binding that is not processor/chip/pin is a problem")
check(says(problems_of(lambda m: pin(m, "Corporal", "829", "M").update(direction="input")),
           "a turnout's M is an output"), "a motor pin the file calls an input is a problem")
def board(kind) -> callable:
    """Corporal's 829 with its motor on a new PCA9685 at 0x50 of the given Kind (None: it states none)."""
    def change(m: dict) -> None:
        m["layout"]["processors"]["Corporal"]["drivers"]["0x50"] = {"given": {"IC": "PCA9685", **({"Kind": kind} if kind else {})}}
        pin(m, "Corporal", "829", "M")["route"] = "Corporal/0x50/A1"
    return change


def lines_of(change) -> list[str]:
    model = copy.deepcopy(MODEL)
    change(model)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "project.json"
        path.write_text(json.dumps(model))
        lines, problems = station_file.build(path, "Corporal")
    return [] if problems else lines


base = station_file.build(PROJECT, "Corporal")[0]


def flipped(m: dict) -> None:
    for key in ("M", "N", "R"):
        b = pin(m, "Corporal", "829", key)
        b["sense"] = "low" if b.get("sense") == "high" else "high"


check([l for l in lines_of(flipped) if not l.startswith(("#", "source "))] == [l for l in base if not l.startswith(("#", "source "))],
      "a binding's sense changes nothing in the station file: a wire's level is the driver's business, not the layout's")

servo = lines_of(board("SERVO"))
check(any(l.startswith("appliance turnout Corporal:829 driver=servo pins=M:Corporal/0x50/A1,") for l in servo)
      and "chip Corporal 0x50 PCA9685 servo" in servo,
      "a switch whose motor is a channel of a board of Kind SERVO is declared on the servo driver, with its board")
check(bool(lines_of(board("servo"))), "the board's Kind is read whatever its case")
check(says(problems_of(board("PWM")), "a PCA9685 drives servos or LEDs, not both"),
      "a servo on a board of Kind PWM is a problem: a board is of one flavor")
check(says(problems_of(board(None)), "states no Kind this tool knows"),
      "a PCA9685 that states no Kind is a problem: the flavor is not guessed from what is bound")

# 3. another schema version
check(says(problems_of(lambda m: m.update(schema="layout-model/v3.4.0")), "is layout-model/v3.4.0; this tool reads layout-model/v3.6.0"),
      "a project file of another schema version is refused by name")

print("PASSED" if not failures else f"FAILED ({failures})")
sys.exit(1 if failures else 0)
