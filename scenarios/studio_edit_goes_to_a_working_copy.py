#!/usr/bin/env python3
"""A field changed through tools/studio.py is saved to a working copy and derived, and the design file itself stays as it was.

The Studio trial (docs/Studio.md, section 8) changes a design through three requests of its local server. This
scenario starts the server on a free port with its working copies in a temporary folder, and asks as the page does:

  * before any edit the server shows the design file itself;
  * an edit of switch SW1 (named 827) at Corporal to DISPATCHER and MANUAL is saved and derived: the design that the server then
    shows states both and has the finding `switch operation` on the switch, and it is the working copy;
  * the design file is byte for byte what it was;
  * an edit whose path names a record that the file lacks makes it: a new place with a switch in it, which the
    working copy then has, with the findings of its open ends;
  * an edit that gives an error of form (a mast of 0 heads) is refused with the deriver's words, and the working copy
    stays as it was;
  * an edit with the fingerprint of an earlier design is refused, so a stale page writes nothing;
  * an edit of the derived part, and a file outside the repository, are refused;
  * discarding the working copy shows the design file again;
  * keeping the working copy writes it over the file that was opened, and that request alone changes a design file
    (shown on a copy of the example, which the scenario makes in the repository and deletes).

Run from the repository root: uv run python scenarios/studio_edit_goes_to_a_working_copy.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "docs/examples/corporal.design.json"
FILE = ROOT / NAME
SWITCH = ["places", "Corporal", "switch", "SW1"]
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


def ask(path: str, body: dict | None = None):
    """A request as the page makes it: (status, the answer as JSON, whether it is the working copy)."""
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(BASE + path, data=data, headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(request, timeout=30) as r:
            return r.status, json.loads(r.read()), r.headers.get("X-Studio-Working-Copy") == "yes"
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read()), False


def findings(design: dict) -> list:
    return [(f["check"], f["item"]) for rec in design["derived"]["places"].values() for f in rec.get("findings", [])]


original = FILE.read_bytes()
with tempfile.TemporaryDirectory() as work:
    server = subprocess.Popen([sys.executable, str(ROOT / "tools" / "studio.py"), "--port", "0", "--work", work],
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    try:
        BASE = server.stdout.readline().split()[2].split("/web/")[0]
        status, first, working = ask(f"/studio/design?file={NAME}")
        check(status == 200 and not working and first == json.loads(original), "before any edit the server shows the design file itself")

        status, answer, _ = ask("/studio/edit", {"file": NAME, "of": first["derived"]["of"], "edits": [
            {"path": SWITCH + ["switch.authorization"], "value": "DISPATCHER"},
            {"path": SWITCH + ["switch.operation"], "value": "MANUAL"}]})
        _, edited, working = ask(f"/studio/design?file={NAME}")
        switch = edited["places"]["Corporal"]["switch"]["SW1"]
        check(status == 200 and answer.get("ok") is True and working
              and (switch["switch.authorization"], switch["switch.operation"]) == ("DISPATCHER", "MANUAL"),
              "switch SW1 changed to DISPATCHER and MANUAL is saved, and the server shows the working copy")
        check(("switch operation", {"switch": "SW1"}) in findings(edited) and ("switch operation", {"switch": "SW1"}) not in findings(first),
              "the working copy is derived: it has the finding `switch operation` on switch SW1, which the file has not")
        check(FILE.read_bytes() == original, "the design file is byte for byte what it was")

        status, answer, _ = ask("/studio/edit", {"file": NAME, "of": edited["derived"]["of"], "edits": [
            {"path": ["places", "Loader"], "value": {"location": {"line": "Coast", "location": "Sargent"}}},
            {"path": ["places", "Loader", "switch", "835"], "value": {"switch.authorization": "CREW", "switch.operation": "MANUAL", "tags": ["Coast"]}}]})
        _, edited, _ = ask(f"/studio/design?file={NAME}")
        check(answer.get("ok") is True and "835" in edited["places"].get("Loader", {}).get("switch", {})
              and ("expected field", {"switch": "835"}) in findings(edited),
              "a new place with a new switch is saved, and the switch has the finding of its open ends")

        status, answer, _ = ask("/studio/edit", {"file": NAME, "of": edited["derived"]["of"], "edits": [
            {"path": ["places", "Corporal", "mast", "M1", "heads"], "value": 0}]})
        _, after, _ = ask(f"/studio/design?file={NAME}")
        check(answer.get("ok") is False and "error of form" in answer.get("errors", "") and after == edited,
              "a mast of 0 heads is refused with the deriver's words, and the working copy stays as it was")

        status, answer, _ = ask("/studio/edit", {"file": NAME, "of": first["derived"]["of"], "edits": [
            {"path": SWITCH + ["switch.hand"], "value": "RH"}]})
        check(status == 409 and ask(f"/studio/design?file={NAME}")[1] == edited,
              "an edit with the fingerprint of an earlier design is refused, and nothing is written")

        status, _, _ = ask("/studio/edit", {"file": NAME, "of": edited["derived"]["of"], "edits": [
            {"path": ["derived", "of"], "value": "x"}]})
        check(status == 400, "an edit of the derived part is refused")
        status, _, _ = ask("/studio/edit", {"file": "../outside.json", "of": None, "edits": [{"path": ["version"], "value": "9"}]})
        check(status == 403, "a file outside the repository is refused")

        status, _, _ = ask("/studio/discard", {"file": NAME})
        _, last, working = ask(f"/studio/design?file={NAME}")
        check(status == 200 and not working and last == first, "discarding the working copy shows the design file again")

        copy = Path(tempfile.mkstemp(dir=ROOT, prefix="studio-scenario-", suffix=".design.json")[1])
        try:
            shutil.copyfile(FILE, copy)
            status, _, _ = ask("/studio/keep", {"file": copy.name, "of": first["derived"]["of"]})
            check(status == 409 and copy.read_bytes() == original, "keeping is refused where the file has no working copy")
            ask("/studio/edit", {"file": copy.name, "of": first["derived"]["of"], "edits": [
                {"path": SWITCH + ["switch.operation"], "value": "MANUAL"}]})
            _, edited, _ = ask(f"/studio/design?file={copy.name}")
            before = copy.read_bytes()
            status, _, _ = ask("/studio/keep", {"file": copy.name, "of": edited["derived"]["of"]})
            _, kept, working = ask(f"/studio/design?file={copy.name}")
            check(before == original and status == 200 and json.loads(copy.read_text()) == edited and kept == edited and not working,
                  "keeping the working copy writes it over the file that was opened, and the working copy is gone")
        finally:
            copy.unlink()
    finally:
        server.terminate()
        server.wait()

sys.exit(1 if failures else 0)
