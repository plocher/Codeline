"""It puts both crossovers of the example in CP Aromas and leaves Watsonville Yard its two yard switches. Throwaway.

The second crossover, 951 with 951A, moves from Watsonville Yard to Aromas with the main track beyond it. The legs to
the yard, and their edges, are other than main track: they lose the tag `main track` and take the tag `yard`.
Run once; then tools/derive_model.py and prototypes/fileform2/corporal.py.

    uv run python prototypes/fileform2/aromas.py
"""
import json
from pathlib import Path

FILE = Path(__file__).parent.parent.parent / "docs/examples/corporal.design.json"
design = json.loads(FILE.read_text())
design.pop("derived", None)
places = design["places"]
aromas, yard, junction = places["Aromas"], places["Watsonville Yard"], places["Watsonville Junction"]
assert set(yard["switch"]) == {"SW1", "SW2", "SW3", "SW4"} and set(aromas["switch"]) == {"SW1", "SW2"}, "already run"

MAIN = ["Coast", "main track"]
YARD = ["Coast", "yard"]
old = yard["switch"]

aromas["section"]["S1"]["b"] = {"switch": "SW3", "end": "common"}
aromas["section"]["S3"]["b"] = {"switch": "SW4", "end": "normal"}
aromas["section"].update({
    "S4": {"a": {"switch": "SW3", "end": "reverse"}, "b": {"switch": "SW4", "end": "reverse"}, "tags": MAIN},
    "S5": {"a": {"switch": "SW3", "end": "normal"}, "b": {"at": "Watsonville Junction", "switch": "SW1", "end": "normal"}, "tags": MAIN + ["T7"]},
    "S6": {"a": {"switch": "SW4", "end": "common"}, "b": {"at": "Watsonville Yard", "switch": "SW1", "end": "common"}, "tags": MAIN + ["T8"]},
})
aromas["switch"]["SW3"] = {**old["SW1"], "common": {"section": "S1", "end": "b"}, "normal": {"section": "S5", "end": "a"},
                           "reverse": {"section": "S4", "end": "a"}}
aromas["switch"]["SW4"] = {**old["SW2"], "common": {"section": "S6", "end": "a"}, "normal": {"section": "S3", "end": "b"},
                           "reverse": {"section": "S4", "end": "b"}, "follows": "SW3"}

yard["edge"] = {k: {**v, "tags": YARD} for k, v in yard["edge"].items()}
yard["section"] = {
    "S1": {"a": {"edge": "E1"}, "b": {"switch": "SW1", "end": "reverse"}, "tags": YARD},
    "S2": {"a": {"edge": "E2"}, "b": {"switch": "SW2", "end": "reverse"}, "tags": YARD},
    "S3": {"a": {"switch": "SW1", "end": "normal"}, "b": {"switch": "SW2", "end": "normal"}, "tags": MAIN + ["T8"]},
    "S4": {"a": {"switch": "SW2", "end": "common"}, "b": {"at": "Watsonville Junction", "switch": "SW1", "end": "reverse"}, "tags": MAIN + ["T8"]},
}
yard["switch"] = {
    "SW1": {**old["SW3"], "common": {"at": "Aromas", "section": "S6", "end": "b"}, "normal": {"section": "S3", "end": "a"},
            "reverse": {"section": "S1", "end": "b"}},
    "SW2": {**old["SW4"], "common": {"section": "S4", "end": "a"}, "normal": {"section": "S3", "end": "b"},
            "reverse": {"section": "S2", "end": "b"}},
}
junction["switch"]["SW1"]["normal"] = {"at": "Aromas", "section": "S5", "end": "b"}
junction["switch"]["SW1"]["reverse"] = {"at": "Watsonville Yard", "section": "S4", "end": "b"}

FILE.write_text(json.dumps(design, indent=1))
