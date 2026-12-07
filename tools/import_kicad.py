#!/usr/bin/env python3
"""Import a KiCad project into a Layout Data Model File.

    uv run python tools/import_kicad.py PROJECT.kicad_sch -o OUT.layout.json [--log LOG] [--quiet] [--symbols DIR]
    uv run python tools/import_kicad.py NETLIST.net      -o OUT.layout.json [--log LOG] [--quiet] [--symbols DIR]

The KiCad importer is the one harvested from FieldUnit-Subdivision (`tools/layout_compiler`, reading KiCad through
`tools/kicad_services`); this command line is the donor's `tools/compile_layout.py`. Given the project's root sheet,
the importer exports a netlist with kicad-cli into a temporary location, reads it and deletes it: a netlist is a
cache of the project's state and is never used stale. Given a saved `kicadsexpr` netlist instead (a machine without
KiCad), the caller answers for its freshness. The sheets and the symbol libraries are always read beside the
netlist, for the geometry. `--symbols DIR`: the `.kicad_sym` files in DIR stand in for the libraries of the same
name in KiCad's tables.

The importer writes `given` and `relations`; `derived` comes from Codeline's reference derivation
(`tools/layout_model/derive.py`, the one `tools/derive_layout.py` runs), which the importer calls with the facts it
read. The result is checked against the schema (`schema/layout-model/`) and written in the canonical form.

Diagnostics go to the log (stderr by default), most severe first: error, warning, info, missing. The importer's
own codes are in `tools/layout_compiler/diagnostics.json`, the rule checks' in
`schema/layout-model/rules/diagnostics.json`. `--quiet` shows errors only.

Exit 0 when OUT is written; 1 when there is an error-level finding or a schema error, and then nothing is
written; 2 on a bad invocation.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # the repository root: `tools.layout_compiler`

from tools import layout_model  # noqa: E402
from tools.kicad_services import pinned  # noqa: E402
from tools.layout_compiler import emit, geometry, seams, source  # noqa: E402

ORDER = {"error": 0, "warning": 1, "info": 2, "missing": 3}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project", type=Path, help="the root .kicad_sch (exported fresh) or a saved .net")
    ap.add_argument("-o", "--output", type=Path, required=True)
    ap.add_argument("--log", type=Path, help="write diagnostics here instead of stderr")
    ap.add_argument("--quiet", action="store_true", help="errors only on stderr")
    ap.add_argument("--symbols", type=Path, help="a directory of .kicad_sym files read in place of the tables' libraries of the same name")
    a = ap.parse_args(argv)
    if not a.project.is_file():
        print(f"no such project or netlist: {a.project}", file=sys.stderr)
        return 2
    libraries = pinned.libraries(a.symbols, a.project.parent if a.project.suffix == ".kicad_sch" else None) if a.symbols else None
    sm = seams.resolve(source.from_path(a.project, libraries))
    geo = geometry.read(sm)
    model = emit.emit(sm, geometry=geo)                               # the drawing's facts, then the reference derivation
    diags = sorted(sm.report.diags, key=lambda d: (ORDER.get(d.severity, 9), d.code, d.where, d.source))
    lines = [str(d) for d in diags if not (a.quiet and d.severity != "error")]
    if a.log:
        a.log.write_text("\n".join(str(d) for d in diags) + "\n", encoding="utf-8")
    else:
        for line in lines:
            print(line, file=sys.stderr)
    counts = {k: sum(1 for d in diags if d.severity == k) for k in ORDER}
    summary = ", ".join(f"{v} {k}" for k, v in counts.items() if v)
    if sm.report.errors:
        print(f"{len(sm.report.errors)} error(s); no file written ({summary})", file=sys.stderr)
        return 1
    errors = layout_model.errors(model)
    if errors:
        for e in errors:
            print(f"schema: {e}", file=sys.stderr)
        print("the model does not validate; no file written", file=sys.stderr)
        return 1
    layout_model.write(a.output, model)
    print(f"wrote {a.output} ({summary or 'clean'})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
