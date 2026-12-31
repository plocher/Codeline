#!/usr/bin/env python3
"""Every device and element of the example file serves an appliance that the rules give (File Form 3.18, 3.19).

tools/expand_layout.py prints every appliance of docs/examples/corporal.design.json. This scenario states:

  * no element of a processor serves something that the rules do not give;
  * a switch that a crew works with a motor has a switch control in the field, also at a place with no
    interlocking: switches 1 and 3 of the Beet Loader, built on the processor of Corporal with their turnouts;
  * a maintainer call is a control in the office and a lamp in the field, at its house.

Run from the repository root: uv run python scenarios/model_example_appliances.py
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


run = subprocess.run([sys.executable, str(ROOT / "tools" / "expand_layout.py"), str(ROOT / "docs" / "examples" / "corporal.design.json")],
                     capture_output=True, text=True)
found = [line for line in run.stderr.splitlines() if line.startswith("finding:")]
check(run.returncode == 0 and not found, f"the example expands, and each of its elements serves an appliance of the rules{f': {found}' if found else ''}")
entries = {e["id"]: e for e in map(json.loads, filter(None, run.stdout.splitlines()))}


def is_(key, appliance, on):
    e = entries.get(key, {})
    return e.get("appliance") == appliance and e.get("built on") == on


check(all(is_(f"Beet Loader:{n}", "turnout", "Corporal") and is_(f"Beet Loader:field:switch-control:{n}", "control", "Corporal")
          for n in ("1", "3")),
      "switches 1 and 3 of the Beet Loader, a place with no interlocking, each have a turnout and a crew's switch control "
      "in the field, built on the processor of Corporal")
check(is_("Corporal:office:maintainer-call:1MC", "control", "SouthCTC") and is_("Corporal:field:maintainer-call:1MC", "lamp", "Corporal"),
      "maintainer call 1MC of Corporal is a control in the office and a lamp in the field")

print("PASS" if not failures else f"FAIL ({failures})")
sys.exit(1 if failures else 0)
