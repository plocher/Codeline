"""Names and Styles as the rules read them: the one definition the reference derivation and the domain libraries share.

ADR 0003: a mast is its signal (lever and side) plus its heads' letters, ascending (rules 6 and 7): that reading is the
KiCad importer's alone (``mast_atoms``; the owner, 2026-11-12: the Name is a label composed of stated atoms, and
neither the reference derivation nor any consumer reads it). A gang id is a switch
name less its trailing letter, and the switch named by the id alone leads the gang (D8). ADR 0013 §4: "powered" is the
seam word, a switch or derail whose position the field unit knows and may move, never "has a motor"; a CP Name makes
nothing powered. The owner, 2026-11-09: a derail is a switch with the word ``derail`` in its Style, and the switch
vocabulary names its regime; a dependent derail (D8: its gang id names a switch gang) takes its switch's regime. The
owner, 2026-11-13: which switch a derail follows is stated, ``relations.switch``, which the KiCad importer reads once
from the drawn gang id (``derail_switch``); the derivation and every consumer read the stated relation (``depends_on``)
and never a derail's Name.
"""
from __future__ import annotations

import re
from typing import Any, Iterable

POWERED = frozenset({"powered", "dual", "local"})   # a motor the dispatcher or the crew's lever asks for (ADR 0013 §4)
LOCKED = frozenset({"lock"})                       # a motor too, behind an electric lock: the dispatcher releases, the crew's lever asks
HAND = frozenset({"manual", "manual_sensed", "spring"})   # worked by hand with no lever device at all
REGIMES = POWERED | LOCKED | HAND                  # the switch words; one of them states how a switch or derail is worked
# The railroad's two questions, which a switch states as given.Authorization and given.Operation (FieldUnit-Subdivision
# issue 162, approved by the owner; Codeline docs/Codeline.md "Kinds of Switches"): who may ask for the points, and how
# they move. Anything but ``manual`` has a motor; ``controlled`` or ``dual`` with ``manual`` is not a switch.
AUTHORIZATIONS = ("controlled", "dual", "locked", "uncontrolled")
OPERATIONS = ("power", "spring", "automatic", "variable", "manual")
# A switch that states neither property is read from its Style word. ``lock`` is ``locked power`` (the owner,
# 2026-12-04): on a layout a locked switch always has a motor, worked from a fascia lever through the field unit, which
# locks that lever out while the dispatcher holds the switch locked; it could not do so for points thrown by hand. The
# donor read the word as the prototype's electric lock on a hand-throw switch. ``spring`` alone is a hand-thrown spring
# switch, worked by hand with no lever.
STYLE_KINDS = {"powered": ("controlled", "power"), "dual": ("dual", "power"), "local": ("uncontrolled", "power"),
               "lock": ("locked", "power"), "manual": ("uncontrolled", "manual"),
               "manual_sensed": ("uncontrolled", "manual"), "spring": ("uncontrolled", "manual")}
# Two switch words that together state one kind (Codeline issue 17): Corporal's 829 is drawn ``powered, spring``, a
# spring switch the dispatcher controls. Read as that kind, and named by the word ``powered``.
STYLE_PAIRS = {frozenset({"powered", "spring"}): ("controlled", "spring")}
DERAIL = "derail"
LADDER = "LADDER"                                  # a ladder marker's Kind, a POLICY on its start leg (issue #145)
SELECTOR = "selector"                              # the device that serves a ladder by its Name, a knob's ordered choices (issue #145)
# A driver chip that is built as one of several boards states which in its Kind, and every function pin of a board is
# of one capability (issue #159; the owner, 2026-12-04): a PCA9685 is a servo driver (SERVO, position pins) or an LED
# PWM driver (PWM, level pins). By IC, then Kind, that capability. The symbol lint checks a library's pin contract
# against it; the KiCad importer checks what is wired to the board.
DRIVER_FLAVORS = {"PCA9685": {"SERVO": "position", "PWM": "level"}}


def driver_flavor(ic: str, kind: str):
    """(the board's Kind as this table spells it, its pins' capability) for a chip built as several boards, or None
    when ``kind`` names none of them. Case is not compared (the owner, 2026-12-04: the importer is not case sensitive,
    though we write the values in upper case); the value is written to the file as drawn."""
    for board, capability in DRIVER_FLAVORS.get(ic, {}).items():
        if board.casefold() == (kind or "").strip().casefold():
            return board, capability
    return None
# An office unit of one of these Styles is a lever machine (US&S, GRS): its signals and switches are worked by
# numbered levers on columns, so a signal there is a number. Any other office (a screen, such as CATS) names its
# signals as it likes (the owner, 2026-12-05; Codeline issue 11). Case is not compared.
LEVER_MACHINES = frozenset({"us&s", "grs"})
LEVER = re.compile(r"^\d+")
MAST_NAME = re.compile(r"^(0?[1-9]\d{0,3}[LRNSEW])([A-Z]+)$")
GANG = re.compile(r"(?<=\d)[A-Z]$")
# ADR 0003 D1: a drawing uses N/S, E/W or L/R as local policy decides, with one fixed mapping: Left = North and West,
# Right = South and East. The code uses LEFT and RIGHT; the drawn letter stays in the name.
DIRECTION = {"L": "LEFT", "N": "LEFT", "W": "LEFT", "R": "RIGHT", "S": "RIGHT", "E": "RIGHT"}


def direction_of(letter: str) -> str | None:
    """The direction a drawn letter names, ``LEFT`` or ``RIGHT`` (ADR 0003 D1); None for any other letter."""
    return DIRECTION.get(letter)


def styles(given: dict[str, str]) -> list[str]:
    return sorted(x.strip() for x in given.get("Style", "").split(",") if x.strip())


def lever_machine(office_unit: dict[str, Any]) -> bool:
    """An office unit that is a lever machine: its Style says so, or it has a column or a lever (a lever machine drawn
    with no Style is still one). An office unit that states another Style and has neither is a screen office."""
    if any(s.casefold() in LEVER_MACHINES for s in styles(office_unit.get("given", {}))):
        return True
    return bool(office_unit.get("columns")) or any(d.get("given", {}).get("Appliance") == "lever"
                                                   for d in office_unit.get("devices", []))


def _given(name: str, appliances: dict[str, dict[str, Any]]) -> dict[str, str]:
    return appliances.get(name, {}).get("given", {})


def is_switch(given: dict[str, str]) -> bool:
    return given.get("Appliance") == "switch"


def is_derail(given: dict[str, str]) -> bool:
    """A derail: a switch with the word ``derail`` in its Style (the owner, 2026-11-09), ports C and R."""
    return is_switch(given) and DERAIL in styles(given)


def states_kind(given: dict[str, str]) -> bool:
    """A switch that states its Authorization or its Operation: then its Style's switch word is not read."""
    return "Authorization" in given or "Operation" in given


def stated_kind(given: dict[str, str]) -> tuple[str, str] | None:
    """(Authorization, Operation) as a switch states them; None when it states neither, or a pair that is no switch:
    one missing, a word not in the vocabulary, or ``controlled`` or ``dual`` with ``manual`` (``switch.kind``)."""
    a, o = given.get("Authorization"), given.get("Operation")
    if a not in AUTHORIZATIONS or o not in OPERATIONS or (o == "manual" and a in ("controlled", "dual")):
        return None
    return a, o


def own_kind(given: dict[str, str]) -> tuple[str, str] | None:
    """(Authorization, Operation) of a switch or derail by what it states itself: the two properties when it states
    either, else its Style word's (``STYLE_KINDS``); None when it states neither and no one switch word."""
    if states_kind(given):
        return stated_kind(given)
    words = REGIMES & set(styles(given))
    return STYLE_KINDS[next(iter(words))] if len(words) == 1 else STYLE_PAIRS.get(frozenset(words))


def word_of(kind: tuple[str, str] | None) -> str | None:
    """The switch word the rules name a kind by: ``powered`` (controlled), ``dual``, ``lock`` (locked), ``local``
    (uncontrolled with a motor) or ``manual`` (uncontrolled, by hand)."""
    if kind is None:
        return None
    a, o = kind
    return {"controlled": "powered", "dual": "dual", "locked": "lock"}.get(a) or ("manual" if o == "manual" else "local")


def regime_word(given: dict[str, str]) -> str | None:
    """The one switch word a switch or derail states: in its Style (``powered``, ``dual``, ``local``, ``lock``,
    ``manual_sensed``, ``manual``, ``spring``), or, when it states Authorization or Operation, the word of that kind
    (``word_of``); None when it states none, more than one, or a pair that is no switch."""
    if states_kind(given):
        return word_of(stated_kind(given))
    words = REGIMES & set(styles(given))
    return next(iter(words)) if len(words) == 1 else word_of(STYLE_PAIRS.get(frozenset(words)))


def derail_switch(name: str, switches: Iterable[str]) -> str | None:
    """The switch a drawn derail Name says it follows (ADR 0003 D8: its gang id names a switch or lock gang of the
    interlocking): among ``switches``, the names of the interlocking's switches and locks, the one named by the id alone,
    else the gang's first member by name. None for an independent derail (``5``, ``5D`` with no switch 5). For the KiCad
    importer, which states it as ``relations.switch``; nothing else reads a derail's Name (the owner, 2026-11-13)."""
    lead = GANG.sub("", name)
    gang = sorted(s for s in switches if GANG.sub("", s) == lead)
    return None if not gang else lead if lead in gang else gang[0]


def depends_on(name: str, appliances: dict[str, dict[str, Any]]) -> str | None:
    """The switch a dependent derail follows, as stated: its ``relations.switch``, by bare name (the owner, 2026-11-13;
    ADR 0003 D8 is the importer's reading). None for an independent derail (none stated), for a derail whose stated
    switch is no switch or lock of the interlocking (``derail.switch`` reports it; the derail is then read as drawn, on
    its own) and for anything that is no derail."""
    a = appliances.get(name, {})
    if not is_derail(a.get("given", {})):
        return None
    lead = (a.get("relations", {}).get("switch") or "").rpartition(":")[2]
    g = _given(lead, appliances)
    return lead if lead and is_switch(g) and not is_derail(g) else None


def regime(name: str, appliances: dict[str, dict[str, Any]]) -> str | None:
    """How a switch or derail is worked: its own switch word, or for a dependent derail its switch's, whatever its own
    word says (the owner, 2026-11-09). None for a switch that states no word and for anything that is no switch."""
    g = _given(name, appliances)
    if not is_switch(g):
        return None
    lead = depends_on(name, appliances)
    return regime(lead, appliances) if lead else regime_word(g)


def kind(name: str, appliances: dict[str, dict[str, Any]]) -> tuple[str, str] | None:
    """(Authorization, Operation) of a switch or derail (``own_kind``), or for a dependent derail its switch's. None for
    a switch that states no kind and for anything that is no switch."""
    g = _given(name, appliances)
    if not is_switch(g):
        return None
    lead = depends_on(name, appliances)
    return kind(lead, appliances) if lead else own_kind(g)


def is_powered(name: str, appliances: dict[str, dict[str, Any]]) -> bool:
    """A powered switch or derail (ADR 0013 §4): one with a motor, any Operation but ``manual``, so the field unit
    knows its position and may move it (the field unit drives every switch that has a motor): by Style word
    ``powered``, ``dual``, ``local`` or ``lock``; by the two properties any Operation but ``manual``. A hand-throw
    switch (``manual``, ``manual_sensed``), a spring switch thrown by hand and a stated ``locked manual`` are not
    powered, whatever CP Name they state: a CP Name makes nothing powered. A dependent derail is powered when its switch is. False for a switch that states no kind and for anything
    that is no switch."""
    k = kind(name, appliances)
    return k is not None and k[1] != "manual"


def dispatcher_controlled(name: str, appliances: dict[str, dict[str, Any]]) -> bool:
    """A dispatcher-controlled switch or derail: one whose regime is ``powered`` or ``dual``, a machine the dispatcher
    throws from the desk, which must lie within a control point (the owner, 2026-11-09). A ``local`` switch is powered
    (``is_powered``) but not the dispatcher's: the crew works it from a fascia lever. A ``lock`` switch is not thrown
    from the desk either, though the dispatcher releases it; where a switch may lie is ``in_control_point``, not this.
    A dependent derail follows its switch. False for a switch that states no regime word and for anything that is no switch."""
    return regime(name, appliances) in ("powered", "dual")


def in_control_point(name: str, appliances: dict[str, dict[str, Any]]) -> bool:
    """A switch or derail the dispatcher has a part in: ``controlled``, ``dual`` or ``locked`` (Style ``powered``,
    ``dual`` or ``lock``). Signals protect it, so it is a controlled point: every way a train can reach it
    passes a ``CONTROLLED`` mast first (the owner, 2026-12-04: "switches protected by signals ARE controlled points";
    Sargent's 835 is a lock under the home signals 836). An ``uncontrolled`` switch is not one, with a motor
    (``local``) or by hand: it may lie between control points in ABS or APB territory under automatic masts, where
    its point contacts are tied into the block signals. A dependent derail follows its switch. False for a switch that states no
    kind and for anything that is no switch."""
    k = kind(name, appliances)
    return k is not None and k[0] != "uncontrolled"


def gang_lead(name: str, appliances: dict[str, dict[str, Any]]) -> str | None:
    """The leader a gang follower follows, by bare name (Codeline issue 13; the owner, 2026-12-05: a gang is stated,
    not parsed from a name). A follower states it as a dependent derail does, ``relations.switch``: the switch of its
    own interlocking whose demand moves it too. Stated, the name is not read, so ``M010B`` may follow ``M010`` and
    ``22`` may follow ``21``. A stated leader that is no switch of the interlocking, is a derail, is the switch itself
    or itself follows another is ``switch.gang`` (the derivation reports it), and the switch is then on its own.
    Where nothing is stated the drawn name is still read, until every writer states the relation: a name less its
    trailing letter that names another switch (``815`` of ``815A``). None for a leader, a switch in no gang, a derail
    (``depends_on`` is its reading) and anything that is no switch."""
    a = appliances.get(name, {})
    g = a.get("given", {})
    if not is_switch(g) or is_derail(g):
        return None
    stated = a.get("relations", {}).get("switch")
    if stated:
        lead = stated.rpartition(":")[2]
        other = appliances.get(lead, {})
        ok = lead != name and is_switch(other.get("given", {})) and not is_derail(other.get("given", {})) \
            and not other.get("relations", {}).get("switch")
        return lead if ok else None
    lead = GANG.sub("", name)
    return lead if lead != name and is_switch(_given(lead, appliances)) else None


def leads_gang(name: str, appliances: dict[str, dict[str, Any]]) -> bool:
    """A switch that is no gang follower (``gang_lead``)."""
    return gang_lead(name, appliances) is None


def mast_atoms(name: str) -> tuple[str, str, tuple[str, ...]] | None:
    """The atoms a drawn mast Name is shorthand for (ADR 0003 rules 5 to 7): the signal number (``784`` of ``784WBC``),
    the direction the side letter names (``LEFT`` for W, D1) and the head letters top down (``("B", "C")``). None when
    the name is not the grammar. For the KiCad importer, which states them; nothing else reads a mast's Name."""
    m = MAST_NAME.match(name)
    if m is None:
        return None
    signal = m.group(1)
    return LEVER.match(signal).group(0), DIRECTION[signal[-1]], tuple(m.group(2))


def lever_class(name: str, appliances: dict[str, dict[str, Any]]) -> str | None:
    """The class of a field switch or derail the dispatcher works with a desk lever: ``switch`` (regime ``powered`` or
    ``dual``) or ``lock`` (an electric lock). None for every one that has no desk lever: a ``local`` one (its
    Local-Switch alone works it), a hand-throw one, a dependent derail (its switch's lever), a gang follower (it
    reports through its gang's lead), and for anything that is no switch."""
    g = _given(name, appliances)
    if not is_switch(g) or depends_on(name, appliances):
        return None
    if not leads_gang(name, appliances):
        return None
    r = regime(name, appliances)
    return "lock" if r in LOCKED else "switch" if r in ("powered", "dual") else None
