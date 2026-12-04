#!/usr/bin/env python3
"""Functional scenario: the bindings a station file carries, and the checks made on paper.

tools/station_file.py reads relations.bindings of the field devices and layout.processors:

1. Every station that derives declares, for each of its switches with a machine device, a
   turnout on driver `bit` with the device's M, N and R pins, whoever asks for its points (the
   field unit drives every machine); and a `chip` record for every chip of the processors it names.
2. A project file whose bindings are wrong on paper writes no station file, and says why:
   a pin bound twice, a chip its processor does not have, a pin its IC does not have, a binding
   that is not processor/chip/pin, a commanded switch whose motor pin gives no bits.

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
for station in ("Corporal", "Sargent", "Luchessa", "Christopher"):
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
        if name not in decls:                             # a servo: the factory has no driver for it yet
            good &= any(l.startswith(f"# STOPGAP turnout {station}:{name}: ") for l in lines)
            continue
        pins = dict(p.split(":", 1) for p in decls[name].split("pins=")[1].split()[0].split(","))
        want = {k: bound[k] for k in ("M", "N", "R") if k in bound}
        good &= pins == want and "driver=bit" in decls[name]
        good &= ("turnout.motor_control:CONSTANT" in decls[name]) == ("M" in pins)
        good &= all(ref.rsplit("/", 1)[0] in chips for ref in pins.values())
    check(good and bool(decls), f"{station}: every switch with a machine device is declared from its bindings")

# 2. what is refused on paper
check(says(problems_of(lambda m: machine(m, "Corporal", "829")["relations"]["bindings"].update(
    N=machine(m, "Corporal", "827")["relations"]["bindings"]["N"])), "is already bound to"),
      "a pin bound twice is a problem")
check(says(problems_of(lambda m: machine(m, "Corporal", "829")["relations"]["bindings"].update(M="Corporal/0x2F/A1")),
           "processor Corporal has no chip 0x2F"), "a chip its processor does not have is a problem")
check(says(problems_of(lambda m: machine(m, "Corporal", "829")["relations"]["bindings"].update(M="Nowhere/0x20/A1")),
           "layout.processors has no Nowhere"), "a processor the layout does not have is a problem")
check(says(problems_of(lambda m: machine(m, "Corporal", "829")["relations"]["bindings"].update(M="Corporal/0x21/A9")),
           "a MCP23017 has no pin A9"), "a pin its IC does not have is a problem")
check(says(problems_of(lambda m: machine(m, "Corporal", "829")["relations"]["bindings"].update(M="0x21/B5")),
           "is not processor/chip/pin"), "a binding that is not processor/chip/pin is a problem")


def servo_motor(m: dict) -> None:
    m["layout"]["processors"]["Corporal"]["drivers"]["0x50"] = {"given": {"IC": "PCA9685"}}
    machine(m, "Corporal", "829")["relations"]["bindings"]["M"] = "Corporal/0x50/A1"


def lines_of(change) -> list[str]:
    model = copy.deepcopy(MODEL)
    change(model)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "project.json"
        path.write_text(json.dumps(model))
        lines, problems = station_file.build(path, "Corporal")
    return [] if problems else lines


servo = lines_of(servo_motor)
check(any(l.startswith("# STOPGAP turnout Corporal:829: its motor Corporal/0x50/A1 is on a PCA9685") for l in servo)
      and not any(l.startswith("appliance turnout Corporal:829 ") for l in servo),
      "a switch whose motor is a PWM channel is in the plant and runs simulated, and the file says so "
      "(no servo driver in the factory yet)")

print("PASSED" if not failures else f"FAILED ({failures})")
sys.exit(1 if failures else 0)
