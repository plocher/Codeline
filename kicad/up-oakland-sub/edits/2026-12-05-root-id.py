#!/usr/bin/env python3
"""Make the project file and every sheet agree with the root sheet's own id. Close the project in KiCad first.

    python3 kicad/up-oakland-sub/edits/2026-12-05-root-id.py kicad/up-oakland-sub UP-Oakland-Sub

Why it is needed. When the wye's project became UP-Oakland-Sub (2026-12-05), its project file was carried over, and
its `schematic.top_level_sheets` entry still gave the old wye sheet's id for the root. KiCad's application takes the
root of every sheet path from that entry, and on the owner's next save wrote all the symbols' paths under it; the
root sheet file itself has another id, which kicad-cli (and so the importer) uses. Seen from kicad-cli no symbol was
then placed anywhere: 20 dangling wires, and an import of nothing.

This writes the root sheet file's id into the project file and into every sheet's paths. It changes no drawing.
"""
import json, re, sys
from pathlib import Path
d, project = Path(sys.argv[1]), sys.argv[2]
root = re.search(r'^\t\(uuid "([^"]+)"\)', (d / f"{project}.kicad_sch").read_text(), re.M).group(1)
pro = json.loads((d / f"{project}.kicad_pro").read_text())
stale = {s["uuid"] for s in pro["schematic"].get("top_level_sheets", []) if s["filename"] == f"{project}.kicad_sch"} - {root}
for old in stale:
    for s in pro["schematic"]["top_level_sheets"]:
        s["uuid"] = root if s["uuid"] == old else s["uuid"]
    pro["sheets"] = [[root if u == old else u, n] for u, n in pro["sheets"]]
    for f in d.glob("*.kicad_sch"):
        t = f.read_text(); n = t.count(f'(path "/{old}')
        f.write_text(t.replace(f'(path "/{old}', f'(path "/{root}')); print(f"{f.name}: {n} paths {old[:8]} -> {root[:8]}")
(d / f"{project}.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n"); print("stale root ids:", sorted(stale) or "none")
