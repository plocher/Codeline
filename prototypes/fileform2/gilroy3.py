"""It gives the Gilroy places the owner's names (2026-12-30). Throwaway.

Gilroy Yard is Gilroy Caltrain Yard, a place whose box holds the whole yard and whose name has no CP. The two ends of
the siding are the control points Gilroy North and Gilroy South, and the siding itself is named Gilroy Interchange.
Run once, after gilroy2.py; then tools/derive_model.py.

    uv run python prototypes/fileform2/gilroy3.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "tools/coast.design.json"
text = FILE.read_text()
assert '"Gilroy North"' not in text, "already run"
for old, new in (("Gilroy Yard", "Gilroy Caltrain Yard"), ("Gilroy Interchange North", "Gilroy North"),
                 ("Gilroy Interchange South", "Gilroy South")):
    text = text.replace(f'"{old}"', f'"{new}"')
design = json.loads(text)
design.pop("derived", None)
places = design["places"]
places["Gilroy Caltrain Yard"].pop("control point")
places["Gilroy North"]["section"]["S11"] = {"name": "Gilroy Interchange", **places["Gilroy North"]["section"]["S11"]}
FILE.write_text(json.dumps(design, indent=1) + "\n")
