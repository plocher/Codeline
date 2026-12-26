"""It gives tools/coast.design.json the third main track of Shark. Throwaway.

It runs after tracknames.py, and a second run changes nothing. tracknames.py reads two main tracks at most in a band, and refuses
the file that this program has written:

    uv run python prototypes/fileform2/threemains.py
    uv run python tools/derive_model.py tools/coast.design.json -o tools/coast.design.json

At this point it seems correct that Main 3 is the bottom track at Shark, runs into Track 6 of San Jose and ends in Main 2 at switch 7
of Bird (owner, 2026-12-25). So a band of `3MT` runs from Shark to that switch, and the band of `2MT` begins there. Main 1 and Main 2
run on through the limit under their own IDs. SECTIONS is the way of Main 3, and the program checks it: from the edge at Shark, by
the normal end of each switch, to the reverse end of switch 7.
"""

import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
SECTIONS = [("Shark", "S3"), ("Shark", "S8"), ("Alameda", "S1"), ("Alameda", "S6"), ("Alameda", "S12"), ("Alameda", "S14"), ("Bird", "S10")]
END = {"at": "Bird", "switch": "7"}

design = json.loads(FILE.read_text())
places, mains = design["places"], design["layout"]["subdivision"]["Coast"]["line"]["Coast"]["mains"]

here, end, way = ("Shark", "section", "S3"), "a", []
while here != ("Bird", "switch", "7"):
    place, kind, i = here
    if kind == "section":
        way.append((place, i))
        out = "b" if end == "a" else "a"
    else:
        out = "normal" if end == "common" else "common"
    met = places[place][kind][i][out]
    kind = next(k for k in met if k not in ("at", "end"))
    here, end = (met.get("at", place), kind, met[kind]), met["end"]
assert way == SECTIONS and end == "reverse", (way, end)

mains["M1"]["from"] = END
mains["M6"] = {"from": {"location": "Shark"}, "to": END, "is": "3MT",
               "main tracks": [{"id": "T1", "name": "Main 1"}, {"id": "T2", "name": "Main 2"}, {"id": "T9", "name": "Main 3"}]}
for place, s in SECTIONS:
    tags = places[place]["section"][s]["tags"]
    if "T9" not in tags:
        tags.append("T9")
FILE.write_text(json.dumps(design, indent=1, ensure_ascii=False) + "\n")
