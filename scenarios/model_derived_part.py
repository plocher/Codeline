#!/usr/bin/env python3
"""tools/derive_model.py writes the derived part of a layout file from its stated part (File Form 6.4).

SPCoast in the form of docs/FileForm.md is tools/spcoast.design.json, stated part and derived
part. This scenario states what the deriver gives for it:

  * the file's derived part is what the deriver gives from its stated part, so the file is
    never out of step with the program;
  * a route has a section for each signal with a mast that leads into a block of the route,
    and a gang is written as its leader (Object:ROUTE);
  * a way that leaves against a track's current of traffic is a route, and says which track;
  * a way over a locked switch is a route by each of its ends, from main track into the industry and back (Object:ROUTE);
  * a ladder's positions are numbered by the yard's tracks (Object:SELECTOR);
  * a current-sensing track circuit covers everything between its insulated joints (Object:TRACK_CIRCUIT).

Run from the repository root: uv run python scenarios/model_derived_part.py
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "tools" / "spcoast.design.json"
failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  {'ok  ' if ok else 'FAIL'}  {what}")
    failures += not ok


def routes(place: str, mast: str) -> dict:
    """The routes of a mast, by the positions of their switches."""
    out = {}
    for r in DERIVED["places"][place]["route"].get(mast, []):
        switches = {s: p for sec in r["sections"] for s, p in sec["switches"].items()}
        out[" ".join(f"{s}:{p}" for s, p in sorted(switches.items()))] = r
    return out


run = subprocess.run([sys.executable, str(ROOT / "tools" / "derive_model.py"), str(FILE)],
                     capture_output=True, text=True)
check(run.returncode == 0 and run.stdout == FILE.read_text(),
      "tools/spcoast.design.json holds the derived part that the deriver gives from its stated part")
DERIVED = json.loads(FILE.read_text())["derived"]

r = routes("Corporal", "830WAB").get("827:NORMAL 829:NORMAL", {})
check(r.get("sections") == [{"signal": "830", "switches": {"829": "NORMAL"}, "blocks": ["829T1"]},
                            {"signal": "828", "switches": {"827": "NORMAL"}, "blocks": ["827T1"]}]
      and r.get("approach") == "832T",
      "Corporal 830WAB to main track 1: a section of signal 830 with 829, a section of 828 with 827, approach 832T")
r = routes("Watsonville", "840WA").get("3:NORMAL", {})
check([s["signal"] for s in r.get("sections", [])] == ["840"],
      "Watsonville 840WA: mast 838WAB stands at the route's end and leads away from it, so 838 has no section")
r = routes("Gilroy", "778EAB").get("777:NORMAL 781:NORMAL", {})
check([(s["signal"], s["blocks"]) for s in r.get("sections", [])] == [("778", ["777T1", "780T", "781T1"])],
      "Gilroy 778EAB: block 780T, which no mast leads into, is in the section before it")
check("815:NORMAL" in routes("Christopher", "816WAB"),
      "Christopher 816WAB runs over 815A alone, and its route is written with the leader, 815")

check(routes("Corporal", "830WAB").get("829:REVERSE", {}).get("against") == "820T",
      "Corporal 830WAB over 829 reversed leaves against the current of traffic of 820T: a route, with `against`")
check("against" not in routes("Corporal", "830WAB")["827:NORMAL 829:NORMAL"],
      "Corporal 830WAB over 829 normal leaves with the current of traffic: no `against`")

check(sorted(routes("Sargent", "836WAB")) == ["835:NORMAL", "835:REVERSE"],
      "Sargent 836WAB meets locked switch 835 at its common end: a route over 835 normal, and one over its reverse")
check(sorted(routes("Corporal", "828EA")) == ["827:NORMAL 829:NORMAL", "827:REVERSE"],
      "Corporal 828EA leads along the main track, and over locked switch 827 onto the beet loader track")
check(list(routes("Sargent", "836EB")) == ["835:REVERSE"],
      "Sargent 836EB comes onto 835 from its reverse end: that route is written")

ladders = DERIVED["places"]["Watsonville"].get("ladder", {})
check(bool(ladders) and all(list(lad["positions"]) == [str(n) for n in range(1, len(lad["positions"]) + 1)]
                            for lad in ladders.values()),
      f"Watsonville's ladders ({', '.join(sorted(ladders))}) have positions numbered from 1")
pairs = [{p: v["block"][:1] for p, v in lad["positions"].items()} for lad in ladders.values()]
check(len(pairs) == 2 and all(pairs[0].get(p) == t for p, t in pairs[1].items() if p in pairs[0]),
      "two ladders that face each other give a yard track one number")

covers = {name: r["covers"] for name, r in DERIVED["places"]["Corporal"]["track circuit"].items()}
kinds = {name: sorted(k for c in cs for k in c if k != "at") for name, cs in covers.items()}
check(kinds.get("829T1") == ["switch"] and kinds.get("827T1") == ["derail", "section", "switch"] and kinds.get("832T") == ["section"],
      "Corporal: 829T1 covers its switch alone, 827T1 the derail and the track between as well, and 832T a section")
check({"at": "Sargent", "switch": "1"} in covers.get("1T1", []) and "833T" not in covers,
      "Corporal 1T1 runs on through both switches of the siding to Sargent; optical 833T covers a spot, and is left out")

print("PASS" if not failures else f"FAIL ({failures})")
sys.exit(1 if failures else 0)
