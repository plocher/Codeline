"""It writes docs/examples/corporal.design.json. Throwaway, beside convert.py and edges.py.

The layout and the places are the JSON of docs/FileForm.md 2.3. The railroads, the rulebooks, the offices, the
field units and the processors are those of the example of the earlier form, at commit 057c71f. The derived part is
what tools/derive_model.py gives. The text is in the lines of File Form 6.1.

    uv run python prototypes/fileform2/corporal.py
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
FILE = "docs/examples/corporal.design.json"
old = json.loads(subprocess.run(["git", "show", f"057c71f:{FILE}"], cwd=ROOT, capture_output=True, text=True,
                                check=True).stdout)
form = (ROOT / "docs/FileForm.md").read_text().split("### 2.3 ")[1]
new = json.loads(form.split("```json\n")[1].split("```")[0])

design = {"version": new["version"], "layout": new["layout"],
          "railroads": {"SP": {"name": "Southern Pacific", "entries": old["railroads"]["Southern Pacific"]}},
          "rulebooks": old["rulebooks"], "places": new["places"],
          **{part: old[part] for part in ("offices", "field units", "processors")}}

with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "corporal.design.json"
    f.write_text(json.dumps(design))
    subprocess.run([sys.executable, str(ROOT / "tools/derive_model.py"), str(f), "-o", str(f)], check=True)
    design = json.loads(f.read_text())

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
