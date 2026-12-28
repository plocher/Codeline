"""It prints the example file in File Form 2.3. Throwaway, beside convert.py and edges.py.

docs/examples/corporal.design.json is the source: the Studio trial builds it (docs/Studio.md, section 8). This
script writes that file again in the lines of File Form 6.1, and puts its version, its layout and its places into
the JSON block of docs/FileForm.md 2.3. It changes no value: the file must hold what tools/derive_model.py gives.

    uv run python prototypes/fileform2/corporal.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
FILE = "docs/examples/corporal.design.json"
design = json.loads((ROOT / FILE).read_text())

# How deep each part is opened into lines of its own: a dict by key, "*" for any other key, None for one line.
ROWS = {"*": None}
BANDS = {k: ROWS for k in ("locations", "stations", "equations", "mains", "method", "passenger speed", "freight speed",
                           "office", "dispatcher", "annotations")}
TABLES = {k: ROWS for k in ("dispatchers", "tag table", "layer table", "groups", "recipes", "ignored findings")}
KINDS = {"*": ROWS, "location": None, "field": {"*": ROWS}, "office": {"*": ROWS}}
OPEN = {"layout": {**TABLES, "subdivision": {"*": {"line": {"*": BANDS}}}}, "railroads": ROWS,
        "rulebooks": {"*": {"masts": {"*": ROWS}}}, "places": {"*": KINDS}, "offices": ROWS, "field units": ROWS,
        "processors": {"*": {k: ROWS for k in ("boards", "chips", "transports", "devices", "elements")}},
        "derived": {"lines": {"*": {"*": ROWS}}, "places": {"*": {"*": ROWS, "route": {"*": ROWS}}}, "field units": ROWS,
                    "findings": ROWS}}


def lines(v, how, depth=0):
    if how is None or not isinstance(v, (dict, list)) or not v:
        return json.dumps(v, ensure_ascii=False)
    pad = " " * (depth + 1)
    if isinstance(v, list):
        return "[\n" + ",\n".join(pad + lines(x, how.get("*"), depth + 1) for x in v) + "\n" + " " * depth + "]"
    return "{\n" + ",\n".join(f"{pad}{json.dumps(k, ensure_ascii=False)}: {lines(x, how.get(k, how.get('*')), depth + 1)}"
                              for k, x in v.items()) + "\n" + " " * depth + "}"


text = lines(design, OPEN) + "\n"
assert json.loads(text) == design
(ROOT / FILE).write_text(text)

doc = ROOT / "docs/FileForm.md"
before, after = doc.read_text().split("### 2.3 ", 1)
top, block = after.split("```json\n", 1)
printed = lines({k: design[k] for k in ("version", "layout", "places")}, OPEN) + "\n"
doc.write_text(before + "### 2.3 " + top + "```json\n" + printed + block[block.index("```"):])
