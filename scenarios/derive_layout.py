#!/usr/bin/env python3
"""tools/derive_layout.py derives a layout file from its stated facts, and refuses one in error.

The derivation is the one harvested from FieldUnit-Subdivision (docs/Roadmap.md section 5).
Its own suites (schema/layout-model/rules/features, tests/layout_model) cover the rules; this
scenario covers the command line a writer such as tools/cats_import.py uses:

  * the frozen fixture with every `derived` removed derives back to the fixture, byte for byte;
  * a file whose facts are in error is reported, exits 1, and nothing is written.

Run from the repository root: uv run python scenarios/derive_layout.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools import layout_model  # noqa: E402
from tools.layout_model import derive  # noqa: E402

FIXTURE = ROOT / "tests" / "layout_model" / "fixtures" / "spcoast.layout.json"
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


def run(src: Path, out: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "tools" / "derive_layout.py"), str(src), "-o", str(out), "--quiet"],
                          capture_output=True, text=True)


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    facts = derive.strip(layout_model.read(FIXTURE))
    layout_model.write(tmp / "facts.json", facts)
    r = run(tmp / "facts.json", tmp / "derived.json")
    check(r.returncode == 0, "the fixture's stated facts derive with no error (exit 0)")
    check((tmp / "derived.json").is_file() and (tmp / "derived.json").read_bytes() == FIXTURE.read_bytes(),
          "the derived file is the fixture, byte for byte")

    # A track circuit whose CP Name is no house of its interlocking is an error (control_point.house).
    broken = derive.strip(layout_model.read(FIXTURE))
    broken["interlockings"]["Corporal"]["appliances"]["LOST"] = {"given": {"Appliance": "track_circuit", "CP Name": "Nowhere"}}
    layout_model.write(tmp / "broken.json", broken)
    r = run(tmp / "broken.json", tmp / "broken.derived.json")
    check(r.returncode == 1, "a file with an error-level finding exits 1")
    check("control_point.house" in r.stderr and "LOST" in r.stderr, "the finding is printed with its code and entity")
    check(not (tmp / "broken.derived.json").exists(), "nothing is written for it")

print(f"\nderive_layout: {failures} failure(s)")
sys.exit(1 if failures else 0)
