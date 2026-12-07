# Import features

How the KiCad importer turns a drawing into facts of the Layout Data Model File, as Gherkin features. A feature
in this tree starts from a drawing (placed symbols, pins, nets) and ends at the `given` and `relations` written, or
an import diagnostic. These rules belong to the importer and retire with it (ADR 0012 §3.3): Studio draws no wire
and never runs them. The rules about the model itself are in `schema/layout-model/rules/features/`.

## Layout

The seam (`trackplan/`, `field/`, ...), then one file per Role, or Role plus Appliance where Role is too wide, with
the same file names as the model features of the same rule.

## Scenarios

- A scenario is one route through the rule, named in the user's words.
- A scenario that reports has its import diagnostic code as a tag (`@train_order.track`).
- The registry `../diagnostics.json` names one scenario per code as `file#scenario`, the file relative to this
  directory.
- `@pending` marks a rule that is stated before the importer has it. Its code is `proposed` in the registry.

## Steps

`steps/import_steps.py`. A Given is netlist fragments: a table of placed symbols (`Ref`, `Symbol`, `Role`, every
other column a field) and a table of nets (`Net`, `Pins` as `REF.pin`, or `REF.UNIT.pin` for a pin drawn in a
named unit of a multi-unit symbol). The interlocking's declaration and its processor are scaffolding the step adds.
A Then names a thing by its `Ref`, the table's handle; the step finds it by the symbol's location in the drawing
(`library:symbol(Name)`, `seams.loc`), since a diagnostic's `source` never carries a KiCad reference.

Added in Codeline, for the donor's scenarios that were unittest tests there (the end of `steps/import_steps.py`):
`these symbols, with no scaffolding:` states a drawing whole; `the file holds at "<path>":` states the file's value
at a path as JSON, where `<REF>` is the id of the row written for a symbol and `<REF.side>` its side;
`the diagnostics "<prefixes>" are:` states every diagnostic of those codes as a table of `Code`, `On` and, where
wanted, `Level`. A scenario that uses the table needs no tag. `steps/trackplan_a_steps.py`, `trackplan_b_steps.py`
and `rules_c_steps.py` hold the few steps those scenarios needed beside (a field drawn empty, a diagnostic's
location, an import with mast glyphs placed).

## The corpus

`corpus/spcoast.feature` imports a whole KiCad project: the Railroad drawing at the commit
`tests/layout_model/fixtures/spcoast.corpus.json` pins, which must import byte for byte as `spcoast.layout.json`
beside it. It needs kicad-cli and the Railroad repository and is skipped without them (`steps/corpus_steps.py`).
When the importer's behaviour changes on purpose, build the fixture again from the corpus and review the difference.

## Run

    cd tools/layout_compiler/features && uv run python -m behave --tags='not @pending'

`make check` runs them.
