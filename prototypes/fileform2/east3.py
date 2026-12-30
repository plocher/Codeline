"""Throwaway: level 4 of the example file east of Sargent.

Gives each of the field units Logan, Aromas, Watsonville Yard and Watsonville Junction a
processor with its boards and devices, and gives the office SouthCTC the levers, lamps and
CODE contacts of those places. The wiring is made up: pins are taken in order.

    uv run python prototypes/fileform2/east3.py
    uv run python tools/derive_model.py docs/examples/corporal.design.json -o docs/examples/corporal.design.json
    uv run python prototypes/fileform2/corporal.py
"""
import json
import pathlib

FILE = pathlib.Path(__file__).resolve().parents[2] / "docs/examples/corporal.design.json"
PLACES = ["Logan", "Aromas", "Watsonville Yard", "Watsonville Junction"]


class Pins:
    """Pins of 16-pin chips, taken in order from the first address."""

    def __init__(self, first):
        self.next = 0
        self.first = first

    def take(self, *names):
        out = {}
        for name in names:
            out[name] = f"0x{self.first + self.next // 16:02X}/{self.next % 16}"
            self.next += 1
        return out

    def chips(self):
        return [f"0x{self.first + i:02X}" for i in range((self.next + 15) // 16)]


def field(design, place):
    things = design["places"][place]
    pins = Pins(0x20)
    devices, elements = [], []
    on_switch = set()
    for key, switch in things["switch"].items():
        circuit = switch["track circuits"][0]
        on_switch.add(circuit)
        devices.append({"type": "SWITCH_OS",
                        "serves": [{"at": place, "switch": key}, {"at": place, "track circuit": circuit}],
                        "wiring": pins.take("M", "N", "R", "OCC")})
    for key, mast in things["mast"].items():
        heads = [{"type": "HEAD_3MUX2A", "head": "AB"[i], "wiring": pins.take("S0", "S1")}
                 for i in range(mast["heads"])]
        devices.append({"type": "MAST", "serves": {"at": place, "mast": key}, "elements": heads})
    for key in things["track circuit"]:
        if key not in on_switch:
            elements.append({"type": "SENSOR", "serves": {"at": place, "track circuit": key},
                             "wiring": pins.take("OCC"), "holdoff.dropout_ms": 1500})
    return {"board": "cpNode-Xiao", "runs": [{"field unit": place}],
            "boards": [{"type": "cpNode-IOX", "chips": {chip: {"type": "MCP23017"}}} for chip in pins.chips()],
            "devices": devices, "elements": elements}


def office(design, processor, place, pins):
    things = design["places"][place]
    processor["elements"].append({"type": "CONTACT", "serves": {"code": place}, "wiring": pins.take("CONTACT")})
    for key, switch in things["switch"].items():
        processor["elements"].append({"type": "LAMP", "serves": {"at": place, "track lamp": switch["track circuits"][0]},
                                      "wiring": pins.take("LAMP")})
        if "follows" not in switch:
            processor["devices"].append({"type": "SWITCH_LEVER", "serves": {"at": place, "switch control": key},
                                         "wiring": pins.take("NWK", "RWK", "RWS", "NWS")})
    for key in things["signal"]:
        processor["devices"].append({"type": "SIGNAL_LEVER", "serves": {"at": place, "signal control": key},
                                     "wiring": pins.take("NGS", "HS", "SGS", "NGK", "SGK", "STOP")})


def main():
    design = json.loads(FILE.read_text())
    pins = Pins(0x1D)
    south = design["processors"]["SouthCTC"]
    for place in PLACES:
        design["processors"][place] = field(design, place)
        office(design, south, place, pins)
    for chip in pins.chips():
        south["chips"][chip] = {"type": "MAX7313"}
    FILE.write_text(json.dumps(design, indent=1) + "\n")


main()
