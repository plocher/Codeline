"""Steps of the corpus feature: the importer on a whole KiCad project, the SPCoast test corpus.

The corpus is the Railroad drawing at the commit ``tests/layout_model/fixtures/spcoast.corpus.json`` pins; the frozen
fixture ``spcoast.layout.json`` beside it was built from the same commit. The drawing is read there, never the live
one, so an edit to the live drawing changes no scenario (the owner, 2026-11-14). The Railroad repository is checked out
at the commit into a temporary directory once per run (``kicad_services.pinned``: a shared clone, the repository is
only read), the netlist is exported there with kicad-cli and deleted at once, and the checkout is removed when the run
ends. Without kicad-cli, or without the repository and the commit, the scenarios are skipped, never faked.
"""
from __future__ import annotations

import atexit
import copy
import re
import shutil
import tempfile
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path

from behave import given, then, when

from tools import layout_model
from tools.kicad_services import pinned, sch_text
from tools.layout_compiler import emit, geometry, seams
from tools.layout_compiler.source import from_project, from_symbols, kicad_cli_available

FIXTURES = Path(__file__).resolve().parents[4] / "tests" / "layout_model" / "fixtures"
PIN = pinned.Pin.load(FIXTURES / "spcoast.corpus.json")
FROZEN = FIXTURES / "spcoast.layout.json"
AVAILABLE = PIN.available() and kicad_cli_available()
WHY_SKIPPED = f"SPCoast corpus {PIN.repository}@{PIN.commit} not present or kicad-cli missing"

_open = ExitStack()
atexit.register(_open.close)
_read: dict[str, object] = {}                    # the corpus is read and imported once per run


def _corpus():
    if not _read:
        project, libraries = _open.enter_context(pinned.opened(PIN))
        sm = seams.resolve(from_project(project, libraries))
        geo = geometry.read(sm)
        _read.update(sm=sm, geo=geo, model=emit.emit(sm, geometry=geo))
    return _read


@given("the SPCoast drawing at its pinned commit")
def corpus(context):
    if not AVAILABLE:
        context.scenario.skip(WHY_SKIPPED)
        return
    c = _corpus()
    context.seams, context.geometry, context.model = c["sm"], c["geo"], c["model"]


@when("it is imported")
def corpus_imported(context):
    """The import is the Given's: one export and one import serve every scenario."""


@then("the file written is the frozen fixture, byte for byte")
def is_frozen(context):
    got, want = layout_model.dumps(context.model), FROZEN.read_text(encoding="utf-8")
    if got != want:
        a, b = got.splitlines(), want.splitlines()
        first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        raise AssertionError(f"differs from {FROZEN.name} at line {first + 1}: {a[first:first + 1]} is not {b[first:first + 1]}")


@then("the file written is read and written back unchanged")
def round_trips(context):
    text = layout_model.dumps(context.model)
    assert layout_model.dumps(layout_model.loads(text)) == text


@then("these diagnostics are reported, and no other:")
def corpus_diagnostics(context):
    """Every diagnostic of the import, counted by code and level: the importer's and the rule checks' together."""
    got: dict[tuple[str, str], int] = {}
    for d in context.seams.report.diags:
        got[(d.code, d.severity)] = got.get((d.code, d.severity), 0) + 1
    want = {(row["Code"].strip(), row["Level"].strip()): int(row["Count"]) for row in context.table}
    assert got == want, f"reported: {sorted((c, s, n) for (c, s), n in got.items())}"


@then("imported with no geometry, the file is the same less its geometry, its glyphs and its libraries' provenance")
def only_geometry_from_coordinates(context):
    """Nothing but geometry comes from a coordinate (ADR 0010 DoD3)."""
    off = emit.emit(context.seams)
    on = copy.deepcopy(context.model)
    for ix in on["interlockings"].values():
        ix.pop("geometry", None)
    on["layout"].pop("glyphs")
    on["provenance"].pop("libraries")
    assert layout_model.dumps(on) == layout_model.dumps(off)


@then('with every coordinate of the sheet of "{name}" moved by ({dx:g}, {dy:g}), the geometry read is the same')
def sheet_move(context, name, dx, dy):
    """A sheet moved on the page changes nothing (ADR 0010 DoD2): the embedded library is not the drawing and stays."""
    sm = context.seams
    sheet = sm.source.sheet_files[sm.interlockings[name].sym.sheet]
    project_dir = Path(sm.source.project).parent
    with tempfile.TemporaryDirectory() as tmp:
        for f in project_dir.glob("*.kicad_sch"):
            shutil.copy(f, Path(tmp) / f.name)
        text = (Path(tmp) / sheet).read_text(encoding="utf-8")
        start = next(e for _, e in sch_text.blocks(text, "lib_symbols", 1))
        head, body = text[:start], text[start:]
        body = re.sub(r"\((at|xy) (-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)",
                      lambda m: f"({m.group(1)} {round(float(m.group(2)) + dx, 2):g} {round(float(m.group(3)) + dy, 2):g}", body)
        (Path(tmp) / sheet).write_text(head + body, encoding="utf-8")
        moved = geometry.read(sm, project_dir=Path(tmp))
    assert layout_model.dumps(moved.interlockings) == layout_model.dumps(context.geometry.interlockings)
    assert layout_model.dumps(moved.glyphs) == layout_model.dumps(context.geometry.glyphs)


@then("every pin of every placed symbol is where KiCad places it")
def pins_land(context):
    """The placement the file states (at, rotation, mirror) applied to the glyph's ports gives each pin's position
    on the sheet as KiCad's own placement of the symbol does (ADR 0010 §4.3; ``geometry.check_transform``)."""
    wrong = geometry.check_transform(context.geometry, context.seams)
    assert wrong == [], wrong[:5]


@when('each "{lib_id}" states Kind "{kind}"')
def stated_kind(context, lib_id, kind):
    """The corpus read again with a field its symbols will state: nothing else of the drawing changes."""
    src = getattr(context, "restated", context.seams).source
    syms = [replace(s, fields={**s.fields, "Kind": kind}) if s.lib_id == lib_id else s for s in src.symbols.values()]
    context.restated = seams.resolve(from_symbols(syms, src.nets))
    context.restated_model = emit.emit(context.restated)


@then('no "{codes}" is reported for the drawing so stated')
def restated_clean(context, codes):
    hits = [str(d) for c in codes.split() for d in context.restated.report.by_code(c)]
    assert not hits, hits


@then('the driver "{key}" on "{name}" of the drawing so stated is written as:')
def restated_driver(context, key, name):
    import json
    got = context.restated_model["layout"]["processors"][name]["drivers"][key]["given"]
    assert got == json.loads(context.text), f"{key} on {name}: {got}"


@then('a "{lib_id}" of the drawing carries on its pins only: {roles}')
def board_carries(context, lib_id, roles):
    """What is wired to a board's function pins, by Role: the check has something to check."""
    src = context.seams.source
    wired = {src.symbols[q.ref].role for net in src.nets for p in net.pins if src.symbols[p.ref].lib_id == lib_id and p.pin != "IOBus"
             for q in net.others(p.ref) if src.symbols[q.ref].role in ("DEVICE", "ENCODER")}
    assert wired == set(roles.split(", ")), f"{lib_id}: {sorted(wired)}"
