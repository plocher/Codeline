"""Unit tests of a symbol's units below the importer: the units' names as the library readers give them
(``tools/kicad_services``), and each pin's unit in the importer's input (``tools/layout_compiler/source.py``).

The donor's file also held the lint of the train order and switch symbols (``tools/contract/lint_symbol_fields.py``);
the symbol lint was not harvested, and those tests stayed with it.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.kicad_services.sch_text import library_symbols
from tools.kicad_services.symbol_library_reader import SymbolLibraryReader
from tools.layout_compiler.source import Net, PinRef, Symbol, from_netlist, from_symbols


def _pin(name: str, number: str, etype: str) -> str:
    return (f'\t\t\t(pin {etype} line\n\t\t\t\t(at 0 0 0)\n\t\t\t\t(length 2.54)\n'
            f'\t\t\t\t(name "{name}"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n'
            f'\t\t\t\t(number "{number}"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)\n')


def _prop(name: str, value: str) -> str:
    return f'\t\t(property "{name}" "{value}"\n\t\t\t(at 0 0 0)\n\t\t)\n'


def _unit(symbol: str, unit: int, name: str | None, pins: list[tuple[str, str, str]]) -> str:
    head = f'\t\t(symbol "{symbol}_{unit}_1"\n' + (f'\t\t\t(unit_name "{name}")\n' if name else "")
    return head + "".join(_pin(*p) for p in pins) + "\t\t)\n"


def face_pins(unit: int) -> list[tuple[str, str, str]]:
    n = (unit - 1) * 4
    return [("STOP", str(n + 1), "input"), ("SLOW", str(n + 2), "input"), ("CALLON", str(n + 3), "input"), ("IND", str(n + 4), "output")]


def library(units: list[tuple[int, str | None, list]], name: str = "Device-TrainOrder", fields: dict[str, str] | None = None, **props: str) -> str:
    """A one-symbol library text: ``units`` are (number, unit name or None, pins); ``fields`` replaces the default
    train order unit device's fields, ``props`` adds to them."""
    if fields is None:
        fields = {"Role": "DEVICE", "Appliance": "train_order", "Name": "${Value}", "Pin.STOP": "binary", "Pin.SLOW": "binary",
                  "Pin.CALLON": "binary", "Pin.IND": "indication"}
    fields = {**fields, **props}
    return ('(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "kicad_symbol_editor")\n\t(symbol "' + name + '"\n'
            + _prop("Reference", "D") + '\t\t(property "Value" ""\n\t\t\t(at 0 0 0)\n\t\t\t(do_not_autoplace yes)\n\t\t)\n'
            + "".join(_prop(k, v) for k, v in fields.items())
            + '\t\t(property "ki_locked" ""\n\t\t\t(at 0 0 0)\n\t\t)\n'
            + "".join(_unit(name, u, n, p) for u, n, p in units) + "\t)\n)\n")


TWO_FACES = library([(1, "N", face_pins(1)), (2, "S", face_pins(2))])

class UnitNames(unittest.TestCase):
    def test_the_text_reader_lists_the_units_names(self):
        sym = library_symbols(TWO_FACES)["Device-TrainOrder"]
        self.assertEqual(sym["unit_names"], {1: "N", 2: "S"})
        self.assertEqual(sym["units"][2], ["STOP", "SLOW", "CALLON", "IND"])
        self.assertEqual(library_symbols(library([(1, None, face_pins(1))]))["Device-TrainOrder"]["unit_names"], {})

    def test_the_library_reader_gives_each_pin_its_unit_and_the_units_their_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / "Fixture.kicad_sym"
            lib.write_text(TWO_FACES)
            sym = SymbolLibraryReader().read(lib).get("Device-TrainOrder")
        self.assertEqual(sym.unit_names, {1: "N", 2: "S"})
        self.assertEqual({p.number: p.unit for p in sym.pins}, {str(n): 1 + (n - 1) // 4 for n in range(1, 9)})
        self.assertEqual((sym.unit_name_of("1"), sym.unit_name_of("8"), sym.unit_name_of("9")), ("N", "S", ""))


NETLIST = """(export (version "E")
  (design (source "{sch}"))
  (components
    (comp (ref "D1") (value "Gilroy")
      (fields (field (name "Role") "DEVICE") (field (name "Appliance") "train_order") (field (name "Name") "Gilroy"))
      (libsource (lib "Fixture") (part "Device-TrainOrder"))
      (sheetpath (names "/X/") (tstamps "/aaaa/")))
    (comp (ref "X1") (value "0x20")
      (fields (field (name "Role") "IODRIVER") (field (name "IC") "MAX7311") (field (name "Address") "0x20"))
      (libsource (lib "Nowhere") (part "Driver"))
      (sheetpath (names "/X/") (tstamps "/aaaa/"))))
  (nets
    (net (code "1") (name "ns") (node (ref "D1") (pin "1") (pinfunction "STOP_1") (pintype "input")) (node (ref "X1") (pin "1") (pinfunction "A0_1") (pintype "output")))
    (net (code "2") (name "ss") (node (ref "D1") (pin "5") (pinfunction "STOP_5") (pintype "input")) (node (ref "X1") (pin "2") (pinfunction "A1_2") (pintype "output")))))
"""


class PinUnits(unittest.TestCase):
    def test_a_fragment_states_a_pins_unit_and_the_source_reads_pins_by_unit(self):
        d1 = Symbol("D1", "Railroad-Field:Device-TrainOrder", "", {"Role": "DEVICE", "Appliance": "train_order", "Name": "Gilroy"}, "/X/")
        x1 = Symbol("X1", "Railroad-HardwareIO:Driver", "", {"Role": "IODRIVER", "IC": "MAX7311", "Address": "0x20"}, "/X/")
        src = from_symbols([d1, x1], [Net("ns", (PinRef("D1", "STOP", unit="N"), PinRef("X1", "A0"))),
                                       Net("ss", (PinRef("D1", "STOP", unit="S"), PinRef("X1", "A1"))),
                                       Net("i", (PinRef("D1", "IND"), PinRef("X1", "A2")))])
        by_unit = src.pins_of_units("D1")
        self.assertEqual({u: sorted(pins) for u, pins in by_unit.items()}, {"N": ["STOP"], "S": ["STOP"], "": ["IND"]})
        self.assertEqual((by_unit["N"]["STOP"].name, by_unit["S"]["STOP"].name), ("ns", "ss"))
        self.assertEqual(src.pins_of_units("X1"), {"": {"A0": by_unit["N"]["STOP"], "A1": by_unit["S"]["STOP"], "A2": by_unit[""]["IND"]}})

    def test_two_pins_of_one_name_are_read_by_unit_only_and_refused_when_a_unit_has_no_name(self):
        """Same-named pins never overwrite each other: in named units of their own they are read by unit and left out
        of pins_of; one of them in no named unit, or two in one unit, is refused."""
        d1 = Symbol("D1", "Railroad-Field:Device-TrainOrder", "", {"Role": "DEVICE", "Appliance": "train_order", "Name": "Gilroy"}, "/X/")
        x1 = Symbol("X1", "Railroad-HardwareIO:Driver", "", {"Role": "IODRIVER", "IC": "MAX7311", "Address": "0x20"}, "/X/")
        both = [Net("ns", (PinRef("D1", "STOP", unit="N"), PinRef("X1", "A0"))), Net("ss", (PinRef("D1", "STOP", unit="S"), PinRef("X1", "A1")))]
        src = from_symbols([d1, x1], both)
        self.assertEqual(sorted(src.pins_of("D1")), [])
        self.assertIsNone(src.net_of("D1", "STOP"))
        self.assertEqual({u: sorted(p) for u, p in src.pins_of_units("D1").items()}, {"N": ["STOP"], "S": ["STOP"]})
        for second in (PinRef("D1", "STOP"), PinRef("D1", "STOP", unit="N")):
            with self.assertRaises(ValueError) as e:
                from_symbols([d1, x1], [both[0], Net("ss", (second, PinRef("X1", "A1")))])
            self.assertIn("Railroad-Field:Device-TrainOrder(Gilroy): 2 pins named 'STOP'", str(e.exception))   # located by symbol and Name, never by reference
        unnamed = [Net("a", (PinRef("D1", "STOP"), PinRef("X1", "A0"))), Net("b", (PinRef("D1", "STOP"), PinRef("X1", "A1")))]
        src = from_symbols([d1, x1], unnamed)                            # repeats in unnamed units read as before: the last wins
        self.assertEqual(src.net_of("D1", "STOP").name, "b")

    def test_a_netlist_names_each_pins_unit_from_the_library_the_export_names(self):
        """The netlist carries pin numbers; the library says which unit each is drawn in and what the unit is called.
        A library that cannot be found names no unit."""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "Fixture.kicad_sym").write_text(TWO_FACES)
            net = Path(tmp) / "x.net"
            net.write_text(NETLIST.format(sch=str(Path(tmp) / "x.kicad_sch")))
            src = from_netlist(net, libraries={"Fixture": Path(tmp) / "Fixture.kicad_sym"})
            self.assertEqual({u: sorted(p) for u, p in src.pins_of_units("D1").items()}, {"N": ["STOP"], "S": ["STOP"]})
            self.assertEqual(sorted((p.ref, p.pin, p.unit) for n in src.nets for p in n.pins),
                             [("D1", "STOP", "N"), ("D1", "STOP", "S"), ("X1", "A0", ""), ("X1", "A1", "")])
            src = from_netlist(net, libraries={})
            self.assertEqual(src.pins_of_units("D1"), {"": {"STOP": src.net_of("D1", "STOP")}})


if __name__ == "__main__":
    unittest.main()
