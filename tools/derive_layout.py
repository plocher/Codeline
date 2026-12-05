#!/usr/bin/env python3
"""Derive a Layout Data Model File: read its `given` and `relations`, write it with every `derived` map.

    uv run python tools/derive_layout.py IN.layout.json -o OUT.layout.json [--quiet]

The derivation is the reference one harvested from FieldUnit-Subdivision (`tools/layout_model/derive.py`):
any `derived` already in IN is removed first (`derive.strip`) and rebuilt from the stated facts, so IN may be
a file a writer such as `tools/cats_import.py` wrote, or a file already derived. The result is checked
against the schema the file names (`schema/layout-model/`), and written in the canonical form.

Diagnostics go to stderr, most severe first: the schema's errors, then the rule checks (error, warning, info,
missing; their codes are in `schema/layout-model/rules/diagnostics.json`). `--quiet` shows errors only.

Exit 0 when OUT is written; 1 when there is an error-level finding or a schema error, and then nothing is
written; 2 on a bad invocation.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # the repository root: `tools.layout_model`

from tools import layout_model  # noqa: E402
from tools.layout_model import derive  # noqa: E402

ORDER = {"error": 0, "warning": 1, "info": 2, "missing": 3}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("input", type=Path, help="a Layout Data Model File with given and relations")
    ap.add_argument("-o", "--output", type=Path, required=True, help="where the derived file is written")
    ap.add_argument("--quiet", action="store_true", help="errors only on stderr")
    a = ap.parse_args(argv)
    try:
        model = layout_model.read(a.input)
    except (OSError, json.JSONDecodeError) as e:
        print(f"derive_layout: {a.input}: {e}", file=sys.stderr)
        return 2

    derived, report = derive.derive(model)
    schema_errors = layout_model.errors(derived)
    for e in schema_errors:
        print(f"error: schema: {e}", file=sys.stderr)
    for d in sorted(report.diags, key=lambda d: (ORDER.get(d.severity, 9), d.code, d.where)):
        if not a.quiet or d.severity == "error":
            print(d, file=sys.stderr)
    counts = report.counts()
    print(f"derive_layout: {a.input}: {len(schema_errors)} schema error(s); "
          + ", ".join(f"{n} {k}" for k, n in counts.items()), file=sys.stderr)

    if schema_errors or counts["error"]:
        print(f"derive_layout: {a.output} not written", file=sys.stderr)
        return 1
    layout_model.write(a.output, derived)
    return 0


if __name__ == "__main__":
    sys.exit(main())
