"""It puts the platforms of Tamien, Capitol, Blossom Hill and Morgan Hill where the owner has them (2026-12-30).

Tamien has one platform, between Main 2 and the siding: it serves both and states no side. Capitol and Blossom
Hill stand on the upper side of Main 1, the upper track: its section, on the left looking toward rising distance.
Morgan Hill stands on the left of the single track. Throwaway. Run once; then tools/derive_model.py.

    uv run python prototypes/fileform2/platforms.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
stations = design["layout"]["subdivision"]["Coast"]["line"]["Coast"]["stations"]
tamien = stations["Tamien"]["platforms"]
assert "P11" in tamien, "already run"
tamien["P10"] = {"sections": tamien["P11"]["sections"] + tamien["P10"]["sections"], "length": tamien["P10"]["length"]}
del tamien["P11"]
for station, platform in (("Capitol", "P12"), ("Blossom Hill", "P13")):
    p = stations[station]["platforms"][platform]
    assert p["sections"] == [{"at": "Lick", "section": "S5"}]
    p["sections"] = [{"at": "Lick", "section": "S1"}]
    p["side"] = "left"
stations["Morgan Hill"]["platforms"]["P14"]["side"] = "left"
FILE.write_text(json.dumps(design, indent=1) + "\n")
