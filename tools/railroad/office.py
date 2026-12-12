"""The dispatcher's functions (domain library; Codeline issue 14): for each interlocking, the control and indication
functions every office of it presents, worked out from the plant as the data model states it and from nothing drawn
on a desk.

The owner, 2026-12-05 and 06: what the dispatcher controls is a fact of the plant's switches, signals and calls, not
of the levers someone drew. The data model is the plant's statement, from the first design on. One plant has one set
of functions and one or more offices at the same time, all presenting it: a screen office always (Studio, a web view),
a lever or NX machine where one is built. An importer states what each thing is; this library says what follows,
once, for every layout.

Computed here and nowhere else, and stored: the derivation writes the result into each interlocking's
``derived.functions`` (the owner, 2026-12-06), so a consumer in any language reads it from the file and none works it
out again. ``functions`` computes; ``stored`` reads what a derived file holds. What is not stored is a station's
chart (its order, tokens and groups; ``tools/codeline_chart.py``), still computed on demand as the stations of a code
line are (the owner, 2026-10-28). A function states no hardware: an office's devices and their bindings are stated
apart, where an office has them.

What gives a function:

- **A switch the dispatcher throws** (``grammar.kind``: Authorization ``controlled`` or ``dual``, however the points
  move, so a controlled spring switch too; and a derail that follows no switch and is one of those): controls NORMAL
  and REVERSE, indications NORMAL and REVERSE. A gang follower and a dependent derail give none: they are worked and
  reported through their leader.
- **A switch the dispatcher releases** (Authorization ``locked``): control RELEASE, indications RELEASED and REQUEST.
- **A signal**: the ``CONTROLLED`` masts that state one ``signal``. Controls STOP and one for each way a mast of it
  faces, LEFT or RIGHT; indications TIME and the same ways. A mast's facing is a label within its signal, as a lever's
  L and R are. An automatic mast (``ABSOLUTE``, ``PERMISSIVE``) gives none.
- **A maintainer call** (a lamp of Style ``maintainer_call``): control CALL, indication CALL.

Not here yet: the indications of track circuits and field lamps. Which of those are the dispatcher's is not stated in
the file for anything but a switch and a mast (the owner's open question on issue 14), so on a lever machine they still
come from its lamp devices and on a screen from what its track plan shows.

The words are the chart's (``tools/codeline_chart.py`` ``WORD_ORDER``); the chart's order is the chart's own, so the
result is a set.
"""
from __future__ import annotations

from typing import Any, NamedTuple

from tools.layout_model.grammar import depends_on, gang_lead, kind, lever_machine, styles


class Function(NamedTuple):
    """One function of the dispatcher's set: the class of the thing, its bare name (a switch, a signal, a call), the
    word, and ``control`` or ``indication``."""
    cls: str
    appliance: str
    word: str
    direction: str


# Who may ask for the points (``grammar.kind``, the switch's Authorization) to the class of its functions.
CLASS = {"controlled": "switch", "dual": "switch", "locked": "lock"}
WORDS = {
    "switch": (("NORMAL", "REVERSE"), ("NORMAL", "REVERSE")),
    "lock": (("RELEASE",), ("RELEASED", "REQUEST")),
    "maintainer_call": (("CALL",), ("CALL",)),
}


def offices(model: dict[str, Any], interlocking: str) -> list[dict[str, Any]]:
    """The office units an interlocking is worked from: those a column of which names it, or, when no column of any
    office unit names it, every office unit of the file."""
    units = model.get("officeUnits", {})
    mine = [ou for ou in units.values()
            if any(c.get("derived", {}).get("interlocking") == interlocking for c in ou.get("columns", {}).values())]
    return mine or list(units.values())


def lever_machine_works(model: dict[str, Any], interlocking: str) -> bool:
    """The interlocking is worked from a lever machine (``grammar.lever_machine``), stated or drawn. There the
    dispatcher has only what a lever or a selector gives: a function of the set with none is not workable yet."""
    return any(lever_machine(ou) for ou in offices(model, interlocking))


def _both(cls: str, name: str, controls: tuple[str, ...], indications: tuple[str, ...]) -> set[Function]:
    return {Function(cls, name, w, "control") for w in controls} | {Function(cls, name, w, "indication") for w in indications}


def functions(model: dict[str, Any], interlocking: str) -> frozenset[Function]:
    """The dispatcher's set of one interlocking."""
    apps = model.get("interlockings", {}).get(interlocking, {}).get("appliances", {})
    out: set[Function] = set()
    sides: dict[str, set[str]] = {}
    for name, a in apps.items():
        g = a.get("given", {})
        what = g.get("Appliance")
        if what == "switch":
            if depends_on(name, apps) or gang_lead(name, apps):       # worked and reported through its leader
                continue
            cls = CLASS.get((kind(name, apps) or ("",))[0])
            if cls:
                out |= _both(cls, name, *WORDS[cls])
        elif what == "mast" and g.get("Kind") == "CONTROLLED" and g.get("signal"):
            ways = sides.setdefault(g["signal"], set())
            if a.get("relations", {}).get("facing") in ("LEFT", "RIGHT"):
                ways.add(a["relations"]["facing"])
        elif what == "lamp" and "maintainer_call" in styles(g):
            out |= _both("maintainer_call", name, *WORDS["maintainer_call"])
    for signal, ways in sides.items():
        out |= _both("signal", signal, (*sorted(ways), "STOP"), (*sorted(ways), "TIME"))
    return frozenset(out)


def rows(model: dict[str, Any], interlocking: str) -> list[dict[str, str]]:
    """The functions as rows for the file (``derived.functions``); the file's writer puts them in its canonical order."""
    return [{"class": f.cls, "appliance": f.appliance, "word": f.word, "direction": f.direction}
            for f in sorted(functions(model, interlocking), key=lambda f: (f.direction, f.cls, f.appliance, f.word))]


def stored(model: dict[str, Any], interlocking: str) -> frozenset[Function]:
    """What a derived file holds for one interlocking. Nothing is worked out: a file that was not derived holds none."""
    held = model.get("interlockings", {}).get(interlocking, {}).get("derived", {}).get("functions", [])
    return frozenset(Function(r["class"], r["appliance"], r["word"], r["direction"]) for r in held)
