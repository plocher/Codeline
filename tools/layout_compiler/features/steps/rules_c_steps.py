"""Steps of the import features converted from the donor's ``tests/test_layout_compiler.py`` (MastAtoms, RuleTests)
that the generic steps of ``import_steps.py`` cannot state.

Two things. A symbol table drops an empty cell, so a field that is drawn and empty (a desk lever's empty
``Control.<pin>``, KiCad's empty ``Footprint``) or a field whose name the table reserves (``Value``) is stated by its
own step. And the plain When imports without geometry, so a mast glyph's turn is stated by a When of its own.
"""
from __future__ import annotations

from dataclasses import replace

from behave import given, when

from tools.layout_compiler import emit, seams
from tools.layout_compiler.geometry import Geometry
from tools.layout_compiler.source import from_symbols

_WRITTEN = {"(empty)": "", "(space)": " "}


@given('the symbol "{ref}" also has these fields, exactly as drawn:')
def exact_fields(context, ref):
    """Fields added to (or replacing those of) the symbol ``ref``: a table of ``Field`` and ``Value``, where
    ``(empty)`` is a field drawn with no text and ``(space)`` one drawn as a single space."""
    at = [i for i, s in enumerate(context.symbols) if s.ref == ref]
    assert len(at) == 1, f"{ref}: {len(at)} symbols of that reference"
    sym = context.symbols[at[0]]
    more = {row["Field"].strip(): _WRITTEN.get(row["Value"].strip(), row["Value"].strip()) for row in context.table}
    context.symbols[at[0]] = replace(sym, fields={**sym.fields, **more})


@when("the drawing is imported with these mast glyphs placed:")
def imported_with_glyphs(context):
    """The import with geometry, as the KiCad importer always runs it: a table of ``Interlocking``, ``Appliance`` and
    ``Rotation``, the quarter turns of the appliance's glyph in degrees (0 is as the library draws it)."""
    placed: dict = {}
    for row in context.table:
        placed.setdefault(row["Interlocking"].strip(), {}).setdefault("appliances", {})[row["Appliance"].strip()] = {
            "at": {"x": 0, "y": 0}, "rotation": int(row["Rotation"])}
    context.seams = seams.resolve(from_symbols(context.symbols, context.nets))
    context.model = emit.emit(context.seams, geometry=Geometry(interlockings=placed))
