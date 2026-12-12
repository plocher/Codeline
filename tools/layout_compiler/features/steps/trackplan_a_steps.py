"""A step of the trackplan features converted from the donor's unittest scenarios (``tests/test_trackplan.py``).

The drawing tables of ``import_steps.py`` leave an empty cell out: a symbol there cannot state a field that is drawn
and left empty. This step states one."""
from __future__ import annotations

from behave import given


@given('the symbol "{ref}" is drawn with the field {field} left empty')
def field_left_empty(context, ref, field):
    """The field is on the symbol and its value is the empty string (KiCad keeps such a field)."""
    found = [s for s in context.symbols if s.ref == ref]
    assert len(found) == 1, f"{ref}: {len(found)} symbols"
    found[0].fields[field] = ""
