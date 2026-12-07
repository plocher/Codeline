"""Steps that read where a diagnostic is located: its place in the model (``where``), the entities it names, its
place in the drawing (``source``) and the end of its printed line. Added in Codeline (2026-12-06) for the donor's
``Locations`` scenarios (``tests/test_trackplan.py``); used by ``trackplan/diagnostic_location.feature``.
"""
from __future__ import annotations

import re

from behave import then

_HANDLE = re.compile(r"<([^<>.]+)>")


def _one(context, code: str):
    found = context.seams.report.by_code(code)
    assert len(found) == 1, f"{code}: reported {len(found)} times"
    return found[0]


def _ids(context, text: str) -> str:
    """``<REF>`` is the id of the row written for the symbol REF."""
    return _HANDLE.sub(lambda m: context.seams.source.symbols[m.group(1)].uuid, text)


@then('the one diagnostic "{code}" has the model path "{where}"')
def located_in_model(context, code, where):
    got = _one(context, code).where
    assert got == _ids(context, where), f"{code}: its model path is {got!r}"


@then('the one diagnostic "{code}" has no model path and names no entity')
def not_in_model(context, code):
    d = _one(context, code)
    assert (d.where, tuple(d.entities)) == ("", ()), f"{code}: model path {d.where!r}, entities {d.entities!r}"


@then('the one diagnostic "{code}" names these entities, in order:')
def names_entities(context, code):
    got = list(_one(context, code).entities)
    want = [_ids(context, row["Entity"].strip()) for row in context.table]
    assert got == want, f"{code}: its entities are {got!r}"


@then('the one diagnostic "{code}" is located in the drawing at "{source}"')
def located_in_drawing(context, code, source):
    got = _one(context, code).source
    assert got == source, f"{code}: its place in the drawing is {got!r}"


@then('the printed line of the one diagnostic "{code}" ends with "{tail}"')
def printed_ends(context, code, tail):
    got = str(_one(context, code))
    assert got.endswith(tail), f"{code}: printed as {got!r}"
