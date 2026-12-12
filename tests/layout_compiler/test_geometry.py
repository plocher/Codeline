"""Unit tests of the geometry piece of the KiCad importer (``tools/layout_compiler/geometry.py``) and of the sheet
reader below it: the anchor, the style rule, the glyph frame, the transform for every orientation KiCad can write (the
direction of a 90-degree turn was asked of kicad-cli by the donor's ``tests/fixtures/kicad/rotation_probe.py``,
2026-10-25: counter-clockwise as seen on the page), the chaining of wires into runs, the reading of hierarchical
labels. All on symbols and placements built in memory. (ADR 0010; ADR 0011 section 7.)

What the importer writes for a whole drawing is functional behaviour and is stated by the import features
(``tools/layout_compiler/features/corpus/spcoast.feature``: the donor's SPCoast geometry gates), not here.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools import layout_model
from tools.kicad_services.schematic_reader import SchematicPlacementReader
from tools.kicad_services.types import LibrarySymbol, SchematicPlacement, SymbolGraphic, SymbolPin
from tools.layout_compiler import geometry


def pin(name, x, y, rotation=0.0, length=0.0, hidden=False, number=None):
    return SymbolPin(number or name, name, "passive", x, y, rotation, length, hidden)


def switch_like():
    """A three-pin glyph shaped like a switch: C at the library origin's left, N right, R up and right (y up)."""
    return LibrarySymbol("Sw", "SW", (pin("C", -11.43, 0.0), pin("N", 17.78, 0.0, 180.0), pin("R", 17.78, 16.51, 180.0)),
                         graphics=(SymbolGraphic("polyline", ((-11.43, 0.0), (17.78, 0.0)), stroke_width=0.4064, stroke_type="default", fill_type="none"),
                                   SymbolGraphic("polyline", ((0.0, 0.0), (17.78, 16.51)), stroke_width=0, stroke_type="default", fill_type="none"),
                                   SymbolGraphic("circle", ((2.54, -5.08),), radius=1.27, stroke_width=0, stroke_type="default", fill_type="color", fill_color=(255.0, 255.0, 0.0, 1.0)),
                                   SymbolGraphic("text", ((5.08, 2.54),), text="H", size=1.27, justify="left bottom")))


class GlyphRules(unittest.TestCase):
    def test_anchor_is_the_lowest_then_leftmost_pin(self):
        self.assertEqual(geometry.anchor_of({"C": (-11.43, 0.0), "N": (17.78, 0.0), "R": (17.78, 16.51)}), (-11.43, 0.0))
        self.assertEqual(geometry.anchor_of({"A": (-2.54, 0.0), "B": (2.54, 0.0)}), (-2.54, 0.0))     # a joint: its left pin
        self.assertEqual(geometry.anchor_of({"Track": (0.0, -2.54)}), (0.0, -2.54))                 # one pin: that pin
        self.assertEqual(geometry.anchor_of({"lo": (5.0, -1.0), "left": (-5.0, 0.0)}), (5.0, -1.0))  # lowest wins over leftmost
        self.assertEqual(geometry.anchor_of({}), (0.0, 0.0))

    def test_style_is_written_only_where_not_kicads_default(self):
        plain = SymbolGraphic("polyline", stroke_width=0, stroke_type="default", fill_type="none")
        self.assertEqual(geometry.style_of(plain), {})
        wide = SymbolGraphic("polyline", stroke_width=0.4064, stroke_type="solid", fill_type="none")
        self.assertEqual(geometry.style_of(wide), {"stroke": {"width": 0.4064}})
        dashed = SymbolGraphic("polyline", stroke_width=0, stroke_type="dash", fill_type="outline")
        self.assertEqual(geometry.style_of(dashed), {"stroke": {"type": "dash"}, "fill": {"type": "outline"}})
        red = SymbolGraphic("circle", fill_type="color", fill_color=(255.0, 0.0, 0.0, 0.5))
        self.assertEqual(geometry.style_of(red), {"fill": {"type": "color", "color": "#ff0000", "opacity": 0.5}})
        opaque = SymbolGraphic("circle", fill_type="color", fill_color=(0.0, 128.0, 0.0, 1.0))
        self.assertEqual(geometry.style_of(opaque), {"fill": {"type": "color", "color": "#008000"}})

    def test_glyph_is_stated_in_the_files_frame_with_its_anchor_at_the_origin(self):
        g = geometry.glyph_of(switch_like())
        self.assertEqual(g["ports"], {"C": {"x": 0.0, "y": 0.0}, "N": {"x": 29.21, "y": 0.0}, "R": {"x": 29.21, "y": -16.51}})   # y down: R rises
        kinds = sorted(p["type"] for p in g["shape"])
        self.assertEqual(kinds, ["circle", "polyline", "polyline", "text"])
        straight = next(p for p in g["shape"] if p["type"] == "polyline" and p.get("stroke"))
        self.assertEqual(straight, {"type": "polyline", "points": "0.0,0.0 29.21,0.0", "stroke": {"width": 0.4064}})
        diverging = next(p for p in g["shape"] if p["type"] == "polyline" and not p.get("stroke"))
        self.assertEqual(diverging, {"type": "polyline", "points": "11.43,0.0 29.21,-16.51"})                      # width 0: no width
        circle = next(p for p in g["shape"] if p["type"] == "circle")
        self.assertEqual(circle, {"type": "circle", "center": {"x": 13.97, "y": 5.08}, "radius": 1.27, "fill": {"type": "color", "color": "#ffff00"}})
        text = next(p for p in g["shape"] if p["type"] == "text")
        self.assertEqual(text, {"type": "text", "text": "H", "at": {"x": 16.51, "y": -2.54}, "size": 1.27, "justify": "left bottom"})

    def test_a_pins_drawn_line_is_a_primitive_and_a_hidden_or_zero_length_pin_draws_nothing(self):
        sym = LibrarySymbol("P", "P", (pin("A", 0.0, 0.0, 0.0, 2.54), pin("B", 5.08, 0.0, 90.0, 2.54, hidden=True), pin("Z", 2.54, 0.0)))
        g = geometry.glyph_of(sym)
        self.assertEqual(g["shape"], [{"type": "polyline", "points": "0.0,0.0 2.54,0.0"}])
        self.assertEqual(set(g["ports"]), {"A", "B", "Z"})


class TransformRules(unittest.TestCase):
    """§4.3: the transform stated in the Layout Data Model File's frame lands every pin where KiCad's does."""

    def test_kicad_turns_counter_clockwise_as_seen_on_the_page(self):
        """The probe's fact (2026-10-25): a pin below the origin (library 0,-2.54) turned by 90 lands to the right."""
        pl = SchematicPlacement("DOT3", "L:GCOR Rule 9.14 DoT_Left", 189.23, 71.12, 90.0)
        self.assertEqual(tuple(round(v, 2) for v in geometry.kicad_place(pl, (0.0, -2.54))), (191.77, 71.12))
        pl270 = SchematicPlacement("DOT3", "L:GCOR Rule 9.14 DoT_Left", 189.23, 71.12, 270.0)
        self.assertEqual(tuple(round(v, 2) for v in geometry.kicad_place(pl270, (0.0, -2.54))), (186.69, 71.12))

    def test_every_orientation_kicad_can_write_agrees_pin_by_pin(self):
        sym = switch_like()
        glyph = geometry.glyph_of(sym)
        pins = {p.name: (p.x, p.y) for p in sym.pins}
        anchor = geometry.anchor_of(pins)
        for rotation in (0.0, 90.0, 180.0, 270.0):
            for mirror in ("", "x", "y"):
                pl = SchematicPlacement("S1", "L:Sw", 100.33, 50.8, rotation, mirror)
                at = geometry.kicad_place(pl, anchor)
                row = {"at": {"x": at[0], "y": at[1]}, "rotation": int(rotation), "mirror": mirror}
                for name, local in pins.items():
                    want = geometry.kicad_place(pl, local)
                    port = glyph["ports"][name]
                    got = geometry.page_of(row, (port["x"], port["y"]))
                    self.assertAlmostEqual(got[0], want[0], 6, (rotation, mirror, name))
                    self.assertAlmostEqual(got[1], want[1], 6, (rotation, mirror, name))

    def test_the_stated_formula(self):
        """A glyph-local point turned 90 counter-clockwise on a y-down page: (x, y) -> (y, -x) before translation."""
        self.assertEqual(tuple(round(v, 4) for v in geometry.page_of({"at": {"x": 0, "y": 0}, "rotation": 90}, (10.0, 2.0))), (2.0, -10.0))
        self.assertEqual(tuple(round(v, 4) for v in geometry.page_of({"at": {"x": 0, "y": 0}, "mirror": "y"}, (10.0, 2.0))), (-10.0, 2.0))
        self.assertEqual(tuple(round(v, 4) for v in geometry.page_of({"at": {"x": 0, "y": 0}, "mirror": "x"}, (10.0, 2.0))), (10.0, -2.0))
        # mirror first: (10, 2) -> (-10, 2); then the turn: (2, 10); then translate
        self.assertEqual(tuple(round(v, 4) for v in geometry.page_of({"at": {"x": 1, "y": 1}, "mirror": "y", "rotation": 90}, (10.0, 2.0))), (3.0, 11.0))


class RunRules(unittest.TestCase):
    def test_wires_chain_end_to_end_break_at_ports_and_drop_collinear_vertices(self):
        wires = [((0.0, 0.0), (10.0, 0.0)), ((10.0, 0.0), (20.0, 0.0)), ((20.0, 0.0), (20.0, 5.0)), ((20.0, 5.0), (30.0, 5.0))]
        self.assertEqual(geometry.chain(wires, set()), [[(0.0, 0.0), (20.0, 0.0), (20.0, 5.0), (30.0, 5.0)]])
        two = geometry.chain(wires, {(20.0, 0.0)})                                     # a port in the middle splits the run
        self.assertEqual(sorted(geometry._ordered(r) for r in two), [[(0.0, 0.0), (20.0, 0.0)], [(20.0, 0.0), (20.0, 5.0), (30.0, 5.0)]])

    def test_a_run_is_stated_from_its_lesser_end(self):
        self.assertEqual(geometry._ordered([(5.0, 1.0), (1.0, 1.0)]), [(1.0, 1.0), (5.0, 1.0)])
        self.assertEqual(geometry._ordered([(1.0, 1.0), (5.0, 1.0)]), [(1.0, 1.0), (5.0, 1.0)])


class LabelRules(unittest.TestCase):
    """ADR 0013 §7.1: a hierarchical label continues a run. The reader states each label as drawn, its name and anchor;
    geometry states a run's end on one as ``label:<Name>`` and nothing else."""

    SHEET = """(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "0")
  (paper "A4")
  (lib_symbols)
  (wire (pts (xy 10 20) (xy 30 20)) (stroke (width 0) (type default)) (uuid "1"))
  (hierarchical_label "ToSargentMT" (shape bidirectional) (at 30 20 0) (effects (font (size 1.27 1.27)) (justify left)) (uuid "2"))
  (hierarchical_label "Beet Loader 1" (shape input) (at 30 40 180) (uuid "3"))
)
"""

    def test_the_reader_states_every_hierarchical_label_with_its_name_and_anchor(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.kicad_sch"
            path.write_text(self.SHEET, encoding="utf-8")
            model = SchematicPlacementReader().read(path)
        self.assertEqual([(lb.name, lb.x, lb.y, lb.rotation, lb.shape) for lb in model.hierarchical_labels],
                         [("ToSargentMT", 30.0, 20.0, 0.0, "bidirectional"), ("Beet Loader 1", 30.0, 40.0, 180.0, "input")])
        self.assertEqual(model.wires, [((10.0, 20.0), (30.0, 20.0))])            # a label is no wire and no junction
        self.assertEqual(model.junctions, set())

    def test_a_label_end_is_the_labels_name_and_the_schema_takes_it(self):
        self.assertEqual(geometry.LABEL_END + "ToSargentMT", "label:ToSargentMT")
        run = {"points": "0.0,0.0 10.0,0.0", "relations": {"from": "Luchessa:783.R", "to": "label:Beet Loader 1"}}
        self.assertEqual(layout_model.errors({**layout_model.loads(layout_model.dumps(_minimal_file(run)))}), [])


def _minimal_file(run: dict) -> dict:
    """The least Layout Data Model File that holds one run of geometry, for the schema check."""
    return {"schema": layout_model.SCHEMA_ID, "layout": {"name": "T"},
            "interlockings": {"X": {"geometry": {"appliances": {}, "houses": {}, "track": [run], "markers": []}}},
            "provenance": {"sourceType": "test", "writer": {"name": "tests", "version": "0"}}}


class Facing(unittest.TestCase):
    """Which way a mast glyph faces (the owner, 2026-11-08): unturned LEFT, a half turn RIGHT, a mirror across y swaps
    them, a quarter turn neither. The same transform as the file's placement transform, so the sheet and the file agree."""

    def test_the_glyphs_turn_says_which_trains_it_faces(self):
        self.assertEqual(geometry.facing({"at": {"x": 0, "y": 0}}), "LEFT")
        self.assertEqual(geometry.facing({"at": {"x": 0, "y": 0}, "rotation": 180}), "RIGHT")
        self.assertEqual(geometry.facing({"at": {"x": 0, "y": 0}, "mirror": "y"}), "RIGHT")
        self.assertEqual(geometry.facing({"at": {"x": 0, "y": 0}, "rotation": 180, "mirror": "y"}), "LEFT")
        self.assertEqual(geometry.facing({"at": {"x": 0, "y": 0}, "rotation": 180, "mirror": "x"}), "RIGHT")
        self.assertIsNone(geometry.facing({"at": {"x": 0, "y": 0}, "rotation": 90}))
        self.assertIsNone(geometry.facing({"at": {"x": 0, "y": 0}, "rotation": 270}))


if __name__ == "__main__":
    unittest.main()
