[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ [Data Model](DataModel.md) · **▸ Objects** · [Layout File](FileForm.md) · [Glossary](Glossary.md)
---

# The Functional Data Model: Objects

<details>
<summary>Contents</summary>

- [1. The form of an entry](#1-the-form-of-an-entry)
- [2. `Object:SWITCH`](#2-objectswitch)
  - [ROLE](#role)
  - [COMPOSED CLUSTERS](#composed-clusters)
  - [BEHAVIOR](#behavior)
  - [EXAMPLE: Switch 829 at CP Corporal](#example-switch-829-at-cp-corporal)
- [3. `Object:DERAIL`](#3-objectderail)
  - [ROLE](#role-1)
  - [COMPOSED CLUSTERS](#composed-clusters-1)
  - [BEHAVIOR](#behavior-1)
  - [EXAMPLE](#example)
- [4. `Object:SWITCH_CONTROL`](#4-objectswitch_control)
- [5. `Object:SIGNAL_CONTROL`](#5-objectsignal_control)
- [6. `Object:LOCK_CONTROL`](#6-objectlock_control)
- [7. `Object:MAINTAINER_CALL`](#7-objectmaintainer_call)
- [8. `Object:CODE`](#8-objectcode)
- [9. `Object:INTERLOCKING`](#9-objectinterlocking)
- [10. `Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)
- [11. `Object:SIGNAL`](#11-objectsignal)
- [12. `Object:ROUTE`](#12-objectroute)
- [13. `Object:OFFICE`](#13-objectoffice)
- [14. `Object:CODE_LINE`](#14-objectcode_line)
- [15. `Object:FIELD_UNIT`](#15-objectfield_unit)
- [16. `Object:AUTOMATIC_BLOCK`](#16-objectautomatic_block)
- [17. `Object:SELECTOR`](#17-objectselector)
- [18. `Object:BAND`](#18-objectband)
- [19. `Object:CROSSING`](#19-objectcrossing)
- [20. `Object:ANNOTATION`](#20-objectannotation)
- [21. `Object:PROCESSOR`](#21-objectprocessor)
- [22. `Object:HOUSE`](#22-objecthouse)
- [23. `Object:TRANSPORT`](#23-objecttransport)
- [24. `Object:TRAIN_ORDER_SIGNAL`](#24-objecttrain_order_signal)
- [25. `Object:LAYOUT`](#25-objectlayout)
- [26. `Object:SUBDIVISION`](#26-objectsubdivision)
- [27. `Object:LINE`](#27-objectline)
- [28. `Object:LOCATION`](#28-objectlocation)
- [29. `Object:STATION`](#29-objectstation)
- [30. `Object:PLATFORM`](#30-objectplatform)
- [31. `Object:PLACE`](#31-objectplace)
- [32. `Object:GROUP`](#32-objectgroup)
- [33. `Object:SECTION`](#33-objectsection)
- [34. `Object:BLOCK`](#34-objectblock)
- [35. `Object:TAG`](#35-objecttag)
- [36. `Object:VALIDATION_CHECK`](#36-objectvalidation_check)
- [37. `Object:FINDING`](#37-objectfinding)
- [38. `Object:LAYER`](#38-objectlayer)
- [39. `Object:RECIPE`](#39-objectrecipe)
- [40. `Object:MAST`](#40-objectmast)
- [41. `Object:SIGN`](#41-objectsign)
- [42. `Object:EDGE`](#42-objectedge)
- [`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff), [`Cluster:LAMP`](clusters/README.Clusters.md#clusterlamp) and [`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever), in the Cluster Reference
- [`Cluster:TAGS`](#clustertags)
- [`Cluster:SWITCH_CONTROL`](#clusterswitch_control)
- [`Cluster:SIGNAL_CONTROL`](#clustersignal_control)
- [`Cluster:LOCK_CONTROL`](#clusterlock_control)
- [`Cluster:MAINTAINER_CALL`](#clustermaintainer_call)
- [`Cluster:CODE`](#clustercode)
- [`Cluster:OFFICE`](#clusteroffice)
- [`Cluster:CODE_LINE`](#clustercode_line)
- [`Cluster:INTERLOCKING`](#clusterinterlocking)
- [`Cluster:TRACK_CIRCUIT`](#clustertrack_circuit)
- [`Cluster:SIGNAL`](#clustersignal)
- [`Cluster:SWITCH`](#clusterswitch)
  - [TYPES](#types)
  - [COMMANDS](#commands)
  - [EVENTS](#events)
  - [ATTRIBUTES](#attributes)

</details>

This document is the catalog of the objects in the [Functional Data Model](DataModel.md).
Section numbers and test numbers such as 4.2 and T1 refer to that document.

Forty-one objects are written: the switch, the derail, five controls of a panel or a
fascia (the switch control, the signal control, the lock control, the maintainer call
and the CODE button), and the interlocking with its safety logic, as far as a switch
alone allows. The track circuit, the signal and the route make eleven, and the office, the code line and the field unit fourteen. The automatic block and the selector make sixteen, and the band, the crossing and the annotation nineteen. The processor, the house, the transport and the train order signal make twenty-three. The layout, the subdivision, the line, the location, the station, the platform, the place, the group, the section, the block and the tag make thirty-four, the validation check and the finding thirty-six, the layer and the recipe thirty-eight, the signal mast thirty-nine, the sign forty, and the edge forty-one. The others follow their form.

A crew uses the fascia's versions of the switch plate and the lock plate.

A single lamp with no meaning of its own is a lamp:
[`Cluster:LAMP`](clusters/README.Clusters.md#clusterlamp), and as an appliance
[`Appliance:LAMP`](appliances/README.Appliances.md#appliancelamp). A single contact,
or a lever of several positions that belongs to no control, is a lever:
[`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever), and as an appliance
[`Appliance:LEVER`](appliances/README.Appliances.md#appliancelever).

## 1. The form of an entry

The catalog describes an object as the
[Smart Appliance Catalog](appliances/README.Appliances.md) describes an appliance, and
a cluster as the [Cluster Reference](clusters/README.Clusters.md) describes one. It
uses that reference's interaction model, its canonical types, and its persistence and
access classes.

An entry says what the object is and what it does. What the object is connected to is
in the relationships (section 3). How an office, a code line and a field unit use it is
in [Codeline](Codeline.md) 7.

An object has these parts:

| Part | Contents |
| :--- | :--- |
| ROLE | What the object is, in the prototype's terms. |
| COMPOSED CLUSTERS | The clusters the object has, required or optional. |
| BEHAVIOR | The contract, as behave features. A Background creates the object with its provisioning attributes. A scenario uses only the commands and the attributes of the object's clusters. |
| EXAMPLE | The object at CP Corporal, on the SPCoast. |

A cluster has these parts:

| Part | Contents |
| :--- | :--- |
| TYPES | The types that the cluster introduces. Any other type is in the Cluster Reference's table of canonical types. |
| COMMANDS | Typed operations that express intent. |
| EVENTS | Notices of something that happened once. |
| ATTRIBUTES | The complete functional state of the object. |

Some entries are named types and not objects. A named type is a type as a boolean, an
integer or a string is one: data, with no commands, no events and no state that anyone
writes. A route is a named type, computed from objects and read by the logic. Such an
entry has TYPES in the place of COMPOSED CLUSTERS.

Every part is present in every entry. A part with nothing in it says "None".

**Every object composes [`Cluster:TAGS`](#clustertags)**, and a named type that a designer states has its attribute as a
field. This paragraph states it for the whole catalog, and an entry does not list the cluster.

**Every object can state a `layer`**, and so can a named type that a designer states. It is a `string`,
`NV config`, with no default: the ID of a layer of the layout ([`Object:LAYER`](#38-objectlayer)). A tag carries meaning, and
a layer serves drawing and filtering. *Proposed, and not yet ruled:* an object states one layer at most. This paragraph
states it for the whole catalog.

**Every object has an ID**, and so has every named type with an entry of its own that a designer places, such as a section,
an edge, a band, a platform or a group. A joint has one too. At this point it seems correct that the name is
what the user calls a thing and the ID is what the data model calls it (owner, 2026-12-22):

| | What it is | Who gives it | What reads it |
| :--- | :--- | :--- | :--- |
| ID | What identifies the object. | The designer states it, such as `833`, or Studio assigns it. | Every reference and every relationship holds it. [Data Model](DataModel.md) 4.2 says where it is unique. |
| Name | A label: what the user calls the thing. | The designer, or a design tool. | A person. Nothing refers to it, and nothing is read out of it. |

At this point it seems correct that a person sees the name, and that every relationship between things holds an ID (owner,
2026-12-23).

**The model requires of an ID that it is unique, and nothing else.** At this point it seems correct that how an ID is spelled
is for the designer and Studio to choose (owner, 2026-12-23). Railroads and eras number their things in many ways.
[Studio](Studio.md) 7 has the patterns that Studio proposes.

**The attributes are the state.** The set of a cluster's attributes is, by definition,
the complete functional state of the object. An attribute's classes say who writes it:

| Classes | Written by |
| :--- | :--- |
| `NV config`, `VITAL` or `RW` | A designer or a maintainer. |
| `volatile`, `RO` | The object alone: from a command, from a report of the world, or from its other attributes. |

**A derived attribute is worked out from the stated ones when the design is saved.** No designer writes it, and no object
writes it while operating. In the table of a named type the word `Derived` stands in the place of its default. Every
other field of such a table is stated, `NV config`, unless its row gives other classes.

**The operating state of an object is its terms.** A term is one relay of the AREMA
and AAR circuits, under the relay's name without the final "R" (`NWS`, `LR`, `LAS`).
It is `ASSERTED` or `UNASSERTED`, and it starts `UNASSERTED`. A lamp and a contact
use the words `ON` and `OFF` for the same two values: `ON` is `ASSERTED` and `OFF` is
`UNASSERTED` (the type `OnOff` of [`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff)). In an equation an
asserted term reads `TRUE`. The equations are Structured Text (IEC 61131-3). The terms
are named after the relays so that a tool can watch a field unit and draw its logic as
the circuits draw it ([notes on the circuits](AREMA/aar-relay-logic.md)). A layout
does not have every relay of the prototype, and a relay whose mechanism a layout lacks
has no term.

**A name is the railroad's, and it is read in its context.** The railroad's names are
not unique in the absolute sense: `FL` is the fleeting of a signal and the flasher of
a lamp, a traffic relay is `FSR` or `FR` in the drawings, and "stick" names three
different relays of a signal. No name is changed here to avoid such a meeting. A term
is always written with its object (`signal.FL`, `switch_control.normal_lamp.FL`), and
where two meanings could be confused the text says which is meant. A name is checked
against a drawing or an addendum before it is used
([notes on the circuits](AREMA/aar-relay-logic.md)).

A term is one of three kinds:

| Kind | Who asserts and drops it |
| :--- | :--- |
| Written | A command of the object. One exception is stated where it occurs: a hand-thrown switch has no command that anyone calls, so its tick writes `NWS` and `RWS` from the report of its turnout ([`Object:SWITCH`](#2-objectswitch)). |
| Input | A command of the object that only the interlocking calls. It carries a fact about another object into this one. |
| Computed | The object, at each tick, by its own equation. |

**A term may be slow to pick up or slow to release.** These are the railroad's words
for the two timers that any term's equation may use. Each is a duration, and never a
count of ticks: the behavior must not change with the rate of the tick.

| The railroad's word | Structured Text | What it does |
| :--- | :--- | :--- |
| Slow pick-up | `TON` (on-delay) | The term is asserted only after its condition has held for the whole time. It drops at once. |
| Slow release | `TOF` (off-delay) | The term is asserted at once, and stays asserted for the time after its condition has ended. |

Slow pick-up is used with a time of its own
twice: the time element of a signal (`TE`), and the hold of the code line before an
office is taken as lost (`code_line.office_hold_ms`). It is used with the one report
delay of the layout (`interlocking.report_delay`) three times: by the track relay, by
the proof of a switch and of a signal at stop, and by a signal that clears onto track
whose H another place gives ([`Object:INTERLOCKING`](#9-objectinterlocking), "The
report delay"). Slow release of a term is used nowhere. Where a timer is warranted, and where a slow relay
of the prototype is not mirrored, is examined in
[`Object:INTERLOCKING`](#9-objectinterlocking), "Time and order".

**A scenario states the report delay only where it is the subject.** The scenarios of
the track circuit, the switch and the signal state it. Every other scenario is read
with the delay passed after each report and each demand.

**A logical attribute is a reading of the terms.** `switch.demanded` is `NORMAL`,
`NEITHER` or `REVERSE`, and code reads that value and does not test two terms. A
logical attribute is admitted only if its Structured Text uses nothing but the
object's own terms.

**A command writes terms, and takes no arguments.** Where an object has one term for
each of several things, it has one command for each: a signal has an `RC`, an
`allow()` and a `deny()` for each of its routes, and the route says which command is
meant. It is admitted by the same test:
its Structured Text uses nothing but the object's own terms and its provisioning
attributes. Where a term can be asserted and dropped from outside, there are two
commands (`enable()`, `disable()`). A command returns nothing. Whoever called it reads
the terms at the next tick to see what it did.

**Dependency runs one way.** An object reads itself and its own parts: a switch reads
its turnout, and a signal reads its masts. It never reads the interlocking and never
reads another object. The interlocking reads every object, and it tells an object what
it needs to know of the others by asserting and dropping that object's input terms. So
the interlocking has equations and its provisioning, and no operating state of its
own about any object.

One value is the exception in name only: `interlocking.report_delay`. The
interlocking makes each of its objects with it, so in an object's equation it is that
object's provisioning. It keeps the interlocking's name because the layout states it
once.

## 2. `Object:SWITCH`
*A railroad track switch.*

### ROLE

`switch`: a railroad track switch (`829`, `827`). It guides a train from one track to
another. Its parts are:

| Part | What it is |
| :--- | :--- |
| Points | Movable rails that pivot to meet a stock rail and steer the wheel flanges onto one path or the other. |
| Stock rails | The two fixed running rails. They anchor the switch and support the closed point against the wheels. |
| Closure rails | The rails that connect the points to the frog. |
| Guard rails | Rails opposite the frog that hold the wheels to their path through it. |
| Frog | The casting where the inner rails of the two paths cross, so that wheel flanges can pass through. |
| Switch machine, or switch stand | A motor, or a hand lever, that throws the points between normal and reverse. |
| Point lock | A device that holds the closed point against its stock rail under traffic. |

A switch is the whole assembly, out to the rail joints at its three ends. It includes
the fouling point at each end, and the track that connects its parts to those rail
joints. A rail joint at an end can be insulated or not.

![The three ends of a switch, and a left-hand and a right-hand switch](datamodel/switch-ends.svg)

A switch has three ends and two paths:

| End | Path | A train can take it when the points are at |
| :--- | :--- | :--- |
| `common` | | |
| `normal` | `common` to `normal` | `NORMAL` |
| `reverse` | `common` to `reverse` | `REVERSE` |

### COMPOSED CLUSTERS

- [`Cluster:SWITCH`](#clusterswitch) *(required)*

### BEHAVIOR

The terms of a switch, and what its commands and its tick do with them:

| Term | Kind | Asserted when |
| :--- | :--- | :--- |
| `NWS`, `RWS` | Written | The points are asked to be at `NORMAL`, at `REVERSE`. |
| `LR` | Input | The points may be asked to move. The interlocking drops it while a signal is cleared over the switch, while a train is on it, and while a time runs ([`Object:INTERLOCKING`](#9-objectinterlocking)). |
| `WLS` | Written | The dispatcher's release, as it was delivered: the dispatcher has given the switch to a crew. |
| `WL` | Input | The crew's lock is open: the crew has taken the switch that the dispatcher released. |
| `NWC`, `RWC` | Computed | The switch is proven at `NORMAL`, at `REVERSE`. They are slow to pick up. |
| `WLK` | Computed | The switch is in local hands: released to a crew, held by a crew whose lock is open, or taken out of service by a maintainer. |

```
(* commands *)
normal():   IF LR AND switch.operation <> MANUAL THEN NWS := TRUE;  RWS := FALSE; END_IF;
reverse():  IF LR AND switch.operation <> MANUAL THEN NWS := FALSE; RWS := TRUE;  END_IF;
enable():   LR  := TRUE;
disable():  LR  := FALSE;
unlock():   IF LR AND switch.authorization is LOCKED or DUAL THEN WLS := TRUE; END_IF;
lock():     WLS := FALSE;

(* commands that only the interlocking calls *)
open():     IF WLS THEN WL := TRUE; END_IF;
close():    WL := FALSE;

(* each tick *)
NASK(IN := NWS, PT := interlocking.report_delay);     (* two TON timers: the demand *)
RASK(IN := RWS, PT := interlocking.report_delay);     (* has stood for the delay    *)
NWC := NASK AND the turnout reports NORMAL;
RWC := RASK AND the turnout reports REVERSE;
WLK := WLS OR WL OR the turnout is out of service;
(* last, where switch.operation <> MANUAL: *)
IF switch.demanded <> NEITHER AND switch.demanded <> the end last commanded THEN
    the turnout is commanded switch.demanded;
END_IF;

(* logical attributes *)
switch.demanded := NORMAL if NWS AND NOT RWS,  REVERSE if RWS AND NOT NWS,  otherwise NEITHER;
switch.position := NORMAL if NWC AND NOT RWC,  REVERSE if RWC AND NOT NWC,  otherwise NEITHER;
switch.enabled  := LR;
switch.locked   := NOT WLS AND NOT WL;
```

A switch is **proven** at an end when `NWC` or `RWC` is asserted: its points are
reported there, that is where they were asked to be, and they were asked long enough
ago that the report answers the demand. The end that is proven is the
end that is indicated. On the code line the two terms are named `NWK` and `RWK`.

What the equations say:

- **Only the tick talks to the turnout.** That is my statement of what the text
  implied. A command of the switch writes terms and sends nothing. The tick
  commands the turnout, after its equations, when the demand differs from the end
  it last commanded. So the turnout hears exactly the demands that `NASK` and `RASK`
  saw. A `reverse()` and a `normal()` within one tick leave `NWS` asserted
  throughout: the turnout heard neither, the points did not move, and `NWC` rightly
  stands.
- **The repetition of a command has no equation yet.** `switch.retries` says how
  often a command is repeated while the points are not at the demand
  ([Codeline](Codeline.md) 4, "Kinds of Switches"). Whether the catalog states that
  as an equation, or leaves it out of the object, is the owner's.
- **The gates of a command are `LR` and the kind of switch.** A hand-thrown switch
  takes no demand, and only a `LOCKED` or `DUAL` switch is released. `lock()` has no
  gate at all.
- **A proof answers the demand it proves** (owner, 2026-12-14: "reasonable - I
  agree"; at this point it seems correct). `NWC` and `RWC` pick up only after the
  demand has stood for the report delay
  ([`Object:INTERLOCKING`](#9-objectinterlocking), "The report delay"). They drop at
  once. Without the wait, a demand for `REVERSE` followed at once by one for `NORMAL`
  met the report of `NORMAL` from before the first demand, and the switch read as
  proven with its points moving. After the delay every report is newer than the
  demand. `NASK` and `RASK` are the two timers, and they are not relay names. A
  hand-thrown switch has the same wait after its points are reported at an end, and
  it costs nothing.
- **`LR` is the gate of the switch.** While it is dropped, `normal()`, `reverse()` and
  `unlock()` change nothing. The switch does not judge whether a movement is safe. It
  obeys its own term, which the interlocking wrote. A demand against a dropped `LR` is
  not kept: the caller reads `switch.demanded` at the next tick and sees that nothing
  changed.
- **`LR` is not the point lock, and it is not the switch lock.** The point lock holds
  the points mechanically under a train. A layout has none, so it has no term, and
  the prototype's sequence of unlock, move, wait and lock again is only: move, and
  wait for the report. The switch lock is `WLS`.
- **On the prototype, proven also means locked in place.** A layout turnout has no
  point lock: spring tension holds the points, and the report may come from the limits
  of the motor's throw and not from the points themselves. The report is the only
  information there is, so the layout takes the report as the proof.
- **Correspondence is agreement, not position.** Points that lie at an end where they
  were not asked to be are proven at neither end.
- **Neither end is proven** while the points move and while nothing reports them.
  `switch.position` is then `NEITHER`, neither end is indicated, and a signal over the
  switch is at stop ([`Object:ROUTE`](#12-objectroute)).
- **A switch on a main track that a crew works has two locks.** The dispatcher's
  release is `WLS`. The crew's lock is `WL`: the padlock and the lock lever at the
  switch. `WLS` is the dispatcher's control as it was delivered and nothing more:
  `lock()` drops it at once and judges nothing. The dispatcher's lock is in place
  while neither term is asserted, so it does not go back while the crew's lock is
  open, and it goes back by itself when the crew's lock closes
  ([`Object:INTERLOCKING`](#9-objectinterlocking), "Authority over a switch"). `WL`
  is the name of the lock at the switch in the AAR drawings (`7WL`, 8055 sheet 6).
- **The turnout's report is not a term of the switch.** The prototype has no relay
  for the bare point contacts: they feed the correspondence relay. The report stays
  the turnout appliance's state, and the switch reads it as a part of itself.
- **The switch lock is not in the proof.** A switch that the dispatcher has given to a
  crew goes on reporting, and its ends go on being indicated as the crew moves the
  points. What holds the signals at stop then is the interlocking, which reads `WLK`.
- **`WLK` says that the switch is in local hands.** A layout has no door or magnet on
  its switch lock, so `WLK` is asserted by the release, by the crew's open lock, and
  also while a maintainer has the turnout out of service. The interlocking consents
  to no route over such a switch, and the office sees why. What "out of service" is
  on the appliance is not defined here. The reading of the session that built the
  object is `maintenance.offline` of the turnout, as the turnout reports it; whether
  that is right is the owner's.
- **A hand-thrown switch sets its demand from its report.** It has no motor and
  nobody asks it, so where `switch.operation` is `MANUAL` the tick first does
  `NWS := the turnout reports NORMAL; RWS := the turnout reports REVERSE;`. That
  leaves one equation for every switch: a hand-thrown switch with feedback is proven
  where its points lie.

**A dark switch is proven at neither end.** A switch whose points nothing reports has
`switch.position` at `NEITHER`, and nothing is added to make it look proven. On dark
track that costs nothing: no signal and no route asks for the proof.

**In signaled track a switch that cannot be proven is not safe, and it is a finding**
(a conflict, [Studio](Studio.md) 5):

| The switch | Why it is a conflict | The way forward |
| :--- | :--- | :--- |
| Is in a route of a signal, and reports nothing | The route can never check. | Make the switch `LOCKED` or `DUAL`, with points that are reported. |
| Is in the block of an automatic block signal, and reports nothing | The block can never know that the switch is lined and locked for the main track. | The same. |
| Is `DISPATCHER`, `DUAL` or `LOCKED`, and states that it has no track circuit | Nothing knows whether a train is on the switch, so a dispatcher who cannot see it could move the points under a train. | Give the switch a track circuit, its own or one that it shares, or make it `CREW` ([plocher/Codeline#49](https://github.com/plocher/Codeline/issues/49)). |

**The kinds of switch, and who works each,** are in [Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4.

**A switch is covered by zero or one track circuit**
([`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)), and refers to that track circuit. Some have an OS section of their own,
some share one, and some have none.

**A switch that the dispatcher works or releases has an OS section of its own by default.** At this point it seems correct that the default follows
from the kind of switch, which is its authorization (owner, 2026-12-26). In a gang the authorization is the leader's:

| `switch.authorization` | Its track circuit, where the design states nothing |
| :--- | :--- |
| `DISPATCHER`, `DUAL`, `LOCKED` | An OS section of its own. |
| `CREW` | None. |

At this point it seems correct that a derail has none of its own, whatever it follows (owner, 2026-12-26). It lies in the track circuit that covers it, which is normally its leader's.

Under timetable and train order, DTC and track warrants a train crew or a tower operator throws the switches, and where there are no automatic
block signals there is no OS section, track circuit or signal. Those switches are `CREW`. It is always correct to give each switch an OS section of its own
(owner, 2026-12-26). How the file states the three cases, and how far the default reaches, is in [File Form](FileForm.md#38-switch) 3.8.

A `CREW` switch that refers to
none is valid, with a motor or without: the crew stands at the switch and sees the
train.

A layout has few true hand-thrown switches. Most switches that a crew works have a
motor: the crew asks with a lever on the fascia, and the switch has a demand that does
not come from the dispatcher or over the code line.

**A `CREW` switch with a motor in signaled track is not a conflict.** The field unit
reads the fascia lever and works the motor, so its vital lockings hold the points
against the crew as they do against the dispatcher, and the points are reported. The
designer may still want to choose: leave the crew's movement unrestricted by the
dispatcher, or make the switch `LOCKED` or `DUAL`. How that choice is put to the
designer is not defined.

A Background creates the switch. Its table gives the provisioning attributes, and an
attribute that the table leaves out has its default. The attributes of the table are
taken together, so their order does not matter (my statement): `DISPATCHER` with
`POWER` is accepted in either order.

```gherkin
Feature: A switch about which nothing has been said

  Background:
    Given a switch created with:
      | attribute | value |

  Scenario: It grants nothing
    Then the design has a finding whose item is the switch
    And switch.demanded is NEITHER
    And switch.position is NEITHER
    And switch.enabled is false
    And switch.locked is true


Feature: A power switch that the dispatcher works

  Background:
    Given a switch created with:
      | attribute            | value      |
      | switch.id            | 1          |
      | switch.authorization | DISPATCHER |
      | switch.operation     | POWER      |
    And enable()
    And normal()
    And the turnout reports NORMAL
    And interlocking.report_delay has passed

  Scenario: A demand is followed to proof
    When reverse()
    Then switch.demanded is REVERSE
    And switch.position is NEITHER
    When the turnout reports IN_TRANSIT
    Then switch.position is NEITHER
    When interlocking.report_delay has passed
    And the turnout reports REVERSE
    Then switch.position is REVERSE

  Scenario: A report that is older than the demand is not taken as proof
    Given reverse()
    And a tick passes
    When normal() before the turnout has reported anything new
    Then switch.demanded is NORMAL
    And switch.position is NEITHER
    When the turnout reports IN_TRANSIT before interlocking.report_delay has passed
    And interlocking.report_delay has passed
    Then switch.position is NEITHER
    When the turnout reports NORMAL
    Then switch.position is NORMAL

  Scenario: A proof drops at once
    When the turnout reports IN_TRANSIT
    Then switch.position is NEITHER

  Scenario: Points that lie where they were not asked are proven at neither end
    When the turnout reports REVERSE
    Then switch.demanded is NORMAL
    And switch.position is NEITHER

  Scenario: Points that cannot be trusted are proven at neither end
    When the report of the turnout is lost
    Then switch.position is NEITHER

  Scenario: A disabled switch takes no demand
    Given disable()
    When reverse()
    Then switch.demanded is NORMAL

  Scenario: A demand against a disabled switch is not kept
    Given disable()
    And reverse()
    When enable()
    Then switch.demanded is NORMAL

  Scenario: A disabled switch goes on proving its points
    When disable()
    Then switch.position is NORMAL


Feature: A dual-control switch

  Background:
    Given a switch created with:
      | attribute            | value |
      | switch.id            | 7     |
      | switch.authorization | DUAL  |
      | switch.operation     | POWER |
    And enable()

  Scenario: It starts locked
    Then switch.locked is true

  Scenario: The dispatcher gives it to a crew and takes it back
    When unlock()
    Then switch.locked is false
    And switch.WLK is ASSERTED
    When lock()
    Then switch.locked is true
    And switch.WLK is UNASSERTED

  Scenario: A turnout that is out of service puts the switch in local hands
    When the turnout is out of service
    Then switch.WLK is ASSERTED
    And switch.locked is true

  Scenario: A disabled switch is not given to a crew
    Given disable()
    When unlock()
    Then switch.locked is true

  Scenario: It can be taken back while it is disabled
    Given unlock()
    And disable()
    When lock()
    Then switch.locked is true

  Scenario: Taken back while the crew's lock is open, it is locked when the crew's lock closes
    Given unlock()
    And open()
    When lock()
    Then switch.WLS is UNASSERTED
    And switch.WLK is ASSERTED
    And switch.locked is false
    When close()
    Then switch.locked is true

  Scenario: Once the release is taken back, the crew's lock does not open again
    Given unlock()
    And open()
    And lock()
    And close()
    When open()
    Then switch.WL is UNASSERTED


Feature: A hand-thrown switch

  Background:
    Given a switch created with:
      | attribute            | value  |
      | switch.id            | 5      |
      | switch.authorization | CREW   |
      | switch.operation     | MANUAL |

  Scenario: It takes no demand
    Given enable()
    And the turnout reports NORMAL
    When reverse()
    Then switch.demanded is NORMAL

  Scenario: Its demand follows its points
    When the turnout reports REVERSE
    Then switch.demanded is REVERSE
    When interlocking.report_delay has passed
    Then switch.position is REVERSE
    When the turnout reports IN_TRANSIT
    Then switch.position is NEITHER

  Scenario: A dispatcher cannot work points that have no motor
    When switch.authorization is written DISPATCHER
    Then switch.authorization is CREW

  Scenario: Dark, it is proven at neither end
    Given nothing reports the points
    Then switch.position is NEITHER
```

The three conflicts above are rules of the layout model, not behavior of one switch. They
are checked where a design is validated, and no feature here states them.

The features are in the gate: `scenarios/model_switch.cpp` runs them against `src/codeline/model/Switch.h`.

### EXAMPLE: Switch 829 at CP Corporal

![Switch 829 at CP Corporal, with what it is related to](datamodel/switch.svg)

At CP Corporal the two main tracks from Christopher join into the single track to
Sargent. Switch 829 is where they join: main track 1 by normal, main track 2 by
reverse.

| Attribute | Switch 829 | Switch 827 |
| :--- | :--- | :--- |
| `switch.id` | `829` | `827` |
| `switch.authorization` | `DISPATCHER` | `LOCKED` |
| `switch.operation` | `SPRING` | `POWER` |
| `switch.location` | Corporal | Corporal |

Switch 827 is on main track 1, where the industry track of the beet loader leaves it.
A crew works it from a lever at the switch, once the dispatcher has released its
lock. The derail `827D` follows it.

A dispatcher who wants an eastward train to leave main track 2 moves lever 829 to
reverse. No locking holds the points, so the interlocking has the switch enabled.
`reverse()` reaches the switch: `RWS` is asserted and `NWS` is dropped, and
`switch.demanded` is `REVERSE`. `NWC` drops at once, and `switch.position` is
`NEITHER` while the points move. When the turnout reports `REVERSE`, `RWC` is
asserted and the switch is proven at reverse.

## 3. `Object:DERAIL`
*A device that puts a car off the rails before it can foul another track.*

### ROLE

`derail`: a derail (`827D`). It has two positions, as a switch has:

| Position | The derail | A car that passes it |
| :--- | :--- | :--- |
| `NORMAL` | On the rail: it derails. | Leaves the rails. |
| `REVERSE` | Off the rail: lined for movement. | Passes. |

`NORMAL` is the derail's safe state, as stop is a signal's and the main track is a
main-track switch's: it protects the main track or the interlocking from a car that
rolls and from a movement that nobody authorized.

The safety logic treats a derail as a switch. To call it to derail is `normal()`,
which asserts `NWS`. Proven on the rail it has `NWC`, indicated as `NWK`, and that is
the term a conflicting route needs before it can lock and clear.

On the track graph a derail has the three ends of a switch, and no track is ever
joined to `normal`:

| End | Path | A train can take it when the derail is at |
| :--- | :--- | :--- |
| `common` | | |
| `normal` | `common` to `normal`, which leads off the rails | `NORMAL` |
| `reverse` | `common` to `reverse` | `REVERSE` |

Traffic through a derail always goes from `common` to `reverse` or from `reverse` to
`common`.

![A derail at NORMAL puts the car off the rails, and at REVERSE it lets the car pass](datamodel/derail.svg)

**A derail is independent, or it follows a switch.** At this point it seems correct that
a derail is an object of a kind of its own and states the switch that it follows (owner,
2026-12-15):

| `follows` | The derail |
| :--- | :--- |
| Absent | It is independent. It has a demand of its own, as a switch has. |
| A switch | The two are a gang, with one demand ([`Object:INTERLOCKING`](#9-objectinterlocking)). |

The names suggest the relationship, and a design tool or an importer can state it from them.
The logic does not read it out of the names: `827D` follows 827 because it says so.

### COMPOSED CLUSTERS

- [`Cluster:SWITCH`](#clusterswitch) *(required)*

### BEHAVIOR

The features of [`Object:SWITCH`](#2-objectswitch) hold for a derail. One that follows a
switch gets the gang's demand, and the gang's behavior is the interlocking's.

### EXAMPLE: Derail `827D` at CP Corporal

`827D` is on the industry track of the beet loader, short of switch 827. Its `common`
end is toward the beet loader, and its `reverse` end toward the switch. It follows
switch 827: the two are a gang, with one demand, and the crew's lever for 827 works
both. With the gang at `NORMAL`, 827 is lined for main track 1 and `827D` is on the
rail: a car that rolls out of the industry track does not reach the main track. With
the gang at `REVERSE`, 827 is lined for the industry track and `827D` is off the rail,
and a train passes. A route over main track 1 has the gang at `NORMAL` as one term,
so it clears only with `827D` proven on the rail.

## 4. `Object:SWITCH_CONTROL`
*A switch lever or switch plate, with its two lamps.*

### ROLE

`switch_control`: the control with which a person asks for the points of one switch,
and the lamps that show where the points are. It is an appliance, backed by three
devices:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| Rotary SPDT, behind the lever | `normal_lever` | Input | The throw that is closed while the lever stands at normal. |
| | `reverse_lever` | Input | The throw that is closed while the lever stands at reverse. |
| Lamp | `normal_lamp` | Output | The normal lamp. |
| Lamp | `reverse_lamp` | Output | The reverse lamp. |

A switch control stands on an office's panel or on a fascia. That is not a kind of
switch control. It is where the control stands, and it decides which logic reads it:
the office's, or the field unit's. A crew can have a switch plate on the fascia that is
the same as the office's.

A switch control does not know the switch. It decides nothing, and its lamps do not
follow its lever. A logic reads the inputs and sets the lamps. A lamp is dark, lit or
blinking, and the logic says which: `on()` or `off()`, and `blink()` or `steady()`.

### COMPOSED CLUSTERS

- [`Cluster:SWITCH_CONTROL`](#clusterswitch_control) *(required)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

### BEHAVIOR

```gherkin
Feature: A switch control

  Background:
    Given a switch control created with:
      | attribute | value |

  Scenario: Nothing is lit before a logic says so
    Then switch_control.normal_lamp is OFF
    And switch_control.reverse_lamp is OFF

  Scenario: The inputs state where the lever stands
    When the lever is moved to normal
    Then switch_control.normal_lever is ON
    And switch_control.reverse_lever is OFF
    When the lever is moved to reverse
    Then switch_control.normal_lever is OFF
    And switch_control.reverse_lever is ON

  Scenario: A lever that passes between its positions raises nothing
    When the lever is moved to reverse
    Then no fault is raised

  Scenario: A lever between its positions is in transit
    When the lever is held between normal and reverse
    Then switch_control.normal_lever is OFF
    And switch_control.reverse_lever is OFF
    And switch_control.lever.in_transit is ON

  Scenario: A lever with both contacts closed is in transit as well
    When both contacts of the lever are closed
    Then switch_control.lever.in_transit is ON

  Scenario: A lever that stays in transit is a fault for the maintainer
    When the lever is held between normal and reverse
    And switch_control.lever.settle_ms has passed
    Then a fault is raised

  Scenario: A lamp is lit by a command and by nothing else
    When the lever is moved to reverse
    Then switch_control.reverse_lamp is OFF
    When switch_control.reverse_lamp.on()
    Then switch_control.reverse_lamp is ON
    And switch_control.normal_lamp is OFF

  Scenario: A lamp that is on and asked to blink is lit and dark in turn
    When switch_control.normal_lamp.on()
    And switch_control.normal_lamp.blink()
    Then switch_control.normal_lamp is ON
    And switch_control.normal_lamp.blink is ON
    And switch_control.normal_lamp.lit follows switch_control.normal_lamp.FL
    When switch_control.normal_lamp.steady()
    Then switch_control.normal_lamp.lit is ON

  Scenario: A lamp that is off stays dark when it is asked to blink
    When switch_control.normal_lamp.blink()
    Then switch_control.normal_lamp.lit is OFF
```

The features enter the gate when the object is built.

### EXAMPLE: Switch lever 829 at the office that works CP Corporal

Lever 829 works switch 829. The office's logic binds each instance to one
term of the station on the code line:

| Instance | Term | Spelled |
| :--- | :--- | :--- |
| `normal_lever` | Control: switch `829`, `NORMAL` | `829NWS` |
| `reverse_lever` | Control: switch `829`, `REVERSE` | `829RWS` |
| `normal_lamp` | Indication: switch `829`, `NORMAL` | `829NWK` |
| `reverse_lamp` | Indication: switch `829`, `REVERSE` | `829RWK` |

**When CODE is pressed**, the office's logic reads `normal_lever` and `reverse_lever` and
states the two controls. A lever at reverse gives `(829NWS) 829RWS`.

**When an indication packet is received**, the office's logic sets the two lamps from
the indication and from where the lever stands, by the lamp equations of
[`Object:OFFICE`](#13-objectoffice). `N` is an input that is on, or a lit
lamp. `(N)` is one that is off, or a dark lamp. `*N*` is a blinking lamp.

| Indication | Lever: `normal_lever`, `reverse_lever` | Lamps: `normal_lamp`, `reverse_lamp` |
| :--- | :--- | :--- |
| `829NWK (829RWK)` | `N (R)` | `N (R)` |
| `829NWK (829RWK)` | `(N) R` | `*N* (R)` |
| `(829NWK) 829RWK` | `(N) R` | `(N) R` |
| `(829NWK) 829RWK` | `N (R)` | `(N) *R*` |
| `(829NWK) (829RWK)` | `N (R)` or `(N) R` | `(N) (R)` |
| Any | `(N) (R)` or `N R` | As the indication says, steady. The lever is in transit. |

The lamp of the end that is indicated is lit. It blinks while the lever stands at the
other end: the lever asks for one end and the points are at the other. Both lamps are
dark while no end is indicated. For a lever in transit the lamps go on showing where the
points are, because a display of the fault on them would hide that.

The lamps follow the indication and the lever as they are now, and nothing that went
before. The normal lamp goes dark when `829NWK` is no longer asserted, whatever the
points do. If `829NWK` is asserted again while the lever does not stand at normal, the
normal lamp blinks again.

The dispatcher moves the switch from normal to reverse:

| Step | Indication | Lever | Lamps |
| :--- | :--- | :--- | :--- |
| The switch is at normal. | `829NWK (829RWK)` | `N (R)` | `N (R)` |
| The dispatcher moves the lever. | `829NWK (829RWK)` | `(N) R` | `*N* (R)` |
| The dispatcher presses CODE. | `829NWK (829RWK)` | `(N) R` | `*N* (R)` |
| The points start to move. | `(829NWK) (829RWK)` | `(N) R` | `(N) (R)` |
| The points move. | `(829NWK) (829RWK)` | `(N) R` | `(N) (R)` |
| The points finish the move. | `(829NWK) 829RWK` | `(N) R` | `(N) R` |

## 5. `Object:SIGNAL_CONTROL`
*A signal lever, with its three lamps.*

### ROLE

`signal_control`: the control with which a person asks for a signal in one direction or
for stop, and its lamps. It is an appliance, backed by four devices:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| Rotary SP3T, behind the lever | `left_lever` | Input | The throw that is closed while the lever stands at left. |
| | `stop_lever` | Input | The throw that is closed while the lever stands at stop. |
| | `right_lever` | Input | The throw that is closed while the lever stands at right. |
| Lamp | `left_lamp` | Output | The left lamp. |
| Lamp | `stop_lamp` | Output | The stop lamp. |
| Lamp | `right_lamp` | Output | The right lamp. |

It is the same as a switch control, with an SP3T and one more lamp.

**Left and right are the only directions the data model has.** The lever stands at left, at
stop or at right, and a signal is asked `LEFT`, `RIGHT` or `STOP`. Which way a train
then moves on the railroad, west or north or any other, is stated nowhere. A railroad
chooses the directions of each timetable, and one layout can hold subdivisions that chose
differently, so no property of the layout can say it. The designer names the masts,
and each mast is of one side of its signal: that tie is all the data model reads. A
direction letter in a mast's name, and in the spelling of a control or an indication
that follows from it (`830WGS`), is a label
([plocher/Codeline#12](https://github.com/plocher/Codeline/issues/12)). A design tool
can use a line's timetable directions to suggest names.

### COMPOSED CLUSTERS

- [`Cluster:SIGNAL_CONTROL`](#clustersignal_control) *(required)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

### BEHAVIOR

The features of [`Object:SWITCH_CONTROL`](#4-objectswitch_control) hold, with three
inputs and three lamps.

### EXAMPLE: Signal lever 830 at the office that works CP Corporal

At Corporal a westward train moves to the left.

| Instance | Term | Spelled |
| :--- | :--- | :--- |
| `left_lever` | Control: signal `830`, for a westward train. | `830WGS` |
| `right_lever` | Control: signal `830`, for an eastward train. | `830EGS` |
| `stop_lever` | Control: signal `830`, stop. | `830HS` |
| `left_lamp` | Indication: signal `830`, westward. | `830WGK` |
| `right_lamp` | Indication: signal `830`, eastward. | `830EGK` |
| `stop_lamp` | No indication of its own. The office's logic lights it while neither `830WGK` nor `830EGK` is asserted. | |

`HS` is the control term that becomes the signal's `stop()`
([Code Line Interface](codeline/README.CodeLine.md#what-each-object-puts-on-the-code-line)).

The left and right lamps blink as those of a switch control do: while the lever does not
stand at the direction that is indicated. The stop lamp blinks while the lever does not
stand at stop, and while time is running (`830TEK`). The equations are in
[`Object:OFFICE`](#13-objectoffice).

A fleet toggle beside the lever states the control `FLEET` for the same signal, and a
lamp beside it shows the indication `FLEET`, which the field unit gives only while the
signal is fleeted ([`Object:SIGNAL`](#11-objectsignal)). The toggle and its lamp are a
device of their own, and are not written as an entry yet.

## 6. `Object:LOCK_CONTROL`
*A lock lever or lock plate, with its two lamps.*

### ROLE

`lock_control`: the control with which a person releases the lock of one switch, and
its lamps. It is an appliance, backed by three devices:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| SPST, behind the lever | `release_lever` | Input | Closed while the lever stands at release. |
| Lamp | `released_lamp` | Output | The released lamp. |
| Lamp | `request_lamp` | Output | The request lamp. |

It stands on an office's panel or, as a lock plate, on a fascia. The plate on the fascia is
the crew's lock lever, and it is optional ([Codeline](Codeline.md#7-one-object-seen-from-the-office-the-code-line-and-the-field-unit) 7).

### COMPOSED CLUSTERS

- [`Cluster:LOCK_CONTROL`](#clusterlock_control) *(required)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

### BEHAVIOR

```gherkin
Feature: A lock control

  Background:
    Given a lock control created with:
      | attribute | value |

  Scenario: The input states whether the lever stands at release
    When the lever is moved to release
    Then lock_control.release_lever is ON
    When the lever is moved back
    Then lock_control.release_lever is OFF

  Scenario: A lamp is lit by a command and by nothing else
    When the lever is moved to release
    Then lock_control.released_lamp is OFF
    When lock_control.released_lamp.on()
    Then lock_control.released_lamp is ON
    And lock_control.request_lamp is OFF
```

The features enter the gate when the object is built.

### EXAMPLE: Lock lever 827 at the office that works CP Corporal

Lever 827 releases the lock of switch 827 and its derail.

| Instance | Term | Spelled |
| :--- | :--- | :--- |
| `release_lever` | Control: lock `827`, `RELEASE` | `827WLS` |
| `released_lamp` | Indication: lock `827`, `RELEASED` | `827WLK` |
| `request_lamp` | Indication: lock `827`, `REQUEST`. A crew asks for the release. | `827WLQK` |

When CODE is pressed, the office's logic reads `release_lever` and states the control.
When an indication packet is received, it sets the two lamps from `827WLK` and `827WLQK`.
`WLQK` is the crew's request for the release, as the code line names it
([Code Line Interface](codeline/README.CodeLine.md#what-each-object-puts-on-the-code-line)).
The released lamp blinks while `827WLK` is asserted and the lever does not stand at
release, as every lamp that answers a lever does ([`Object:OFFICE`](#13-objectoffice)).

**A lock plate on a fascia** has other words. A crew's lever goes between locked and
unlock requested, and its lamps say locked and unlocked. The field unit's logic reads
the lever and sets the lamps. `L` is a lit lamp, `(L)` a dark one and `*U*` a blinking
one:

| Step | Lever | Lamps: locked, unlocked |
| :--- | :--- | :--- |
| The switch is locked. | Locked | `L (U)` |
| The crew moves the lever, with its switch lever at normal. The field unit indicates `REQUEST`. | Unlock requested | `L *U*` |
| The crew moves the lever, with its switch lever at reverse. No request is indicated. | Unlock requested | `L (U)` |
| The dispatcher's release is in effect, and the crew's lock opens. | Unlock requested | `(L) U` |

From the last step the crew's switch plate works the switch. Until then it does
nothing. The owner's words for the two lamps are LOCKED and REQUESTED. This plate is not written as an entry of its own yet.

## 7. `Object:MAINTAINER_CALL`
*The maintainer call lever, with its lamp.*

### ROLE

`maintainer_call`: the control with which a person calls the maintainer to a station,
and the lamp that shows the call. It is an appliance, backed by two devices:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| SPST, behind the lever | `call_lever` | Input | Closed while the call is asked for. |
| Lamp | `call_lamp` | Output | The call lamp. |

**Where the lamp stands.** The lamp is at a house, where the maintainer answers by telephone. The
call refers to that house and has no location of its own ([`Object:HOUSE`](#22-objecthouse)). An
interlocking with a house at each end can have a call at each.

### COMPOSED CLUSTERS

- [`Cluster:MAINTAINER_CALL`](#clustermaintainer_call) *(required)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

### BEHAVIOR

The features of [`Object:LOCK_CONTROL`](#6-objectlock_control) hold, with the one input
`call_lever` and the one lamp `call_lamp`.

### EXAMPLE: The maintainer call for CP Corporal

| Instance | Term | Spelled |
| :--- | :--- | :--- |
| `call_lever` | Control: maintainer call, `CALL` | `1MCS` |
| `call_lamp` | Indication: maintainer call, `CALL` | `1MCK` |

The office's logic lights `call_lamp` while `1MCK` is asserted: the call is lit at the
field unit. The lamp blinks while the lever does not ask for the call.

## 8. `Object:CODE`
*The CODE button of a station.*

### ROLE

`code`: the button that a person presses to send what the levers of one station say.
It is an appliance, backed by one device:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| SPST momentary pushbutton | `button` | Input | Closed while the button is pressed. |

It has no lamp.

### COMPOSED CLUSTERS

- [`Cluster:CODE`](#clustercode) *(required)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

### BEHAVIOR

```gherkin
Feature: A CODE button

  Background:
    Given a CODE button created with:
      | attribute | value |

  Scenario: It is on while it is pressed
    When the button is pressed
    Then code.button is ON
    When the button is let go
    Then code.button is OFF
```

The features enter the gate when the object is built.

### EXAMPLE: The CODE button for CP Corporal

The CODE button has no term on the code line. A press sends the
control packet of the station ([Code Line Interface](codeline/README.CodeLine.md#3-what-a-code-line-carries) 3).

## 9. `Object:INTERLOCKING`
*The safety logic for the switches, signals and track circuits of one or more related control points.*

### ROLE

`interlocking`: one or more related control points, and the safety logic that works
them. A field unit holds it, whole ([Data Model](DataModel.md) 3.5).

An interlocking and a control point are the same kind of thing: a point on the
railroad that is controlled with signal authority. A US&S CTC machine knows only
stations: a station is one column of the machine, and every column has its CODE
button. A later office manages many columns with one CODE button, and on a screen
the columns need not exist at all. An interlocking is the word for all the stations
that are managed as a unit. Signals control the movement of trains, so each signal of an
interlocking is one control point, with the switches that it governs, and no switch or track
circuit has to name one ([plocher/Codeline#15](https://github.com/plocher/Codeline/issues/15)).

**The limits of an interlocking follow from its home signals.** Start at each of its controlled masts and follow the
track in the mast's direction, by every path that a train could take through a switch. Stop at a joint where another
controlled or absolute mast stands, whichever way it faces, or where the track ends. The track that was covered is the
interlocking. It can be in several pieces that do not touch, as at Watsonville, where switch 837 and the two ladders are
apart. At Corporal it covers switches 827 and 829 and derail `827D`.

**Every track into an interlocking has a home signal**, which a train meets before the first switch. Trains can run in
both directions on any track, and that includes double track ([Data Model](DataModel.md) 3.3). At Corporal, `828EA` and
`830EAB` stand on the two main tracks from Christopher, and one of them faces trains that come against the current.

**An interlocking is worked by a dispatcher or by a tower operator**, and it states
which in `interlocking.operator`:

| `interlocking.operator` | Who works it | Where its levers and lamps are |
| :--- | :--- | :--- |
| `DISPATCHER` | A dispatcher, from a distance. | In the office that its station is assigned to, joined by a code line ([Data Model](DataModel.md) 3.3). |
| `TOWER` | An operator at the place. | In a tower: at the interlocking, on its field unit, with no code line and no office ([`Object:OFFICE`](#13-objectoffice)). |

Where it states neither, it is `DISPATCHER` under CTC and `TOWER` under any other
method of operation. A subdivision of an era before CTC has no CTC, so its interlockings
are towers. The safety logic is the same for both, and so is everything in it that
says "dispatcher": at a tower, the tower operator is the one who asks.

The safety logic stands between everything that asks and the objects that act. It is
the only caller of the commands of a switch and of a signal. It has no operating
commands of its own, and it sends no refusal: a demand that is not allowed changes nothing, and the
indication is the only answer.

It has two parts, and a demand passes them in this order:

| Part | Question | Source |
| :--- | :--- | :--- |
| The arbiter | Who may ask now: the dispatcher or a crew? | Codeline's own rule, below. |
| The vital lockings | Is the change safe now, whoever asks? | The AREMA relay logic, below. |

**"Lock" has three meanings, and they are three different things.**

- **The point lock** holds the points physically in place under a train. On the
  prototype it is part of what "proven" means. A layout has none, and the report of
  the points is taken as the proof ([`Object:SWITCH`](#2-objectswitch)).
- **The lock of a switch** is the dispatcher's authorization. A locked switch is the
  dispatcher's, and an unlocked one is given to a crew. It is `switch.locked`, and it
  is the arbiter's only concern.
- **Detector, route, approach and time locking** are vital. They keep the points from
  moving under a train or in front of one. They do not know who asks: they protect
  the railroad from a crew's careless use of a fascia as much as from a dispatcher.

**The arbiter** decides which demand counts by the table of
[Codeline](Codeline.md#7-one-object-seen-from-the-office-the-code-line-and-the-field-unit) 7. The
switch does not know who asks. Two things stand beside that table here:

- In the equations the crew's lock lever is read through the crew's lock, `WL`: on a switch that is not
  locked, the crew's switch lever counts while `WL` is asserted. *Not written: the equation by which it counts
  until the dispatcher takes the switch back ([plocher/Codeline#60](https://github.com/plocher/Codeline/issues/60); "Authority over a switch", below).*
- Where a `LOCKED` switch is locked and nobody's demand counts, the interlocking asks for `NORMAL`: a
  locked switch is held at normal (my statement of what "the lock goes on only with the points at
  normal" implies). A restart is the exception ([Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4,
  "Points That Are Not at the Demand Are a Fault"). *Not written: the equation that makes it
  ([plocher/Codeline#60](https://github.com/plocher/Codeline/issues/60), point 5).*

**The demand of a switch after a restart, before its first control,** is in
[Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4 ("Points That Are Not at
the Demand Are a Fault"). *Not written: the equation that gives it. In the equations of
this catalog, and in `src/codeline/model/`, the switch has no demand at start, and is proven at
neither end ([plocher/Codeline#60](https://github.com/plocher/Codeline/issues/60)).*

**The vital lockings** follow the AREMA relay logic, as [Codeline](Codeline.md) 4 and
[Background](Background.md) 4 state it. Where this entry and those circuits differ,
the circuits are right. The requirements, by what they protect; the Relay column
names the term that carries each:

| | Requirement | Relay |
| :--- | :--- | :--- |
| | **The points of a switch** | |
| 1 | A demand moves the points only while the points are free: the OS section is vacant, and no route, approach or time locking holds the switch. | `LR` |
| 2 | Where the points are is known only from what the turnout reports. While the points move, are out of correspondence, or, on the prototype, are not held by the point lock, neither end is indicated, and a signal over the switch goes to stop. | `NWC`, `RWC` |
| 3 | No signal over a switch clears until every switch of the route is proven. | |
| | **A signal** | |
| 4 | A signal mast shows better than stop only while every term of its route's equation holds: each signal of the route at the position the route needs, each switch proven, each lock locked, each track circuit vacant, each opposing signal mast proven at stop with no time running, and H from what is in front ([`Object:ROUTE`](#12-objectroute)). | `H`, `LGP`/`RGP`, `LAS`/`RAS` |
| 5 | The home relay gives the basic proceed. The distant relay raises it when the next signal is at proceed, and feeds the signal in rear. | `H`, `D` |
| | A signal does not go from one direction to the other in one step. It is first brought to stop, and the release runs ([`Object:SIGNAL`](#11-objectsignal)). | |
| 6 | A signal is indicated as cleared only when its mast is confirmed to display proceed. | |
| | **The release of a route** | |
| 7 | When a signal drops, for any reason, the locks hold until the mast is proven at stop by a report that follows the command. | `LGP`, `RGP` |
| 8 | Then, with the approach proven vacant, the locks release at once. With the approach occupied or not known, a time runs first, and it is indicated while it runs. | `LAS`/`RAS`, `TE` |
| 9 | A mast that never proves stop holds the locks without limit. | |
| 10 | A route with a train on it holds its locks, and releases them section by section behind the train. | |
| | **The dispatcher's unlock of a switch** | |
| 11 | The unlock is refused while a route over the switch is not idle or a signal over it is not proven at stop. An unlock stands until the dispatcher takes it back with a control; a crew that locks the switch again in the field does not end it, and the dispatcher cannot take it back while the crew's lock is open. | |
| | **Track circuits and memory** | |
| 12 | A track circuit reads occupied when a train shunts it, and when nothing is known. | `TR` |
| 13 | In an automatic block, a signal that a train has passed remembers it while the train is in its block. The signal in rear may then show approach behind the train, and the opposing signals stay at stop. This is the direction of traffic of automatic block signaling ([`Object:SIGNAL`](#11-objectsignal)). | `SR` |
| | **Start** | |
| 14 | At start, every signal is taken to have just dropped, and time locking applies wherever an approach is occupied or not known. | |

**"Direction" is two things, and they are kept apart.** The direction that is
*authorized* is the absolute signal that the dispatcher cleared: its request and its
approach stick (`LHS` and `LAS`, or `RHS` and `RAS`). It has no term of its own, and
nothing of it outlasts the signal and its release. The direction that a train is
*seen* to run is requirement 13: the directional stick `SR` of an automatic block
signal, which the train picks up as it passes. An interlocking has no `SR`: within it
the track circuits say where the train is.

**A signal proven at stop** is a signal that is known to display stop: a sensor reports
that the semaphore blade is at stop, or that the stop lamp is lit and its filament
draws current. It says nothing about a train.

**A layout differs from the prototype in the sensors it has**, and the requirements
stand as written. An appliance supplies what its hardware cannot sense
([Data Model](DataModel.md) 3.6):

- **Requirements 7 and 9.** A signal mast on a layout usually has no sensor for its
  blade or its lamp. Its appliance then reports what it was commanded, and the safety
  logic takes that as the proof of stop. A turnout is the same: it can have a contact
  for each end, one contact, or none, and its appliance supplies the part of the
  report that the hardware lacks. The safety logic still believes only a report.
- **Requirement 12.** On the prototype a track relay also drops when the power of its
  track circuit fails, and more generally when the detection cannot be trusted. For a
  layout to tell the safety logic of that, something would have to sense the state of
  the power supply or of the detector. A layout usually has no such sensor, so the
  requirement does not name these cases. What a layout does know is that one appliance
  cannot be reached, and the track circuit then reads occupied. The loss of a whole
  node, with every appliance on it, is a different matter
  ([Data Model](DataModel.md) 3.6).

A layout can also state a departure from this logic ([Data Model](DataModel.md) 3.5).
One is defined: an interlocking released to the crews, below.

**A control from the dispatcher is a request.** The safety logic decides whether it is
acted on, in three steps, and judges each control of a packet on its own
([Code Line Interface](codeline/README.CodeLine.md#53-what-the-field-does-with-a-packet) 5.3):

| Step | What is checked | When it fails |
| :--- | :--- | :--- |
| 1. The packet | It is for this station, it is well formed, and it is intact. | The whole packet is discarded. No control in it is acted on. |
| 2. Across objects | What the control needs of other objects: the route locking, approach locking and time locking on a switch, the routes over a lock, the release of a signal that was cleared, the track circuit that covers a switch. | That control is not acted on. A control that depends on it does not happen either: a signal does not clear over a switch that was not allowed to move. A gang is one switch here: if any member may not move, none does. |
| 3. The object itself | The object's own rule, which looks only inward: this switch has a motor, this lever states one position. | That control is not acted on. |

Step 2 comes before step 3 because it rules out the most, and it leaves each object a
simple check of its own.

Three rules stand beside the steps:

- **A control toward stop is always acted on.** Stop and cancel are never held back.
  What follows them, the release of the locks, is governed by time.
- **Where two controls of one packet conflict, the one toward the safer state wins.**
  The safer state of a signal is stop, of a switch normal, and of a switch lock
  locked. The other control is not acted on. A control toward normal or toward locked
  is still held by its own rules: points do not move under a train, and a switch is
  locked at normal.
- **Indications are sent in response to a control, and when the state of any of the
  interlocking's indications changes.** They show what is true and never what was
  asked. A control that was not acted on is seen at the office as a lever that
  disagrees with its lamps.
- **Nothing that was not acted on is kept**, with the one exception below. The
  dispatcher presses CODE again.

**A signal asked for the other direction while it is cleared** is the exception
(owner, 2026-12-14; at this point it seems correct). The control is acted on, and it
does two things in order: the signal goes to `STOP` at once, and the other direction
is kept as the signal's request while the signal is released.

| What | Where it is |
| :--- | :--- |
| The request that is kept | The signal's own request (`LHS` or `RHS`). `left()` drops `RHS` and asserts `LHS`, so the masts to the right go to stop ([`Object:SIGNAL`](#11-objectsignal)). |
| What holds it back | The interlocking withholds its consent while the stick of the other direction is down: the masts are not yet proven at stop, or the time runs. |
| How long it is kept | Only while that release runs. The interlocking does not call `stop()` for a request without consent during it. When the stick is back, the request is judged as any other: it gets its consent, or it is dropped. |
| What ends it early | A train that takes the signal ends the request, as it ends any request. So no signal clears behind a train without a new action of the dispatcher: there is no route stacking. |

The interlocking keeps nothing for this. A signal that stayed cleared for a direction
its lever no longer asks for would go against "a control toward stop is always acted
on", so nothing is provisioned here, and a signal never goes from one direction to the
other in one step.

### COMPOSED CLUSTERS

- [`Cluster:INTERLOCKING`](#clusterinterlocking) *(required)*

The cluster holds what is provisioned for the logic as a whole. The interlocking has
no terms: every term is held by the object it belongs to, and the interlocking reads
them and writes the inputs (section 1, "Dependency runs one way").

### BEHAVIOR

The points of a switch are **free** when the track circuit that covers the switch is
not occupied and no route, approach or time locking holds the switch. The interlocking
then has the switch enabled (`LR`), and otherwise disabled (step 2 of the equations below). A switch does not
say whether a train is on it: its OS section does
([`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)).

**On dark track the safety logic degrades gracefully.** Dark track has no signals and
no detection. Where no track circuit covers a switch, nothing can say occupied or not
occupied, and where a turnout reports nothing, nothing proves the points. Every part of
the logic that depends on a track circuit or on the report of a turnout must then give
way in a stated manner, and must not refuse everything. How each requirement degrades
is not stated yet, with one exception: a switch that cannot be proven is of no concern
on dark track, and in signaled track it is a finding of the design
([`Object:SWITCH`](#2-objectswitch)).

**H and D are what one place tells the next.** Nothing else passes between two places
along the track. A signal never reads a neighbour's track circuit, switch or lock: it
reads H and D, and whoever gives them has already taken those facts into account. This
holds between two automatic block signals, between an automatic block signal and an
interlocking, and between two interlockings, also where they are one block apart, and
whether one field unit holds both or not. Between two field units they go over MQTT or
over wires ("What carries a report, and what carries H and D", below).

| H and D say | H | D |
| :--- | :--- | :--- |
| Do not enter: the track in front is not known to be safe | Not given | |
| Enter, and expect the next signal at stop | Given | Not given |
| Enter, and the next signal shows approach or better | Given | Given |

Each giver owns what goes into its H:

| The giver, in front | It gives H while | It gives D while |
| :--- | :--- | :--- |
| An automatic block signal | Its own block is vacant. Each hand-thrown switch in the block is proven at `NORMAL`, locked, with no release requested. And it gets H from in front. Or a train has passed it and is in its block: its directional stick `SR` ([`Object:SIGNAL`](#11-objectsignal)). | Its mast shows approach or better. |
| An interlocking, for the track that leads to it | The track between that it detects is vacant, and it has no traffic outbound onto that track: none of its signals is asked for, or not yet released from, a movement onto that track toward the receiver, and its OS section toward that track is vacant. | Its mast that faces the arriving train shows approach or better. |

So everything that takes H away is the giver's own: a train in the block, a crew's
request to unlock a switch, a movement that the giver has cleared the other way. The
receiver needs to know none of it.

As equations. The interlocking that reads the giver's track circuits computes them,
for the place in rear:

```
(* An automatic block signal S gives, to the place in rear of it: *)
H given := S.H OR S.SR;      (* its route allows better than stop, or a train passed it
                                and is in its block *)
D given := S.H;              (* its mast shows approach or better *)

(* An interlocking gives, for a track K that leads to it, to the place at the far end: *)
traffic outbound onto K :=
           any of its signals S with a route onto K:
               NOT the stick of S for that direction             (* cleared, or not yet released *)
            OR (S is asked for that direction AND such a route is lined)
        OR NOT TR of the OS section of such a route;             (* its train has not left yet *)
H given := each track circuit of K that it reads:  TR
       AND NOT traffic outbound onto K;
D given := H of the route that is lined from its mast that faces the arriving train;
```

`S.H` of an automatic block signal already holds its own block, its switches and the H
from in front, because the consent to its one route needs them
([`Object:SIGNAL`](#11-objectsignal)). These equations are a reading of the table and
of the AAR line circuits (8027A, 8066A).

**Traffic outbound is a traffic stick without a name, and it has no memory** (the
planning session's reading of the owner's answer of 2026-12-14, and its proposal; at
this point it seems correct). For each track that leads away from an interlocking it
is one computed term: one of its signals is asked onto the track, or is cleared or
not yet released, or the OS section toward the track is occupied.

- **The OS section is in it because the stick is released at once.** A train that
  takes a signal ends the request and releases the stick while it is still on the OS
  section and not yet on the track beyond. Without the OS section the interlocking
  would give H toward itself again in that time, and the far end could clear a signal
  toward the train. This holds for a single block as for an automatic block.
- **A fleeted signal holds it by its standing request.** That is how fleeting keeps a
  direction.
- **Its name is a description.** The AAR names of the traffic relays (`FS`, `FR`;
  8059A, 8066A) are not used for it until they are checked against the drawings.
- **A train that has arrived withholds H toward the track it came from**
  (owner, 2026-12-14; at this point it seems correct). The term cannot tell which way a train on
  the OS section runs. A train that arrives from K and stands on the OS section also
  withholds H toward K, so the last automatic block signal in rear of it stays at
  stop until the OS section is vacant, with its own block vacant. That is safe, and
  stricter than a following move needs, and it is accepted.
- **Not built, and not designed:** a direction that is kept while the track is vacant
  and that a traffic lever sets
  ([plocher/Codeline#48](https://github.com/plocher/Codeline/issues/48)). The owner
  names two levers: "1) the signal lever allowing traffic into the APB/ABS route 2) a
  traffic direction lever on a machine". The catalog is the first, with fleeting on
  the signal.

**A single block is held by the signals at both of its ends.** The owner (2026-12-14):
"A single block between interlockings is not an ABS section, as it has no intermediate
block signals. the railroad treats the entire stretch between the two interlocking
limits as one single block governed by the governing signals at each end". The
planning session's reading of it, and at this point it seems correct that:

- **The single block K is a term of H of every signal, at either end, that has a route
  onto K.** No signal clears onto K while K is occupied.
- **It does not matter which interlocking reads K's track circuit.** The interlocking
  that reads it takes its `TR` into the H of its own routes onto K directly. The other
  end takes it through "H given", as above. So the tail of a route onto a single
  block is two terms ([`Object:ROUTE`](#12-objectroute)):

  ```
  H from what is in front of r :=
          each track circuit of K that its own interlocking reads:  TR
      AND H given by the interlocking at the far end of K;
  ```

- **A single block has no directional stick and no following move.** A second train
  enters only when K is vacant again.
- **Nothing else changes.** Traffic outbound is as written.

**The opposing signals tumble down by this chain, and no equation is added for it.**
An interlocking that clears a signal onto single track takes H from the far end at
once. Each opposing automatic block signal then loses the H from in front of it, goes
to stop, and gives no H to the next, through to the opposing absolute signal at the
far end, which cannot clear. The signals of the train's own direction are not touched,
because their H comes from the other end. When the train has passed a signal and is
in its block, that signal's `SR` gives H to the rear, so a following train is let in
behind it on approach.

**H passes one signal in each tick.** The interlocking reads the `H` and `SR` of the
signal in front as that signal computed them one tick before. So a chain tumbles down
in as many ticks as it has signals, and where the signals are in different field
units, in as many delays of the transport. For that long the far end still has its H
("The report delay" and "Time and order", below).

**Within one field unit, "H given" is an equation of this tick.** A field unit reads
the terms of every object it holds once, at the start of the tick, and each of its
interlockings evaluates "H given" and "traffic outbound" from that one reading.
Nothing stores them from one tick to the next. So two interlockings of one field unit
that adjoin the same track see each other's request in the same tick.

**The end of signaled track is not a special case.** A place gives H and D toward
dark track or a yard as it does anywhere, and nothing is there to take them.

**A mast that governs movement onto undetected track has no one in front to give it
H.** That track is main line worked under an authority, an industry track or a yard
([Data Model](DataModel.md) 3.4): no track circuit proves it vacant, and no place
stands in front. So the tail of the mast's route is absent, and H is given by rule:

| | Onto signaled track | Onto undetected track |
| :--- | :--- | :--- |
| H | From the giver in front. | Given. Nothing is there to check. |
| D | From the giver in front. | Not given. |
| The mast clears on | Its own interlocking's terms, and the tail. | Its own interlocking's terms alone: the lever, each switch proven, each lock locked, each track circuit of the route vacant. |
| The mast shows | What H and D allow. | No better than the rulebook gives for leaving signaled track. |

Such a signal says that the interlocking is lined and clear, and nothing about the
track beyond it. The authority to occupy that track is the dispatcher's (a track
warrant, a DTC block) or the yard's, and is not in the data model.

**A gang is treated as one switch, in everything.** What a gang is, with its leader and its
followers, is in [Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4 ("A Gang Is One Switch to Everyone but the
Field Unit"). One switch of a gang is the leader only because its ID stands for the whole gang, on a lever and
on the code line, and `switch.authorization` is the
leader's for every member. The leader has no other standing. Wherever this logic speaks of a switch, a
gang is every one of its members together:

| For one switch | For a gang |
| :--- | :--- |
| The points are free. | The points of every member are free. If one is not, no member moves. |
| A demand becomes a command. | It becomes a command to every member. |
| It is proven at an end. | Every member is proven at that end ([Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4). |
| It is a term of a route. | The gang is the term, for a route over any member. |
| Its switch lock is released. | The release is for the gang. |

**The vital logic, as equations.** The interlocking is the wiring between the objects.
Each object holds its own terms and its own equations
([`Object:SWITCH`](#2-objectswitch), [`Object:SIGNAL`](#11-objectsignal),
[`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)). The interlocking reads those
terms, and its equations say when it asserts and when it drops each input term, by
calling the object's commands. The AREMA circuits settle what the equations must say
([notes](AREMA/aar-relay-logic.md)).

In each tick the interlocking reads the objects, writes their inputs in this order,
and the objects then run their own equations:

```
(* 1. Each signal S: the track just beyond it and just in rear of it. *)
S.osVacant()             while  no route is lined from S,
                                OR TR of the first track circuit of each route lined from S;
S.approachVacantLeft()   while  the approach of the mast to the left that is lined is known vacant;
S.aheadProceedLeft()     while  D from what is in front of the route lined to the left;
                         (* otherwise osOccupied(), approachOccupiedLeft(), aheadStopLeft();
                            and the same for Right *)

(* 2. Each switch W. It comes before the routes: a route is consented to only
      with its switches already held. *)
W.enable()  while
        each signal S with a route over W:   S.LAS AND S.RAS
    AND each automatic block signal that governs the block W is in:  its stick
    AND the track circuit that covers W:     TR
    AND each track circuit in rear of W, on a route that is lined over W:  TR;
                         (* otherwise disable() *)

(* 3. Each route r of each mast m of each signal S. *)
S.allow() of r  while
        each switch W of r:           asked for the end that r needs      (* r is lined *)
    AND each switch W of r:           W.NWC or W.RWC, as r needs
    AND each switch W of r:           NOT W.WLK, and no release of its lock requested,
                                      or W is LOCKED and r meets it at its reverse end
    AND each track circuit T of r:    T.TR
    AND each other signal S' of r:    S'.LHS or S'.RHS, as r needs
    AND each signal S' of r:          the stick of its other direction, and NOT S'.timing
    AND H from what is in front of r
    AND (the stick of S for the direction of m          (* not cleared yet: the first stage *)
         OR each switch W of r: NOT W.LR);              (* cleared: step 2 has its switches held *)
                         (* otherwise deny() of r *)

(* 4. Each track circuit T that covers a hand-thrown switch W which no route of a
      signal chooses. *)
T.shunt()   while  W.WLK OR a release of its lock is requested OR NOT W.NWC;
                         (* otherwise unshunt() *)
```

**The switches come before the routes.** The consent to a route that is cleared needs
its switches disabled, so the step that disables them is evaluated first. In the tick
after a stick has dropped, step 2 disables the switches and step 3 then consents, and
the mast clears in that tick. The steps were first written in the other order, with
which no signal clears; the analysis of time and order found it ("Time and order",
below).

**Direction in the terms that tie a signal to the track: what the AAR circuits do,
and three proposals.** The proposals are mine, and no equation is changed by them:
the owner rules. They come from running CP Corporal, where one route has two signals
(the route of `830WAB` needs 830 and 828 at `LEFT`) and signal 828 has an eastward
mast `828EA` and no westward mast on the main track.

What the circuits do ([notes](AREMA/aar-relay-logic.md); "READ" there means read off
the drawing):

| The question | What was read | Source |
| :--- | :--- | :--- |
| What tells a signal that a train took it | Each direction's stick has its own track contacts, chosen by the switches: `4RASR` picks through `3TPR` back and `4RTR` back; `6RASR` through `1TR` back (by-passed by `5NWCR`) and `3TR` back; `2RASR` through `1TR` back. "Two track restoring of ASR is provided for all train movements, except straight through movements against the normal direction of traffic". | 8058 revised p240; 8055 revised p216 and addendum p214; 8055A p211 |
| What ends the request | The interlocking track circuit "between home signals", or a stop code. With one track circuit between the home signals only one direction can be asked, so no direction is needed there. Which track circuit ends which request on 8055, with two, was not read. | 8055 addendum p213 |
| Which signals lock a switch | The stick of each direction of every signal that governs over it. A signal that cannot reach the switch as the switches lie is by-passed: `1-7LR` has `6RASR` and `6LASR` only unless `3NWCR` and `5NWCR`. | 8055 revised p216 |
| Which track circuits lock a switch | The detector track of its own group, and that of the other group outright (`3-5LR` has `1TPR` and `3TPR`) or unless the switches between lie away from it (`1-7LR`). No direction of travel is in it. | 8055 revised p216 |
| Release behind a train, section by section | Only in the older issue, by two route locking sticks for each track section, one for each direction: `3ELSR := 6RASR AND (3TR OR 3ELSR)`. They are memory that the signal's stick sets. | 8055A p211 |

Not read: the sheets of 8071 (route type interlocking, with a "switch locking stick"),
and how the request relay of 8055 chooses its track circuit.

| | The equation now | At CP Corporal | Proposal |
| :--- | :--- | :--- | :--- |
| `TP` has no direction | One `TP` for the signal, from the first track circuit of any route lined from it. | A westward train on `827T1` reads as a train that took 828, through the lined route of `828EA`, and ends the `LEFT` of 828. "Signal 828 can be left at `LEFT`" fails, and a fleeted 830 does not clear again until 828 is asked again. | `LTP` and `RTP`, as `LAR` and `RAR` are: each from the first track circuit of the route lined from a mast of that direction, and vacant where none is. The stick, the request and `TE` of a direction read their own. That is what each `ASR` does. |
| A signal locks every switch that any of its routes crosses | `each signal S with a route over W: S.LAS AND S.RAS`. | 830 cleared to the right over 829 reverse holds 827, which that route does not cross. Safe, and coarse. | The by-pass of 8055: `S.LAS AND S.RAS`, or no route of S over W is lined. The switches that decide "lined" are held by the same sticks, so the by-pass cannot change under a cleared signal. |
| A lined route has no direction | `each track circuit in rear of W, on a route that is lined over W`, and "in rear" includes the section that holds W (my statement, as it is built). | The lined route of `828EA` keeps 829 held behind a westward train until `827T1` is vacant. The feature "The locks release behind the train, section by section" holds only where one route is lined over the switch. | None to the equation: this is what the revised 8055 does. The proposal is to say so, and to correct the feature to "829 is free when `829T1` and `827T1` are vacant". Release section by section needs the two route locking sticks of 8055A, which are memory, and is not proposed. |

A route is **lined** when each of its switches is asked for the end the route needs.
At most one route of a mast is lined, since a switch is asked for one end. A route
whose switches lie against it fails at its first term, and most routes fail there.
The list of switches of each route, with the end it needs of each, is the `Route`
type ([`Object:ROUTE`](#12-objectroute)). It is computed from the track and given to
the interlocking when it is made. `S.LAS` is the
stick of `S` for movement to the left, and "the stick" of a direction is `LAS` or
`RAS`.

Then the interlocking calls the commands that carry a demand:

| When | The interlocking calls |
| :--- | :--- |
| A control for a direction is acted on | `left()` or `right()` of the signal. |
| A control for stop is acted on | `stop()` of the signal. |
| A request does not get its consent once the switches that were asked for with it have finished moving, and the stick of the signal's other direction is up | `stop()` of the signal. An unfulfilled demand is not kept ([Code Line Interface](codeline/README.CodeLine.md) 5.1, rule 1). While the other direction is still being released, the request waits ("A signal asked for the other direction", above). Three cases are not judged, and they are my statement of what other text implies: a fleeted signal, which waits for its consent behind each train; a signal that a lined route of another signal needs at that position (828 at `LEFT` for the route of `830WAB`); and any request in the tick that carried its packet, because the controls of one packet are acted on together. |
| The control for fleeting is acted on | `fleet()` or `stick()` of the signal. |
| The demand that counts asks for an end | `normal()` or `reverse()` of the switch. The switch does nothing while it is disabled. |
| The dispatcher's release is asked for, and the switch is at `NORMAL` | `unlock()` of the switch. The switch does nothing while it is disabled. |
| The crew's lock lever stands at unlock, and the crew's switch lever stands at normal | `open()` of the switch. The switch does nothing unless it is released. |
| The crew's lock lever stands at locked, and the switch is proven at `NORMAL` | `close()` of the switch. |
| The dispatcher's lock is asked for | `lock()` of the switch, whatever the switch does. The release ends at once, and the lock is in place when the crew's lock is. |
| A release is asked for, and the switch is not at `NORMAL` | Nothing. `switch.locked` does not change. |

**Authority over a switch is handed over with the switch at normal**
([Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4, "Authority Is Handed Over at Normal"). A release is asked for by the dispatcher's
control, and the lock is asked for by the dispatcher's control. The
crew's lock plate requests, and grants nothing.

**A switch lock is the dispatcher's, always** (owner, 2026-12-14; at this point it
seems correct). A lock that no dispatcher can release is not a dispatcher's lock:

| The case | What it is |
| :--- | :--- |
| An office has a lever for the lock. | The lock. The dispatcher releases it and takes the release back. |
| No office has a lever for it, and none ever will: a switch on an industry track, a `LOCKED` or `DUAL` switch at a place that no office works. | A mistake in the design. A validation check reports it; no behavior is defined for it. Such a switch is `CREW`. |
| The office is lost, and the interlocking is released to the crews. | Every lock of the interlocking is released, and it cannot be put back until the office returns (below). |

**The lock is a thing that goes on only with the points at normal** (owner,
2026-12-14; at this point it seems correct). That is the physical protocol a layout
simulates. Where the crew has a lock lever, it gives two locks and four steps. *Not written: the
equations of a switch whose crew has none. `open()` and `close()` read that lever, so without it `WL`
is never asserted, and the crew's switch lever never counts.* What is ruled for such a switch: the
crew's switch lever counts from the dispatcher's release until his lock takes effect
([Codeline](Codeline.md#7-one-object-seen-from-the-office-the-code-line-and-the-field-unit) 7 and 4).

| Step | Who | What it needs | Term |
| :--- | :--- | :--- | :--- |
| 1. The release | The dispatcher, with the lock lever. | The switch at `NORMAL` and enabled. | `WLS` asserted |
| 2. The crew takes the switch | The crew, with its lock lever at unlock. | The release in effect, and the crew's switch lever at normal. | `WL` asserted |
| 3. The crew gives it back | The crew, with its lock lever at locked. | The points proven at `NORMAL`. | `WL` dropped |
| 4. The dispatcher's lock | The dispatcher, with the lock lever restored. | Nothing to drop the release. The lock is in place once the crew's lock is. | `WLS` dropped; locked while `NOT WLS AND NOT WL` |

- **The crew has the switch from step 2 until the dispatcher takes it back**
  ([Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4, "Authority Is Handed Over
  at Normal"). *Not written in the equations: they drop `WL` at step 3, and the crew's lever
  counts only while `WL` is asserted ([plocher/Codeline#60](https://github.com/plocher/Codeline/issues/60)).*
- **Putting the lock back says that the crew intends to give the switch back.** It
  never happens in the middle of a move or by accident. The crew's lock lever stays
  at unlock until the crew has finished.
- **The dispatcher cannot take the switch back until the crew has locked it.** A
  dispatcher can code the lock, and with the crew's lock open that demand does not
  lock the switch: the demand is to verify that the points are normal and the crew's
  lock is in place, and then to hold the switch there. That cannot be done while the
  crew holds the switch.
- **A lock that was coded while the crew holds the switch goes in by itself** (owner,
  2026-12-14: the proposal "looks reasonable"; at this point it seems correct). The
  control is delivered once: `lock()` drops `WLS` at once. The switch stays in local
  hands because `WL` stands, and the dispatcher's lock is in place when the crew's
  lock closes. So the dispatcher does not code again, and the interlocking does not
  go on asking: what remembers the dispatcher's lock is the dropped `WLS`, and what
  holds it off is `WL`. Between the two the office shows released against a lever at
  lock, so the lamp blinks. How the prototype's delivery sticks hold a lock control
  was not checked against a drawing.
- **A crew that locks again does not end the release**
  ([Code Line Interface](codeline/README.CodeLine.md#51-the-control-transaction--stored-demand-lifecycle) 5.1,
  rule 4). Once the dispatcher has coded the lock, the crew's lock does not
  open again: `WL` picks up only through `WLS`.
- **A release needs no request.** A crew asks by radio, or the dispatcher releases
  the switch before the crew is there. The release then stands, and the crew's lock
  opens when the crew comes (step 2). The request lamp is one way to ask and not a
  condition.
- **A release that stands while the crew's switch lever is at reverse waits.** Step 2
  needs the lever at normal, so the crew's lock opens when the lever is put there. In
  relay terms `WL` picks up through the lever's normal contact and then holds itself,
  which is `open()` and `close()`. So a lever that was left at reverse asks for
  nothing at the moment the lock opens, and the interlocking remembers nothing.
- **The crew's request is seen only with its switch lever at normal.** The two levers
  of the crew give three cases before the grant:

  | Crew's lock lever | Crew's switch lever | What it is | The plate's lamps |
  | :--- | :--- | :--- | :--- |
  | Locked | Normal | The usual state. | Locked lit. |
  | Unlock | Normal | The dispatcher sees the request (`WLQK`). | Locked lit, request shown. |
  | Unlock | Reverse | Not valid. The dispatcher does not see the request. | Locked lit, no request shown. |

  The plate shows the crew what the dispatcher sees, so in the third case the crew
  can tell that its request did not go. No lamp is added for it.

  ```
  WLQK := the crew's lock lever stands at unlock
          AND (the crew's switch lever stands at normal OR WL);
  ```

  With `OR WL` the request stays up while the crew works the switch, and drops when
  the crew puts its lock lever back. That is how the dispatcher learns that the crew
  is done ([Code Line Interface](codeline/README.CodeLine.md) 5.1, rule 4).
- **A refused ask changes nothing**, and nothing is sent that says no. A `LOCKED` and a `DUAL` switch come back at normal
  ([Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4, "Authority Is Handed Over at Normal").
- **Where the crew's lever is the switch stand itself**, as on a hand-thrown switch,
  the lever and the points are one thing, and "the switch lever at normal" is the
  points at normal.
- **The interlocking never moves the points to get a lock back.** A lock coded over
  a switch that the crew holds waits until the crew has put its lock back (owner,
  2026-12-14). Nothing is provisioned for it.

The signal itself ends its request when a train takes it, and when a consent is
withdrawn with no train ([`Object:SIGNAL`](#11-objectsignal), step 4). The
interlocking does not call `stop()` for those.

What the equations say:

- **A mast clears in two stages.** The interlocking consents while the route is
  available and the signal is not cleared yet. The signal drops its stick. The
  interlocking reads the stick and disables the switches of the route (3). From then
  on its consent needs the switches disabled, and the signal asserts `H`. That takes
  two ticks.
- **A train that enters is held by the track circuits.** The interlocking calls
  `osOccupied()` and withdraws the consent, and the mast drops. The signal's stick
  comes back, because the train has taken the signal. A switch of the route stays
  disabled while its own track circuit, or one in rear of it on the route, is
  occupied, so the switches come free in order behind the train. Nothing is
  remembered within the interlocking: the track circuits say where the train is. (The
  directional stick of an automatic block signal, requirement 13, is another matter
  and stands outside the interlocking's routes.) This follows the revised
  issue of the AAR drawing (8055, sheet 2), whose lock relays list the approach sticks
  and the track relays. The older issue kept a stick relay for each track section and
  direction.
- **The opposing direction is locked out** while a route is cleared or releasing: the
  consent needs the stick of the other direction of every signal of the route.
- **A switch control is not stored.** While a switch is disabled, `normal()` and
  `reverse()` do nothing, and nothing remembers them. The dispatcher presses CODE
  again. A crew's lever still stands where it was, so it counts when the switch is
  enabled again.
- **The switch lock is two terms, `WLS` and `WL`.** The release is taken only while
  the switch is enabled. While the crew's lock is open the crew's lever counts and
  the points are proven and indicated as they move. While either term is asserted
  every signal over the switch is at stop, because the consent needs `NOT WLK`. A
  crew that locks the switch again in the field does not end the release. The
  dispatcher ends it, and the lock is in place once the crew's lock is.
- **A crew locks a switch only at normal, and one route clears while it is released.**
  The crew's lock goes back in place only while the switch is proven normal, so a
  locked switch that is reversed is in local hands. The route from its common end over its reverse end exists as every route of
  its mast does ([`Object:ROUTE`](#12-objectroute)). At this point it seems correct that the masts at the common end and
  at the normal end are at stop while the switch is released, and that the crew that asked for the release passes the
  mast at stop on the dispatcher's authority, which is given to that crew alone (owner, 2026-12-26). The route that meets the switch at its reverse end
  leads the crew's own train out, and its consent takes `W.RWC` without the lock term
  ([Codeline 67](https://github.com/plocher/Codeline/issues/67): not built yet).
- **A lock in an automatic block opens when the signals are at stop and no time
  runs.** The crew's request takes the consent from the signals that govern the block,
  in both directions, and the switch is enabled only when their sticks are back. Two
  cases follow from it:

  | The crew | What the signals did | The lock |
  | :--- | :--- | :--- |
  | Came on the main track and stopped short of the switch | They were already at stop, because the train occupies the block. Nothing was taken away, so their sticks are up. | Opens at once. The switch's own track circuit is vacant. |
  | Came on the spur | They are put to stop by the request. Where a train is on an approach it may have seen a proceed indication, and the time runs. | Opens when the signals are at stop, and after the time where it ran. |

- **The approach makes the interlocking quick.** A time element on the prototype ran
  for one to ten minutes. With the approach known vacant, a signal that is taken away
  is released as soon as its masts are proven at stop, and the time runs only when a
  train may have seen the indication. Where a layout does not detect the approach, the
  interlocking calls `approachOccupied…()` and the time always runs.
- **Every switch on a main track that a crew works has a switch plate**, with which the
  crew asks for the points, and it can have a lock plate, with which it requests the release. `DUAL` and `LOCKED` switches differ in how the two are used.
  The dispatcher grants the request, with the office's lever for the lock.
- **The layers repeat each other on purpose.** The interlocking does not ask a
  disabled switch to move, and the switch would not move if it were asked. Proven,
  locked and enabled each cover the failure of another.
- **At start every term is dropped.** Every switch is disabled and every signal is
  taken to have just dropped. What a switch is then asked for is in
  [Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4.

**An interlocking can be taken out of service.** A maintainer takes the whole
interlocking with one command, `outOfService()`, and gives it back with `inService()`.
Taking five or ten appliances one by one invites a mistake. The dispatcher has no part
in it. While the interlocking is out of service:

- It denies every route, so every signal is at stop.
- It enables every switch, whatever the track circuits and the sticks say. The
  maintainer must be able to ask anything of an appliance, also what the vital logic
  would not allow, because the fault that is being looked for may be a broken wire or
  a shorted contact that the logic believes.
- The maintainer's demand is the one that counts, before the dispatcher's and the
  crew's.
- Its station states the status `OFFLINE` on the code line, and goes on sending its
  indication packet. That is how the office learns of it
  ([`Object:CODE_LINE`](#14-objectcode_line)).

With `inService()` the equations above take over again at the next tick, and they
write every input from what the objects then report. The maintenance of one appliance
stays as it is, for work on one thing.

**Out of service does not outlast a restart.** At start every term is dropped, and
`interlocking.out_of_service` with them: the interlocking starts in service, with
every switch disabled and every signal taken to have just dropped. The reason for
taking it may be that the firmware needs a reset, and a restart must then give a clean
start. A maintainer who still needs the interlocking takes it again after the reset.

**An interlocking can be released to the crews while no office works it.** This is
the fallback of [Codeline](Codeline.md#engineering-principles) 1, a stated departure from
the relay logic ([Data Model](DataModel.md) 3.5), and a first pass. A layout chooses it once, and each interlocking has the choice as
`interlocking.without_office`:

| `without_office` | While the office is not `ONLINE` |
| :--- | :--- |
| `HOLD` | Nothing changes. The demands stay as last accepted, and nobody can ask for a signal. |
| `CREWS` | The interlocking is released to the crews. |

```
interlocking.released_to_crews :=
        interlocking.without_office = CREWS
    AND NOT interlocking.out_of_service
    AND code_line.office_lost;
```

Whether the office is lost is the code line's to say, and the interlocking keeps only
its preference. It measures no time and remembers nothing of the office
([`Object:CODE_LINE`](#14-objectcode_line)). An office that is `OFFLINE` has decided,
so the release is at once. One that is `DOWN` may be back in a moment, so the code
line waits for its hold. Whether a lost office is ever `DOWN` depends on the binding
([`Object:CODE_LINE`](#14-objectcode_line), "An end that is lost without saying so"). A layout with no office is nothing special: its office is
`DOWN` from the start.

In relay terms it is the local-control relay of a field location: one relay that
changes who is listened to. While `released_to_crews` is asserted:

| | With a dispatcher | Released to the crews |
| :--- | :--- | :--- |
| Who asks for a switch | The arbiter decides, above. | The crew's lever, for every switch that has one. |
| The switch locks | Locked, until the dispatcher releases one. | Every lock is released, and none can be put back: there is no dispatcher to take a release back. |
| What clears a signal | The lever's consent and the route's consent. | The route's terms alone, without the lock term: each switch proven as it lies, each track circuit vacant, and H from what is in front, which then says only that the track is vacant. No lever is read, no opposing mast is checked, and D is not waited for. |
| What a signal means | Authority to occupy the track. | What is known of the track ahead, as an automatic block signal gives it. It gives no authority. |
| What holds the points | Detector, route, approach and time locking. | Detector locking alone. |

**The signals follow the switches and do not lock them.** A signal that cleared by
itself over a lined route has no lever to put it to stop. So a demand for the points
drops the signal over them, as a hand-throw switch does in automatic block territory,
and the signal does not hold the switch.

**A released lock does not hold the signals at stop while the interlocking is
released to the crews.** The prototype has no way to run without a dispatcher: it
would stop, or fall back to something safe such as track warrants by radio. A layout
makes this up, and with no office the crews must still be able to work, ready to
stop short of anything unsafe (owner, 2026-12-14; at this point it seems correct).
So the lock term of a route (`NOT WLK`, and no release requested) is set aside with
the other lockings of a dispatcher's route, and the switch proven as it lies is
enough.

**The aspects are computed as always, and the caution is a rule of the railroad.**
The field logic limits no aspect because the interlocking is released to the crews.
The restriction is an operating rule for the crews: *while the dispatcher is offline,
all trains run at restricted speed, prepared to stop.* That keeps the signal rules as
they are (owner, 2026-12-14; at this point it seems correct). The rule is the
layout's own, since the prototype has no such state. It has no home in the data
model, and that stands for now (owner, 2026-12-14; at this point it seems correct): a
rulebook file holds the table of indications and aspects, and no operating rules.

**Open: a switch that stands at reverse when the office is lost.** A reading: nothing
moves by itself, and its lock opens when the crew's levers allow, as a standing
release waits.

**An office that returns finds the switches as the crews left them**, also unlocked
and at reverse. That is so on the prototype and with lock levers, and nothing special
is done for it (owner, 2026-12-14). The dispatcher gets each lock back as always:
when the crew's lock is in place.

**Detection and proving are untouched.** The points do not move under a train. A mast
shows stop while a switch of its route is not proven or a track circuit is occupied.
What is set aside are the lockings that protect a dispatcher's cleared route, because
there is none.

**A mast shows clear until a train enters the track in front of it.** With its route
lined and the track vacant, a mast at each end of a single track shows clear.

H and D still join the two ends, and what is in them changes. With a dispatcher, the
place in front puts two things into its H: the track is vacant, and its own signals
do not oppose. Released, there is no authority to give, so the signal part is absent
and the occupancy still arrives. D, the state of the signal at the far end, is not
waited for: the mast shows its best.

When a train enters the track, H drops at both ends and the masts into the track
tumble down: the one at the far end goes to stop against the train, and the one behind
the train stays at stop until the track is vacant, as any block signal does.

**This does not keep two trains from entering at both ends at once.** Both masts show
clear until one of the trains is on the track. That is accepted, and the crews arrange
their moves outside the data model ([Codeline](Codeline.md#engineering-principles) 1).

**Two things take an interlocking from the dispatcher, and they are different:**

| | The office is shut down | A maintainer takes an interlocking |
| :--- | :--- | :--- |
| What it is | Released to the crews: `interlocking.released_to_crews`. | Out of service: `interlocking.out_of_service`. |
| How much of the layout | All of it. The office that is offline is the layout's, so no released interlocking stands beside one that a dispatcher works. | One interlocking, by itself. |
| Whose demand counts | The crews'. | The maintainer's, who needs to try things. |
| The signals | Clear by themselves over a lined route. | At stop. |
| The switches | Held by detector locking alone. | Every switch is enabled, whatever the logic says. |
| What the office sees | Nothing: it is not there. | The station's status `OFFLINE`. |

**The return.** When the office is `ONLINE` again the term drops. Every signal goes
to stop and is released as a signal that drops for any reason is: at once with the
approach proven vacant, and after its time otherwise (requirements 7 and 8). Each
`DUAL` and `LOCKED` switch is taken back at normal, and the dispatcher presses CODE:
nothing that the crews set is kept as a control.

*Not built yet:* [plocher/Codeline#42](https://github.com/plocher/Codeline/issues/42).

What a layout leaves out of the prototype:

- **The point lock.** The report of the points is the proof.
- **The door, latch and magnet of an electric switch lock.** The lock is `WLS`, and
  the signals go to stop when the release is taken.
- **The sensing of a mast at stop.** A mast reports what it was commanded.
- **The release of a lock for a train that already stands at the switch**, without
  the dispatcher.

Not from the AREMA circuits, or not written:

- A track circuit in rear holds a switch only on a route that is lined over the
  switch. The drawing wires that condition for one track plan; the general rule is
  Claude's reading of it.
- A switch control that is repeated when the points do not arrive
  (`docs/Codeline.md` 4) is Codeline's own.

The features below state the arbiter, and requirements 1 and 2. Requirement 12 is in
[`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit), and the requirements that need a
route are in [`Object:ROUTE`](#12-objectroute).

```gherkin
Feature: A switch that the dispatcher works

  Background:
    Given an interlocking with a switch created with:
      | attribute            | value      |
      | switch.id            | 1          |
      | switch.authorization | DISPATCHER |
      | switch.operation     | POWER      |
    And a track circuit 1T that covers the switch
    And the points are reported NORMAL
    And switch.demanded is NORMAL
    And track_circuit.occupied is false
    And no route over the switch is lined

  Scenario: A control for free points becomes a command
    When the dispatcher's control for switch 1 states REVERSE
    Then switch.demanded is REVERSE

  Scenario: Detector locking holds the points under a train
    Given track_circuit.occupied is true
    When the dispatcher's control for switch 1 states REVERSE
    Then switch.demanded is NORMAL

  Scenario: A control that was not allowed is not kept
    Given track_circuit.occupied is true
    And the dispatcher's control for switch 1 states REVERSE
    When the track is reported vacant
    Then switch.demanded is NORMAL

  Scenario: The indication follows the report
    When the dispatcher's control for switch 1 states REVERSE
    Then the indication for switch 1 is (NORMAL) (REVERSE)
    When the points are reported IN_TRANSIT
    Then the indication for switch 1 is (NORMAL) (REVERSE)
    When the points are reported REVERSE
    Then the indication for switch 1 is (NORMAL) REVERSE

  Scenario: A crew's lever does not count
    When the crew's lever for switch 1 states REVERSE
    Then switch.demanded is NORMAL


Feature: A dual-control switch

  Background:
    Given an interlocking with a switch created with:
      | attribute            | value |
      | switch.id            | 7     |
      | switch.authorization | DUAL  |
      | switch.operation     | POWER |
    And a track circuit 7T that covers the switch
    And the points are reported NORMAL
    And switch.demanded is NORMAL
    And track_circuit.occupied is false
    And no route over the switch is lined

  Scenario: While it is locked, the dispatcher's control counts
    When the crew's lever for switch 7 states REVERSE
    Then switch.demanded is NORMAL
    When the dispatcher's control for switch 7 states REVERSE
    Then switch.demanded is REVERSE

  Scenario: Released, and not yet taken by the crew, nobody's demand counts
    Given the dispatcher's control for switch 7 states unlocked
    And switch.locked is false
    When the crew's lever for switch 7 states REVERSE
    Then switch.demanded is NORMAL

  Scenario: The crew's lock opens only with the crew's switch lever at normal
    Given the dispatcher's control for switch 7 states unlocked
    And the crew's lever for switch 7 states REVERSE
    When the crew's lock lever for switch 7 is moved to unlock
    Then switch.WL is UNASSERTED
    When the crew's lever for switch 7 states NORMAL
    Then switch.WL is ASSERTED

  Scenario: A lock coded while the crew's lock is open goes in when the crew locks
    Given the dispatcher's control for switch 7 states unlocked
    And switch.WL is ASSERTED
    When the dispatcher's control for switch 7 states locked
    Then switch.WLS is UNASSERTED
    And switch.locked is false
    When the crew's lock lever for switch 7 is moved to locked
    Then switch.WL is UNASSERTED
    And switch.locked is true

  Scenario: While the crew's lock is open, the crew's lever counts
    Given the dispatcher's control for switch 7 states unlocked
    And switch.locked is false
    And switch.WL is ASSERTED
    When the dispatcher's control for switch 7 states REVERSE
    Then switch.demanded is NORMAL
    When the crew's lever for switch 7 states REVERSE
    Then switch.demanded is REVERSE

  Scenario: Detector locking holds the points against a crew as well
    Given the dispatcher's control for switch 7 states unlocked
    And switch.locked is false
    And switch.WL is ASSERTED
    And track_circuit.occupied is true
    When the crew's lever for switch 7 states REVERSE
    Then switch.demanded is NORMAL


Feature: A switch that only a crew works

  Background:
    Given an interlocking with a switch created with:
      | attribute            | value |
      | switch.id            | 5     |
      | switch.authorization | CREW  |
      | switch.operation     | POWER |
    And the points are reported NORMAL
    And switch.demanded is NORMAL

  Scenario: The crew's lever counts
    When the crew's lever for switch 5 states REVERSE
    Then switch.demanded is REVERSE
```

The features are in the gate: `scenarios/model_interlocking.cpp` runs them against `src/codeline/model/Interlocking.h`.

> **Not built yet.** `outOfService()` and `inService()`, an automatic block signal inside the interlocking's steps, "H
> given" and "traffic outbound" toward another place, the release to the crews, and the rules for the controls of one
> packet.

**The report delay: one duration, used by three slow pick-ups** (owner, 2026-12-14;
at this point it seems correct). `interlocking.report_delay` is the longest time that
a report may take to reach the logic of an interlocking, from an appliance or from
another place. It is a `duration_ms`, and its default is 100 ms. The owner: "sounds
like a 100ms-ish pick up delay would be useful in several places. As with hardcoded
constants, the value belongs in the data model".

- **It is a requirement on every binding in use.** A binding that cannot deliver a
  report within the delay is not fit for the layout, or the layout states a longer
  delay.
- **For a report that answers a command, the delay is counted from the command.**
  That is my addition, and the proof of a switch and of a signal needs it: within the
  delay after a command, the report no longer states what the command ended (a
  turnout that is commanded away from where it lies reports `IN_TRANSIT`). If a
  binding can promise only the report's way, the two proofs must wait twice the
  delay, as H does.

| The slow pick-up | Where | It waits | Why |
| :--- | :--- | :--- | :--- |
| The track relay, `TR` | [`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit) | The delay, after the detection reports vacant. | The reports of two track circuits that a train bridges can arrive apart. |
| A proof: `NWC` and `RWC` of a switch, `LGP` and `RGP` of a signal | [`Object:SWITCH`](#2-objectswitch), [`Object:SIGNAL`](#11-objectsignal) | The delay, after the demand that the report answers. | A report may be older than the demand. The owner: "reasonable - I agree". |
| `H` of a route whose H in front another place gives | [`Object:SIGNAL`](#11-objectsignal) | The wait of the route: twice the delay, there and back, for each place that the H passes. It starts when the stick has dropped. | The far end needs the time to hear the request, and this end needs the time to hear the far end's. The owner: "reasonable - I agree". |

**The value lives on the interlocking** (owner, 2026-12-14; at this point it seems correct).
The layout states it once, and the field unit hands it to each interlocking as that interlocking's own provisioning, as
it does `interlocking.without_office`
([`Object:FIELD_UNIT`](#15-objectfield_unit)). The interlocking makes its objects
with it: to a switch, a signal or a track circuit it is provisioning, and no object
reads the interlocking for it. An override for one interlocking is not built. The
owner named three places: "maybe Railroad, possibly interlocking?", and then "Would
this be better as a property of the code line object, since it knows what that
latency might be for its domain". The catalog has no Railroad object. The code line
carries controls and indications between an office and its stations, and none of the
three delays is on it; its own time (`code_line.office_hold_ms`) stays its own. So it
is not the code line's. This paragraph and the attribute's row in
[`Cluster:INTERLOCKING`](#clusterinterlocking) define the value, and every equation
names it.

**H from another place: the term that carries the timer is `H` of the route.** `H` is
slow to pick up by "the wait of r", a field of the route that is computed from the
track ([`Object:ROUTE`](#12-objectroute)). The reasons are mine:

- **The wait must start with this end's own request, and not with the H from the far
  end.** That H has usually stood for a long time. What matters is the time since
  this end's request withdrew its own H toward the far end. The stick drops in the
  tick of the request and the consent, and `H` is the second stage, so a slow pick-up
  of `H` starts there.
- **Everything that fails in the wait starts it again**, because the consent is a
  term of `H`: the far end's H is one term of the consent.
- **The interlocking keeps no timer.** It stays without operating state, and the
  signal already holds the two stages and the time element.

**What two ends that ask together then do.** Each end's request withdraws its H
toward the other. Within the wait each hears the other's withdrawal, each
consent is denied in the wait, and no mast shows proceed. Both requests then end by
themselves, by one of two ways. With the approach occupied, the stick stays down, the
signal's step 4 ends the request, and the time runs although no mast cleared. With
the approach vacant, the stick is released at once and the signal keeps its request;
the interlocking then calls `stop()`, because the request has no consent ("Then the
interlocking calls the commands that carry a demand"). The dispatcher asks again (owner, 2026-12-14; at this point it seems correct).

**The wait of a route counts the places that the H passes** (owner, 2026-12-14; at this point it seems correct):

```
the wait of r := 2 * interlocking.report_delay * (the places that the H passes);
```

The places are counted from the track, when the route is made, along the track that
r leads onto, from the mast of r to the opposing absolute signal: one for each
automatic block signal between them that faces the mast of r, and one for the
interlocking of the opposing absolute signal. That interlocking is not counted where
it adjoins the same track and the same field unit holds it. Where no opposing
absolute signal leads onto that track, as on a track that is signaled for one
direction, nothing is counted.

| Between the two ends | The wait | Why |
| :--- | :--- | :--- |
| A single block, and one field unit holds both interlockings | None. | "H given" is an equation of this tick: both see the other's request in the tick after it, both consents are denied, and neither `H` is asserted. |
| A single block, and two field units | Twice the delay. | One place: the far interlocking. |
| Automatic block signals between the two ends, in one field unit or in several | Twice the delay for each opposing automatic block signal, and for the far interlocking. | H passes one signal in each tick, and one binding between two field units in each delay. The withdrawal must pass every signal between the ends, and the answer must pass them back. |

Within one field unit a place is passed in one tick, so a tick must be shorter than
the report delay. The prototype's timer before `AR` on coded track is set for the
same cascade (AREMA 16.6.6, D.3).

**What carries a report, and what carries H and D** (owner, 2026-12-14; at this point
it seems correct): "The transport for appliances will probably be MQTT, witht he
nuance that local (I2C) and proxied (CMRI...) appliances can be short circuited to be
low latency in-memory data passing structures. H and D will be either MQTT when used,
else can be realized as physical wires between fieldunits."

| What is carried | By |
| :--- | :--- |
| A report from an appliance, and a command to it | MQTT. In memory, where the appliance is local to the field unit or proxied by it. |
| H and D between two field units | MQTT. Or wires between the field units. |
| H and D within one field unit | Nothing: they are equations of this tick. |

The report delay bounds the slowest of these that a layout uses. In memory and on a
wire the time is near nothing, so the default is set by MQTT.

**H and D read as not given once their giver is known to be lost** (owner,
2026-12-14; at this point it seems correct), by whatever the binding can detect. On
MQTT that is the last will. A wire does it by itself, since a dead giver does not
energize it. So the live end holds its signal at stop toward a lost neighbor, and a
crew that must go there goes at restricted speed, prepared to stop, by the operating
rule that is stated for a lost office ("The aspects are computed as always", above).

- **What it is for.** The owner: "at which point the train heads into a dead field
  unit controlled interlocking where nothing is working. In particular, trains going
  the other way can't be approved". And: "The behavior should be deterministic, but
  implementing it doesn't feel P0 urgent". So the rule makes the behavior determined,
  and no train is cleared toward an interlocking where nothing works.
- **For a single block whose giver alone reads it, the H that stays is not false by
  itself** (the planning session's trace, which I checked against traffic outbound).
  A giver that dies while giving H had the track between vacant and no traffic
  outbound at that moment: none of its signals asked, cleared or not yet released
  onto that track, and its OS section vacant. Once dead it authorizes nothing. A
  request made just before it died withdrew the H, and the wait of twice the report
  delay gave the withdrawal time to arrive before its own mast could clear. So that
  H stays true unless something enters the track without authority: a train past a
  dead mast, a crew that works by hand out of the dead interlocking, a car that
  rolls.
- **Two cases escape that trace, with authorized trains** (mine). In both, the H
  that stays is false, so the rule is needed for more than a determined behavior.
  - A dead field unit holds an automatic block signal between two live ends. The
    tumble-down from one end stops at the dead signal, and the H that the dead
    signal last gave to its rear stays. The other end can then clear an opposing
    train.
  - Each end reads a part of a single block, and the far end dies. A train that the
    near end cleared runs into the far part, the near end's own track circuits read
    vacant behind it, and the H of the dead end still says vacant. The near end can
    then clear a second train into the block.
- **Nothing is built until the binding for H and D is defined**
  ([plocher/Codeline#56](https://github.com/plocher/Codeline/issues/56)), and
  the requirement belongs to that binding's definition. For the office the detection of a lost end
  stays optional ([`Object:CODE_LINE`](#14-objectcode_line)).
- **Not covered, and not designed:** a giver whose connection stands while its logic
  has stopped. The owner: "this COULD be turned into a nonce or the field unit can
  watch for its neighbor's death rattle or loss of currency". It is left as the
  heartbeat for the office is.

**Not defined:** the MQTT binding for H and D: its topics, and whether a message is
retained ([plocher/Codeline#56](https://github.com/plocher/Codeline/issues/56)).

**Time and order: where a slow relay is warranted** (the frame is the owner's,
2026-12-14; the tables and findings are mine. The three proposals that followed are
ruled, and are "The report delay", above). The logic follows relay behavior, so the reason for each slow relay must be
known before it is copied or left out. A slow relay on the prototype does one of two
jobs:

| Job | What the slow relay bridges | In the data model |
| :--- | :--- | :--- |
| (a) | A contact transfer, or a race between relays, inside one location. | It does not arise as a race: the equations of an interlocking are evaluated in a fixed order each tick. The order then stands for the relay's timing, and it must be stated (the second table). |
| (b) | A gap in real time between two places or two devices. | It arises wherever a term comes from outside the interlocking (the first table). |

The test for a timer: does the term cross a boundary where real time can separate two
events that the logic needs together or in order? A slow relay that only covers a
contact transfer is not mirrored.

**What enters an interlocking from outside.** "Late" is the delay of a report or a
message: the appliance's own time, and the transport's.

| What enters | The two events that time can separate | What the logic does then | To the safe side | A timer |
| :--- | :--- | :--- | :--- | :--- |
| The turnout's report, into `NWC` and `RWC` | The demand and the report of the points. | A late report proves the switch late. A report that is lost for a moment drops the proof, the consent and a cleared signal with it, and the signal is not asked again. | Yes. The cost is a signal knocked down by a contact that bounces. | No. |
| The same report, after two demands close together | A demand for `REVERSE`, then one for `NORMAL` before the report of the first has come: the report still says `NORMAL`, and the points are moving. | `NWC` is asserted for as long as the report is late, with the points not at rest. | No, without a timer. It needs two demands within the delay, with the switch enabled. | It has one: `NWC` and `RWC` are slow to pick up by the report delay. |
| The turnout out of service or unhealthy, into `WLK` | None that the logic needs together. | The switch reads as in local hands. | Yes. | No. |
| A mast's report, into `LGP` | `H` asserted, then dropped before the mast's report of proceed has come: the report still says `STOP`. | `LGP` is asserted with the mast still showing proceed, and with the approach vacant the stick is released and the switches are enabled. | No, without a timer. It needs a signal that clears and drops within the delay. | It has one: `LGP` and `RGP` are slow to pick up by the report delay. |
| A mast that is unhealthy or not heard | None. | It is not proven at stop, so the stick is not released. | Yes. | No. |
| The detection's report, into `TR` | The reports of two track circuits that a train bridges: vacant of the one before occupied of the other. | The train reads as on neither for that time. `TR` is slow to pick up, so the first holds. | Yes. | It has one: the report delay, which every binding must keep. |
| The same report, for the approach, into `LAR` | A train enters the approach, and the signal is taken away before the report has come. | The signal is released without its time. | No, for that time. The prototype has the same gap, the drop time of a track relay. | No. |
| The crew's switch lever | The lever and the opening of the crew's lock. | The lever is read as a level. It counts while `WL` is asserted, whatever came first. *Not written: that it counts until the dispatcher takes the switch back ([plocher/Codeline#60](https://github.com/plocher/Codeline/issues/60)).* | Yes. | No. The lever has its own settle time below the object. |
| The crew's lock lever, into `open()`, `close()` and `WLQK` | The lock lever at locked, and the points proven at `NORMAL`. | `close()` waits for both as levels. Until then the crew's lever still counts and brings the points to normal. | Yes. | No. |
| A selector's position | The positions that the knob passes. | The position is given once the knob has stood there for the encoder's debounce time ([`Object:SELECTOR`](#17-objectselector)). | Yes. | It has one, below the object. |
| A control packet | Two packets, or a packet and the state it was coded for. | Each control is judged when it arrives, by the same rules as any demand. Nothing is stored or replayed. | Yes. | No. |
| The office's status, into `code_line.office_lost` | The loss of the office, and its return a moment later. | The code line waits for its hold before the office is taken as lost. | Yes. | It has one. |
| A maintainer's commands | None. | Out of service is taken at once. | Yes. | No. |
| H given by another place | Two ends that are asked onto the same track within the delay of H between them. A request with a route lined withdraws the H toward the far end at once, before the stick drops. Each end still has the H of the other when it consents, and neither has yet heard the other withdraw it. | Both sticks drop, and one tick later both masts show proceed. When the withdrawals arrive both consents are denied, both signals go to stop, and time runs. | No, without a timer: two opposing signals are cleared. | It has one: `H` is slow to pick up by the wait of its route, twice the report delay for each place that the H passes ("The report delay"). |
| D given by another place | The next signal goes to stop, and D is withdrawn late. | The mast shows clear for that time where approach is due. | No, for that time. The train still meets the next signal at stop, and the prototype's line relay has the same gap. | No. |
| At the office: an indication packet and a station's status | The packet and the announcement come by two paths. | The station is current only with both ([`Object:OFFICE`](#13-objectoffice)). The office is not an interlocking and decides nothing. | Yes. | No. |

**Inside one interlocking.** The order of the tick removes every race in the sense
that the result does not depend on chance. It does not remove the order: where an
equation reads a value of the tick before, that is one tick of delay, and it stands
for a relay's timing only where it is meant.

| What is read from the tick before | Where | Meant | What it stands for |
| :--- | :--- | :--- | :--- |
| Every term of an object that the interlocking reads | The interlocking writes the inputs, and the objects run after it. | Yes, and stated. | The pick-up or drop time of one relay: every fact reaches the logic one tick late, all alike. |
| `H`, in `SR` | The signal's step 0, before step 1. | Yes, and stated. | The quick pick-up of the stick, "to insure it is energized before relay H opens" (8044A). |
| `LAS`, in `H` | The signal's step 1, before step 2. | Yes, and stated: a mast clears in two stages. | The switches are locked before the signal clears. |
| `TE`, in `LAS` and in `H` | The signal's steps 1 and 2, before step 3. | Yes, and stated since finding 3. | Nothing. The release comes one tick after the time has run, to the safe side. |
| `LR` of a switch, in the consent to a route | It was read from the tick before, with the routes' step ahead of the switches' step. | No. Finding 1, corrected: the switches' step is now step 2 and the routes' step 3, so the consent reads `LR` of this tick. | |
| H given by one signal to the next within one interlocking | The interlocking's step 3 reads `H` and `SR` of the signal in front as that signal computed them one tick before. | Yes, and stated since finding 2. | The line relay of each signal picks or drops after the one in front: the tumble-down takes one tick for each signal. |

Objects never read each other, so the order in which the objects of one tick run does
not matter.

**The slow relays of the AAR drawings**, as far as the
[notes on the circuits](AREMA/aar-relay-logic.md) have them. Most are known from the
text of an addendum, and the sheets were not traced.

| Relay | Slow how | Its job, as the source states it | (a) or (b) | In the data model |
| :--- | :--- | :--- | :--- | :--- |
| `TPR`, the track repeater | Slow pick-up | "momentary loss of shunt protection" (8055, 8058, 8066A). | (b) | `TR` is slow to pick up by the report delay. |
| `TER`, the time element | A time | Time locking. | (b) | `TE` of the signal. |
| `SR` on coded track | "an 8-second release time" (8081A, list of names) | Not stated in what was read. | Not determined | Not mirrored. `SR` holds on the track circuits of its block, and ends with the slow pick-up of their `TR`. |
| `SR` on a two-wire line | Quick pick-up | "to insure it is energized before relay H opens" (8044A). | (a) | The order: step 0 before step 1. |
| `FSR`, the traffic stick | Quick pick-up | It "checks that code is being received in the block before allowing the signal to clear", and then keeps code from the opposite end (8081A). | (b), my reading | Not mirrored. Traffic outbound has no memory. The check of the far end before a signal clears is the slow pick-up of `H` ("The report delay"). |
| The timer before `AR` on coded track | A delay of pick-up | "This timer allows the tumbledown to cascade" (AREMA 16.6.6, D.3). | (b) | The slow pick-up of `H`, by the wait of its route, which counts the places of the cascade ("The report delay"). |
| `RCR`, the route check relay | Slow pick-up | "to prevent dropping the time locking relay before the new route is established if a composite switch and signal control is sent out" (8059A). | (a) | Not mirrored. A route is lined only when its switches are asked for its ends, so the former route is not lined from the moment the packet is acted on. |
| `GZPR` | Slow pick-up | "to insure a route is lined before locking becomes effective" (8066A). | (a) | The same. |
| The track repeater behind `HSR` | Slow release | With a back contact of the track relay it makes "an impulse" that resets the signal stick (8055A). | (a) | Not mirrored. The signal's step 4 reads a level (`NOT TP`). |
| `HPR`, the repeater of the line relay | Slow release | Not stated in what was read (8002, 8029A). My guess is the reversal of the polar line between approach and clear; it is a guess. | (a), if the guess holds | Not mirrored. H and D are two terms, and no polarity is reversed. |
| The D relay, the AD relays | Slow release | Not stated in what was read (8000, 8060). | Not determined | Not mirrored. |
| `NLPR`, the repeater of the signal lever at normal | Slow release | Not stated in what was read (8010, 8036). | Not determined | Not mirrored. |
| `AER`, the approach lighting relay | Slow release | Not stated in what was read (8000 to 8009). | Not determined | Approach lighting has no entry. |
| `TDR`, the transfer delay relay | By its name | The name alone was read (8081A). | Not determined | Not mirrored. |

What was not read: the sheets of most of these drawings (the addenda were read, and a
few sheets were looked at), pages 356 and 357 of the 8081A addendum, the damaged
addendum of 8027A, and the figures of AREMA 16.6.6. The highway crossing drawings
have timers of their own and were skimmed; they are outside the data model. Nothing in
the table is from memory.

**Findings.** All three are corrected in the text.

1. **As the interlocking's steps were first ordered, a signal did not clear.** The
   consent to a route needs the stick of the signal, or every switch of the route
   disabled. The routes' step came before the switches' step. In the tick after the
   stick had dropped, the consent read `LR` still asserted and was denied. With the
   approach vacant the stick then picked up again, and the two alternated; with the
   approach occupied the signal's step 4 took the denial as a consent withdrawn and
   ended the request. The switches' step is now step 2 and the routes' step is step
   3. Two hand traces agree, mine and the planning session's, on the first tick, the
   clearing and the release; nothing runs these equations yet.
2. **H passes one signal in each tick.** It is now stated where H is given ("The
   opposing signals tumble down by this chain"). This is the time that the slow
   pick-up of `H` must cover.
3. **`TE` is read one tick late**, in the stick and in `H`, to the safe side. It is
   now stated with the signal's equations.

**The three proposals are ruled** (owner, 2026-12-14). A signal that clears onto
track whose H another place gives waits; a proof answers the demand it proves; and the
delay of a binding is bounded. All three use one stated delay ("The report delay",
above). The other form of the second, a report that names the demand it answers, is
not taken.

No timer is used for a turnout's report that bounces, for the approach, or for D.

### EXAMPLE: CP Corporal

CP Corporal is one interlocking: switches 829 and 827 with the derail `827D`, signals
830 and 828, and track circuits `829T1` and `827T1`. The eight steps of
[Data Model](DataModel.md) 3.5, "From a control to the points, at the field unit",
follow the dispatcher's control for switch 829 through this logic. Step 3 is the
arbiter and step 4 is the vital lockings.

A train stands on the OS section of switch 829, and the dispatcher moves lever 829 to
reverse and presses CODE. Track circuit `829T1` is occupied, so the interlocking has
switch 829 disabled. The switch takes no demand, and the indication stays normal. In
the office the normal lamp of lever 829 blinks. When the train has left, the lamp
still blinks: the control was not kept, and the dispatcher presses CODE again.

## 10. `Object:TRACK_CIRCUIT`
*One detector, and the track that it covers.*

### ROLE

`track_circuit`: one detector, and the track that it covers. On the
prototype the two rails are the circuit: the wheels of a train shunt it, and the track
relay drops. At this point it seems correct that this object is the single track circuit,
and that [`Object:BLOCK`](#34-objectblock) groups one or more of them into what the
dispatcher sees (owner, 2026-12-22; [Data Model](DataModel.md) 3.4). The track circuit is the device, and the track that it covers is a block, or a cut section
of one. Only the block is reported ([`Object:BLOCK`](#34-objectblock)).

| What it is | Its ID, as the railroad numbers it |
| :--- | :--- |
| The one track circuit of a block | That of the block: `XXXT`. |
| One of several track circuits of a block | Two digits and the ID of the block: `01XXXT`, `02XXXT`. |

The ID is that of its track relay's circuit, as `829T1` is on a drawing.

**A track circuit is one detector.** At this point it seems correct that its kind says what it **covers** (owner,
2026-12-22):

| The detector | It covers |
| :--- | :--- |
| Current-sensing | Everything between its insulated joints: whole switches and whole sections. It runs out from the spot where it is placed to those joints, or to the end of the track, in every direction. |
| Optical | The spot where it stands. |

**The designer places it.** These can stand between the same insulated joints:

| Between the same insulated joints | The result |
| :--- | :--- |
| One current-sensing detector | One track circuit. It is the ordinary case. |
| Two current-sensing detectors | A finding. |
| A current-sensing detector and optical ones | Track circuits of one block. Each optical one has its normal hysteresis. |

What optical detectors alone make there is open ([Roadmap](Roadmap.md) 6, item 25).

A detector can be
wired to two field units; each has it as a track circuit of its own, with an ID of its own.

**An OS section is a track circuit that covers a switch, at least to its fouling points.** At this point it seems correct
that it can cover more (owner, 2026-12-23). It tells the dispatcher of a train or a car wherever a move over the switch would do damage or
put a train off the rails. At Corporal `827T1` covers switch 827, derail `827D` and the track between them, and is the OS section of 827. Three
track circuits in one block, one each for the switch, the track and the derail, would tell the dispatcher the same.

**A switch is covered by one current-sensing track circuit at most, and by any optical ones.** A switch in
signaled territory usually has an OS section of its own. One track circuit can cover several
switches: the switches of a yard lead share one group detector. The switch has no fact
of its own about a train: what is asked of the switch is asked of the track circuits that
cover it.
Detector locking does not know who asks, so a shared detector holds every switch that the
track circuit covers, against the dispatcher and against a crew's lever alike, while a train is
anywhere on it. A switch that no track circuit covers has no detector locking, and only a crew
may work it. A switch that the dispatcher works or releases has an OS section by default
([`Object:SWITCH`](#2-objectswitch)).

A track circuit says one thing: whether its track is occupied. It does not say whether
the dispatcher sees it: a lamp of the model board says that
([`Object:OFFICE`](#13-objectoffice)). It does not say which
train is there, where on that track it is, or which way it moves.

A track circuit reads occupied for three reasons. A train is on it. Nothing is known
about it. Or it is shunted: the interlocking shunts it while a hand-thrown switch that it
covers, and that no route of a signal chooses, is in local hands, has its release
requested, or is not proven at `NORMAL`. A track circuit does not read a switch, so
the interlocking tells it. The unlocked switch also takes H from the signals that govern the
track ([`Object:SIGNAL`](#11-objectsignal)). The two are done together, as the
prototype breaks a circuit and shunts it as well.

> **Not built yet.** The program has no object for the block apart from this one, and its `TrackCircuit` reads one
> detector ([plocher/Codeline#75](https://github.com/plocher/Codeline/issues/75)). In BEHAVIOR below and
> [`Cluster:TRACK_CIRCUIT`](#clustertrack_circuit), "the block" is the track of the built object, and "every detector" is
> that one.

### COMPOSED CLUSTERS

- [`Cluster:TRACK_CIRCUIT`](#clustertrack_circuit) *(required)*

### BEHAVIOR

This is requirement 12 of the safety logic
([`Object:INTERLOCKING`](#9-objectinterlocking)): a track circuit reads occupied when
a train shunts it, and when nothing is known. One detector that reports occupied, or that
reports nothing, is enough.

```
(* each tick *)
VAC(IN := every detector of the block reports vacant, PT := interlocking.report_delay);
                    (* a TON timer: VAC reads TRUE once IN has held for PT *)
TR := VAC AND NOT SH;

(* logical attributes *)
track_circuit.occupied := NOT TR;
```

**The track relay is slow to pick up** (owner, 2026-12-14; at this point it seems
correct). `TR` drops at once when any detector of the block reports occupied, or reports nothing.
It picks up only after all of them have reported vacant for the whole of the report
delay, `interlocking.report_delay`
([`Object:INTERLOCKING`](#9-objectinterlocking), "The report delay").

- **What it is for.** The reports of two track circuits come from different
  appliances and can arrive apart, by as much as the report delay.
- **It holds at start as well.** A track circuit whose first evaluation already finds
  the track reported vacant waits the delay like any other. `VAC` is the timer, and
  it is not a relay name.
- **A report counts only from an appliance that is known to be usable.** That is my
  statement of what "the detection reports" means, here and for the turnout of a
  switch: an appliance that is not heard, or not healthy, reports nothing, and one
  that returns is believed once it is known usable again.
- **One timer serves every detector of the block.** A train that passes from one section
  to the next can leave the first before the second has reported it. That gap is shorter
  than the report delay, so the block stays occupied.
- **The track circuit has no time of its own.** The delay is the layout's, one value
  for every track circuit. A detector with no hysteresis is not covered by it: that
  is the detector's to have, below the appliance.
- **It is a duration, and not a count of ticks**, as every time in the data model is:
  the behavior must not change with the rate of the tick. A timer that is evaluated
  each tick holds for at least one tick, so the race inside one evaluation needs no
  rule of its own.
- **It adds to the detector's own hysteresis and does not replace it.** The owner:
  "The optical detector symbology has a hysteresis field; commercial layout detectors
  (like Chubb's DCCOD) have a 1-2s delay." That delay is the detector's, below the
  appliance, and it covers the physical gap: a point detector, a short engine, the
  space between two cars.
- **It errs to the restrictive side only.** Everything that waits for a vacant track
  circuit waits that much longer: detector locking, the release of a directional
  stick, a fleeted signal that clears again.
- **A shunt is not delayed.** `unshunt()` takes effect at once, because the shunt is
  the interlocking's own and no report is behind it
  (owner, 2026-12-14; at this point it seems correct).
- **The hold time of a detector is a setting of its appliance**
  ([`Cluster:HOLDOFF`](clusters/README.Clusters.md#clusterholdoff)). It is stated with the wiring, which has
  no file form yet ([Roadmap](Roadmap.md) 6).

```gherkin
Feature: A track circuit about which nothing is known

  Background:
    Given a track circuit created with:
      | attribute | value |

  Scenario: It reads occupied
    Then track_circuit.occupied is true


Feature: A track circuit

  Background:
    Given a track circuit created with:
      | attribute          | value |
      | track_circuit.id   | 1T    |
    And the track is reported vacant
    And interlocking.report_delay has passed

  Scenario: It follows the report
    Then track_circuit.occupied is false
    When the track is reported occupied
    Then track_circuit.occupied is true
    When the track is reported vacant
    And interlocking.report_delay has passed
    Then track_circuit.occupied is false

  Scenario: Occupied is believed at once, and vacant only after the report delay
    When the track is reported occupied
    Then track_circuit.occupied is true
    When the track is reported vacant
    Then track_circuit.occupied is true
    When interlocking.report_delay has passed
    Then track_circuit.occupied is false

  Scenario: A report of occupied within the report delay starts the time again
    Given the track is reported occupied
    And the track is reported vacant
    And half of interlocking.report_delay has passed
    When the track is reported occupied
    And the track is reported vacant
    And half of interlocking.report_delay has passed
    Then track_circuit.occupied is true
    When half of interlocking.report_delay has passed
    Then track_circuit.occupied is false

  Scenario: Reported vacant from the start, it still waits the report delay
    Given a track circuit whose first tick finds the track reported vacant
    Then track_circuit.occupied is true
    When interlocking.report_delay has passed
    Then track_circuit.occupied is false

  Scenario: A report that is lost reads occupied
    When the report of the track is lost
    Then track_circuit.occupied is true

  Scenario: A report that returns is believed
    Given the report of the track is lost
    When the track is reported vacant
    And interlocking.report_delay has passed
    Then track_circuit.occupied is false

  Scenario: Shunted, it reads occupied whatever is reported
    When shunt() is called
    Then track_circuit.occupied is true
    When the track is reported vacant
    Then track_circuit.occupied is true

  Scenario: Unshunted, it follows the report again
    Given shunt() is called
    When unshunt() is called
    Then track_circuit.occupied is false


Feature: A block that is cut into sections

  Background:
    Given the track circuit 1T with the detectors 011T and 021T
    And every detector is reported vacant
    And interlocking.report_delay has passed

  Scenario: It is occupied while any section is
    When 021T is reported occupied
    Then track_circuit.occupied is true

  Scenario: A train that passes from one section to the next leaves no gap
    Given 011T is reported occupied
    When 011T is reported vacant
    And half of interlocking.report_delay has passed
    Then track_circuit.occupied is true
    When 021T is reported occupied
    Then track_circuit.occupied is true

  Scenario: A detector about which nothing is known makes it occupied
    When the report of 021T is lost
    Then track_circuit.occupied is true


Feature: An optical detector at an insulated joint

  Background:
    Given the track circuits 1T and 2T on the two sides of an insulated joint
    And an optical detector at that joint
    And every detector is reported vacant
    And interlocking.report_delay has passed

  Scenario: It holds the block behind a train until the last car has passed
    Given a train has passed from 1T onto 2T
    And the last car is one that no current detector sees
    When the optical detector is reported occupied
    And the detector of 1T is reported vacant
    And interlocking.report_delay has passed
    Then 1T is occupied
    And 2T is occupied

  Scenario: Both blocks follow their own detectors once it is clear
    Given the optical detector is reported occupied
    When the optical detector is reported vacant
    And interlocking.report_delay has passed
    Then 1T is vacant
    And 2T is vacant
```

The features are in the gate: `scenarios/model_track_circuit.cpp` runs them against `src/codeline/model/TrackCircuit.h`.
Two are not: "A block that is cut into sections" and "An optical detector at an insulated joint" need an object that
reads several detectors ([plocher/Codeline#75](https://github.com/plocher/Codeline/issues/75)).

### EXAMPLE: The OS section of switch 829 at CP Corporal

Track circuit `829T1` is an OS section: it covers switch 829 to its fouling points. It is the one track circuit of the block
`829T1`. Its insulated joints are at masts `830WAB`
and `830EAB`, and on main track 1 where `827T1` begins. A sensor appliance reports it.

A train enters the switch. The sensor reports the track occupied, `TR` drops, and
`track_circuit.occupied` becomes `true`. The interlocking then has switch 829
disabled, whoever asks: that is detector locking. The field unit indicates the track
circuit as occupied (`829T1K`), and the office's logic lights a lamp on its track
diagram.

The gaps between the cars of a train are bridged by the sensor appliance, below this
object. The track circuit adds the report delay when the train has left, and the
safety logic adds no delay of its own.

## 11. `Object:SIGNAL`
*The signal masts of one place, and what is asked of them: movement to the left, movement to the right, or stop.*

### ROLE

`signal`: the signal masts of one place that are asked for together (`830`). A signal
is asked for one of three things, and for nothing else:

| Demand | Meaning |
| :--- | :--- |
| `LEFT` | Allow movement to the left. |
| `RIGHT` | Allow movement to the right. |
| `STOP` | Stop all movement. |

In the field unit's logic a signal has:

| Part | What it is |
| :--- | :--- |
| Its demand | `LEFT`, `STOP` or `RIGHT`. |
| A time element | The time that runs when the dispatcher takes a proceed indication away and an oncoming train may already have seen it and committed to it. |
| Its masts | The signal masts that belong to the signal. Each governs movement to the left or to the right. |
| For each mast, its routes | Every route that can be reached from the mast. |
| For each route, its equation | The vital logic of that route, evaluated once in each tick. |

A signal mast is an object of its own ([`Object:MAST`](#40-objectmast)).

**There are two kinds of signal.** The signal does not know who asks, as a switch does
not.

| Kind | Who asks | The routes of a mast | What a proceed indication gives |
| :--- | :--- | :--- | :--- |
| Absolute signal, or home signal | The dispatcher, with a signal lever. | One for each way the switches ahead can lie. | Authority. |
| Automatic block signal | Nobody. It is automatic. | One. There are no switches in it. | Safety information only. The authority comes from the method of operation in force. |

**A mast is one of three kinds**, and the designer states which:

| Kind | What it is | A train that meets it at stop |
| :--- | :--- | :--- |
| `CONTROLLED` | A mast of an absolute signal. A dispatcher or a tower operator works it, and it belongs to an interlocking. | Stays until it clears. |
| `ABSOLUTE` | It works by itself and has no number plate, as at the head block of an APB stretch. | Stays until it clears. |
| `PERMISSIVE` | It works by itself, and a number plate is fixed to it. It can also carry a grade plate, "G". | Stops, and then may go on at restricted speed. With the grade plate it need not stop first. |

![A controlled mast at each limit of an interlocking, permissive masts with plates, and absolute masts at a siding](datamodel/mast-kinds.svg)

**An automatic block signal is the simple case of the same thing.** Its routes hold no
switches, so each mast has one route, and the equation of that route is a function of
the H and D that the signal gets from the block in front of it. H is home, the state of
the block that the signal governs. D is distant, the state of the next signal in front:

| H from the block in front | D from the block in front | The route allows |
| :--- | :--- | :--- |
| Not asserted | | `STOP` |
| Asserted | Not asserted | `APPROACH` |
| Asserted | Asserted | `CLEAR` |

Its own track circuit must be vacant as well, and every hand-thrown switch in its
block locked at `NORMAL`. The signal in turn gives H and D to the
signal in rear of it: H while its own block is vacant and the signal in front gives H
or the direction of a train is remembered, and D while its own mast shows approach or
better. "Remembered" is its directional stick `SR`, below: a train has passed the
signal and is still in its block. The chain begins at the home signals at the two ends of the track, and the
dispatcher works those. So the left, stop and right of an automatic block signal comes
from its H and D, and through them from the dispatcher
([`Cluster:APB`](clusters/README.Clusters.md#clusterapb)).

**A switch in the block does not choose a route. The request to unlock it takes H
away in both directions and occupies its track circuit.** A hand-thrown switch in the block, such as the switch of a spur, leads to
no second route of the signal, so the mast still has one route. The H of the block, in
each direction, needs the switch proven at `NORMAL` with its switch lock in place and
no release of it requested. When a crew requests the release, both signals that govern
the block lose H and show `STOP`, and a change of the direction of traffic on single
track does not bring H back. The lock opens only after that, when those signals are at
stop and no time is running ([`Object:INTERLOCKING`](#9-objectinterlocking)). The track circuit that covers the switch reads occupied as well
([`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)), so the dispatcher sees it. Both
end when the switch is locked again at `NORMAL`.

On single track the chain tumbles the opposing signals down to `STOP` from one end of
the track to the other, and it lets a following train advance behind the first on the
intermediate signals ([`Object:INTERLOCKING`](#9-objectinterlocking), "H and D are
what one place tells the next").

### COMPOSED CLUSTERS

- [`Cluster:SIGNAL`](#clustersignal) *(required)*

### BEHAVIOR

The terms of a signal. `L` and `R` are its two directions, and a signal that has masts
for one direction has the terms of that direction only:

| Term | Kind | Asserted when |
| :--- | :--- | :--- |
| `LHS`, `RHS` | Written | The signal is asked to allow movement to the left, to the right. |
| `FL` | Written | The signal is fleeted. |
| `RC`, one for each route | Input | The interlocking consents to this route: it is lined and available ([`Object:ROUTE`](#12-objectroute)). |
| `TP` | Input | The OS section is vacant: the first track circuit that a train enters when it passes a mast of the signal. Which track circuit that is, for the route that is lined, is the interlocking's choice. |
| `LAR`, `RAR` | Input | The approach is vacant: the track in rear of the mast that is lined, from which a train can have seen its indication. |
| `LD`, `RD` | Input | What is in front of the route that is lined shows approach or better. |
| `LRC`, `RRC` | Computed | The interlocking consents to a route of this direction. |
| `LAS`, `RAS` | Computed | The approach stick: nothing of this direction is cleared, and what was cleared is released. |
| `LGP`, `RGP` | Computed | Every mast of this direction is proven at stop. They are slow to pick up. |
| `TE` | Computed | The time has run. It is a timer. |
| `H`, `D`, one of each for each route | Computed | Home: the route allows better than stop. Distant: it allows better than approach. `H` is slow to pick up where another place gives the H in front of its route. |
| `SR` | Computed | The directional stick, of an automatic block signal only: a train came from the approach and passed the signal while it showed better than stop, and is still in its block. |

A signal owns its masts, as a switch owns its turnout, and it reads their reports. It
knows the routes of each mast, and what each may show. It does not know which
switches a route runs over: the interlocking does.

**`H` and `D` belong to a route, and how a mast expresses them is a separate matter.**
The logic says which route is lined and what it allows. The rulebook's tables say how
the heads of the mast show that (steps 1 to 4 below), and that is the only place where
two schemes of signaling differ:

| Scheme | What the mast tells the engineer | How the heads express the route that is lined |
| :--- | :--- | :--- |
| Route signaling | Which route is lined. The engineer knows the railroad and fits the speed to the route. | A head for each route: the top head for one, the lower head for the other. |
| Speed signaling | What speed to run. The speed is chosen to fit the route that is lined, and the engineer need not know where the train is going. | The aspect of the mast as a whole, by the speed of the route. |

The AAR drawings are route signaling, so they wire one home relay for each head: on a
signal with heads A and C for one direction, `AHR` carries a contact of the switch at
normal and `CHR` one of the switch at reverse. That is one home relay for each route,
and it is the route that the terms here belong to, under either scheme. The
interlocking holds the switch contacts, and it consents to the route.

```
(* commands *)
left():    IF RHS THEN FL := FALSE; END_IF;  LHS := TRUE;  RHS := FALSE;
right():   IF LHS THEN FL := FALSE; END_IF;  LHS := FALSE; RHS := TRUE;
stop():    LHS := FALSE; RHS := FALSE; FL := FALSE;
fleet():   IF signal.kind = ABSOLUTE THEN FL := TRUE; END_IF;
stick():   FL := FALSE;

(* commands that only the interlocking calls *)
allow():   RC := TRUE;     deny():  RC := FALSE;          (* of one route *)
osVacant():              TP  := TRUE;     osOccupied():             TP  := FALSE;
approachVacantLeft():    LAR := TRUE;     approachOccupiedLeft():   LAR := FALSE;
aheadProceedLeft():      LD  := TRUE;     aheadStopLeft():          LD  := FALSE;
(* and the same three pairs for Right *)

(* each tick, in this order. The equations for R are the same with the letters exchanged.
   Each step is done for both directions before the next step is done for either, so
   H reads both sticks as the tick before left them. *)

(* 0. The directional stick, where signal.kind = AUTOMATIC_BLOCK. It is written for a
      mast that governs movement to the left. H is still last tick's: the mast showed
      better than stop, and the train came from its approach. *)
SR := NOT TP AND ((H of its route AND NOT LAR) OR SR);

(* 1. Each route r of each mast that governs movement to the left.
      LAS is still last tick's. *)
H(r)(IN := RC(r) AND LHS AND NOT LAS AND RAS AND NOT TE,
     PT := the wait of r);             (* a TON timer. The wait is twice
                                          interlocking.report_delay for each place that
                                          the H in front of r passes, and nothing where
                                          it passes none *)
D(r) := H(r) AND LD;
(* each mast is commanded what its one route with H gives, through the signal's
   tables: CLEAR for D(r), APPROACH for H(r); with no such route, STOP. At most one
   route of a mast is lined, so at most one has H. *)

(* 2. The direction. *)
LRC := RC of any route to the left;
LSTOP(IN := NOT H of every route to the left, PT := interlocking.report_delay);
                                       (* a TON timer: every mast to the left has been
                                          commanded STOP for the delay *)
LGP := LSTOP AND every mast to the left reports STOP;
LAS := LGP AND NOT (LHS AND LRC)
       AND (LAS          (* it stays released *)
            OR NOT TP    (* a train took the signal *)
            OR LAR       (* no train can have seen the indication *)
            OR TE);      (* the time has run *)

(* 3. The one time element. *)
TE(IN := (NOT LAS OR NOT RAS) AND LGP AND RGP
         AND NOT (LHS AND LRC) AND NOT (RHS AND RRC) AND TP,
   PT := signal.time);                 (* a TON timer; TE reads TRUE when the time has run *)

(* 4. The request. *)
IF NOT TP AND NOT FL THEN                    (* a train took the signal *)
    LHS := FALSE; RHS := FALSE;
END_IF;
IF TP AND ((LHS AND NOT LAS AND NOT LRC) OR (RHS AND NOT RAS AND NOT RRC)) THEN
    LHS := FALSE; RHS := FALSE; FL := FALSE; (* consent was withdrawn, and no train took it *)
END_IF;

(* logical attributes *)
signal.demanded  := LEFT if LHS AND NOT RHS,  RIGHT if RHS AND NOT LHS,  otherwise STOP;
signal.direction := LEFT if H of a route to the left,  RIGHT if H of a route to the right,  otherwise STOP;
signal.timing    := TE.IN AND NOT TE;
signal.fleeting  := FL;
```

What the equations say:

- **A signal clears with two consents.** `left()` is the request, and `allow()` is the
  interlocking's consent for one route. Neither clears a mast alone.
- **A mast clears in two stages.** With the request and the consent, the approach
  stick drops (step 2). The interlocking reads that and disables the switches of the
  route. One tick later `H` is asserted (step 1), if the consent still stands, and the
  consent stands only with the switches disabled
  ([`Object:INTERLOCKING`](#9-objectinterlocking)).
- **Where another place gives the H in front, the second stage waits** (owner,
  2026-12-14: "reasonable - I agree"; at this point it seems correct). `H` of such a
  route is slow to pick up by the wait of the route, which is twice the report delay
  for each place that the H passes.
  In that time the far end hears that this signal was asked, and this end hears if
  the far end was asked too. Why `H` carries the timer, what two ends that ask
  together do, and what is open, is in
  [`Object:INTERLOCKING`](#9-objectinterlocking), "The report delay". Every other
  route has no wait, and its mast clears one tick after the stick drops.
- **A signal that drops is not released at once.** The stick stays down until every
  mast of the direction is proven at stop, and then until a train has taken the
  signal, the approach is vacant, or the time has run.
- **Proven at stop answers the command to stop.** `LGP` picks up only after `H` of
  every route of the direction has been dropped for the report delay, and it drops at
  once. Without the wait, a signal that cleared and dropped again within the delay
  met the mast's report of `STOP` from before it cleared, and was released with the
  mast still showing proceed. The reasoning is that of the switch's proof
  ([`Object:SWITCH`](#2-objectswitch)), and it holds here unchanged: a mast reports
  its commanded state, so after the delay its report is newer than the command.
  `LSTOP` is the timer, and it is not a relay name.
- **The other direction is locked out.** `H` needs the stick of the other direction
  asserted.
- **A direction with no mast can still be asked, and has no other term** (my
  statement). Signal 828 is asked `LEFT` for the route of `830WAB` and has no mast
  for it. Such a direction has no stick and no proof of stop, and both read as
  asserted in the equations of the other direction and of `TE`.
- **The interlocking never consents to one direction while the other is being
  released.** The signal relies on it: with one stick down and a consent for the
  other direction, both sticks are down and `TE` is not fed. Step 3 of the interlocking excludes it,
  because the consent needs the stick of the other direction.
- **A signal holds what it was asked** until `stop()`, a command for the other
  direction, a train that takes it, or a consent that is withdrawn. It does not clear
  again by itself: the dispatcher asks again.
- **A fleeted signal clears again behind each train.** Fleeting is off unless the
  dispatcher turns it on for one signal, with `fleet()`, and `stick()` turns it off:
  a signal that is not fleeted is a stick signal. While `FL` is asserted, a train that
  takes the signal does not end the request. The mast goes to stop under the train, as
  always, and it clears again when the interlocking consents again behind the train.
  Fleeting changes nothing else.
- **Traffic is set by clearing a signal, and the signal has no term for it.** The
  opposing signals are held at stop by the chain of H and D, and the opposing
  direction is locked out while a route is cleared or releasing. That is all the
  safety logic needs. The direction that is in use is shown by a lamp, and the lamp
  is an equation of the office, because an interlocking knows only its side of the
  track between two interlockings ([`Object:OFFICE`](#13-objectoffice)). No traffic
  lever is required. A machine that has one is not described
  ([plocher/Codeline#48](https://github.com/plocher/Codeline/issues/48)).
- **Fleeting lives in the field unit, and the field unit indicates it.** The
  indication is `FLK`, so the dispatcher sees whether the signal will clear again for
  the next train. Fleeting is knocked down by `stop()`, by a command for the other
  direction, by a consent that is withdrawn with no train, and at start.
- **"Stick" names three things.** `stick()` makes the signal a stick signal. `LAS` and
  `RAS` are the approach stick relays. `SR` is the directional stick of an automatic
  block signal. They are not related.
- **`SR` is the direction of traffic of automatic block signaling** (owner,
  2026-12-14; at this point it seems correct). It is what a train was seen to do, and
  not what a dispatcher authorized: the train passed the signal while the mast showed
  better than stop, and `SR` holds while the train is in the signal's block. It
  matters to the signal in rear alone, which gets H through it
  ([`Object:INTERLOCKING`](#9-objectinterlocking)). A train that comes the other way
  enters the block with the mast at stop, so `SR` does not pick up, and the signal in
  rear stays at stop against it.
- **`SR` picks up only with the approach occupied as well** (the planning session's
  reading of the owner's answer of 2026-12-14; at this point it seems correct). The
  mast showing better than stop when its block becomes occupied does not prove that
  the train passed the mast: the train may have entered the block from the far end.
  With the approach occupied at the same moment, it came from the rear. The AAR book
  has this form: 8027A sheet 1, note 2 ("alternate stick circuit for use when 2 track
  circuit pick up is desired"), and the title of sheet 6, "approach pick up of
  directional stick relay". An interlocking's traffic outbound is the first barrier
  against a train from the far end ([`Object:INTERLOCKING`](#9-objectinterlocking)),
  and this is the second.
- **The approach of an automatic block signal is the one block in rear of its mast**
  (owner, 2026-12-14: it "matched my (and your) understanding"; at this point it
  seems correct). The track states it, and the designer states nothing.
  - For the first automatic block signal beyond an interlocking, it is the OS section
    that adjoins its block.
  - Where the approach is not detected, `LAR` is never asserted, and `SR` picks up
    from `H` and the block alone. That is not a mistake in the design. It is harmless
    at the edge of signaled track, because `SR` matters only to the signal in rear,
    and at such an edge there is none to take the H.
- **`SR` picks up only in the tick in which the block is first reported occupied, and
  the approach must be reported occupied in that same tick.** One tick later `H` is
  already dropped. So two things are required of the track and of its detection:
  - The approach adjoins the block, with no undetected track between them.
  - The detection does not release the approach before it reports the block.

  The owner (2026-12-14): "The hysteresis in the detectors will help, but I've seen
  this sort of thing happen on the prototype with a short block and a high speed
  train..." So a detector's release delay is what keeps the approach reported
  occupied in the tick in which the block is first reported occupied. The layout's
  detectors do this (owner, 2026-12-14): "detection (minus possibly a few ms of
  debounce) is immediate, dropout delay is on the order of 1,000ms". The delays
  belong to the detector, below the appliance; the data model fixes no number and
  has no attribute for them, and requires only that the release is not shorter than
  the pick-up. The track circuit object now meets that by itself, whatever is below
  it: its `TR` drops at once and picks up after the report delay
  ([`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)). The miss is known on the prototype too. Where the overlap is missed, `SR` does not pick up,
  and the signals in rear stay at stop until the train has left the block: the
  failure is to the safe side. When
  this is built, a scenario must show it: a single short engine that runs out of an
  OS section into the first automatic block.
- **A train that passes a permissive signal at stop does not pick `SR` up.** The
  signals in rear of it then stay at stop until it has left the block. That is safe,
  and stricter than a following move needs.
- **How `SR` is held is a reading, and one check is not written.** The equation holds
  `SR` on the track circuits of the block, so it ends when the train has left. The
  AAR circuits hold it while the home relay is down (8029A), and coded track gives it
  a release time (8 seconds). They also select each stick over the opposing stick
  dropped (8044A), and warn of both sticks picking up after a track circuit failure
  or the operation of a hand-thrown switch. In this form both cannot pick up while
  the track circuits are true, because a pick-up needs `H`; whether the cross-check
  is needed against a track circuit that fails is not examined. The pick-up circuit
  of 8027A was not traced contact by contact
  ([notes](AREMA/aar-relay-logic.md), "Directional stick relay").
- **A signal has one time element**, whether it has masts for one direction or for
  two. `TE` is one term: a timer that is fed while a direction waits to be released,
  and that is asserted when the time has run. While it is fed, a stick is down, so no
  mast of the signal shows better than stop, in either direction. The time does not
  run while a train is on the OS section.
- **`NOT TE` in `H` is the prototype's check** that the time element is back at rest
  before a signal clears.
- **`TE` is read one tick late.** Steps 1 and 2 come before step 3, so `H` and the
  stick read the `TE` of the tick before: the release comes one tick after the time
  has run. That is to the safe side.
- **At start every term is dropped.** Both sticks are down, so the signal is taken to
  have just dropped: the time runs once the masts report stop, unless the approach is
  vacant.

**The mast clears one tick after the stick drops.** How long a tick is, and whether
that delay matters on a layout, is not examined.

**An automatic block signal has no lever.** Where `signal.kind` is `AUTOMATIC_BLOCK`
the signal has masts for one direction, nobody calls `left()` or `right()`, and the
request of that direction is held asserted. Step 4 does not apply, and step 0 applies
to it alone. Its `TP` is the whole of its own block: the interlocking calls
`osOccupied()` while any track circuit of the block is occupied. Everything else is
the same, with the one route of its mast.

**Most of the time the lever is at stop, and every mast of the signal shows `STOP`.**
With `LEFT` demanded, the equations of every mast that governs movement to the right
resolve to `STOP`, and the other way round.

**A signal does not go from `LEFT` to `RIGHT`, or back, in one step.** The dispatcher
first brings the signal to `STOP`. The masts are proven at stop, and the time element
runs where it must. Only then is the other direction asked. A control that asks a
cleared signal for the other direction puts the signal to stop first, and the request
is kept only while the signal is released
([`Object:INTERLOCKING`](#9-objectinterlocking)). The other controls of the same packet
are judged on their own.

**The indication of a mast is chosen by tables and refined by equations.**

| Step | What happens | Decided by |
| :--- | :--- | :--- |
| 1 | The candidates: the indications that this mast can show. | The form of the mast. It is a table of the rulebook. |
| 2 | For each route from the mast, its equation gives the least permissive indication that every condition along the route allows. | The route's equation and the state of the railroad at this tick. |
| 3 | Across the routes of the mast, the most permissive result is taken. A route that is not lined resolves to `STOP`. | The same. |
| 4 | The result is sent to the mast, which shows it as an aspect. | The mast appliance, by the rulebook's table and its own form. |
| 5 | The mast reports what it was commanded. | The mast appliance. |

The candidates differ widely. A railroad with speed signaling has many indications, and a
western road with route signaling has fewer. A mast of one lower-quadrant semaphore shows
`STOP` and `CLEAR`, and a mast of two shows `APPROACH` as well.

**The table lists whole masts.** An entry is the form of a mast: a searchlight of one
head, a colour light of three, a position light with its lower arm, a dwarf. For each
indication of the rulebook the entry gives the aspect of that form, or none. One
indication has many aspects: Conrail's chart of 1988 shows Clear on a position light, on
colour lights of one, two and three heads, and on a dwarf. The table is not built
([#62](https://github.com/plocher/Codeline/issues/62)).

**A form belongs to a family.** A family is one kind of signal hardware, with the forms
that its rulebook groups it into: colour lights of one, two and three heads; position
lights, high and pedestal; colour position lights, high and dwarf. A railroad has the
families that it was built up with over time, and each stretch has the family of the
company and the years that signaled it. The family of a mast is stated where it stops
being the same for everything below, for the layout, for a subdivision or for the one
mast, and the nearest statement holds. Where none is stated it is the family that the
railroad of the layout chose. A railroad that has had several by the era of the layout
leaves the choice among them to the layout ([File Form](FileForm.md) 3.1, 3.24). The form of a mast is what its family and its
heads give, unless the mast states one: two heads of the colour light family are the form
of two heads. A small lamp beside the main display is a marker and no head, and a mast
that has one states a form that says so.

**The design states the heads of a mast, and the form follows.** The routes from a mast
give the indications that it is required to show. A form qualifies when it has the heads
that the design states and an aspect for each of those indications. The era leaves out
the forms that were made later, and the railroad and the rulebook narrow the rest. An
editor offers the forms that remain, and a simulation shows a default among them. A mast
that no form satisfies is a finding. The builder of a mast chooses its form, inside the
appliance.

**Mapping an indication to an aspect is the mast appliance's own.** The field unit sends
the indication of step 3 and reads the report of step 5. Nothing above the appliance
states an aspect, a colour or the position of an arm
([`Cluster:MAST`](clusters/README.Clusters.md#clustermast)).

**In the usual case one mast of the signal shows something other than `STOP`**, for
one route, as the switches lie. What it shows depends on the railroad at that moment
and on other traffic.

**A mast reports its commanded state**, as an MQTT mast of JMRI does. The signal is
proven at stop by that report ([`Object:INTERLOCKING`](#9-objectinterlocking),
requirements 7 and 9).

```gherkin
Feature: A signal about which nothing has been asked

  Background:
    Given a signal created with:
      | attribute   | value |
      | signal.id   | 2     |
    And a mast that governs movement to the left
    And a mast that governs movement to the right

  Scenario: It asks for stop, and every mast shows stop
    Then signal.demanded is STOP
    And every mast of the signal is commanded STOP


Feature: A signal that the dispatcher works

  Background:
    Given a signal created with:
      | attribute   | value    |
      | signal.id   | 2        |
      | signal.kind | ABSOLUTE |
    And a mast that governs movement to the left
    And a mast that governs movement to the right

  Scenario: A demand to the left holds every mast to the right at stop
    When left()
    Then signal.demanded is LEFT
    And every mast that governs movement to the right is commanded STOP

  Scenario: A demand to the right holds every mast to the left at stop
    When right()
    Then signal.demanded is RIGHT
    And every mast that governs movement to the left is commanded STOP

  Scenario: Stop holds every mast at stop
    Given left()
    When stop()
    Then signal.demanded is STOP
    And every mast of the signal is commanded STOP
```

```gherkin
Feature: A signal clears with two consents

  Background:
    Given a signal created with:
      | attribute   | value    |
      | signal.id   | 2        |
      | signal.kind | ABSOLUTE |
    And a mast 2LA that governs movement to the left, with one route
    And a mast 2RA that governs movement to the right, with one route
    And every mast reports STOP
    And osVacant()
    And approachVacantLeft()
    And approachVacantRight()

  Scenario: The request alone does not clear the mast
    When left()
    Then signal.direction is STOP

  Scenario: The consent alone does not clear the mast
    When allow() of the route of mast 2LA
    Then signal.direction is STOP

  Scenario: With both, the stick drops first and the mast clears a tick later
    Given left()
    When allow() of the route of mast 2LA
    Then signal.LAS is UNASSERTED
    And signal.direction is STOP
    When a tick passes
    Then signal.direction is LEFT
    And mast 2LA is commanded APPROACH

  Scenario: What is in front raises it to clear
    Given left()
    And allow() of the route of mast 2LA
    When aheadProceedLeft()
    Then mast 2LA is commanded CLEAR

  Scenario: A train that takes the signal ends the request
    Given mast 2LA shows APPROACH
    When osOccupied()
    And deny() of the route of mast 2LA
    Then signal.demanded is STOP
    And signal.timing is false

  Scenario: A consent withdrawn with no train ends the request
    Given mast 2LA shows APPROACH
    When deny() of the route of mast 2LA
    Then signal.demanded is STOP

  Scenario: Taken away with the approach vacant, it is released when the mast reports stop
    Given mast 2LA shows APPROACH
    When stop()
    And interlocking.report_delay has passed
    And mast 2LA reports STOP
    Then signal.LAS is ASSERTED
    And signal.timing is false

  Scenario: A report of stop that is older than the command is not taken as proof
    Given left()
    And allow() of the route of mast 2LA
    And two ticks pass
    When stop() before mast 2LA has reported anything new
    Then signal.LGP is UNASSERTED
    And signal.LAS is UNASSERTED
    When mast 2LA reports APPROACH before interlocking.report_delay has passed
    And interlocking.report_delay has passed
    Then signal.LGP is UNASSERTED
    When mast 2LA reports STOP
    Then signal.LGP is ASSERTED

  Scenario: Taken away with the approach occupied, the time runs
    Given mast 2LA shows APPROACH
    And approachOccupiedLeft()
    When stop()
    And interlocking.report_delay has passed
    And mast 2LA reports STOP
    Then signal.timing is true
    And signal.LAS is UNASSERTED
    When signal.time has passed
    Then signal.LAS is ASSERTED

  Scenario: While the time runs, the other direction does not clear
    Given the time of the signal is running
    When right()
    And allow() of the route of mast 2RA
    Then signal.direction is STOP
```

```gherkin
Feature: A signal onto track whose H another place gives

  Background:
    Given a signal created with:
      | attribute   | value    |
      | signal.id   | 2        |
      | signal.kind | ABSOLUTE |
    And a mast 2LA that governs movement to the left, with one route
    And the wait of that route is twice interlocking.report_delay
    And every mast reports STOP
    And osVacant()
    And approachVacantLeft()
    And allow() of the route of mast 2LA
    And left()

  Scenario: The stick drops at once, and the mast clears only after the wait
    Then signal.LAS is UNASSERTED
    When a tick passes
    Then signal.direction is STOP
    When twice interlocking.report_delay has passed
    Then signal.direction is LEFT

  Scenario: A consent that is withdrawn in the wait, with the approach vacant, releases the stick and leaves the request
    When deny() of the route of mast 2LA before the wait has passed
    Then signal.LAS is ASSERTED
    And signal.demanded is LEFT
    And mast 2LA was never commanded better than STOP

  Scenario: A consent that is withdrawn in the wait, with the approach occupied, ends the request, and the time runs
    Given approachOccupiedLeft()
    When deny() of the route of mast 2LA before the wait has passed
    Then signal.demanded is STOP
    And signal.timing is true
    And mast 2LA was never commanded better than STOP
```

```gherkin
Feature: An automatic block signal

  Background:
    Given a signal created with:
      | attribute   | value           |
      | signal.id   | 12              |
      | signal.kind | AUTOMATIC_BLOCK |
    And a mast that governs movement to the left
    And the track circuit of its block is vacant

  Scenario: Without H from the block in front, the mast shows stop
    When the block in front gives (H) (D)
    Then the mast is commanded STOP

  Scenario: With H and without D, the route allows approach
    When the block in front gives H (D)
    Then the route of the mast allows APPROACH

  Scenario: With H and D, the route allows clear
    When the block in front gives H D
    Then the route of the mast allows CLEAR

  Scenario: A train in its own block holds the mast at stop
    Given the block in front gives H D
    When the track circuit of its block is occupied
    Then the mast is commanded STOP

  Scenario: The request to unlock a switch in the block takes H away
    Given a hand-thrown switch in the block in front, locked at NORMAL
    And the block in front gives H D
    When a crew requests the release of its lock
    Then the block in front gives (H) (D)
    And the track circuit that covers the switch is occupied
    And the mast is commanded STOP

  Scenario: H returns when the switch is locked again at normal
    Given a hand-thrown switch in the block in front that is unlocked
    When the switch is locked at NORMAL
    Then the track circuit that covers the switch is vacant
    And the block in front gives H
```

What the interlocking tells an automatic block signal, for the one route of its mast
`m`:

```
allow() of the route of m  while  H from the block in front
                     AND TR of the track circuit of its own block
                     AND each hand-thrown switch in the block: NWC AND NOT WLK,
                         and no release of its lock requested;
aheadProceed  while  D from the block in front;
```

The features for an absolute signal's step 2, and for the release with the time
element, are in [`Object:ROUTE`](#12-objectroute).

The features are in the gate: `scenarios/model_signal.cpp` runs them against `src/codeline/model/Signal.h`. Two are not:
"The request to unlock a switch in the block takes H away" and "H returns when the switch is locked again at normal" need
the block in front, which gives the H ([plocher/Codeline#75](https://github.com/plocher/Codeline/issues/75)).

### EXAMPLE: Signal 830 at CP Corporal

Signal 830 governs switch 829, where main track 1 and main track 2 from Christopher,
to the left, join into the single track to Sargent, to the right. It has two masts:

| Mast | Stands on | Governs movement | Its route |
| :--- | :--- | :--- | :--- |
| `830WAB` | The single track | To the left | To main track 1, with switch 829 normal, and on over switch 827. |
| `830EAB` | Main track 2 | To the right | To the single track, with switch 829 reverse. |

The mast on main track 1, `828EA`, stands beyond switch 827 and is a mast of signal
828. Its route to the single track passes switch 829 normal and needs both signals at
right ([`Object:ROUTE`](#12-objectroute), example).

The lever stands at stop, and both masts show `STOP`.

The dispatcher wants an eastward train to leave main track 2. Switch 829 is proven at
reverse. The dispatcher moves lever 830 to right and presses CODE: `right()` asserts
`RHS`. Mast `830WAB` governs movement to the left, so it stays at `STOP`. The
interlocking has allowed the route of `830EAB`, whose terms are all met, so `H` of
that route is asserted and `830EAB` shows the most that the single track ahead
allows. Had signal 828 been at right as well, `828EA` would still show `STOP`: its
route needs switch 829 normal, and the interlocking denies it.

---

## 12. `Object:ROUTE`
*The signal-protected track from one signal mast to the next, and the equation that says what the mast may show for it.*

### ROLE

`route`: the track that one signal mast governs for one way the switches can lie, from
that mast to the next signal mast in the same direction (`830WAB` to main track 1). A
route is computed from the track and the signals. Nobody draws it and nobody asks for
it: a dispatcher asks a signal ([`Object:SIGNAL`](#11-objectsignal)), and each mast of
that signal has its routes.

The words, as this catalog uses them:

| Word | Meaning |
| :--- | :--- |
| Signal | What one signal lever works: `LEFT`, `STOP` or `RIGHT`, for the signal masts of one place. |
| Signal mast | One of the masts that the signal works. It governs movement in one direction. |
| The routes of a signal mast | One route for each way the switches in front of the mast can lie. Each has an equation. |
| What the mast shows | The result of evaluating all of its routes. All but one give `STOP`, because their switches lie against them. The one that is lined gives what its track circuits and the signals in front allow. |

**A route is a list of route sections, in order, and a tail.** A route section is not a section of track
([`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)).

| Part | What it holds |
| :--- | :--- |
| A section | One signal on the way, with the position that the route needs of it (`LEFT` or `RIGHT`), the switches it governs with the position the route needs of each, the locks that must be locked, and its track circuits. |
| The tail | The H and D that the route gets from what is in front of it: the next signal mast, or the block of an automatic block signal. At the end of signaled track nothing gives them. Where the route leads onto a single block between two interlockings, H is `TR` of each track circuit of that block that the route's own interlocking reads, and the H given from the far end ([`Object:INTERLOCKING`](#9-objectinterlocking)). Where another place gives that H, the route has a wait: `H` of the route is slow to pick up by it ([`Object:INTERLOCKING`](#9-objectinterlocking), "The report delay"). |

**A route that leaves signaled track ends where the dark track begins.** At this point it seems correct that the end of
signaled track is its tail, and that the dark track beyond is not followed (owner, 2026-12-25): no switch of it is in the
route, and one route stands for all of it. A switch that the dispatcher works or releases has an OS section, and one that lacks it is
reported at the switch (owner, 2026-12-25; [`Object:SWITCH`](#2-objectswitch)). Dark track is track that no track circuit covers ([`Object:SECTION`](#33-objectsection)).
What H, D and the mast then are is in [`Object:INTERLOCKING`](#9-objectinterlocking).

**A route is written over every switch of its way.** At this point it seems correct that an absolute signal gives authority for every possible route that
leads from it, over all switches, and that who works a switch and how it moves make no difference to the mast (owner, 2026-12-26). So a mast leads a train from
main track into an industry over a `LOCKED` switch.

At this point it seems correct that while a locked switch is released the masts at its common end and at its normal end are at stop, over every route (owner, 2026-12-26).
The dispatcher has no control of the position of a released switch, so stop is the one safe indication for the main track. The crew that asks for the release also asks for
authority to pass the mast at stop, and the dispatcher gives it to that crew alone. The mast at the reverse end leads the crew's own train out, and can clear over the
reverse end while the switch is released (owner, 2026-12-18; [`Object:INTERLOCKING`](#9-objectinterlocking), "What the equations say").

**An edge can be the end of signaled track.** At this point it seems correct that a route which meets an edge on detected track
has that end as its tail where `leads to` of the edge is none or a subdivision (owner, 2026-12-25). Where the edge states no `leads to`, the
designer has not said what is beyond: the way is no route, and the mast has a finding ([`Object:EDGE`](#42-objectedge)).

The first section of a route is that of the mast's own signal. A route has a further section for
each signal whose switches it runs over before it meets the next mast. That is each signal with a mast whose insulated
joint leads into a track circuit that the route crosses:

| Where one section meets the next | The route |
| :--- | :--- |
| A signal mast stands there | Ends at that mast. The mast's state is the tail of the route. |
| No signal mast stands there | Runs on. The terms of the next section are terms of this route as well. |

**The sections are why a route releases behind a train piece by piece.** Each switch
can have its own signal and its own track circuit, so a
route over several switches is several sections. When the rear of a train clears the
track circuit of one section, the switches of that section come free, while the
sections in front of the train stay held. This sectional release is not a separate
rule. It follows from how the track is divided.

A signal can lack a mast for one direction, where two switches are too close for one.
Its function then passes to the mast in rear, and that is a route of two sections.

**The equation of a route** is evaluated once per tick. Every term must hold:

| Term | Holds when |
| :--- | :--- |
| Each signal of the route | It is at the position that the route needs. |
| Each switch | It is proven where the route needs it. A switch that is in motion or out of correspondence is proven at neither end. |
| Each lock | The switch lock is in place: the switch is not in local hands (`NOT WLK`): it is not given to a crew, and its turnout is not out of service. A route that meets a locked switch at its reverse end has no lock term for it. |
| Each track circuit | It is vacant. |
| Each opposing signal mast | Its signal is not asked for that direction, the mast is proven at stop, and what it cleared is released. |
| The time element of each signal of the route | It is at rest. |
| H from what is in front | It is asserted. |

When every term holds, the route allows `APPROACH`. With D from what is in front as
well, it allows `CLEAR`. When any term fails, it allows `STOP`. The signal's tables
turn that into the indication of the mast (`Object:SIGNAL`, steps 1 to 4).

**A route has a ceiling.** It is the most that the route may ever allow, and it is
computed with the route, from the track. What the route allows at a given moment is
the less permissive of the two: what its terms give at this tick, and its ceiling.

| Contribution to the ceiling | From |
| :--- | :--- |
| A word for each switch the route passes, in the position it passes it | `switch.ceiling.normal` or `switch.ceiling.reverse`, as drawn. |
| A word for the method of operation of the track it passes | The reference table of methods: yard limits give `RESTRICTING`, CTC gives nothing. |
| A word from a heuristic of the generator | What the generator knows of the track, such as the speed of a switch's diverging path, or the class of a track ([Data Model](DataModel.md#speed) 3.4). The table of heuristics is not filled ([#37](https://github.com/plocher/Codeline/issues/37)). |

The ceiling is the least permissive contribution, by the `permissiveness` reference
table, and `CLEAR` where there is none. The words of the ceiling carry the speed
(`MEDIUM_CLEAR`, `SLOW_APPROACH`), so speed signaling needs no other fact of the route:
the rulebook's table reads what the route allows.

**The opposing signal masts are terms.** An opposing signal mast is a mast of a signal
of the route that governs the other direction over the same track, or a mast with a route over the other track
of a crossing ([`Object:CROSSING`](#19-objectcrossing)). Where the two masts are
of one signal, the routes of the other need the signal at the other position, and one signal is at one position,
so those routes give `STOP`. The equation does not rely on that. It needs each opposing mast proven at
stop by its report and released, as it needs every other term
([`Object:INTERLOCKING`](#9-objectinterlocking), step 3).

**A mast in front, or no mast, is not the same thing for a train.** The terms are the
same and the result differs. With a mast between two sections, an occupied second
section holds that mast at `STOP`, and the mast in rear allows `APPROACH` up to it.
With no mast there, the occupied track circuit is a term of the one route, and the
mast in rear allows `STOP`.

**A route is in one of five states**, and the state says which locks it holds. The
state is not stored. It is read off the terms of the route, of its signal `S` in the
route's direction, and of its switches:

| State | In the terms | Locks held | It leaves the state when |
| :--- | :--- | :--- | :--- |
| Idle | The request of `S` is dropped, its stick is asserted, and none of its track circuits is occupied. | None. | Its signal is asked for its direction. |
| Aligning | The request is asserted, `RC` of the route is not, and the stick is still asserted: a switch that was asked for with it is still moving to the end the route needs. | None. The switches move under their own demands. | The interlocking consents, and it is cleared. Or the switches have finished and there is still no consent: the interlocking calls `stop()`, and it is idle. |
| Cleared | The request and `RC` of the route are asserted, and the stick is dropped. | Each of its switches is disabled. | A train enters it, or its mast is put to `STOP`. |
| Occupied | `RC` of the route is dropped, the stick is asserted, and a track circuit of the route is occupied. | Each switch whose track circuit, or one in rear of it, is occupied. They release in order behind the train. | The train is clear of the route. |
| Releasing | `RC` of the route is dropped, and the stick is dropped. | The same, until the mast is proven at stop, and then, where the approach is occupied or not known, until the time of the signal has run. | The stick is asserted again. |

The **approach** of a route is the track in rear of its mast, from which a train can
already have seen a proceed indication. At start every route is releasing
([`Object:INTERLOCKING`](#9-objectinterlocking), requirements 7 to 10 and 14). The
time element is the signal's: one runs for the lever, and the route that was cleared
waits on it.

**The signals of a route stand and fall together.** For a route of more than one
section:

- **When any signal of the route goes to `STOP`, the mast goes to `STOP`.** The route
  of `830WAB` needs signal 828, so putting 828 to stop drops `830WAB` as surely as
  putting 830 to stop does, and the route releases.
- **While the time of any signal of the route runs, the route allows `STOP`.** The
  direction does not matter: a signal whose time runs is at stop, and what it locks
  stays locked until the time has run. With `828TEK` indicated, `830WAB` does not
  clear over switch 827.
- **The time of the route's own release runs on the signal that governs its mast**,
  and is indicated there (`830TEK`), whichever of its signals was put to stop. It is
  the approach of that mast that decides whether the time must run.

### TYPES

A route is a named type, not an object with clusters. It has no commands, and nothing
addresses it. Its parts are computed, and its terms are owned by the signal, the
switches, the locks and the track circuits that it names.

| Type | Fields |
| :--- | :--- |
| `Route` | `mast`: the signal mast it starts at. `direction`: `LEFT` or `RIGHT`. `sections`: an ordered list of `RouteSection`, the first being that of the mast's own signal. `approach`: the track circuits in rear of its mast from which a train can have seen the indication, computed from the track, the same for every route of the mast, and none where that track is not detected. `tail`: what is in front, which gives H and D. `wait`: how long `H` is slow to pick up: twice `interlocking.report_delay` for each place that the H in front passes, counted from the track, and nothing where it passes none ([`Object:INTERLOCKING`](#9-objectinterlocking), "The wait of a route"). `ceiling`: the most that the route may ever allow. |
| `RouteSection` | `signal`, and the position the route needs of it. `switches`: each with the end the route needs. `locks`: the switch locks that must be in place; step 3 of the interlocking reads the lock of every switch of the section, so this field names no switch beyond those. `track_circuits`. |
| `RouteState` (`IDLE` \| `ALIGNING` \| `CLEARED` \| `OCCUPIED` \| `RELEASING`) | The state of a route, below. It is read off the terms of the mast, the signal and the switches; nothing stores it. |

### BEHAVIOR

**The equation of a route** is the interlocking's consent to it: step 3 of
[`Object:INTERLOCKING`](#9-objectinterlocking), "The vital logic, as equations". Each
line of that equation is one kind of term of the ROLE. Its three terms, `RC`, `H` and `D`, are held by the signal of its mast. What it
allows is its `H` and `D`, which the signal computes from the consent, its own
request and its stick ([`Object:SIGNAL`](#11-objectsignal)).

The features state the behavior in the words of the objects.

```gherkin
Feature: The equation of a route of two sections

  Background:
    Given a route from mast 830WAB with the sections:
      | signal | position | switches   | locks | track circuits |
      | 830    | LEFT     | 829 NORMAL |       | 829T1          |
      | 828    | LEFT     | 827 NORMAL | 827   | 827T1          |
    And signal 830 is at LEFT and signal 828 is at LEFT
    And switch 829 and switch 827 are proven at NORMAL
    And lock 827 is locked
    And 829T1 and 827T1 are vacant
    And the opposing masts 830EAB and 828EA are proven at stop

  Scenario: With H and without D from what is in front, it allows approach
    When what is in front gives H (D)
    Then the route allows APPROACH

  Scenario: With H and D, it allows clear
    When what is in front gives H D
    Then the route allows CLEAR

  Scenario: Without H, it allows stop
    When what is in front gives (H) (D)
    Then the route allows STOP

  Scenario: Its own signal at stop holds it at stop
    Given what is in front gives H D
    When signal 830 is at STOP
    Then the route allows STOP

  Scenario: The signal of its second section at stop holds it at stop
    Given what is in front gives H D
    When signal 828 is at STOP
    Then the route allows STOP

  Scenario: While a switch asked for with it is moving, the route is aligning
    Given what is in front gives H D
    And switch 829 was asked for NORMAL in the same packet and is reported IN_TRANSIT
    Then the route is aligning
    And the route allows STOP
    When switch 829 is proven at NORMAL
    Then the route is cleared

  Scenario: A switch that is not proven holds it at stop
    Given what is in front gives H D
    When switch 829 reports neither end
    Then the route allows STOP

  Scenario: The time of the signal of its second section holds it at stop
    Given what is in front gives H D
    When the time of signal 828 is running
    Then the route allows STOP

  Scenario: An opposing mast that is not proven at stop holds it at stop
    Given what is in front gives H D
    When mast 828EA does not report STOP
    Then the route allows STOP

  Scenario: An open lock holds it at stop
    Given signal 830 is at STOP and the route is idle
    And lock 827 is unlocked
    And what is in front gives H D
    When signal 830 is asked LEFT
    Then the route allows STOP

  Scenario: A lock is not opened under a route that is cleared
    Given what is in front gives H D
    When the release of lock 827 is asked for
    Then lock 827 is locked
    And the route allows CLEAR

  Scenario: A train in its second section holds it at stop
    Given what is in front gives H D
    When 827T1 is occupied
    Then the route allows STOP


Feature: A route that leaves signaled track

  Background:
    Given mast 8WA of signal 8, which governs switch 7
    And 7T1 covers switch 7
    And the track past the reverse end of switch 7 is dark beyond an insulated joint with no mast

  Scenario: It ends where the dark track begins
    Then mast 8WA has a route over switch 7 REVERSE with the track circuit 7T1
    And the tail of that route is the end of signaled track
    And the design has no finding on mast 8WA

  Scenario: Dark track that branches is one route
    Given switch 3 in the dark track, whose ends lead to two industries
    Then mast 8WA has one route over switch 7 REVERSE
    And switch 3 is in no route

  Scenario Outline: On detected track it ends at an edge that says what is beyond
    Given the track past the joint is detected and ends at an edge that leads to <beyond>
    Then mast 8WA has a route over switch 7 REVERSE
    And the tail of that route is the end of signaled track
    And the design has no finding on mast 8WA

    Examples:
      | beyond        |
      | none          |
      | a subdivision |

  Scenario: An edge that does not say what is beyond ends no route
    Given the track past the joint is detected and ends at an edge that states no leads to
    Then mast 8WA has no route over switch 7 REVERSE
    And the design has a finding whose item is mast 8WA

  Scenario: A dispatcher's switch with no track circuit is the fault, and the route waits for it
    Given the dark track holds switch 9, whose switch.authorization is DISPATCHER
    And switch 9 states that it has no track circuit
    Then the design has a finding whose item is switch 9
    And mast 8WA has no route over switch 7 REVERSE

  Scenario: A joint with nothing beyond it is a design that is not done
    Given the insulated joint has nothing on its far side
    Then mast 8WA has no route over switch 7 REVERSE
    And the design has a finding whose item is mast 8WA


Feature: The locks of a route

  Background:
    Given the route from mast 830WAB of the feature above
    And what is in front gives H D
    And mast 830WAB shows CLEAR

  Scenario: A cleared route holds its switches
    Then the route is cleared
    And switch.enabled of 829 is false
    And switch.enabled of 827 is false

  Scenario: A train that enters puts the mast at stop, and the route holds
    When 829T1 is occupied
    Then mast 830WAB is commanded STOP
    And the route is occupied
    And switch.enabled of 829 is false

  Scenario: The locks release behind the train, section by section
    Given 829T1 is occupied
    And 827T1 is occupied
    When 829T1 is vacant
    Then switch.enabled of 829 is true
    And switch.enabled of 827 is false

  Scenario: Taken away with the approach vacant, it releases when the mast is proven at stop
    Given the approach of the route is vacant
    When signal 830 is put to STOP
    And mast 830WAB reports STOP
    Then the route is idle
    And switch.enabled of 829 is true

  Scenario: Taken away with the approach occupied, it holds until the time has run
    Given the approach of the route is occupied
    When signal 830 is put to STOP
    And mast 830WAB reports STOP
    Then the route is releasing
    And switch.enabled of 829 is false
    When the time of signal 830 has run
    Then the route is idle

  Scenario: The signal of its second section put to stop drops the mast, and the time runs on 830
    Given the approach of the route is occupied
    When signal 828 is put to STOP
    Then mast 830WAB is commanded STOP
    When mast 830WAB reports STOP
    Then the route is releasing
    And the time of signal 830 is running

  Scenario: A mast that never reports stop holds the locks
    When signal 830 is put to STOP
    Then the route is releasing
    And switch.enabled of 829 is false


Feature: A fleeted signal

  Background:
    Given the route from mast 830WAB of the feature above
    And what is in front gives H D
    And fleet() of signal 830
    And mast 830WAB shows CLEAR

  Scenario: The mast goes to stop under the train, and the demand stays
    When 829T1 is occupied
    Then mast 830WAB is commanded STOP
    And signal.demanded of 830 is LEFT

  Scenario: It clears again when the interlocking consents again
    Given a train has taken the route and is clear of it
    When what is in front gives H D
    Then mast 830WAB shows CLEAR

  Scenario: A coded stop ends the demand and knocks fleeting down
    When signal 830 is put to STOP
    Then signal.demanded of 830 is STOP
    And signal.fleeting of 830 is false

  Scenario: The indication follows the field unit, not the toggle
    Then the indication for signal 830 is FLEET
    When signal 830 is put to STOP
    Then the indication for signal 830 is (FLEET)

  Scenario: Without fleeting, the train ends the demand
    Given stick() of signal 830
    When 829T1 is occupied
    Then signal.demanded of 830 is STOP


Feature: A route at start

  Scenario: It is releasing
    Given a route about which nothing is known
    Then the route is releasing
```

The features are in the gate: `scenarios/model_route.cpp` runs them against `src/codeline/model/Route.h` and
`src/codeline/model/Interlocking.h`. "A route that leaves signaled track" is not: it is about how a route is computed
from the track, and in `src/codeline/model/` a route is written by hand.

### EXAMPLE: Mast `830WAB` at CP Corporal

At CP Corporal the double track from Christopher becomes the single track to Sargent.
Signal 830 governs switch 829, where the two main tracks join. Signal 828 governs
switch 827, where the industry track of the beet loader leaves the main track, and 827
is normally locked for the main track. The two switches are close together, so signal
828 has no westward mast on the main track. Mast `830WAB` does that work.

A westward train from Sargent passes `830WAB`, takes switch 829 normal and switch 827
normal, and goes on toward Christopher. The route of `830WAB` for that has two
sections and a tail:

| | Signal | Switches | Locks | Track circuits |
| :--- | :--- | :--- | :--- | :--- |
| Section 1 | 830 at `LEFT` | 829 at `NORMAL` | | `829T1` |
| Section 2 | 828 at `LEFT` | 827 at `NORMAL` | 827 locked | `827T1` |
| Tail | H and D from Christopher, for the track between the two control points | | | |

Signal 828 can be left at `LEFT`. It is turned only for a move to or from the beet
loader, and in ordinary work the dispatcher turns signal 830 alone. Both signals
indicate when `830WAB` clears (`830WGK`, `828WGK`), because the route needs both.

A train from the beet loader to main track 1 runs over 827 alone, so its route has one section and needs 828 only. Signal
830 can be at stop, or at right for another train.

![The masts of signal 828 lead into the section of switch 827, and those of signal 830 into the section of switch 829](datamodel/signal-governs.svg)

What `830WAB` shows, with both signals at `LEFT`, both switches proven and both track
circuits vacant:

| From Christopher | `830WAB` allows |
| :--- | :--- |
| No H: the track between is occupied | `STOP` |
| H, no D: the track between is vacant, and Christopher's mast is at `STOP` | `APPROACH` |
| H and D: the track between is vacant, and Christopher's mast shows approach or better | `CLEAR` |

**Signal 828 is put to stop while `830WAB` shows clear and a train is on its
approach.** Both signals are at `LEFT`, which at Corporal is westward. The terms are
those of the two signals and the two switches:

| Step | What happens | Terms |
| :--- | :--- | :--- |
| 1 | The control for 828 at `STOP` is acted on. | `signal.demanded` of 828 is `STOP`. |
| 2 | The route of `830WAB` has lost a term. | The interlocking calls `deny()` of the route. Its `H` drops, and `830WAB` is commanded `STOP`. |
| 3 | The consent of 830 was withdrawn, and no train took the signal. | 830 drops its own request: `signal.demanded` of 830 is `STOP`. Both `830WGK` and `828WGK` go out. |
| 4 | `830WAB` reports `STOP`. | `LGP` of 830 is asserted. |
| 5 | The approach of `830WAB` is occupied and the train has not entered. | `LAR` and `TP` of 830 leave `LAS` dropped. The timer `TE` of 830 is fed: `signal.timing` is `true`, and `830TEK` is indicated. |
| 6 | While the time runs. | With `LAS` of 830 dropped, the interlocking keeps 829 and 827 disabled: neither switch moves, and the lock of 827 is not released. It consents to no mast for the other direction. |
| 7 | The time has run. | `TE` of 830 is asserted, and `LAS` with it. The interlocking enables 829 and 827, and the route is idle. |

Signal 828 has no westward mast on the main track, so it has no approach of its own
there and `828TEK` is not indicated. Switch 827 and its lock are held through the
release of 830. If the track plan had a track circuit and a mast between the two
switches, 828 would have its own release and its own time for that mast.

If a mast `828WA` stood between the two switches, the same track would be two routes.
The route of `830WAB` would be section 1, and its tail would be the state of `828WA`.
The route of `828WA` would be section 2, with the tail from Christopher.

### EXAMPLE: Mast `830EAB` at CP Corporal

`830EAB` stands on main track 2 and governs movement to the right, onto the single
track. It has one route, of one section: signal 830 at `RIGHT`, switch 829 at
`REVERSE`, and track circuit `829T1`. Its tail is the H and D of the single track
toward Sargent.

## 13. `Object:OFFICE`
*What issues the control demands of a territory and shows their results.*

### ROLE

`office`: what issues the control demands of its territory ([Data Model](DataModel.md) 3.5) and shows their results, in the forms that the
[Code Line Interface](codeline/README.CodeLine.md#1-the-code-line-is-a-reflection-of-the-panel) 1 gives. An office is the levers and lamps of its interlockings
moved away from them, and joined to their field units by a code line ([Data Model](DataModel.md) 3.5, "The tower, pulled apart"). It holds the controls of its stations (for each
station a column or more of switch, signal and lock controls, and one CODE button) and
the office's end of the code line.

The office's logic is thin. It decides nothing about safety, and it holds no state
about the railroad except the indications as it last received them. It does three
things:

| When | What the office does |
| :--- | :--- |
| CODE of a station is pressed | It reads the levers of that station, makes the station's control packet from them, and sends it. |
| An indication packet of a station arrives | It keeps the indications. At each tick it sets every lamp of the station from them, and from where the levers stand. |
| Optional | One stroke of a bell when an OS section becomes occupied. A lamp that shows activity on the code line. |

**A lever position is wired to a control, and an indication to a lamp.** That wiring
is the office's provisioning: each lever position refers to the control it states, or the several that a position of a
selector states ([`Object:SELECTOR`](#17-objectselector)), and
each lamp refers to the indication it shows. The controls and the indications of a station
follow by rule from what the field unit works
([Code Line Interface](codeline/README.CodeLine.md) 7), so a control with no lever is
sent unasserted, and an indication with no lamp is not shown.

**An indication of track exists where a lamp of the model board shows it.** What is indicated is a block, and never a
track circuit below it ([`Object:BLOCK`](#34-objectblock)). A block
does not say whether the dispatcher sees it. The lamp says it: a track lamp
**shows** one block. There are three cases:

| Track | Its lamp | What is indicated |
| :--- | :--- | :--- |
| An OS section | Follows by rule. Every OS section has a lamp. | Its block (`829T1K`). |
| Signaled track between two interlockings | Follows by rule: one lamp for the track between them, and a traffic lamp for each direction. | Each block of that track, by the interlocking that reads it (`832TK`). Nothing more is indicated where it is an automatic block, and nothing for traffic. |
| Any other block | Only where the designer places a lamp. | The block that the lamp names. |

A block that no lamp shows has no indication. The interlocking reads it for
its locking and its signals all the same.

The track of several track circuits at one field unit is one block made
of them, and the field unit sends one indication for it. The arrival lamp at
Watsonville shows the staging ladder as the block `841T`, and the departure lamp shows
`843T`.

**The track between two interlockings is shown as one piece.** Where it is an
automatic block, the block follows from the track, and the designer can name it
([`Object:AUTOMATIC_BLOCK`](#16-objectautomatic_block)); a single block is shown the
same way. The dispatcher needs to know
whether a train is using the block, not which track circuit it is on, so the block has
one lamp, and the lamp states the block: `<id>BK`. The model holds what the track between them is
made of: its blocks, and the interlocking that reads each. From that the
office's logic for the lamp is made, as the OR of those blocks' indications.
The designer does not write them out, and no interlocking indicates the
whole: each sends the blocks it reads, by their own names, once. Between
Corporal and Sargent there are three blocks. Corporal reads two of them and
Sargent the third, neither knows the other's, and the office is where they meet. A
designer who wants to see one stretch alone makes it a block and places a lamp for it.

**The traffic lamp is the office's, and it holds itself.** It lights when the signal
into the section is indicated clear, and it stays lit until the whole block is
vacant. No direction is remembered after that: with no train in the section and no
signal cleared into it, no direction is in use, until the dispatcher codes a signal
again. A fleeted signal clears again behind each train, before the section is
vacant, so its lamp stays lit from train to train. The AAR drawing 8059A has this
relay at the control machine (`4-6RFSR`, lamp `4-6RFE`), held by the block
indication (`4RBKR`).

**`BK` is a name of the office.** It is the block's ID with `BK`, and it is not an
indication on the code line. `832TK`, `834TK` and `836TK` are indications, and each is
stated by its track circuit. The block between Corporal and Sargent has the ID `832` in
this example; the ID is the designer's.

```
track_lamp   := station.current AND 829T1K;                 (* an OS section *)

(* the automatic block 832 between Corporal and Sargent; Sargent is to the east *)
832BK        := (corporal.current AND (832TK OR 834TK)) OR (sargent.current AND 836TK);
block_lamp   := 832BK;
east_lamp    := (corporal.current AND 830EGK) OR (east_lamp AND 832BK);
west_lamp    := (sargent.current  AND 836WGK) OR (west_lamp AND 832BK);
                (* 836WGK: signal 836 at Sargent, indicated clear westward *)
```

**The controls, when CODE is pressed.** Each control is the lever position that is
wired to it, at that moment. A lever in transit states neither of its controls.

```
(* at the tick code.button goes from OFF to ON, and only while station.current *)
829NWS := switch_control.normal_lever  AND NOT switch_control.lever.in_transit;
829RWS := switch_control.reverse_lever AND NOT switch_control.lever.in_transit;
```

Nothing is kept from one press to the next: every packet is made from where the levers
stand.

**The lamps, at each tick.** A lamp is its indication. It blinks while its lever does
not stand at the position that answers it: the lever asks for one thing and the
indication says another.

```
normal_lamp        := office.online AND (829NWK OR NOT station.current);
normal_lamp.blink  := NOT station.current
                      OR (NOT switch_control.normal_lever AND NOT switch_control.lever.in_transit);
```

The same two equations serve every lamp that answers a lever position: the two lamps
of a switch control, the left and right lamps of a signal control, the released lamp
of a lock control, the call lamp. A lamp that answers no lever (the request lamp of a
lock control, a track lamp of the model board) has the first equation, and blinks
only while the station is not current. While the lever is in transit no lamp of it blinks: no intent can be read from
it, and the lamps go on showing what is indicated.

**The stop lamp of a signal control has no indication of its own.** The office derives it, as the
[Code Line Interface](codeline/README.CodeLine.md#54-what-the-office-does-with-a-packet) 5.4 says:

```
stop_lamp        := office.online AND ((NOT 830WGK AND NOT 830EGK) OR NOT station.current);
stop_lamp.blink  := NOT station.current
                    OR 830TEK
                    OR (NOT signal_control.stop_lever AND NOT signal_control.lever.in_transit);
```

**Every lamp of a station that is not current blinks, and CODE sends nothing.** Dark
is not a safe thing to show: a dark lamp already says something of a current station
(a switch in transit, a signal that runs its time), and a lamp that is lit steadily
reads as a valid state. So the whole station blinks, lit and dark together, as a
lever out of correspondence does (owner, 2026-12-14; at this point it seems correct).

- **The whole station tells it, and one lamp does not.** A current station never
  blinks every lamp at once: at most one lamp of a lever blinks, with the others of
  that lever dark.
- **One lamp that blinks alone is ambiguous between its causes, and that is
  accepted** (owner, 2026-12-14; at this point it seems correct). A blink is also a
  valid state of a current station: the lamp of a lever that disagrees with its
  indication, and the stop lamp while time runs. A dispatcher who looks at one
  blinking lamp cannot tell these from a station that is not current. No other
  pattern, second rate or lamp for the station is added.
- **An office that is offline stays dark, and a station that is not current blinks**
  (owner, 2026-12-14; at this point it seems correct). The dispatcher switched the
  office off, and a panel that is off shows nothing.

```
station.current := office.online
                   AND station.status <> DOWN
                   AND (the last indication packet of the station was valid);
```

A packet that is malformed is discarded as a whole and drops
`station.current` until a valid one arrives
([Code Line Interface](codeline/README.CodeLine.md) 5.4). `station.why` says which of
the reasons holds.

**An office can be taken offline.** `offline()` and `online()` write `office.online`,
and that is the office's status on its code line
([`Object:CODE_LINE`](#14-objectcode_line)). An office that is offline sends nothing
and shows nothing. What its stations do about it is theirs. At `online()` the office
waits for a valid indication packet of each station, as at start.

**A station that is out of service is still shown.** Its status is `OFFLINE`, its
indications are true, and `station.current` holds. The office shows that the station
is out of service; how (a lamp, a message) is the office machine's.

**What the office is connected to** is stated as relationships, and a tool reads them
as it reads the attributes:

| From | To |
| :--- | :--- |
| Office | Its territory, its code line, and its stations. |
| Station | Its CODE button and its controls. At the field, what the encoding says a station is: an interlocking on the AAR encoding. |
| Lever position of a control | The control that it states. |
| Lamp of a control | The indication that it shows. |

**What a tool that watches an office sees**, for each station: whether it is current
and why not; the indication packet as last received and the control packet as last
sent, term by term, each with its time; each control with its lever, its indications
and its lamp equations as they evaluate; and the counts of packets sent, received and
discarded.

**The bell and the activity lamp** are options of one office machine. The bell is
struck once at the tick the indication of an OS section goes from unasserted to
asserted. The activity lamp is lit for `office.activity_ms` after a packet is sent or
received. Each is a lamp-like output ([`Appliance:LAMP`](appliances/README.Appliances.md#appliancelamp)).

**Dependency runs one way here as well.** The office reads its controls and writes
their lamps. A control reads nothing. The office never reads an object of the field,
and never commands one: what it knows of the railroad is the indication packet.

**A tower** is the levers and lamps of one interlocking at the interlocking: a local control panel, whose levers reach
its field unit directly. It has no code line, and it is no office: an office always has a code line, and a place that is
worked from a tower is assigned to none. The field unit's logic reads the levers and sets the lamps,
with the same lamp equations, as it does for a crew's control on a fascia. At this point it
seems correct that a tower is electrically like the levers of motorized switches and signals
on a fascia, and is not crew operated (owner, 2026-12-26). The local panel of an interlocking that a dispatcher works, such as the
crew's levers of its `DUAL` switches, is in the field in the same way, and the office of that interlocking is only the remote levers and lamps.

> **Not written.** The panel of a tower: its controls and lamps, with a CODE button or without one, as a built panel or on a screen. At this point it
> seems correct that this is written when the first tower of a design is built, and that Studio carries the choices (owner, 2026-12-26;
> [Roadmap](Roadmap.md) 6, item 26).

| What | Who has it |
| :--- | :--- |
| What is inside the interlocking | The tower operator, who is its dispatcher. |
| Traffic into and out of the interlocking | The tower operator together with the dispatcher of the territory around it. H and D say between them what they say between two interlockings ([`Object:INTERLOCKING`](#9-objectinterlocking)). |

### COMPOSED CLUSTERS

- [`Cluster:OFFICE`](#clusteroffice) *(required)*

### BEHAVIOR

```gherkin
Feature: An office

  Background:
    Given an office with the station Corporal
    And switch control 829, wired to the controls 829NWS and 829RWS and the indications 829NWK and 829RWK
    And signal control 830, wired to 830WGS, 830HS and 830EGS and the indications 830WGK and 830EGK
    And a valid indication packet with 829NWK asserted and no signal indicated

  Scenario: Nothing is sent until CODE is pressed
    When lever 829 is moved to reverse
    Then no control packet is sent

  Scenario: CODE sends what the levers say
    When lever 829 is moved to reverse
    And CODE is pressed
    Then a control packet is sent with 829RWS asserted and 829NWS unasserted

  Scenario: A lever in transit states neither control
    When lever 829 is held between normal and reverse
    And CODE is pressed
    Then a control packet is sent with 829NWS unasserted and 829RWS unasserted

  Scenario: A lamp is its indication
    Then switch_control.normal_lamp.lit is ON
    And switch_control.reverse_lamp.lit is OFF

  Scenario: The indicated lamp blinks while the lever stands elsewhere
    When lever 829 is moved to reverse
    Then switch_control.normal_lamp is ON
    And switch_control.normal_lamp.blink is ON
    When an indication packet arrives with 829RWK asserted and 829NWK unasserted
    Then switch_control.reverse_lamp is ON
    And switch_control.reverse_lamp.blink is OFF
    And switch_control.normal_lamp is OFF

  Scenario: The stop lamp is lit while neither direction is indicated
    Then signal_control.stop_lamp is ON
    And signal_control.stop_lamp.blink is OFF

  Scenario: The stop lamp blinks while time runs
    When an indication packet arrives with 830TEK asserted
    Then signal_control.stop_lamp.blink is ON

  Scenario: Every lamp of a station that is not current blinks, and it sends nothing
    When a malformed indication packet arrives
    Then every lamp of the station is ON
    And every lamp of the station blinks
    And station.why is MALFORMED
    And a StationNotCurrentEvent is raised
    When CODE is pressed
    Then no control packet is sent

  Scenario: An office that is offline shows nothing and sends nothing
    When office.offline()
    Then every lamp of the station is OFF
    When CODE is pressed
    Then no control packet is sent
    When office.online()
    And a valid indication packet arrives
    Then switch_control.normal_lamp.lit is ON
```

The features enter the gate when the object is built.

### EXAMPLE: The office that works CP Corporal

CP Corporal is one station. Its controls stand in two columns:

| Control | Lever positions to controls | Indications to lamps |
| :--- | :--- | :--- |
| Switch control 829 | `829NWS`, `829RWS` | `829NWK`, `829RWK` |
| Signal control 830 | `830WGS`, `830HS`, `830EGS` | `830WGK`, `830EGK`; the stop lamp is made |
| Lock control 827 | `827WLS` | `827WLK`, `827WLQK` |
| Signal control 828 | its three controls | its two indications; the stop lamp is made |
| Maintainer call | `1MCS` | `1MCK` |
| CODE | None: the press is the trigger. | |

The example of each control shows the lamps step by step
([`Object:SWITCH_CONTROL`](#4-objectswitch_control),
[`Object:SIGNAL_CONTROL`](#5-objectsignal_control),
[`Object:LOCK_CONTROL`](#6-objectlock_control)).

## 14. `Object:CODE_LINE`
*What passes between an office and its stations: two packets for each station, and the announcements of the ends.*

### ROLE

`code_line`: the connection between one office and the stations that it works
([Code Line Interface](codeline/README.CodeLine.md)). On the prototype it is a pair of
line wires and the coding units at each end. It decides nothing, and its one equation says when the office is lost.

**Each office has a code line of its own.** A layout with several offices has several
code lines (owner, 2026-12-17), and each interlocking is on that of its office.

**A code line states no carrier.** It is its office, its stations and what passes between
them. An encoding on a transport binds it to a carrier, the processor of its office
states that binding, and every field unit on another processor uses the same one
([`Object:TRANSPORT`](#23-objecttransport)).

The encoding says what a station is: an interlocking under `AAR`, `BITS` and `DIRECT`, a
house under `USS506`. One office is the source of a station's controls.

A code line carries three things for each station:

| What | Direction | When |
| :--- | :--- | :--- |
| The control packet: every control of the station. | Office to station | When CODE is pressed. |
| The indication packet: every indication of the station. | Station to office | After every control packet, when an indication changes, and at start. |
| An announcement: the status of an end. | Both, to everyone on the code line | Whenever it changes. It does not wait for CODE and is in no packet. |

The terms of the two packets follow by rule from what the field unit works
([Code Line Interface](codeline/README.CodeLine.md) 7). Nobody states them.

**A packet is its terms and nothing else.** Each end is built to know what a complete
and correct packet of its station is: its terms, their order
([Code Line Interface](codeline/README.CodeLine.md#4-station-content-is-complete-and-ordered) 4) and their
spelling. Any other packet is malformed, and is discarded as a whole. Nothing in the packet helps with that: no identity, no
version and no header. A station's controls go only to that station, and its
indications come only from it.

**Each end states its own status.** A status is a fact about an end. It is not a
control and not an indication.

| Status | Meaning | Who writes it |
| :--- | :--- | :--- |
| `ONLINE` | The end is working. | The end itself. |
| `OFFLINE` | The end is present, and deliberately not working. | The end itself: an office by `offline()`, a station while its interlocking is out of service. |
| `DOWN` | The end is not heard from. | The end itself when it shuts down in order. Otherwise the binding, where it can tell (below): on MQTT, the last will of the processor. |

`OFFLINE` and `DOWN` are kept apart because the other end may act differently
on them. A dispatcher who goes home has decided something. A link that drops may be
back in a second.

**An end that is lost without saying so is detected by the binding, where the binding
can** (owner, 2026-12-14; at this point it seems correct). His words: "`Current`
requires constant back and forth heartbeat between office and codeline; on MQTT the
codeline can use LW&T, but that doesn't exist in other transports. Framing this
better: A codeline detected station disconnect should be passed on for this scenario,
but the requirement to detect `currency` or `health` might need to be optional..."

So:

- **The data model requires no heartbeat.** No end sends anything only to show that
  it is there.
- **To detect that an end is lost is a capability of the binding**, and a binding
  states whether it has it. The MQTT binding has it: the last will.
- **Where the binding detects a loss, it passes it on as `DOWN`.** Everything that
  reads `DOWN` then works as written: the station that is not current and blinks
  ([`Object:OFFICE`](#13-objectoffice)), and `code_line.office_lost` below.
- **Where it does not, an end that vanishes is never `DOWN`.** The office goes on
  showing the last indications, as a relay machine does, and learns of the loss as a
  dispatcher of one does: a control that is coded changes no lamp. An interlocking is
  then released to the crews only by a deliberate `OFFLINE`, and the hold of
  `code_line.office_hold_ms` never starts. So on such a binding an office that
  crashes never releases the layout to the crews. That consequence is accepted.
- **An orderly shutdown announces itself on any binding.** The end writes its own
  `DOWN`. At start every other end is `DOWN` until it is heard, also on any binding:
  that is a starting value and not a detection.

So "current" at the office is a claim about the last packet and the last announcement,
and not a promise that the station is there at this moment.

**Not built, and not designed:** a way to detect a lost end in the code line protocol
itself, for bindings that have none. It may be added later.

**The office has one status, and each station has one.** Every station of an office
reads the office's status. The office reads the status of each of its stations.

**A status is announced, on one channel that every end of the code line hears.** The
office announces under its own ID, as a station does. There are four announcements:

| Announcement | Meaning |
| :--- | :--- |
| `ONLINE` *name* *health* | The end is working. The health is optional: a few words on how well. |
| `OFFLINE` *name* *reason* | The end is present and deliberately not working, and why. |
| `DOWN` *name* *name* ... | The ends are not heard from. A processor that runs several ends goes down with one announcement that names them all, so no end needs a channel of its own. |
| `CENSUS` | A question to everyone: who is there? |

Each *name* in an announcement is the ID of the end.

**An announcement is not kept by the line.** An end that starts knows nobody: every
other end is `DOWN` to it until it hears otherwise. So each end follows two rules:

- It announces its own status when it starts and whenever that status changes.
- It answers a `CENSUS` with its own status: `ONLINE` with its health, or `OFFLINE`
  with its reason.

An end that starts asks for a census. Everyone who is up answers, and an end that does
not answer stays `DOWN`. A tool that watches the code line asks in the same way.

**The health and the reason are for a person.** No logic reads them. They are kept
with the status, to be looked at.

**A status is an input and nothing more.** Each end reads the other's status as it
reads an indication or a control, and its own logic says what follows:

| End | Reads | What follows |
| :--- | :--- | :--- |
| Office | `station.status` | The station is current only while it is not `DOWN`: a station that has not announced itself is not current, whatever packet of it is at hand ([`Object:OFFICE`](#13-objectoffice)). An `OFFLINE` station is shown as out of service; its indications are still true. |
| Interlocking | `code_line.office_lost` | Where the layout chooses it, the interlocking is released to the crews while the office is lost ([`Object:INTERLOCKING`](#9-objectinterlocking)). Otherwise its demands stay as last accepted. |

**The code line says when the office is lost.** What concerns the code line is watched
and owned by the code line (owner, 2026-12-14; at this point it seems correct). So the
hold is its attribute and the time is its timer, and an interlocking reads one result:

```
HOLD(IN := code_line.office_status = DOWN, PT := code_line.office_hold_ms);   (* a TON timer *)
code_line.office_lost := code_line.office_status = OFFLINE OR HOLD;
```

This is the one place where the code line computes something. It still decides
nothing: what follows from a lost office is the interlocking's.

**No control is ever replayed.** A status that returns to `ONLINE` brings nothing with
it: the station sends its indication packet, and the dispatcher presses CODE.

### COMPOSED CLUSTERS

- [`Cluster:CODE_LINE`](#clustercode_line) *(required)*

### BEHAVIOR

```gherkin
Feature: A code line

  Background:
    Given a code line between an office and the station Corporal
    And the office is ONLINE and the station is ONLINE

  Scenario: An office that is taken offline says so to its stations
    When office.offline()
    Then code_line.office_status is OFFLINE at Corporal

  Scenario: An office that is lost is down, not offline
    Given a binding that detects the loss of an end
    When the office is cut off
    Then code_line.office_status is DOWN at Corporal

  Scenario: An interlocking out of service says so to the office
    When interlocking.outOfService()
    Then station.status of Corporal is OFFLINE at the office
    And the indication packet of Corporal is still sent

  Scenario: A station that is lost is not current at the office
    Given a binding that detects the loss of an end
    When the station is cut off
    Then station.status of Corporal is DOWN at the office
    And station.current of Corporal is UNASSERTED

  Scenario: An end that starts hears from everyone who is up
    Given the station is ONLINE
    When the office starts and announces CENSUS
    Then the station announces "ONLINE Corporal"
    And station.status of Corporal is ONLINE at the office

  Scenario: An end that is offline answers a census with its reason
    Given interlocking.outOfService()
    When CENSUS is announced
    Then the station announces "OFFLINE Corporal" and its reason

  Scenario: An end that does not answer a census stays down
    Given the station is cut off
    When the office starts and announces CENSUS
    Then station.status of Corporal is DOWN at the office
    And station.current of Corporal is UNASSERTED

  Scenario: One announcement takes down every station of a field unit
    Given a binding that detects the loss of an end
    And a field unit that holds the stations Corporal and Sargent
    When the field unit is cut off
    Then the announcement is "DOWN Corporal Sargent"

  Scenario: A packet is checked against what the end was built to expect
    When a control packet arrives with a term that is missing
    Then the whole packet is discarded
    And no control in it is acted on

  Scenario: Nothing is replayed when an end returns
    When the office is cut off
    And the office returns
    Then no control packet is sent until CODE is pressed
```

The features enter the gate when the object is built.

### EXAMPLE: The code line of CP Corporal

One office works the station `Corporal` on a code line bound by the `AAR` encoding, so the
station is the interlocking. Its control packet begins `829NWS (829RWS) ...` and its
indication packet `829NWK (829RWK) ...`.

The dispatcher closes the office for the night with `offline()`. Corporal reads
`code_line.office_status` as `OFFLINE`. Next morning a maintainer takes Corporal out
of service before the office is back. When the dispatcher brings the office online,
the office reads Corporal's status as `OFFLINE`, shows the station as out of service,
and still lights its lamps from the indication packet.

## 15. `Object:FIELD_UNIT`
*The holder of the safety logic and the local logic for one or more interlockings.*

### ROLE

`field_unit`: the logic that the prototype kept in relays beside the track
([Data Model](DataModel.md) 3.5). It holds one or more interlockings
([Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4, "What Belongs to an Interlocking"), each whole, and
the local logic of the place. It runs on a processor, which may run others
([`Object:PROCESSOR`](#21-objectprocessor)).

A field unit is a named type and not an object: it has no commands, no events and no
state of its own. Everything that a tool watches is in its interlockings and in their
objects. It does four things for what it holds:

| What | How |
| :--- | :--- |
| The tick | It gives every object it holds the same `now_ms` at each tick. That is why the lamps of one field unit blink together. |
| The reach | It reaches every appliance through the Smart Appliance contract, whatever stands behind it ([Data Model](DataModel.md) 3.6): over MQTT, or in memory where the appliance is local to it or proxied by it. It gives H and D to another field unit over MQTT or over wires ([`Object:INTERLOCKING`](#9-objectinterlocking), "What carries a report"). |
| The code line | It is one end of the code line for each of its stations. The connection is its processor's ([`Object:PROCESSOR`](#21-objectprocessor)), so when that is lost, one announcement on each code line has the IDs of all its stations there ([`Object:CODE_LINE`](#14-objectcode_line)). |
| The layout's choices | It hands each interlocking what the layout states once for all of them, as that interlocking's own provisioning: `interlocking.without_office` and `interlocking.report_delay`. |

**A field unit and an interlocking are different things.** An interlocking is never
split between field units. Where one field unit holds several, each is provisioned
and taken out of service by itself. When an office is lost, the interlockings that it
works are released to the crews together, where the layout chooses that
([`Object:INTERLOCKING`](#9-objectinterlocking)). Those of another office go on as before.

**Not defined:** the local logic beyond that of a Smart Appliance
([Data Model](DataModel.md) 3.5).

### TYPES

| Field | Type | Behavior |
| :--- | :--- | :--- |
| `field_unit.id` | `string` | It identifies the object, and every reference holds it (section 1). It is unique on the layout. Studio assigns it where none is stated. |
| `field_unit.name` | `string` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). It is empty where none is stated. |
| Its interlockings | A relationship | One or more, each whole. |
| Its controls | A relationship | The levers and lamps of a fascia or a local panel, read by its logic. |

### BEHAVIOR

```gherkin
Feature: A field unit

  Background:
    Given a field unit that holds the interlockings Corporal and Sargent

  Scenario: Every object it holds gets the same tick
    When a tick is given
    Then every object of Corporal and of Sargent has the same now_ms

  Scenario: One announcement takes down all its stations
    Given a binding that detects the loss of an end
    When the field unit is cut off
    Then the announcement is "DOWN Corporal Sargent"

  Scenario: Each interlocking is taken out of service by itself
    When Corporal is taken out of service
    Then Sargent is in service
```

The features enter the gate when the type is built.

### EXAMPLE: The field unit of CP Corporal

One field unit holds the interlocking Corporal: switches 829 and 827 with derail
`827D`, signals 830 and 828, track circuits `829T1` and `827T1`, and the crew's
controls on the fascia. On the code line it is the station `Corporal`.

## 16. `Object:AUTOMATIC_BLOCK`
*Two or more blocks of signaled main track between two ends, as one named unit.*

### ROLE

`automatic_block`: a stretch of signaled main track between two ends that permissive
masts cut into two or more blocks, as one unit. Its signals show whether the track
ahead is occupied, and they grant nothing: the authority to use the track comes from
the method of operation
([Data Model](DataModel.md) 3.4). So an automatic block is the same thing under CTC,
under DTC, under track warrants and under timetable and train order, and with an
office or with none.

**It follows from the masts, and nobody places it.** Three
things end an automatic block: an absolute signal of an interlocking, the edge of dark
track, and the end of main track. At each of them stands a home signal with an absolute
mast. Where permissive masts stand between two such ends,
the track between the ends is one automatic block.

**A single block is not an automatic block.** The track between two interlockings
with no mast between them is usually one block, of one track circuit or more
([`Object:BLOCK`](#34-objectblock)). It is
the approach of both interlockings, and this entry does not apply to it. On a layout
that is the usual case. The signals at its two ends hold it, and it has no following
move ([`Object:INTERLOCKING`](#9-objectinterlocking), "A single block is held by the
signals at both of its ends").

**Between two absolute signals it works as absolute permissive block**
([Codeline](Codeline.md#1-a-subdivision-governed-by-rules-not-just-wires) 1). The absolute
signals at its two ends lead into the same track, and each clears only while the
other is at stop. The H that one end receives from the other carries it: the track is
vacant, and the far signal does not oppose
([`Object:INTERLOCKING`](#9-objectinterlocking)). The permissive masts between them
tumble down with that chain. A single block between two interlockings has the same H
between its ends, with no mast for it to pass through.

**It is of one main track.** Where two tracks run side by side, each has its own
automatic block. A main track with a current of traffic is signaled for that one direction ([`Object:BAND`](#18-objectband)):
the signals for the reverse movement would show stop in all normal
operation, and leaving them out is the saving. The automatic block of a main track with none is signaled in
both directions ([Data Model](DataModel.md) 3.3).

**Its ID is the designer's.** A design tool suggests one where the designer gives
none, from the first of these that applies:

| Source | The ID |
| :--- | :--- |
| The layout that is imported identifies it. | That ID. |
| Otherwise | The ID of its first block, in the order of the line: `832T`. |

The ID is unique within its place and kind (4.2), so the tool adds to a suggestion that is already
in use there.

**Permissive masts make it.** An insulated joint with the same block on both sides has
two track circuits of that block beside it. A mast is permissive because the designer placed it as one, with a number plate, and
the design states it ([`Object:SIGNAL`](#11-objectsignal)). An insulated joint with a block on each side is a block
boundary, and where permissive masts stand at it the track becomes an automatic block of
two. Which of the two a joint is follows from the blocks
([Data Model](DataModel.md) 3.4).

**It holds what the designer put there**: track circuits, the insulated joints between
them, the permissive masts that cut it into blocks, and the switches that crews work
within it. A design tool can suggest their IDs; the data model holds the result.

**It groups what lies between its ends, as an interlocking groups its appliances.**
Each track circuit of it is read by one interlocking, and the data model states which. That
interlocking uses the track circuit for its signals, and indicates it by the track
circuit's own ID. The automatic block adds no indication and no logic at the
interlocking.

**A switch within it is an input to its signals.** A switch that a crew has unlocked,
or that is not proven normal, puts the block signals that protect it to their most
restrictive, as an occupied track circuit does.

**It is not an authority block.** Under CTC the authority block is the track between
two control points, and its limits are those of the automatic block between them.
Under DTC or track warrants the limits of authority are stated apart, and they need not
fall where a block signal stands. The authority block has no entry yet.

**An office reads it as one piece, where it has a lamp.** A lamp of the model board
states the automatic block, `<id>BK`. The office's logic for that term is made from
the composition:

```
<id>BK := TK of any track circuit of the automatic block;   (* asserted while any is occupied *)
```

Each `TK` is taken from the station of the interlocking that reads the track circuit,
so the lamp is lit when either interlocking says occupied. The traffic lamps hold
themselves on the same term ([`Object:OFFICE`](#13-objectoffice)). With no office
there is no lamp, and nothing else changes.

It is a named type and not an object: it has no commands, no
events and no state that anyone writes.

### TYPES

| Field | Type | Behavior |
| :--- | :--- | :--- |
| `automatic_block.id` | `string` | It identifies the object, and every reference holds it (section 1). It is unique within its place and kind. The designer states it, or a design tool suggests it. Studio assigns it where none is stated. |
| `automatic_block.name` | `string` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). It is empty where none is stated. |
| `automatic_block.directions` | `ONE`, `BOTH` | `ONE`: its main track has a current of traffic, and is signaled only for it. `BOTH`: its main track has none. A train that is cleared in at one end then puts the opposing signals to stop through to the other end. That tumble-down is the chain of H and D, and has no equation of its own ([`Object:INTERLOCKING`](#9-objectinterlocking)). |
| Its ends | A relationship | Two, and they follow from the track. Each is an interlocking, by the absolute signal that leads into it, the edge of dark track, or the end of main track. |
| Its main track | A relationship | One. |
| Its track circuits | A relationship | In order along the track, each with the interlocking that reads it. At least one. |
| Its permissive masts | A relationship | The masts between the ends. At least one place with masts. |
| Its switches | A relationship | The switches within it that crews work. None is valid. |
| `<id>BK` | `term` | Computed at the office, where a lamp states it. Any track circuit of the automatic block is indicated occupied. |

### BEHAVIOR

```gherkin
Feature: An automatic block between two interlockings

  Background:
    Given the automatic block 832 between Corporal and Sargent
    And its track circuits 832T and 834T, read by Corporal, and 836T, read by Sargent
    And a lamp of the model board that states 832BK
    And every track circuit is indicated vacant

  Scenario: The lamp is dark while every track circuit is vacant
    Then the lamp is dark

  Scenario: A track circuit of either interlocking lights the lamp
    When Corporal indicates 834TK
    Then the lamp is lit
    When Corporal indicates 834T vacant and Sargent indicates 836TK
    Then the lamp is lit
    When Sargent indicates 836T vacant
    Then the lamp is dark

  Scenario: The designer does not write the track circuits on the lamp
    Then the lamp states 832BK and nothing more
    And the office reads 832TK and 834TK from Corporal and 836TK from Sargent
```

The features enter the gate when the type is built.

### EXAMPLE: The automatic block between Corporal and Sargent

| Part | At Corporal | At Sargent |
| :--- | :--- | :--- |
| End | Signal 830, eastward | Signal 836, westward |
| Track circuits | `832T`, `834T` | `836T` |
| Permissive masts | `831WA`, `832EA` | `833WA`, `834EA` |
| Indications sent | `832TK`, `834TK` | `836TK` |

The ID `832` is an example. The beet loader tracks beside this track are not main
track, and they are not in the automatic block.

## 17. `Object:SELECTOR`
*One control that asks for a set of switches at once: a yard ladder, an entrance and its exits.*

### ROLE

`selector`: the control with which a person chooses one path out of several, and so
asks for every switch of that path. It is an appliance, backed by one device:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| A lever of N positions | `position_1` to `position_N` | Input | The position that is chosen. |

**Each position states a set of switches**, each at `NORMAL` or `REVERSE`. That table
is all that a selector adds. It decides nothing: on the prototype it is the wiring
from the contacts of a rotary switch, or a diode matrix, to the switch controls.

**The table follows from a ladder.** A ladder is the fan of switches that leads from one
track to several. The designer states where it starts ([File Form](FileForm.md) 3.27),
and the derivation follows the track from there:

| Step | Rule |
| :--- | :--- |
| Its switches | From the start, each dispatcher's switch that the track meets at its points, and both of its legs. Plain track between two such switches is passed. A leg ends where the track meets anything else. |
| Its positions | One for each leg that ends. The position states every switch on the way to it, and its track is the first track of that leg. |
| Their order | Across the yard, as the hands of the switches place the legs side by side. Position 1 is on the side of the track that is nearest the start: the one that is reached through the fewest switches. |
| Two ladders that face each other | Where two ladders reach the same tracks from opposite ends, a track has one number on both. One ladder leads with its own order and the other takes the numbers of the tracks. The ladder that leads is the one on the normal leg of the switch where the two part. Where they part at no one switch, it is the first by ID. |

A switch on a ladder has no lever of its own in the office: the selector is its control.

**An entrance and its exits are one selector.** In entrance-exit control a person
names where a train enters and where it leaves, and the switches between follow. A
selector has one entrance, and each of its positions is an exit. A yard that is
entered and left by different ladders has two: one for arrival and one for departure.

**A selector states its position whenever CODE is pressed**, as a switch control
does. It does not say which way a train goes: the direction is the signal's, and the
signal has its own lever. So a dispatcher can line a ladder with one press and clear
the signal with the next.

**Two selectors that state the same switch are a fault in the design.** A rotary
always stands at some position, so both would ask for the switch at every press, each
its own way. The way forward is to take that switch out of both and give it a lever
of its own. The switch at the throat of a yard, which an arrival and a departure both
use, is such a switch.

**The physical form is the lever's encoder**
([`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever)), and the selector is the
same over each:

| Form | The encoder |
| :--- | :--- |
| A rotary switch with a contact for each path | Gives the position where the switch stands, once it has stood there for the encoder's debounce time. A position that the knob passes on its way is not given. |
| A rotary switch and a pushbutton | Gives the rotary's position when the button is pressed, and keeps it. |
| A pushbutton for each path | Gives the path of the button that was pressed last, and keeps it. |
| A rotary encoder with a display | Steps a position, shows it, and gives it. |
| A rotary encoder and a pushbutton | Steps a number between its limits, and gives it when the button is pressed, and keeps it. |
| A click sequence on a screen | Gives the path that was clicked. |

The encoder holds what has to outlast a button, and the display of what is chosen is
the encoder's. The selector sees a lever that stands at one position.

**The design states which form it is, so that the firmware and the simulation can be
made.** That is the encoder's kind, in the implementation model
([Data Model](DataModel.md) 3.6, [Building Appliances](BuildingAppliances.md) 2): the
kind, the selector that it serves, and the pin of each of its terminals. A kind with a
display is given the labels of the selector's positions, which are stated here.

**It stands at an office or on a fascia**, as a switch control does:

| Where | What a position does |
| :--- | :--- |
| At an office | It states the controls of its switches when CODE is pressed: one lever position, several controls ([`Object:OFFICE`](#13-objectoffice)). The interlocking needs nothing new. |
| On a fascia | It is a crew's demand on each of its switches, as a crew's lever is on one ([`Object:SWITCH`](#2-objectswitch)). |

**Each switch keeps its own lockings.** A selector is one more source of demand. A
switch that is locked does not move, whatever the selector says, and a switch that a
crew may not work is not worked by a crew's selector. A signal over the path is asked
by its own lever, and its route proves each switch as it lies
([`Object:ROUTE`](#12-objectroute)).

**Not defined:** a display that shows what the interlocking has lined in place of
what was chosen.

**Its provisioning:**

| Field | Type | Behavior |
| :--- | :--- | :--- |
| `selector.id` | `string` | It identifies the object, and every reference holds it (section 1). It is unique at its office or fascia. Studio assigns it where none is stated. |
| `selector.name` | `string` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). It is empty where none is stated. |
| Its positions | A table | For each position `1..N`: the track that it leads to, and the switches it states, each at `NORMAL` or `REVERSE`. It follows from the selector's ladder ([File Form](FileForm.md) 6.4). The label of a position is the name of its track. |

### COMPOSED CLUSTERS

- [`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever) *(required)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

### BEHAVIOR

```gherkin
Feature: A selector on a fascia

  Background:
    Given switches 1 and 3 that a crew may work, both at NORMAL
    And a selector whose positions state:
      | position | label   | switch 1 | switch 3 |
      | 1        | Track 1 | NORMAL   |          |
      | 2        | Track 2 | REVERSE  | NORMAL   |
      | 3        | Track 3 | REVERSE  | REVERSE  |

  Scenario: A position asks for every switch that it states
    When the selector stands at position 3
    Then switch 1 is asked for REVERSE
    And switch 3 is asked for REVERSE

  Scenario: A switch that a position does not state is left as it is
    Given the selector stands at position 3
    When the selector stands at position 1
    Then switch 1 is asked for NORMAL
    And switch 3 is not asked

  Scenario: A locked switch does not move
    Given switch 3 is locked at NORMAL
    When the selector stands at position 3
    Then switch 1 moves to REVERSE
    And switch 3 stays at NORMAL

  Scenario: In transit it asks for nothing
    When the lever of the selector is in transit
    Then no switch is asked
```

```gherkin
Feature: The positions of a selector follow from its ladder

  Scenario: A ladder numbers its tracks across the yard, from the side nearest its start
    Given the ladder Departure of Watsonville, which starts at 03T
    Then its positions 1 to 7 lead to 1ET, 2ET, 3ET, 4ET, 5ET, 6ET and 7ET
    And position 1 states switch 3 at NORMAL
    And position 7 states switch 3 at REVERSE and switches 5 to 13 at NORMAL

  Scenario: A ladder that faces another takes the numbers of the tracks
    Given the ladder Arrival of Watsonville, which starts at 839AT
    And the ladder Departure on the normal leg of switch 837, where the two part
    Then position 1 of Arrival leads to 1BT
    And position 7 of Arrival leads to 7BT and states switch 15 at REVERSE

  Scenario: A switch on a ladder has no lever in the office
    Given the ladders Departure and Arrival of Watsonville
    Then the office has a selector for each ladder
    And the office has no switch control for switches 3 to 25
```


The features enter the gate when the object is built.

### EXAMPLE

A ladder of two switches serves three tracks. Switch 1 leaves the lead for track 1 at
`NORMAL`. Switch 3 lies beyond it and parts tracks 2 and 3. The table is the one of
the feature above. A crew turns the selector to "Track 3": switches 1 and 3 are each
asked for `REVERSE`, each moves when nothing locks it, and each is proven by its own
report.

### EXAMPLE: The two ladders of Watsonville

Watsonville is a staging yard of seven tracks. A train leaves it over the ladder
`Departure`, which starts at `03T`, and enters it over the ladder `Arrival`, which starts
at `839AT`. Each has a selector at the office: a rotary encoder with a pushbutton. Switch
837 at the throat chooses between the two ladders, and signal 838 clears the routes. Both
have levers of their own, so the two selectors share no switch
([plocher/Codeline#3](https://github.com/plocher/Codeline/issues/3)), and the machine has three
columns for Watsonville: signal 838, switch 837, and the two selectors.

The dispatcher turns a selector to a number and presses its button. The office then holds
that position as the control of each switch on the ladder. The CODE button of Watsonville
sends them with the controls of 837 and 838.

| Position | `Departure`: track | Its switches | `Arrival`: track | Its switches |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `1ET` | 3 `NORMAL` | `1BT` | 15 to 23 `NORMAL`, 25 `REVERSE` |
| 2 | `2ET` | 3 `REVERSE`, 5 `REVERSE` | `2BT` | 15 to 25 `NORMAL` |
| 3 | `3ET` | 3 `REVERSE`, 5 `NORMAL`, 7 `REVERSE` | `3BT` | 15 to 21 `NORMAL`, 23 `REVERSE` |
| 4 | `4ET` | 3 `REVERSE`, 5 and 7 `NORMAL`, 9 `REVERSE` | `4BT` | 15 to 19 `NORMAL`, 21 `REVERSE` |
| 5 | `5ET` | 3 `REVERSE`, 5 to 9 `NORMAL`, 11 `REVERSE` | `5BT` | 15 and 17 `NORMAL`, 19 `REVERSE` |
| 6 | `6ET` | 3 `REVERSE`, 5 to 11 `NORMAL`, 13 `REVERSE` | `6BT` | 15 `NORMAL`, 17 `REVERSE` |
| 7 | `7ET` | 3 `REVERSE`, 5 to 13 `NORMAL` | `7BT` | 15 `REVERSE` |

`Departure` has `1ET` nearest its start, so its own order is 1 to 7. `Arrival` reaches the
same seven tracks from their other end: `1ET`, `1DT`, `1CT` and `1BT` are one staging
track. The two ladders part at switch 837, with `Departure` on its normal leg, so
`Departure` leads and `1BT` is position 1 of `Arrival`. Position 4 is the same staging
track on both selectors.

The staging ladder of UP-Oakland-Sub has a selector that a crew works
([plocher/Codeline#18](https://github.com/plocher/Codeline/issues/18)).

## 18. `Object:BAND`
*A value that holds from one point of a line to another.*

### ROLE

`band`: one value on a stretch of a line, as a railroad's track chart draws it: a bar
beside the line, from here to there ([Data Model](DataModel.md) 3.3). At this point it
seems correct that four things are stated so, each in a list of its own (owner, 2026-12-21):

| The bands of a line | The value | What else it states |
| :--- | :--- | :--- |
| `mains` | Its main tracks, each with its ID. The list says how many there are. | For each main track, its name and its current of traffic. |
| `method` | The method of operation: CTC, DTC, track warrants, timetable and train order, yard limits. | For DTC, the blocks that authority is granted in. |
| `passenger speed` | The timetable's speed limit for passenger trains. | A limit for each track, where they differ. |
| `freight speed` | The timetable's speed limit for freight trains. | A limit for each track, where they differ. |

**The two speeds are of level 2**, and `mains` and `method` of level 1 ([Data Model](DataModel.md) 3.2). At this point it seems
correct that speed bands depend on where the track appliances of level 2 stand, and that a design of levels 0 and 1 states
none (owner, 2026-12-23).

A `mains` band and a `method` band hold for every main track of their stretch. A speed band holds for the tracks
that it lists, and where it lists none, for every main track of its stretch. Where two bands of one list share a
stretch on one track, each of the two has a finding. Bands that meet at a point share no stretch.

**A speed band refers to a track by its ID.** At this point it seems correct that this is a reference as any other (owner,
2026-12-23). A main track is an entry of the list of main tracks of a `mains` band.

*A reading of the chart, and not yet ruled:* a speed band states a limit for each track that it lists, and the track can also be one that is
not main track, such as a siding. The band then refers to its section ([`Object:SECTION`](#33-objectsection)), such as that of
Tamien Siding. The chart is that of the second example below.

**The stretch is what every band has: two limits, both stated.** A limit names a location of the
line ([`Object:LOCATION`](#28-objectlocation)), or a thing of the line that is at one, and it moves with that thing. A limit has no
number of its own, so a correction of a distance disturbs no band. At this point it seems correct that a band covers every track of its line between its two
limits, and that edges at one location are all in it: naming one of them chooses no track (owner, 2026-12-24).

**A band stays as it is stated.** At this point it seems correct that the designer adjusts the bands as the layout grows (owner, 2026-12-24). Where no
thing of track stands at the beginning or the end of the line, several edges do, or the track there is not drawn yet, the designer states a location there, with its
distance, and the band names it.

At this point it seems correct that bands of main tracks and speed bands have limits of their own kinds (owner, 2026-12-22 to 2026-12-24):

| The band | It begins and ends at |
| :--- | :--- |
| `mains` | A switch, where one track becomes two, an edge ([`Object:EDGE`](#42-objectedge)), or a location. |
| `passenger speed`, `freight speed` | A switch, an edge, a mast or a sign. Where a limit changes and no switch and no mast stands, a speed sign stands ([`Object:SIGN`](#41-objectsign)). *Open:* a location where none of them stands. |
| `method` *(proposed, and not yet ruled)* | A location, or a thing that is at one: a station, a switch, a derail, a crossing, an insulated joint, a mast or an edge. |

**Two rulings hold for the limits of a speed band.** At this point it seems correct that it begins and ends at a switch, a mast, an edge or a speed
sign (owner, 2026-12-23), and that the limit of a band is a switch, an edge or a location of its line (owner, 2026-12-24). So a speed band can also
end at a mast or a sign, which a band of main tracks cannot. Whether a speed band can end at a bare location is open ([Roadmap](Roadmap.md) 6, item 26).

A limit that names a location or a thing of another line is a finding. The edge that joins the Hollister Branch to the Coast is the Coast's,
so the first `mains` band of the branch begins at the location Carnadero of the branch's own line.

A `method` band says nothing about the track inside the station at its limit. A DTC block has no limit at a station: a
block limit sign stands at each of its limits, at a location of its own.

**A `mains` band names its main tracks.** At this point it seems correct that each has an ID and a name, which is a label, and that a band that
refers to one main track holds its ID (owner, 2026-12-23). The list has no order: which main track is on top is where its sections are drawn. "Main 1" is
the upper track at Tamien, and "Main 2" is the upper one at Luchessa.

**Each section of a main track carries its ID**, as a tag ([`Object:TAG`](#35-objecttag)). At this point it seems correct that a section states its main track so, as it
states its line, and that the band does not list its sections (owner, 2026-12-25). A change of a name, or an exchange of two, is made in the band and
touches no track. At this point it seems correct that a switch joins tracks and carries the ID of none (owner, 2026-12-25).

**A band of main tracks has no kind.** At this point it seems correct that its list of main tracks says how many there are, and that an empty list says that there
is no main track (owner, 2026-12-25).

**What a band says of its main tracks is the designer's statement.** At this point it seems correct that the track alone does not say it (owner, 2026-12-25): a passing track, double track and
two main tracks are the same track between the same two switches. No check compares the number of main tracks that the band lists with the track.

**The ID of a main track names one track.** At this point it seems correct that a band lists the main tracks that run in it, and that the same
ID in two bands is the same track (owner, 2026-12-25). Main 1 and Main 2 are different tracks with different IDs, and each keeps its own ID in
both bands where they run on through a limit: from Shark to switch 7 of Bird beside Main 3, and from there to Coyote.

**Two tracks with other track between them are two main tracks**, each with its own ID, and the two can have one name (owner, 2026-12-23). "Main 1"
from Shark to Coyote and "Main 1" from Luchessa to Corporal have a single track between them. Whether two bands can give one main track two names is open
([Roadmap](Roadmap.md) 6, item 26).

**Inside its band a main track goes on by the normal end of each switch.** At this point it seems correct that the normal
route is the main line (owner, 2026-12-23). A main track that comes to the points leaves by the `normal` end. One that comes in at
the `normal` or the `reverse` end leaves by the `common` end. This is what holds on the railroad, and no check reads it.

**A switch end whose track leads to another line adds no main track to this line.** At this point it seems correct that the
`reverse` end of switch 797 adds none to the Coast (owner, 2026-12-22). That switch stands at Carnadero, in the double track
from Luchessa to Corporal, and its `reverse` end leads to the Hollister Branch, whose main track is of the other line.

**The current of traffic is stated on the main track's entry in the band.** At this point it seems correct that each main track states its own or none (owner,
2026-12-25). One with a current has automatic signals for that direction only, and a move against it needs the dispatcher's authority. Trains run in both directions on one with none, and
what signals it, if anything, is what stands on the track: its masts and its automatic blocks. The rules of the prototype for the two are in [Background](Background.md) 5.2. A section has the current of the main track whose ID it carries, and a section that carries none has none. A timetable that designates a stretch as double track
says the same as the two currents of its tracks. At this point it seems correct that the model says `left` and `right`, and that the timetable directions of the
line give the words that a view prints (owner, 2026-12-25).

At this point it seems correct that the current of traffic is a fact of the track (owner, 2026-12-26). Two bands that list one main track state the same current for it, or both state none, and a
difference is a finding on each of the two. The sections of that main track then have no current. A main track whose current changes has an ID for each stretch.

**What the methods of operation are**, and that automatic block signals and a current of traffic give no authority, is stated in
[Background](Background.md#52-authority-and-methods-of-operation) 5.2 and [Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3. How the signals of the track beyond an interlocking reach its routes is
in [`Object:INTERLOCKING`](#9-objectinterlocking).

**An assignment is stated beside the bands, and it is not one.** It gives the stations
of a line, from one station to another and both included, to an office or to a dispatcher
([Data Model](DataModel.md) 3.3). Its limits are stations and nothing else.

**The tag `main track` says which track is main track** ([`Object:TAG`](#35-objecttag)), and the bands say how it is
used. The validation checks read a siding and a crossover from the two ([Data Model](DataModel.md) 3.3).

A band is a named type and not an object: it has no commands, no events and no operating
state.

### TYPES

| Type | Values or fields |
| :--- | :--- |
| `DtcBlock` | `name`. `from` and `to`, each a location, or a thing other than a station that is at one. With no `to`, it ends where the next one begins, or where the band ends. |
| `MainTrack` | One main track of a `mains` band: its ID, which Studio assigns where none is stated, and its name, a label such as "MT1" or "Caltrain". `current of traffic`: `left` or `right`, the way that trains run on it, or none, where they run in both directions (owner, 2026-12-25). *Proposed, and not yet ruled:* the name of the type, and the names `id` and `name` of its fields. |
| `TrackLimit` | *A reading of the chart, and not yet ruled.* `track`: the ID of a main track of a `mains` band, or of a section. `limit`: a `uint16` *(mph)*. The limit `0` says that no train of that kind runs there. |

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it (section 1). |
| `name` | `string` | None | A label. |
| `from`, `to` | A location, or a thing that is at one ([`Object:LOCATION`](#28-objectlocation)), as the list of the band allows | None. Leaving one out is an error of form. | The stretch. The same station at both limits of a `method` band, on a line that runs in a loop, is the whole loop. |
| `is` | The word of a method: `TT&TO`, `DTC`, `TWC`, `CTC`, `Yard Limits` | None | Of `method`. The value. |
| `main tracks` | A list of `MainTrack`, in no order | None | Of `mains`. Its main tracks. An empty list says that there is none, and a band with no list states none of them. *Proposed, and not yet ruled:* the name of the field. |
| `DTC blocks` | A list of `DtcBlock` | None | Of `method`, where it is DTC. The blocks that the dispatcher grants to crews. |
| `limit` | `uint16` *(mph)* | What the preference `speed limits` gives ([File Form](FileForm.md) 3.1): the limit of the track class, or none | Of `passenger speed` and `freight speed`. The limit for a train of that kind on every main track of the stretch, where the band lists no track ([Data Model](DataModel.md) 3.4, "Speed"). |
| `tracks` | A list of `TrackLimit` | None. The band holds for every main track of the stretch. | *A reading of the chart, and not yet ruled.* Of `passenger speed` and `freight speed`. The tracks that the band holds for, each with its limit. |

### BEHAVIOR

```gherkin
Feature: The bands of a line

  Background:
    Given a line with the switches A, B and C in order
    And a mains band with one main track from A to B

  Scenario: Correcting the distance of a location disturbs no band
    When the distance of the location of B is changed
    Then the band still ends at B

  Scenario: A band with one limit is an error of form
    Given a method band from A with no other limit
    Then the file is not valid

  Scenario: On a loop, one station is both limits
    Given a line that runs in a loop through the station D
    And a method band from D to D
    Then the band covers the whole loop

  Scenario: A speed band that lists no track holds for every main track
    Given a freight speed band of 35 from A to B that lists no track
    Then the limit of a freight train is 35 on every main track from A to B

  Scenario: A speed band ends at a sign and moves with it
    Given a sign at the location of 85.2
    And a freight speed band of 35 from A to the sign
    When the sign is moved to the location of 85.4
    Then the band ends at 85.4

  Scenario: Two bands of one list that share a stretch on one track are a finding
    Given a freight speed band of 35 from A to B
    And a freight speed band of 60 from A to C
    Then the file is valid
    And the design has a finding on each of the two bands


Feature: The main tracks of a band

  Background:
    Given a mains band with one main track that ends at the switch B
    And a mains band that begins at B whose two main tracks have the IDs T1 and T2 and the names "MT1" and "MT2"
    And the sections of the two tracks past B carry the tags "T1" and "T2"

  Scenario: The names of two main tracks are exchanged in the band
    When the name of T1 is changed to "MT2" and that of T2 to "MT1"
    Then every section carries the tags that it had
    And the name of the track of the sections tagged "T1" is "MT2"

  Scenario: The number of main tracks is what the designer states
    When T2 is taken from the list of the band from B
    Then the file is valid
    And the design has no finding on the band

  Scenario: Two bands can give their main tracks one name
    Given another mains band whose main tracks have the IDs T3 and T4 and the names "MT1" and "MT2"
    Then the file is valid
    And T1 and T3 are two main tracks

  Scenario: A main track that runs on into the next band keeps its ID
    Given a mains band with three main tracks that ends at the switch C, where one with two main tracks begins
    And both bands list the main track T5
    Then the file is valid
    And the design has no finding on T5
    And the sections tagged "T5" on both sides of C are of one main track

  Scenario: A band that lists one ID twice is a finding
    Given a mains band whose two main tracks have the ID T5
    Then the file is valid
    And the design has a finding that names T5

  Scenario: A change of a name disturbs no speed band
    Given a passenger speed band from B that lists T2 with the limit 35
    When the name of T2 is changed from "MT2" to "Caltrain"
    Then the passenger limit is still 35 on the sections tagged "T2"

  # A reading of the chart, and not yet ruled.
  Scenario: A speed band states a limit for each track that it lists
    Given a siding with the section S1, which is not main track
    And a passenger speed band from B that lists T1 and T2 with the limit 35 and S1 with the limit 20
    Then the limit of a passenger train is 35 on T1 and on T2
    And the limit of a passenger train is 20 on S1


Feature: The sections of the main tracks of a band

  Background:
    Given a mains band whose main tracks have the IDs T1 and T2
    And the band states the current of traffic left for T1 and right for T2
    And the sections S1, tagged "T1", and S2, tagged "T2"

  Scenario: A section has the current of traffic of its main track
    Then the current of traffic is left on S1 and right on S2

  Scenario: A main track with no current of traffic stands beside two that have one
    Given the band lists the main track T3 with no current of traffic
    And the section S3, tagged "T3"
    Then the file is valid
    And the design has no finding on the band
    And S3 has no current of traffic

  Scenario: Two bands that state different currents of traffic for one main track are a finding
    Given another mains band that lists T1 with the current of traffic right
    Then the file is valid
    And the design has a finding on each of the two bands
    And S1 has no current of traffic

  Scenario: A section with the IDs of two main tracks is a finding
    When the tag "T2" is added to S1
    Then the file is valid
    And the design has a finding that names S1

  Scenario: A limit of another line is a finding
    Given the edge E1 of the Coast leads to the subdivision Hollister
    And a mains band of the line of the Hollister Branch that begins at E1
    Then the design has a finding that names the band
```

The features enter the gate when the type is built.

### EXAMPLE: The Coast Line at Corporal

The IDs, the names and the limits are illustrative. The names are those of the example of switch 829
([`Object:SWITCH`](#2-objectswitch)).

| Bands | From | To | The method | The IDs of its main tracks, which their sections carry | Their names | Their currents of traffic |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `mains` | Switch 783 at Luchessa | Switch 829 at Corporal | | `T1`, `T2` | "Main 1", "Main 2" | `right`, `left` |
| `mains` | Switch 829 at Corporal | Switch 895 at Logan | | `T3` | None | None |
| `method` | Corporal | Watsonville | `CTC` | | | |

### EXAMPLE: The speed limits at Tamien

This example is illustrative. The figures are those of the prototype's track chart, which has two rows of speeds. Which row is
for passenger trains and which for freight trains is not established. The chart has the figures at mileposts. A switch,
a mast or a speed sign stands at each of them, and which it is at each is not established. The IDs are illustrative.

| The track | Its ID | One row, 48.43 to 48.67 | The other row, 48.43 to 48.67 |
| :--- | :--- | :--- | :--- |
| The main track "M1" | `T1` | 35 | 35 |
| The main track "M2" | `T2` | 35 | 35 |
| The siding "Tamien Siding" | `S1`, a section | 20 | 0 |

From 48.67 the chart has 60 on "M1" and 35 on "M2", and from 49.00 it has 60 on "M1" and 50 on "M2".

## 19. `Object:CROSSING`
*Two tracks that cross at grade and do not connect.*

### ROLE

`crossing`: the place where one track crosses another on the level, a diamond on a
drawing. It always stands in an interlocking, or is the whole of one, with at least two signals: one for each
of the lines that cross. At this point it seems
correct that it is an object of its own, and not a kind of switch (owner, 2026-12-15):
it has no points, no position and no lever.

It has two tracks, in a stated order, and each has two ends:

| End | Path |
| :--- | :--- |
| `left` and `right` of track 1 | From one to the other. |
| `left` and `right` of track 2 | From one to the other. |

`left` and `right` are the two ends of that track, and left is by its own line where it has one.

**A crossing where two lines cross carries the tags of both** ([`Object:LINE`](#27-objectline)). Which of its two tracks is of which line, and
whose main track it is where it also carries `main track`, is open ([Roadmap](Roadmap.md) 6, item 26).

![Crossing X1, with the two ends of each of its tracks](datamodel/crossing.svg)

**The two tracks are independent and they conflict.** A train on one can never pass to
the other, and the two cannot be used at once. Where two switches conflict, their
position says which route is lined. A crossing has no position, so its interlocking keeps two routes apart by the
signals. For a route over one track, every signal mast with a route over the other track is an opposing signal mast
([`Object:ROUTE`](#12-objectroute)): its signal is not asked for that direction, it is proven at stop, and what it
cleared is released. The block of the crossing is vacant as well. So the first of two requests is cleared, and the
other waits.

A crossing is a named type and not an object with clusters: it has no commands, no events
and no state. Whether a train stands on it is asked of the track circuit that covers it
([`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)).

### TYPES

| Field | Type | Behavior |
| :--- | :--- | :--- |
| Its ID | `string` | What identifies it (section 1). Studio assigns it where none is stated. |
| `crossing.name` | `string` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| Its tracks | An ordered list of two | Each has a `left` end and a `right` end, and each end joins one thing. |

### BEHAVIOR

```gherkin
Feature: A crossing

  Background:
    Given a crossing of track 1 and track 2

  Scenario: Each track leads through to its own other end
    Then the path from the left of track 1 leads to the right of track 1
    And the path from the left of track 2 leads to the right of track 2

  Scenario: The tracks do not connect
    Then no path leads from track 1 to track 2

  Scenario: A cleared route over one track holds the signals of the other at stop
    Given a signal for track 1 and a signal for track 2
    And a route over track 1 is cleared
    When the signal for track 2 is asked for
    Then every mast with a route over track 2 shows STOP
```

The features enter the gate when the type is built.

### EXAMPLE

None. CP Corporal has no crossing.

## 20. `Object:ANNOTATION`
*A named thing along a line that a view draws and no logic reads.*

### ROLE

`annotation`: what a timetable or a track chart notes along a line, such as a tunnel, a
fixed bridge, an overpass, a river or a highway crossing. At this point it seems correct
that a line holds its annotations, each with a kind, a name and a position, and that this
is a starting point (owner, 2026-12-15).

**The kind is an open word, and none is built in.** A view draws the kinds that it knows,
and a plain label for any other. Anything more, such as the way a river passes under the
track, belongs to the kind.

**An annotation connects to nothing, and no logic reads it.** What a field unit works is
not an annotation. A grade crossing with flashers and gates, or a movable bridge, is an
object with appliances, and neither has an entry until a layout has one.

An annotation is a named type and not an object: it has no commands, no events and no
state.

### TYPES

| Field | Type | Behavior |
| :--- | :--- | :--- |
| Its ID | `string` | What identifies it (section 1). Studio assigns it where none is stated. |
| Its kind | `string` | An open word: `tunnel`, `river`. |
| Its name | `string` | What the view writes. Nothing is read out of it (4.2). |
| `at` | A location, or a thing that is at one ([`Object:LOCATION`](#28-objectlocation)) | Its position, where it is one point. |
| `from`, `to` | The same, each | Its position, where it is an extent. |

### BEHAVIOR

```gherkin
Feature: An annotation

  Background:
    Given a line with an annotation of the kind "tunnel"

  Scenario: A view that knows the kind draws it
    Given a view that knows the kind "tunnel"
    Then the view draws a tunnel at its position

  Scenario: A view that does not know the kind draws a label
    Given a view that knows no kinds
    Then the view draws the annotation's name at its position

  Scenario: No logic reads it
    When the annotation is removed
    Then every route of the line is as it was
```

The features enter the gate when the type is built.

### EXAMPLE

None is stated for the line through CP Corporal.

## 21. `Object:PROCESSOR`
*The computer that offices and field units run on, and that appliances are wired to.*

### ROLE

`processor`: one running program on a microcontroller board under the layout or on a
host computer. It is the implementation of level 4 ([Data Model](DataModel.md) 3.6). An
office and a field unit are logic, and a processor is what runs that logic. At this point
it seems correct that they are separate objects (owner, 2026-12-17): a field unit changes
with the railroad, and a processor with the electronics.

**A processor runs any number of offices and field units, and each of those runs on one
processor.** At one extreme every field unit has a board of its own beside its track. At
the other, one host computer runs the office and every field unit
([Codeline](Codeline.md) 5).

**The processor states what it runs.** An office and a field unit carry no reference to a
processor. A field unit moves to another board with no change at level 3.

**The processor owns its I/O.** The I2C expanders and the pins belong to it, and so do
the nodes of a C/MRI line that it polls.

**The processor implements appliances.** Each appliance is implemented by one processor.
That processor states the elements that the appliance is made of, and the chips that
those elements are wired to. A processor that runs no office and no field unit and
implements one appliance is a Smart Appliance on a board of its own.

**An element is one working part with its terminals, and it serves one railroad object.**
The elements are a small set, and each has a driver:

| Element | Its terminals | It serves |
| :--- | :--- | :--- |
| A motor | `M`, or two for a machine with two coils | A switch or a derail |
| A servo | `S` | A switch, a derail, or a semaphore arm of a mast |
| A contact, single or changeover | One terminal, or `N` and `R` | A switch (its point contacts), a control |
| A sensor | `OCC` | A track circuit |
| A lamp | One terminal | A lamp of an office or of a fascia |
| A head | Those of its head type | One head of a mast |

An element states the object it serves, the channel that each of its terminals is wired
to, and its settings. An appliance is made of every element that serves its object: a
turnout of a motor and a changeover contact has two feedback bits, and a turnout of a
servo alone has none. A terminal that two elements give to one object is a finding.

**A switch with no motor reports its points with one feedback bit or two.** Feedback taken from the motor's demand needs
a motor (owner, 2026-12-21).

**Each switch of a gang has its own elements.** Switch 827 and its derail `827D` take one
demand, and each has a motor on a channel of its own: the motor of 827 on `0x20/9` and the
motor of `827D` on `0x20/10`. The gang is a fact of the switches
([`Object:SWITCH`](#2-objectswitch)); the wiring states two motors. The two motors can
be wired to one channel, since they take the same demand. A motor that states no channel
is a finding: nothing drives it.

**A device is elements that come together: the logical electrical footprint of one thing
on the layout.** A switch with an OS section is a motor, a changeover contact and a
sensor, with the terminals `M`, `N`, `R` and `OCC`. The device type is an entry of the
catalog, a list of elements, and it is the device's symbol. A device is a convenience: an
element can stand alone, as a sensor wired by hand does. A device whose motor serves a
switch and whose sensor serves a track circuit that the block does not join is a finding
([`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit) states that a switch lies in an OS
section).

**A mast is a device whose elements are its heads.** A head element says how one head is
driven: by two bits through a decoder (`S0`, `S1`), by three lamp outputs (`R`, `Y`, `G`
or `R`, `G`, `B`), by a pixel (`CHAIN`) or by a servo (`ARM`). The form of the mast
and its aspects are the mast appliance's own ([`Object:SIGNAL`](#11-objectsignal)). The heads of one
mast can differ in how they are driven.

**The elements, the devices, the chips and the boards are parts.** [Parts](Parts.md)
defines each one: its terminals or its channels, its settings and what it is made of. A
part's definition is its symbol.

**Sensors, actuators and products are outside the model.** A Tortoise on a Turtle driver
board, a DCCOD detector and a gantry mast are products. A device or an element has a
note, free text of the designer's, for the products, the connector, the cable and
anything else about how it is built. Nothing reads the note. A terminal is wired through
a connector and a cable or by hand, and the record is the same.

**A setting of an element becomes a stored attribute of its appliance.** The mix for yellow
on an `RGB` head, the position of a semaphore arm and the hold time of a detector are
settings. The appliance's core and driver work from the attribute, and the attribute can
be read as well as written. When a layout is loaded, each setting is compared with the
attribute on the appliance:

| The appliance has | What is done |
| :--- | :--- |
| The catalog's default | The layout's value is written. |
| The layout's value | Nothing. |
| Any other value | A person set it. It is left as it is and reported. |

A reported difference is settled by a person, one value at a time, in either direction:
the layout's value is written to the appliance, or the appliance's value is taken into
the layout.

**A chip is a collection of channels at an address.** The processor states each chip by
its type and its address on the bus: an `MCP23017` at `0x21`, a `PCA9685` at `0x40`. The
chip type gives the channels and what each can be. A pixel chain is a collection of
channels at a pin (`D2`), and a C/MRI node is one at its address on the line.

**A board is chips that come together.** A `cpNode-IOX` has one `MCP23017`. A
`cpNode-IOX-Servo` has a `PCA9685` and an `INA219`, each at an address of its own. The
board type is an entry of the catalog, a list of chips with what the board brings, and it
is the board's symbol: a servo on a `cpNode-IOX-Servo` reports a stall, because the board
measures the servo's current. The file states the board's type and the address of each of
its chips. A board is a convenience: a chip can stand alone, as one on a hand-built board
does.

**A channel is one pin of a chip, and it is a number from 0.** A 16-bit expander has the
channels 0 to 15, the bits of its two bytes on the bus. A pixel chain has one channel for
each pixel, and its type gives no count: the chain is as long as the highest channel
that a terminal is wired to, and a pixel below that with no terminal stays dark. A
channel is written with the address of its chip, or the pin of its chain: `0x21/12`,
`D2/2`. The chip's symbol states the number of each pin beside the pin's name. A symbol
that states no number for a pin is a finding. The name (`B5`, `P13`) is the symbol's
label for a reader.

**A pin of the processor's own board is a channel by its printed name,** such as `D3`.
Board pins are sparse, reserved and remappable, so the name is the whole of what is
stated, and the processor's board type gives what the pin can be.

**The terminal says what its channel is.** A channel can be a digital input, a digital
output, an analog input, a PWM output, a servo output or a pixel. A channel that can be
several is set up as the terminal wired to it needs, by the driver. The designer wires
terminals to channels in any order. A terminal on a channel that cannot be what it needs
is a finding: an input on a `PCA9685`, a servo on a chip set up for lamps. Two terminals on one
channel are a finding, except the motors of the switches of one gang.

**The sense of a terminal is a setting of its wiring.** `sense` is `LOW` or `HIGH`: the
level at which the bit is asserted. It is below the appliance. The appliance and
everything above it state NORMAL, REVERSE, occupied and an aspect, and no level. `sense`
applies to a digital input, to a digital output, and to a PWM output that drives a lamp:
`LOW` for a lamp wired common anode, `HIGH` for common cathode. A servo output, an analog
input and a pixel have no sense, and a `sense` stated for one is a finding.

**A setting of level 4 has a default at each level above it, and the nearest one holds.**
A setting of an element, such as `holdoff.dropout_ms`, the mix for yellow on an `RGB` head
or the position of a semaphore arm, has four levels:

| Where it is stated | Example |
| :--- | :--- |
| The element's record | The sensor of `829T1` holds for 500 ms. |
| The processor | Every detector on this processor holds for 2000 ms. |
| The layout | Every detector on the layout holds for 2000 ms. |
| The catalog | The element: a sensor holds for 1500 ms. |

`sense` has five levels:

| Where it is stated | Example |
| :--- | :--- |
| The terminal | The `R` contact of switch 829 is asserted low. |
| The chip | Every bit of the expander at `0x21` is asserted high. |
| The processor | Every bit on this processor is asserted low. |
| The layout | Every bit on the layout is asserted low. |
| The catalog | The element states the sense of each of its terminals: `M` of a motor is asserted high. Any other bit is asserted low. |

A reader of the layout file finds the value that holds by this rule. The file states
each value once, at the level where the designer put it, and its derived part holds none
of them (owner, 2026-12-17; at this point it seems correct).

**A physical office has an element for each lever, button and lamp of its machine.**
An office's controls and lamps are at level 3 ([`Object:OFFICE`](#13-objectoffice)), and
every office has them. A machine that is built adds, on the office's processor, an element
for each one: it serves the control or the lamp, and states wiring and settings as an
element of the plant does. An office on a screen simulates them. A
machine that is built is also shown on a screen, as Studio shows it while it is edited
(owner, 2026-12-17).

**An appliance with no element is not built here.** The field unit finds it under its id,
where a Smart Appliance that someone else made or a simulated one answers
([`Object:TRANSPORT`](#23-objecttransport)). A run can also give a simulated driver to an
appliance that is built: simulation is a property of a run, and the layout states the
hardware only.

**The processor owns its transports and states its bindings**
([`Object:TRANSPORT`](#23-objecttransport)). Every processor has the `LOCAL` transport.
Its other transports are its connections to a broker, a serial line or line wires.

**The processor holds the connection to each code line.** When that connection is lost,
every end that runs on the processor is lost with it, and one announcement on each code
line names them all ([`Object:CODE_LINE`](#14-objectcode_line)).

**The program of a processor is the sum of what is placed on it.** A field unit brings its
vital logic, a transport its code, a board what the board brings, a chip its driver, and
an element the core and the driver of its appliance ([Parts](Parts.md) 7). The
processor's board states I/O and nothing else. The language of the program follows from
the board and from what is generated for it. Two programs on one computer are two
processors.

A processor is a named type: it has no commands, no events and no state of its own.

**Not defined:** the alert for a processor that is lost ([Roadmap](Roadmap.md) 6, item 11).

### TYPES

| Field | Type | Behavior |
| :--- | :--- | :--- |
| `processor.id` | `string` | It identifies the object, and every reference holds it (section 1). It is unique on the layout. Studio assigns it where none is stated. |
| `processor.name` | `string` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). It is empty where none is stated. |
| `processor.board` | `string` | The kind of board or computer, such as `cpNode-Xiao`. |
| What it runs | A relationship | Its offices and its field units. |
| Its chips | A relationship | Each with its type and where it is: an `MCP23017` at `0x20`, a pixel chain at `D2`. Chips that come as a board are stated under the board, with its type. |
| Its defaults | A list of settings | The defaults for everything on the processor. Each chip has a default `sense`. |
| Its transports | A relationship | `LOCAL`, and none or more others ([`Object:TRANSPORT`](#23-objecttransport)). |
| Its elements | A list | Each with its kind, the object it serves, its wiring and its settings. Elements that come as a device are stated under the device, with its type. |

### BEHAVIOR

```gherkin
Feature: A processor

  Scenario: One announcement takes down every end it runs
    Given a binding that detects the loss of an end
    And a processor that runs the field units of Corporal and of Sargent
    When the processor is cut off
    Then the announcement is "DOWN Corporal Sargent"

  Scenario: A field unit works the same on another processor
    Given the field unit of Corporal runs on one processor
    When it is moved to another processor
    Then its controls, its indications and its lockings are as they were

  Scenario: An appliance that is stated twice is a finding
    Given two processors that each state a motor that serves switch 829
    Then a finding names switch 829 and both processors

  Scenario: The nearest default holds
    Given the catalog's sense is LOW
    And the chip at 0x21 states the default sense HIGH
    And the R terminal of switch 829 on that chip states the sense LOW
    Then the sense of M and N of switch 829 is HIGH
    And the sense of R is LOW

  Scenario: A terminal on a channel that cannot serve it is a finding
    Given a chip whose channels are PWM outputs for lamps
    When a terminal that needs a servo channel is wired to it
    Then a finding names the terminal and the chip

  Scenario: One device makes two appliances
    Given a device of a motor and a changeover contact that serve switch 829 and a sensor that serves 829T1
    Then the turnout of switch 829 has the terminals M, N and R
    And the detector of 829T1 has the terminal OCC

  Scenario: A servo with no contacts has no feedback bits
    Given a servo that serves switch 829 and no contact that does
    Then turnout.feedback_bits of switch 829 is 0

  Scenario: A servo on a board that measures current reports a stall
    Given a servo wired to the PCA9685 of a cpNode-IOX-Servo board
    When the servo is jammed
    Then the turnout raises STALL

  Scenario: Each pixel of a chain is a channel
    Given a pixel chain at the pin D2
    When head B of mast 836WAB is wired to D2/2 and a lamp to D2/0
    Then no finding is made

  Scenario: An appliance with no element runs on a simulated driver
    Given no processor states an element that serves switch 829
    When the layout is run
    Then switch 829 is worked by a simulated driver
```

The features enter the gate when the type is built.

### EXAMPLE: The processors of CP Corporal and its office

| Processor | Board | It runs | It implements |
| :--- | :--- | :--- | :--- |
| `Corporal` | `cpNode-Xiao` | The field unit of CP Corporal. | Every device of CP Corporal, on three `cpNode-IOX` boards with their chips at `0x20`, `0x21` and `0x22`. The device of switch 829 and `829T1`: `M` `0x21/12`, `N` `0x21/13`, `R` `0x21/14`, and `OCC`. |
| `SouthCTC` | `cpNode-Xiao` | The office that works CP Corporal. | None. |

## 22. `Object:HOUSE`
*The bungalow at a control point.*

### ROLE

`house`: the bungalow beside the track where a maintainer works, with a telephone and
the prototype's relays. It is at level 2 ([Data Model](DataModel.md) 3.2): it belongs to
a place and has a location on the line. At this point it seems correct that it is an
object of its own (owner, 2026-12-17), because a house can stand where no maintainer
call does, as at Gilroy Caltrain and Watsonville.

**A maintainer call refers to the house where its lamp stands**, and takes its location from
it ([`Object:MAINTAINER_CALL`](#7-objectmaintainer_call)).

**An interlocking can have more than one house.** The ends of a siding can be a mile or
more apart, so Christopher has one at each end. The number of houses says nothing about
the number of signals: a place with one signal can have two, and a place with two
signals can have one.

**A house can be a station of the code line.** The encoding says what a station is. On a
US&S 506 encoding it is one house, and on the AAR encoding the whole interlocking
([Code Line Interface](codeline/README.CodeLine.md) 7.1).

**A house is neither a field unit nor a processor.** On the prototype the safety logic
is in the house. On a layout one field unit holds the whole of Christopher, with both
its houses, and its processor can be anywhere.

A house is a named type and not an object: it has no commands, no events and no state.

### TYPES

| Field | Type | Behavior |
| :--- | :--- | :--- |
| `house.id` | `string` | It identifies the object, and every reference holds it (section 1). It is unique within its place and kind. Studio assigns it where none is stated. |
| `house.name` | `string` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). It is empty where none is stated. |
| Its location | A location ([`Object:LOCATION`](#28-objectlocation)) | Where it stands on the line. Where it is not stated, it is that of its place. |

### BEHAVIOR

```gherkin
Feature: A house

  Background:
    Given the place Christopher with the houses North and South

  Scenario: A maintainer call is at its house
    Given a maintainer call that refers to the house South
    When the house South is moved to a location at 81.7
    Then the maintainer call is at that location

  Scenario: A house needs no maintainer call
    Given no maintainer call refers to the house North
    Then the house North is still shown, and nothing is reported
```

The features enter the gate when the type is built.

### EXAMPLE: The houses of Christopher

| House | Distance of its location | Maintainer call |
| :--- | :--- | :--- |
| `North` | 81.3 | `1` |
| `South` | 81.6 | `2` |

## 23. `Object:TRANSPORT`
*What carries messages to and from a processor, and the encodings that bind an interface to it.*

### ROLE

`transport`: a mechanism that carries messages. It is at level 4
([Data Model](DataModel.md) 3.6). At this point it seems correct that a transport belongs
to its processor (owner, 2026-12-17).

**An encoding exists only inside a transport.** A transport is the mechanism, and an
encoding says what a message on it contains. An encoding that is stated outside a
transport is an error.

**An encoding binds one interface to its transport.** The data model has two interfaces
that cross between programs, and each is defined with no carrier in it:

| Interface | What it is | Defined in |
| :--- | :--- | :--- |
| The code line | The control packet and the indication packet of each station, and the announcements. | [`Object:CODE_LINE`](#14-objectcode_line), [Code Line Interface](codeline/README.CodeLine.md) |
| The appliance API | The attributes, events and commands of a Smart Appliance. | [Smart Appliances](SmartAppliances.md) |

A binding is an encoding on a transport: a serializer that puts one of those interfaces
onto that carrier. The same control packet of Corporal is `0110010010` under `BITS`, one
bit for each term in an order that both ends are built with, and
`827NWS (827RWS) 829NWS (829RWS) ...` under `AAR`.

**Each kind of transport has its encodings:**

| Kind of transport | What it is | Its settings | Binds the code line | Binds the appliance API | Other |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `LOCAL` | A call inside one program. | None | `DIRECT` | `DIRECT` | |
| `MQTT` | A connection to a broker. | The broker's address | `AAR` ([Code Line over MQTT](bindings/CodeLineMQTT.md)), `BITS` | `Smart Appliance` ([MQTT Binding](bindings/MQTT.md)), `JMRI` | |
| `TIMECODE` | The line wires of a relay code line. | None | `USS506`, `BITS` | | |
| `CMRI` | A C/MRI serial line. | The serial port and its baud rate | | | `CMRI`: the input and output bits of its nodes |

An encoding on `MQTT` states the root of its topics. The topics of a station or of an
appliance are formed under that root from its ID.

**`LOCAL` is the transport inside one program, and every processor has it.** Its reach is
its own processor. Its one encoding is `DIRECT`: the values of the interface are handed
over as they are, with no bytes and no topic. In a C++ program `DIRECT` is the
[C++ binding](bindings/Cpp.md). `LOCAL` has no settings.

**A processor states its bindings, and the selection follows.** No office, field unit
or appliance states a transport. One rule selects:

| Connection | Selected binding |
| :--- | :--- |
| Two ends on the same processor | `DIRECT` on `LOCAL`. |
| A field unit and its office on different processors | The code line binding that the office's processor states. |
| A field unit and an appliance that another processor implements | An appliance binding that the implementing processor states. |
| A field unit and an appliance that no processor implements | The appliance binding that the field unit's own processor states. |

**An appliance has an id, the same on every transport.** It follows from the place of the
appliance, where it is used and what it works: `Corporal:830WAB` for a mast,
`Corporal:office:lock-control:827` and `Corporal:field:lock-control:827` for the two lock
controls of switch 827 ([MQTT Binding](bindings/MQTT.md) 1). A binding places the id on its
carrier, as `Smart Appliance` on `MQTT` forms the topics of the appliance from the root of
the encoding, the role and the id.

**An appliance that no processor implements is found under its id.** The field unit of
Corporal needs a mast `830WAB` because its interlocking has one. Where no processor states
elements for that mast, the field unit looks for `Corporal:830WAB` through the appliance
binding of its own processor, and whatever answers there is the mast: a Smart Appliance
that was bought and provisioned with that id, or a simulated one that a run starts. The
layout file states nothing about which. Where the field unit's processor states no
appliance binding, a run supplies the appliance inside the field unit's own program.

**A processor mirrors the appliances that it implements onto each appliance binding that
it states.** This is independent of how the field unit reaches them. A field unit uses the
turnout of switch 829 through `DIRECT`, and a tool that audits or maintains the layout
from elsewhere reads the same turnout under its id on `MQTT`. An appliance on a processor
that states no appliance binding beside `DIRECT` can be watched by nothing outside that
program.

**The derived part of the layout file holds the binding of each field unit's end of a
code line** ([File Form](FileForm.md) 6.4). The binding of an appliance follows from its
id, from the processor whose elements serve it and from the transports that the processors
state. A reader works those out.

**A code line has one binding for every field unit that is on another processor than its
office.** The processor of an office states one code line binding beside `DIRECT`. The
processor of each of those field units connects to the same transport with the same
settings.

**The code that a processor needs is derived**: that of its own bindings, and that of each
binding selected for an end or a consumer on it.

**One transport can carry several encodings, and a processor can have several
transports.** A code line and the appliances of an interlocking can share one MQTT broker
under different topic roots, or use two brokers.

**Each office chooses its own.** One office of a layout can work its stations over
`MQTT`, and another over `TIMECODE` (owner, 2026-12-17).

**The nodes of a C/MRI line belong to its transport**, each under its address on the
line. The appliances on their bits are implemented by the processor that owns the
transport ([`Object:PROCESSOR`](#21-objectprocessor)).

A transport is a named type: it has no commands, no events and no state.

**At this point it seems correct** that the code line and the appliance API are treated
alike, and that `LOCAL` is a transport as the others are (owner, 2026-12-17).

### TYPES

| Field | Type | Behavior |
| :--- | :--- | :--- |
| `transport.id` | `string` | It identifies the object, and every reference holds it (section 1). It is unique within its processor. Studio assigns it where none is stated. |
| `transport.name` | `string` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). It is empty where none is stated. |
| `transport.kind` | `LOCAL` \| `MQTT` \| `TIMECODE` \| `CMRI` | The mechanism. |
| Its settings | By kind, as above | Where it connects. |
| Its encodings | A list | Each with its name and, on `MQTT`, the root of its topics. |
| Its nodes | A list, on `CMRI` | Each with its address and its type. |

### BEHAVIOR

```gherkin
Feature: A transport

  Scenario: A field unit on its office's processor is bound directly
    Given a processor that runs the office and the field unit of Sargent
    Then the binding selected for Sargent's end of the code line is DIRECT on LOCAL

  Scenario: A field unit on another processor uses the office's code line binding
    Given the office's processor states AAR on an MQTT transport
    And the field unit of Corporal runs on another processor
    Then the binding selected for Corporal's end of the code line is AAR on that transport
    And the processor of Corporal needs the code for MQTT and for AAR

  Scenario: A field unit elsewhere and no code line binding is a finding
    Given the office's processor states no code line binding beside DIRECT
    And the field unit of Corporal runs on another processor
    Then a finding says that the office cannot reach Corporal

  Scenario: Two code line bindings on one office's processor are a finding
    Given the office's processor states AAR on MQTT and USS506 on TIMECODE
    Then each of the two bindings has a finding

  Scenario: An appliance is used directly and is also mirrored
    Given the processor of Corporal implements switch 829
    And it states Smart Appliance on an MQTT transport
    Then the binding selected for the field unit of Corporal to reach switch 829 is DIRECT on LOCAL
    And switch 829 answers as Corporal:829 through Smart Appliance on that transport

  Scenario: An appliance that no processor implements is found under its id
    Given no processor states an element that serves mast 830WAB
    And the processor of Corporal states Smart Appliance on an MQTT transport
    Then the field unit of Corporal reaches mast 830WAB as Corporal:830WAB through Smart Appliance on that transport

  Scenario: A bought appliance and a simulated one are the same to the field unit
    Given no processor states an element that serves mast 830WAB
    When a simulated mast answers as Corporal:830WAB
    Then the field unit of Corporal works it as it works a mast that was bought

  Scenario: An appliance on another processor is reached through that processor's binding
    Given another processor implements derail 827D and states Smart Appliance on MQTT
    Then the binding selected for the field unit of Corporal to reach 827D is Smart Appliance on that transport

  Scenario: An appliance on another processor with no binding is a finding
    Given another processor implements derail 827D and states no appliance binding beside DIRECT
    Then a finding says that the field unit of Corporal cannot reach 827D

  Scenario: A code line and the appliances share a broker
    Given a processor with one MQTT transport
    And the encodings AAR and Smart Appliance on it, with different topic roots
    Then each receives only the messages under its own root

  Scenario: Two offices use different transports
    Given an office whose processor states AAR on MQTT
    And another office whose processor states USS506 on TIMECODE
    Then the processor of each field unit of the first needs the code for MQTT
    And the processor of each field unit of the second needs the code for TIMECODE

  Scenario: An encoding on the wrong kind of transport is a finding
    Given a TIMECODE transport
    When the encoding AAR is stated on it
    Then a finding says that AAR rides on MQTT
```

The features enter the gate when the type is built.

### EXAMPLE: The transports of CP Corporal and its office

The processor `SouthCTC` runs the office. Beside `LOCAL` it has one transport, `MQTT`, to
the broker at `192.168.1.21:1883`, with the encoding `AAR` under the root
`/layout/SPCoast/codeline`. The processor `Corporal` runs the field unit and implements
its appliances. The derivation selects:

| Connection | Binding |
| :--- | :--- |
| The code line, between the office and the field unit of Corporal | `AAR` on `MQTT` of `SouthCTC` |
| The field unit of Corporal and switch 829 | `DIRECT` on `LOCAL` of `Corporal` |

Every appliance of Corporal has elements on the processor `Corporal`, which states no
appliance binding beside `DIRECT`: none is mirrored. With a `Smart Appliance` encoding on
an `MQTT` transport of that processor, each would answer under its id, and a mast whose
elements were taken out of the file would be found there.

So the program of `Corporal` holds the code for MQTT and for `AAR`, and reaches the same
broker.

## 24. `Object:TRAIN_ORDER_SIGNAL`
*The train order signal of a station, with a face for each direction.*

### ROLE

`train_order`: the signal at a station with which its operator tells an approaching train whether there
are train orders for it. It belongs to timetable and train order operation
([Background](Background.md) 5.2). It is non-vital: it is in no route, and no locking reads it.

**A board and its faces.** One signal is one board at a place. It has a face for each direction that it
speaks to, named by the direction letter of the layout: `E` and `W`, or `N` and `S`. A board with one face
names that one. The board has an ID, unique within its place and kind, and a name that is a label (section 1). The ID of a
face is that of its board with its letter, `Gilroy.E`.

**A face shows one of three indications**, and each says what a crew does:

| Indication | The orders | The crew |
| :--- | :--- | :--- |
| `STOP` | Form 31 orders, which the engineer signs for | Stops and signs for them. |
| `APPROACH` | Form 19 orders | Takes them on the move, handed up at reduced speed. |
| `CLEAR` | None | Passes. |

**Each face has a lever, worked at the station.** The lever is held: a toggle or a rotary lever with three
positions, which a single-pole, double-throw switch with its centre off provides. It has two contacts:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| Contact | `stop` | Input | Closed while the lever is at stop. |
| Contact | `slow` | Input | Closed while the lever is at slow. |
| Lamps, up to three | `lamp` | Output | Red, yellow or green: the position of the lever. |

The field unit of the place reads the lever and asks the face for its indication. The lever is a control of
the field ([File Form](FileForm.md) 3.19). The code line carries nothing of it, and an office has no control
or lamp for it.

**Each face is an appliance**, [`Appliance:TRAINORDER`](appliances/README.Appliances.md#appliancetrainorder):
a mast of one head that is asked for an indication. The era of train orders is the era of the semaphore,
and at many stations the lever moved the blade by hand. On a layout the head is commonly an arm that a
servo moves.

> **Not built yet.** No program makes this object or its appliance
> ([Codeline 66](https://github.com/plocher/Codeline/issues/66)).

### COMPOSED CLUSTERS

For each face:

- [`Cluster:MAST`](clusters/README.Clusters.md#clustermast) *(required; `mast.heads = 1`)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

### BEHAVIOR

```gherkin
Feature: A face of a train order signal shows what its lever asks for

  Scenario: The lever at its centre shows no orders
    Given the lever of face Gilroy.E has neither contact closed
    Then face Gilroy.E is asked for CLEAR

  Scenario: The lever at slow shows Form 19 orders
    Given the lever of face Gilroy.E has its slow contact closed
    Then face Gilroy.E is asked for APPROACH

  Scenario: The lever at stop shows Form 31 orders
    Given the lever of face Gilroy.E has its stop contact closed
    Then face Gilroy.E is asked for STOP

  Scenario: Both contacts closed show the more restrictive
    Given the lever of face Gilroy.E has both contacts closed
    Then face Gilroy.E is asked for STOP

  Scenario: The lamps follow the lever
    Given the lever of face Gilroy.E has its slow contact closed
    Then the lamp of the lever shows yellow
```

### EXAMPLE: The train order signal at Gilroy

The board `Gilroy` has the faces `E` and `W`.

| Thing | Reference | Id |
| :--- | :--- | :--- |
| Face `E` | `{"at": "Gilroy", "train order": "Gilroy", "face": "E"}` | `Gilroy:Gilroy.E` |
| Its lever | `{"at": "Gilroy", "train order control": "Gilroy", "face": "E"}` | `Gilroy:field:train-order-control:Gilroy.E` |

Gilroy is a place under CTC, where the dispatcher authorizes trains by signal indication. Its board is
there to show the form, and a validation check reports it ([File Form](FileForm.md) 5.3).

## 25. `Object:LAYOUT`
*The model railroad that is designed and built.*

### ROLE

`layout`: the whole railroad, and what holds on all of it: its name, the railroad that it follows, the era and the
rulebook ([Data Model](DataModel.md) 3.3). It contains the subdivisions. It also states the designer's preferences,
which say how a design tool fills in what the designer leaves to it.

**A fact says what the railroad is, and a preference says how this designer likes things filled in.** What follows from a
preference is written on the things themselves, and every other reader reads the things.

A layout is a named type: it has no commands, no events and no operating state.

### TYPES

| Type | Values or fields |
| :--- | :--- |
| `Directions` | `left` and `right`, each a word of the timetable: `West` and `East`. |
| `IgnoredFinding` | `check`: the ID of a validation check. `item`: the ID of an object. `reason`: a `string`, optional. |
| `Preferences` | `switch names`: whether the numbers of the switches are odd or even. `main track numbers`: whether the names that a design tool gives to the main tracks of a band are numbered `top down` or `bottom up`. `trains keep to`: the side that gives each track of double track its current of traffic. `new track`: whether a design tool gives new track a track circuit (`detected`, the default) or leaves it `dark`. `speed limits`: which limits the logic uses. The unit of distance: miles, which is the default, kilometers, or miles and chains. [The Layout File](FileForm.md#31-layout-and-subdivision) 3.1 gives the values of each. |

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `name` | `string` | None. Its absence is a finding. | A label. |
| `railroad` | The ID of a railroad ([File Form](FileForm.md) 3.24) | Not known | The prototype railroad. |
| `region` | `string` | Not known | The part of it that the layout follows. |
| `era` | `string` | Not known | The year or years: `1992`, `1960+`. |
| `rulebook` | The ID of a rulebook | That of the railroad in the era | It gives the aspects of the signals. |
| `mast family` | An enumeration: `COLOR_LIGHT`, `POSITION_LIGHT` ([File Form](FileForm.md) 3.1) | The family that the railroad had in the era, where it had one | The family of the layout's masts ([`Object:SIGNAL`](#11-objectsignal)). |
| `directions` | `Directions` | `left` and `right` | The timetable's words for the two directions. |
| `car length` | `uint16` *(scale feet)* | `50` | The standard car of the era. The length of a section is read as a number of them ([`Object:SECTION`](#33-objectsection)). |
| `preferences` | `Preferences` | The default of each | How a design tool fills in what the designer leaves to it. |
| Its tag table | A list of tags | The factory tags | *The form of the field is proposed, and not yet ruled.* The tags that an object of the layout can list ([`Object:TAG`](#35-objecttag)). |
| Its layer table | A list of layers | None | *The form of the field is proposed, and not yet ruled.* The layers that an object of the layout can state ([`Object:LAYER`](#38-objectlayer)). |
| Its recipes | A list of recipes | None | *Proposed, and not yet ruled.* What Studio saved to show again ([`Object:RECIPE`](#39-objectrecipe)). |
| `defaults` | Settings | The catalog's, one by one | The settings that hold for every processor of the layout. |
| Its disabled checks | A list of IDs of validation checks | *Proposed:* none, so every check is enabled | The checks that are not run ([`Object:VALIDATION_CHECK`](#36-objectvalidation_check)). |
| Its ignored findings | A list of `IgnoredFinding` | None | The findings that the designer has accepted as exceptions ([`Object:FINDING`](#37-objectfinding)). |

*Proposed, and not yet ruled:* the layout has the lists of disabled checks and of ignored findings, and a subdivision has none of its own.

### BEHAVIOR

```gherkin
Feature: A layout

  Background:
    Given a layout with the era 1992 and a subdivision that states no era

  Scenario: A subdivision has what the layout states
    Then the era of the subdivision is 1992

  Scenario: The unit of distance changes no order
    Given a line with the locations A at 83.0 and B at 83.5
    When the preference for the unit of distance is changed to kilometers
    Then B still follows A
```

The features enter the gate when the type is built.

### EXAMPLE: SPCoast

| Field | Value |
| :--- | :--- |
| `name` | SPCoast |
| `railroad`, `region`, `era` | `SP` ("Southern Pacific"), Coast Line, 1992 |
| `directions` | `left` is West, `right` is East |
| It contains | The subdivision Coast |

## 26. `Object:SUBDIVISION`
*A route of a railroad with a timetable of its own, used for dispatching.*

### ROLE

`subdivision`: what holds on its lines where nothing else is stated, and whatever differs from the layout
([Data Model](DataModel.md) 3.3). The layout contains it, and it contains its lines.

**A branch is a subdivision of its own.** At this point it seems correct that the Hollister Branch is a subdivision beside
the Coast (owner, 2026-12-22). The two meet at an edge ([`Object:EDGE`](#42-objectedge)).

**One type stands for every such territory.** At this point it seems correct that a branch, a division, a subdivision and an industrial plant with
track work of its own are each a subdivision (owner, 2026-12-23). So the Hollister Branch and the
Vasona Industrial Lead are each one. Santa Clara and the yard storage lead at Michael are not subdivisions: at this point it seems
correct that the layout stops there for now (owner, 2026-12-26), and each is an edge that states no `leads to` ([`Object:EDGE`](#42-objectedge)). *Proposed, and not yet ruled:* a subdivision can state its `kind`, a label for people.

A subdivision is a named type: it has no commands, no events and no operating state.

### TYPES

The types are those of [`Object:LAYOUT`](#25-objectlayout).

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it on the layout. |
| `name` | `string` | None | A label. |
| `kind` | `string` | None | *Proposed, and not yet ruled.* A label that says what the railroad calls it, such as `branch`, `industrial lead` or `yard`. No logic reads it. |
| `method` | The word of a method of operation | None. Main track that no band covers either is a finding. | The method of operation where no band of a line states one ([`Object:BAND`](#18-objectband)). |
| `office` | The ID of an office | The only office of the layout | The office that has every station of the subdivision, where no assignment of a line says otherwise. |
| `railroad`, `region`, `era`, `rulebook`, `mast family`, `directions`, `car length` | As in the layout | The layout's, one by one | What differs in this subdivision. |
| `preferences` | `Preferences` | The layout's, one by one | The preferences that differ in this subdivision. |

### BEHAVIOR

```gherkin
Feature: A subdivision

  Background:
    Given a layout with the direction words West and East
    And a subdivision with the direction words South and North and the method DTC
    And a line of that subdivision

  Scenario: What it states holds in place of the layout's
    Then the direction words of the line are South and North

  # Proposed, and not yet ruled.
  Scenario: No logic reads its kind
    When the kind of the subdivision is changed from "branch" to "industrial lead"
    Then every route of the line is as it was

  Scenario: Its method holds where no band of the line states one
    Given a method band CTC from the station A to the station B
    Then the method from A to B is CTC
    And the method beyond B is DTC
```

The features enter the gate when the type is built.

### EXAMPLE: The Coast and the Hollister Branch

| Subdivision | `method` | It contains |
| :--- | :--- | :--- |
| `Coast` | `CTC` | The line `Coast` |
| `Hollister` | `DTC` | The line `Hollister`, whose track goes from the edge past the `reverse` end of the Coast's switch 797 |

Everything else is the layout's.

## 27. `Object:LINE`
*A main line or a branch line, with its locations in order from an origin.*

### ROLE

`line`: a line of the railroad ([Background](Background.md#51-trackage-lines-and-locations) 5.1), as the linear structure of a subdivision ([Data Model](DataModel.md) 3.3). The subdivision contains the line, and
the line contains its locations, its stations, its equations, its bands, its assignments and its annotations.

**A line is where its track is.** Its track is every thing of track that carries its tag (below), and it runs to its edges
([`Object:EDGE`](#42-objectedge)). At this point it seems correct that a line states neither where it begins nor where it ends (owner,
2026-12-24). Which end a view draws first follows from the locations of the line.

**A branch meets the line that it leaves at an edge.** At this point it seems correct that switch 797 at Carnadero is
wholly the Coast's, and that the Hollister Branch goes on past the fouling point of its `reverse` leg, at a joint, which is
the edge there (owner, 2026-12-22; [Data Model](DataModel.md) 3.4). The switch and the track as far as the edge are
the Coast's, and the track past it is the branch's.

**Of a branch that is not defined, the design says that it exists and which switch leads to it.** At this point it seems
correct that where the distances of the branch begin is stated when its subdivision is defined (owner, 2026-12-22).

**The switch and the masts of the junction are the Coast's.** At this point it seems correct that nothing of one line's
place stands on another line's track (owner, 2026-12-22). [Data Model](DataModel.md) 3.3 says what the branch contributes.

**A thing of track states its line by carrying the tag of that line.** A thing of track is a section, a switch, a derail, a
crossing or an edge. At this point it seems correct that each line gives one tag, whose word is the ID of the line, that
each thing of track carries the tag of its line, and that a line does not list its track (owner, 2026-12-23;
[`Object:TAG`](#35-objecttag)). A thing of track that carries no line's tag is a finding, and so is a section or a switch that carries
the tags of two lines. A crossing where two lines cross carries both ([`Object:CROSSING`](#19-objectcrossing)). Whether a derail or an
edge can carry two is open ([Roadmap](Roadmap.md) 6, item 26).

**A section states its main track in the same way**, by the ID of a main track of a band ([`Object:BAND`](#18-objectband)).

**The track of a line is every thing of track that carries its tag.** The tag `main track` beside the tag of a line says whose main
track the thing is ([Data Model](DataModel.md) 3.3). A line with no such track has no main track.

A line is a named type: it has no commands, no events and no operating state.

### TYPES

| Type | Values or fields |
| :--- | :--- |
| `Equation` | `after`: the last station before the point. `left` and `right`: the distance of the point by the count on each side of it. |
| `Assignment` | `from` and `to`, each a station, both included, and the ID of the office that has them. |

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it. |
| `name` | `string` | None | A label. |
| `distances rise to` | `left`, `right` | `right` | The side toward which the distances of this line increase. |
| `track class` | `uint8`, 1 to 9 | `3` | The class of its main track ([Data Model](DataModel.md#speed) 3.4). |
| `equations` | A list of `Equation`, in the order of the line | None | Where the count of distance steps. |
| `mains` | A list of bands | Nothing stated | The main tracks, how they are used, and where ([`Object:BAND`](#18-objectband)). |
| `method` | A list of bands | The subdivision's method | The method of operation, and where. |
| `passenger speed`, `freight speed` | A list of bands each | The limit of the track class | The timetable's speed limits, and where. |
| `office` | A list of `Assignment` | The subdivision's | Which stations each office has. |
| `annotations` | A list of annotations | None | What a view draws along the line ([`Object:ANNOTATION`](#20-objectannotation)). |
| Its tag | A tag | Derived | Its word is the ID of the line ([`Object:TAG`](#35-objecttag)). |
| Its track | A list of track objects | Derived | Every thing of track that carries its tag. |
| Its main track | A list of track objects | Derived | Those of its track that are tagged `main track`. |

### BEHAVIOR

```gherkin
Feature: The main track of a line

  Background:
    Given the subdivision Coast with the line Coast, and the switch 797 and the section S1 at its normal end, both tagged "Coast"
    And 797 stands in a mains band with two main tracks from Luchessa to Corporal
    And the track past the reverse end of 797 ends at the edge E1, which leads to the subdivision Hollister
    And the subdivision Hollister with the line Hollister, and the section S2 past E1, tagged "Hollister"
    And 797, S1 and S2 are tagged "main track"

  Scenario: The main track of a line goes on through the switch where a branch leaves
    Then 797 and S1 are main track of Coast

  Scenario: The track of the branch goes on past the edge
    Then S2 is main track of Hollister
    And 797 is not main track of Hollister

  Scenario: Track with no tag is not main track
    When the tag "main track" is taken from S1
    Then S1 is not main track of Coast

  Scenario: A thing of track with no line's tag is a finding
    When the tag "Coast" is taken from S1
    Then the design has a finding whose item is S1

  Scenario: A section with the tags of two lines is a finding
    When S1 is tagged "Hollister" as well
    Then the design has a finding whose item is S1

  Scenario: A line with no tagged track has no main track
    Given a line on which nothing is tagged "main track"
    Then the line has no main track
```

The features enter the gate when the type is built.

### EXAMPLE: The Coast Line

| Field | Value |
| :--- | :--- |
| `equations` | After Lick: `left` 50.94, `right` 51.64 |
| `mains`, from switch 783 at Luchessa to switch 829 at Corporal | "Main 1" with the current of traffic `right`, "Main 2" with `left` |
| `mains`, from switch 829 at Corporal to switch 895 at Logan | One main track |
| `method` | None. The subdivision's CTC holds. |
| Its stations | San Jose to Watsonville Junction, eighteen of them |

## 28. `Object:LOCATION`
*A named point of a line.*

### ROLE

`location`: a point of the linear picture that the timetable draws ([Data Model](DataModel.md) 3.3). Its line contains it.
Anything that needs a point refers to a location: a switch, a joint, a station, a house, a sign, the limit of a band ([`Object:BAND`](#18-objectband)).
At this point it seems correct that the location knows nothing of what is there, and that two things at one point refer
to one location (owner, 2026-12-22).

**The location is the one object that records position on the track plan.** At this point it seems correct that a thing names its location and has no
distance of its own, and that many things share one: two opposing masts and the joint where they stand, and the same again on a second main track.
Things at one location have the order in which the track connects them. A model layout is selectively compressed, and a check assumes no
finer position than the locations give (owner, 2026-12-25).

**Its place in the order is what the data model uses.** The numbers of the distances give the order, and nothing on the
layout is measured by them. Two locations with one distance are one point.

**A thing in a place is at the location of its place** unless it refers to one of its own
([`Object:PLACE`](#31-objectplace)). A thing with neither is a finding.

A milepost, the sign on its post, is a thing that stands at a location.

A location is a named type: it has no commands, no events and no operating state.

### TYPES

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it on its line (4.2). |
| `name` | `string` | None | A label. |
| `distance` | A number, with the decimals that the designer states | None | How far it is from the origin of the line. The preference of the layout says in what unit ([`Object:LAYOUT`](#25-objectlayout)). |
| Its position in the order of the line | `uint16` | Derived | From the distances, after the equations. |

### BEHAVIOR

```gherkin
Feature: A location

  Background:
    Given a line with the locations A at 83.0 and B at 83.5
    And a station and a house that refer to B

  Scenario: What refers to a location moves with it
    When the distance of B is changed to 83.6
    Then the station and the house are at 83.6

  Scenario: The order follows the equations
    Given an equation after B with 83.8 on its left and 63.8 on its right
    And a location C at 64.0 beyond the equation
    Then the order of the line is A, B, C

  Scenario: A thing with no location is a finding
    Given a switch that refers to no location, in a place that refers to none
    Then the file is valid
    And the design has a finding that names the switch
```

The features enter the gate when the type is built.

### EXAMPLE: Corporal on the Coast Line

| Location | `distance` | What refers to it |
| :--- | ---: | :--- |
| Corporal | 83.0 | The station Corporal, the place Corporal, and the limits of the bands that end at the station |
| Sargent | 83.6 | The station Sargent |

## 29. `Object:STATION`
*An item of the timetable and of the dispatcher, at a location.*

### ROLE

`station`: a named stop, control point or interlocking that the timetable of a line lists
([Data Model](DataModel.md) 3.3). At this point it seems correct that a station is at a location and contains its
platforms, and that each platform refers to its sections (owner, 2026-12-22). The line contains the station.

**A station has the ID of its location**, and its name and its distance.

**A junction station is in the timetable of each line.** At this point it seems correct that Carnadero is listed by the
Coast and by the Hollister Branch, and that it is one station with a location on each of the two lines (owner,
2026-12-22). The ID of a location is read on its line (4.2), and both can be `Carnadero`.

A station of the code line is another thing ([`Object:CODE_LINE`](#14-objectcode_line)).

A station is a named type: it has no commands, no events and no operating state.

### TYPES

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its location | The ID of a location of the line. At a junction, one of each line | None | Where it is. It gives the station its ID, its name and its distance. |
| `service` | `passenger` \| `freight` \| `both` | None | What the station serves: passenger trains stop here, freight is received here, or both. A station with none is a name of the timetable with no agency. A timetable prints it. |
| Its platforms | A list of platforms | None | [`Object:PLATFORM`](#30-objectplatform). |

### BEHAVIOR

```gherkin
Feature: A station

  Background:
    Given a line with the location B, named "Sargent", at 83.5
    And a station at B

  Scenario: It has the name and the distance of its location
    Then the station is listed as "Sargent" at 83.5

  Scenario: It is listed in the order of the locations
    Given a station at the location A at 83.0
    Then the timetable lists the station at A before the station at B

  Scenario: A junction station is in the timetable of each line
    Given the lines Coast and Hollister meet at the station Carnadero
    Then the timetable of Coast lists Carnadero
    And the timetable of Hollister lists Carnadero
```

The features enter the gate when the type is built.

### EXAMPLE: Two stations of the Coast Line

| Station | Its location | `service` |
| :--- | :--- | :--- |
| Tamien | Tamien, 48.5 | `passenger` |
| Corporal | Corporal, 83.0 | None |

## 30. `Object:PLATFORM`
*Where passengers board, beside one section or between two.*

### ROLE

`platform`: a platform of a passenger station. Its station contains it, and it refers to the one or two sections that it
serves ([`Object:SECTION`](#33-objectsection)). At this point it seems correct that it has one location, its centerline,
with half its length on each side (owner, 2026-12-22).

A platform is a named type: it has no commands, no events and no operating state.

### TYPES

| Type | Values |
| :--- | :--- |
| `PlatformKind` (`side` \| `island` \| `bay`) | `side`: it serves one section. `island`: it serves two. `bay`: it serves a section that ends at an edge whose `leads to` is none ([`Object:EDGE`](#42-objectedge)). |

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it (section 1). |
| `name` | `string` | None | A label. |
| Its sections | One or two sections | None | The sections that it serves. |
| `length` | `uint16` *(scale feet)* | Not known | How long it is as built. The section is longer: the engine stands beyond the platform. |
| `side` | `left`, `right` | None | The side of the section where it stands, looking toward rising distance. It is stated where the platform serves one section. |
| Its location | The ID of a location | That of its station | Its centerline. |
| Its kind | `PlatformKind` | Derived | From its sections. |
| Its two ends | Two offsets from its centerline, in scale feet | Derived | Half its length to each side. |

### BEHAVIOR

```gherkin
Feature: A platform

  Background:
    Given a station with a platform of 600 feet that serves one section

  Scenario: It is at its station where it states no location
    Then the centerline of the platform is at the location of the station

  Scenario: Its ends lie on both sides of its centerline
    Then each end of the platform is 300 feet from its centerline

  Scenario: The number of sections gives its kind
    Then the platform is a side platform
    When a second section is added to it
    Then the platform is an island platform
```

The features enter the gate when the type is built.

### EXAMPLE: Tamien

The design states a platform of 989 feet beside the main track and beside Tamien Siding. This example reads the two as
one platform:

| Field | Value |
| :--- | :--- |
| Its sections | That of the main track beside it, and Tamien Siding |
| `length` | 989 |
| Its location | That of the station Tamien, 48.5 |
| Its kind | `island` |

## 31. `Object:PLACE`
*A named collection of objects, such as a control point or an industry.*

### ROLE

`place`: a named collection of objects ([Data Model](DataModel.md) 3.4). It contains the switches, the joints, the masts
and the other things that stand there. A place has at most one interlocking, which has its ID
([`Object:INTERLOCKING`](#9-objectinterlocking)). A group is another thing ([`Object:GROUP`](#32-objectgroup)).

**It refers to a location, and gives it to what it contains.** At this point it seems correct that a thing in the place
is at the location of the place unless it refers to one of its own (owner, 2026-12-22). The line of that location gives
the subdivision, and with it the rulebook, the direction words and the preferences that hold at the place.

A place is a named type: it has no commands, no events and no operating state.

### TYPES

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it on the layout. |
| `name` | `string` | None | A label. |
| `location` | A line and the ID of one of its locations | The location of the station whose ID is that of the place, where exactly one line has one | Where the place is. |
| `control point` | `bool` | `false` | The place is a control point of the timetable. A view draws its box and writes `CP` before its ID. |
| `operator` | `DISPATCHER`, `TOWER` | `DISPATCHER` where the method is CTC, `TOWER` elsewhere | Who works the interlocking of the place. |
| `field`, `office` | Levers and lamps by ID | None | The levers and the lamps that the designer places beside those that the rules give: at the field unit, and in the office that works the place. |
| Its interlocking | An interlocking | Derived | It has one where one of its masts is `CONTROLLED`. |

### BEHAVIOR

```gherkin
Feature: The location of a place

  Background:
    Given the place Corporal at the location Corporal
    And the switches 827 and 829 of that place

  Scenario: A thing of the place is at the location of the place
    Then switch 829 is at the location Corporal

  Scenario: A thing that refers to a location of its own is there
    When switch 827 refers to the location B
    Then switch 827 is at B
    And switch 829 is at the location Corporal
```

The features enter the gate when the type is built.

### EXAMPLE: Two places of the Coast Line

| Place | `location` | `control point` |
| :--- | :--- | :--- |
| Corporal | That of the station Corporal, 83.0 | `true` |
| Gilroy Caltrain Yard | A location at 76.35 | `false` |

## 32. `Object:GROUP`
*A named set of objects that a designer handles as one.*

### ROLE

`group`: objects of any type that a designer selects, moves, names, shows and hides together. At this point it seems
correct that a grouping is a stated fact of the design, and that groups nest (owner, 2026-12-22).

**Groups form a tree.** A group can hold other groups. Taking a group apart leaves its members as they are. Where it sat
in another group, they sit in that one.

**Proposed, and not yet ruled:** an object sits directly in one group at most.

**A group has no meaning to the logic.** No equation and no route reads it.

A place is an object of its own, which gives its things a location and a scope for their IDs
([`Object:PLACE`](#31-objectplace)). [`Cluster:GROUPS`](clusters/README.Clusters.md#clustergroups) is another thing: it
addresses several appliances with one command.

A group is a named type: it has no commands, no events and no operating state.

### TYPES

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it (section 1). |
| `name` | `string` | None | A label. |
| Its members | A list of objects of any type and of groups | None | What sits directly in it. |

### BEHAVIOR

```gherkin
Feature: A group

  Background:
    Given a group "Passing siding" that holds two switches and the group "West signals"
    And the group "West signals" holds three masts

  Scenario: A group holds what its inner groups hold
    Then the masts are in the group "Passing siding"
    And the masts sit directly in the group "West signals"

  Scenario: Taking a group apart leaves its members
    When the group "West signals" is taken apart
    Then the three masts sit directly in the group "Passing siding"

  Scenario: No logic reads it
    When the group "Passing siding" is taken apart
    Then every route of the line is as it was
```

The features enter the gate when the type is built.

### EXAMPLE: The beet loader at CP Corporal

The groups are illustrative.

| Group | Its members |
| :--- | :--- |
| Beet loader | Switch 827, derail `827D`, the section between them, the industry track, and the group Beet loader signals |
| Beet loader signals | The masts of signal 828 |

## 33. `Object:SECTION`
*The rails between two joints.*

### ROLE

`section`: the edge of the track graph ([Data Model](DataModel.md) 3.4). A joint is where an end of a section meets an end
of a switch, a crossing or another section, and it is insulated or not. At this point it seems correct that a section is
the same on dark and on detected track (owner, 2026-12-22).

At this point it seems correct that a siding, a house track and an industry track is one section, and that what people call
it is the `name` of that section (owner, 2026-12-22). Where its joints stand depends on the method of operation
([Data Model](DataModel.md) 3.4).

**A section is main track where the designer tagged it so** ([`Object:TAG`](#35-objecttag)). A siding and a crossover are
readings of the validation checks ([Data Model](DataModel.md) 3.3), and a section states neither.

What becomes of the ID, the name and the length when a joint cuts a section is a question of level 2
([Roadmap](Roadmap.md) 6, item 26).

**A section has no location.** It lies between the locations of what stands at its two ends.

**A section carries the tag of its line**, and of one line only ([`Object:LINE`](#27-objectline)). It carries the ID of its main track as well, where a band
lists that track, and of one main track only ([`Object:BAND`](#18-objectband)).

**A section that no track circuit covers is dark.** That is a fact of the track circuits, and a section states nothing
about it.

A section is a named type: it has no commands, no events and no operating state.

### TYPES

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it (section 1). |
| `a`, `b` | A side of a joint, an end of a switch, a derail, a crossing or another section, or an edge | None. Its absence is a finding. | What each end meets. |
| `name` | `string` | None | A label: what people call it, "Tamien Siding". |
| `length` | `uint32` *(scale feet)* | Not known | How long it is as built. It says how many cars fit. |
| `track class` | `uint8`, 1 to 9 | The line's on main track, and `1` on any other | How well it is built and kept ([Data Model](DataModel.md#speed) 3.4). |
| The cars that it holds | `uint16` | Derived | Its length by the car length of the layout, rounded down. |
| Its track circuits | A list of track circuits | Derived | Those that cover it: one current-sensing one at most, and any optical ones. With none, the section is dark. Whether one with optical ones alone is dark is open ([Roadmap](Roadmap.md) 6, item 25). |

### BEHAVIOR

```gherkin
Feature: A section

  Background:
    Given two switches joined by one section

  Scenario: A design that states no detection is dark
    Then the section is dark

  Scenario: A joint put into it makes two sections
    When a joint is put into the section
    Then two sections join the switches, and they meet at the joint

  Scenario: A track circuit covers it
    Given insulated joints at both ends of the section
    When a track circuit is placed between those joints
    Then the section is detected

  Scenario: It holds the cars that fit in its length
    Given the section has the length 1200
    And the car length is 50
    Then the section holds 24 cars

  Scenario: Another name leaves it the same section
    When the name of the section is changed to "House Track"
    Then the same section joins the switches
    And its ID is as it was
```

The features enter the gate when the type is built.

### EXAMPLE: Sections at CP Corporal and the Beet Loader, and a siding

| Section | `name` | `length` | Its track circuit |
| :--- | :--- | ---: | :--- |
| From joint `J3` to joint `J6` | None | Not known | `832T` |
| From joint `J4` to joint `J7` | None | Not known | `825T` |
| `S2` at the Beet Loader | Beet Loader | Not known | None. It is dark. |
| The siding at Morgan Hill | Morgan Hill Controlled Siding | 10529, which holds 210 cars | One of its own |

## 34. `Object:BLOCK`
*One track circuit or more, which the dispatcher sees as one.*

### ROLE

`block`: the track circuits that the designer groups to be read as one. At this point it seems correct that a block serves two readers (owner,
2026-12-26):

| Who reads it | What for |
| :--- | :--- |
| The signals, under ABS, APB and CTC | The block is occupied while any of its track circuits is, and the indications of the signals follow from that. |
| The dispatcher | The model board shows the block as occupied. It tells the dispatcher why a signal cannot be cleared. |

So the dispatcher learns of a train in two ways: directly by the occupancy, and indirectly by how the signals in the field behave.

**A block is the result of the terms below it.** At this point it seems correct that track circuits are the mechanism, devices with batteries, relays and tuned circuits; that
sections, cut and otherwise, are track with insulated joints and track circuits, as the maintainers install, wire and name it; and that a block is a set of
sections (owner, 2026-12-26):

| The term | What it is |
| :--- | :--- |
| Track circuit | The device: an appliance, wired to a field unit or behind a Smart Appliance ([`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)). |
| Cut section | One of the shorter stretches that a long block is built from, each between insulated joints or the end of the track, and each with its own track circuit. It has the ID of its track circuit. |
| OS section | The stretch that covers a switch to its fouling points, with the rail that lies inside. It is a block, or a cut section of one. |
| Block | A set of them. It is what the signals read and what the dispatcher is shown, and it alone is reported on the code line. |

The ordinary block has one track circuit and no cut sections: block, stretch and track circuit are one, with one ID, as `829T1` is. A designer can build the OS of
switch 827 at Corporal as one block of two cut sections, `827T1` and `827DT1`. A block lists its track circuits, and each stands for its cut section.
The word "section" alone is a length of track, and [`Object:SECTION`](#33-objectsection) is one; a stretch of detection is always a cut section or an OS section.

At this point it seems correct that the
designer places insulated joints and track circuits, and then groups the track circuits into blocks (owner, 2026-12-22;
[Data Model](DataModel.md) 3.4). It is reported to the dispatcher as `XXXT`.

**The blocks say which insulated joint is a boundary.** A joint with one block on both sides is inside that block. A
joint with a block on each side is a boundary between them. The joint states neither.

**An optical detector at an insulated joint between two blocks belongs to both.** At this point it seems correct that both
blocks list it, and that each is occupied while it is (owner, 2026-12-22). It stands mostly between two blocks of
automatic block signals. A current-sensing detector does not see a car with plastic wheels, and the optical one holds the
block behind a train occupied until the last car has passed the joint.

**That is the one case of a track circuit in two blocks.** A current-sensing track circuit in two blocks is a finding.

**One field unit reads every track circuit of a block.** A block whose track circuits are wired to two field units is a
finding. Track that two field units read is two blocks or more, one for each field unit at the least, and the office
combines their indications ([`Object:OFFICE`](#13-objectoffice)).

A block is neither an automatic block, which is two blocks or more between two ends
([`Object:AUTOMATIC_BLOCK`](#16-objectautomatic_block)), nor an authority block, the unit of a grant of authority.

A block is an object: it has operating state. It has no commands.

> **Not built yet.** The program has one object for the track circuit and the block, `TrackCircuit`
> ([`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)); [plocher/Codeline#75](https://github.com/plocher/Codeline/issues/75)).

### COMPOSED CLUSTERS

None. Its attributes are listed here until the object is built.

### ATTRIBUTES

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it: `832T`. |
| `name` | `string` | None | A label. |
| Its track circuits | A list of track circuits, in order along the track | None. Its absence is a finding. | At least one. |
| `occupied` | `bool`, volatile, `RO` | `true` | `true` while any of its track circuits is occupied. |

### BEHAVIOR

```gherkin
Feature: A block of two track circuits

  Background:
    Given the block 832T with the track circuits 01832T and 02832T
    And both track circuits are vacant

  Scenario: It is vacant while all of them are
    Then the block 832T is vacant

  Scenario: It is occupied while any of them is
    When 02832T becomes occupied
    Then the block 832T is occupied

  Scenario: The dispatcher sees one report
    When 01832T becomes occupied
    Then the block 832T is occupied
    And the block reports nothing of 01832T


Feature: The track circuits of two blocks

  Background:
    Given the blocks 832T and 834T on the two sides of the insulated joint J6

  Scenario: An optical detector at the joint belongs to both blocks
    Given the optical track circuit 833T at J6, in both blocks
    And every other track circuit is vacant
    When 833T becomes occupied
    Then the block 832T is occupied
    And the block 834T is occupied

  Scenario: A current-sensing track circuit in two blocks is a finding
    Given a current-sensing track circuit that both blocks list
    Then the file is valid
    And the design has a finding that names the track circuit

  Scenario: Two current-sensing detectors between the same insulated joints are a finding
    Given two current-sensing track circuits between the same insulated joints
    Then the file is valid
    And the design has a finding on each of the two
```

The features enter the gate when the object is built.

### EXAMPLE: The blocks at CP Corporal

| Block | Its track circuits | They cover |
| :--- | :--- | :--- |
| `829T1` | One | Switch 829: an OS section |
| `827T1` | One | Switch 827, derail `827D` and the section between them: an OS section |
| `832T` | One, and the optical detector `833T` at joint `J6` | The section from `J3` to `J6` |
| `834T` | One, and the optical detector `833T` at joint `J6` | The section from `J6` toward Sargent |

## 35. `Object:TAG`
*One row of the layout's table of tags: a word, and what it means.*

### ROLE

`tag`: a word that an object can carry, with its meaning. The layout contains one table of tags, and each row is a tag.
An object lists the words that it carries ([`Cluster:TAGS`](#clustertags)). At this point it seems correct that all tags
are of one kind and are read in one way, and that some of them are defined with Codeline (owner, 2026-12-22):

| The tag | Who defines it | Who reads its meaning |
| :--- | :--- | :--- |
| A **factory tag** | Codeline. Its row is in the table of every layout. | The logic and the views. |
| The **tag of a line** | The line. Its word is the ID of the line. | The logic and the views. |
| The **tag of a main track** | The band that lists the main track. Its word is the ID of the main track. | The logic and the views. |
| Any other | The designer. | The designer. A view can show or hide by it. |

There is one factory tag:

| The word | The object types that carry it | Its meaning |
| :--- | :--- | :--- |
| `main track` | The track objects: section, switch, derail, crossing, edge. | The object is part of main track, which trains occupy by authority ([Data Model](DataModel.md) 3.3). |

**Each line gives one tag**, as the factory gives `main track` ([`Object:LINE`](#27-objectline)). A reader knows by that which word is a line:

| The word | The object types that carry it | Its meaning |
| :--- | :--- | :--- |
| The ID of a line | The things of track: section, switch, derail, crossing, edge. | The object is track of that line. |

**Each main track of a band gives one tag** in the same way ([`Object:BAND`](#18-objectband)). At this point it seems correct that a section carries the ID of its
main track (owner, 2026-12-25):

| The word | The object types that carry it | Its meaning |
| :--- | :--- | :--- |
| The ID of a main track | Section. | The object is track of that main track. |

The model's own records define these two kinds of tag. They and the factory tags are the tags that logic reads. A designer's tag is a label: the word "Main 1" on a
section names no main track.

*Proposed, and not yet ruled:* the tag of a line follows from the line and that of a main track from its band, and neither has a row of its own in the table of the layout. An object lists
words, so one word that is the ID of a line or of a main track and also a word of the designer's, or `main track`, says two things. What
becomes of such a word is open ([Roadmap](Roadmap.md) 6, item 26).

**The tag `main track` is a fact of the track.** At this point it seems correct that the reverse leg of a switch that leads to track other than main track is not
main track, with or without a derail (owner, 2026-12-26). So a derail carries the tag only where it stands in main track, and a derail on such a leg carries none.
A joint, insulated or not, carries none: it is where two pieces of track meet.

A factory tag on an object of another type is a finding.

A tag is a named type: it has no commands, no events and no operating state.

### TYPES

The set of fields is proposed, and not yet ruled.

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its word | `string` | None | What an object lists. It identifies the tag on the layout. |
| Factory tag | `bool` | `false` | `true` on the rows that come with Codeline. |
| Its object types | A list of object types | Every type | Of a factory tag. The types that carry it. |
| Its meaning | `string` | None | What the tag says of an object, for people. |

### BEHAVIOR

```gherkin
Feature: The tags of a layout

  Background:
    Given a layout with the factory tag "main track"
    And the designer's tag "beet trains"

  Scenario: A factory tag has its meaning
    Given a section tagged "main track"
    Then the section is main track

  Scenario: An object carries several tags
    Given a section tagged "main track" and "beet trains"
    Then the section is main track
    And a view that shows "beet trains" shows the section

  Scenario: A factory tag on another type of object is a finding
    Given a station tagged "main track"
    Then the file is valid
    And the design has a finding that names the station

  Scenario: The ID of a main track is a tag that logic reads
    Given a mains band whose main track T1 has the current of traffic left
    And a section tagged "T1"
    Then the current of traffic is left on the section

  Scenario: No logic reads a designer's tag
    When the tag "beet trains" is taken from every object
    Then every route of the line is as it was
```

The features enter the gate when the type is built.

### EXAMPLE: The tags at CP Corporal

`beet trains` is a tag of the designer's, and is illustrative.

| Object | Its tags |
| :--- | :--- |
| Switch 829 | `Coast`, `main track` |
| Switch 827 | `Coast`, `main track`, `beet trains` |
| Derail `827D` | `Coast`, `beet trains` |
| The section from joint `J4` to joint `J7` | `Coast`, `beet trains` |

## 36. `Object:VALIDATION_CHECK`
*One rule that a design is checked by.*

### ROLE

`validation check`: a rule that reads the design and gives a finding for each object that breaks it
([Data Model](DataModel.md) 4.3). At this point it seems correct that a check can be enabled or disabled, as a design
rule check of a CAD tool can (owner, 2026-12-22).

**The layout lists the checks that are disabled** ([`Object:LAYOUT`](#25-objectlayout)). A disabled check is not run and
gives no finding.

**A check can read a siding or a crossover from the tags and the bands.** The [Data Model](DataModel.md) 3.3 states the
reading. It is the check's own, and no object holds it.

**An error of form is not a finding**, and no check stands for it ([Data Model](DataModel.md) 4.3).

A validation check is a named type: it has no commands, no events and no operating state.

### TYPES

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | None | What identifies it. A finding and the lists of the layout refer to it. |
| What it checks | `string` | None | The rule, for people. |
| What it validates | One kind of thing, or several | None | The check runs on each thing of that kind that the design states ([Data Model](DataModel.md#32-the-graph-has-four-levels) 3.2). |
| Enabled | `bool` | Derived | `true` unless the layout lists the check as disabled. |

### BEHAVIOR

```gherkin
Feature: A validation check

  Background:
    Given a check "crew switch on CTC main track"
    And a design in which switch 829 breaks its rule

  Scenario: It gives a finding for the object that breaks its rule
    When the checks are run
    Then the check gives one finding, whose item is switch 829

  Scenario: A disabled check gives no finding
    Given the layout lists the check as disabled
    When the checks are run
    Then the check gives no finding

  Scenario: Enabled again, it gives its findings again
    Given the layout lists the check as disabled
    When the check is taken from that list
    And the checks are run
    Then the check gives one finding, whose item is switch 829


Feature: The check that a siding under CTC is detected

  Background:
    Given a mains band with one main track and a method band CTC that run past two switches
    And a section, tagged "main track", that joins the reverse ends of those switches
    And no track circuit covers the section

  Scenario: It reads main track that begins further inside a band and returns as a siding
    When the check is run
    Then the file is valid
    And the check gives a finding whose item is the section

  Scenario: A siding that a track circuit covers gives no finding
    When a track circuit covers the section
    And the check is run
    Then the check gives no finding

  Scenario: A band that begins at the first switch makes it a main track
    When the mains band is cut at both switches into bands with one, two and one main tracks
    And the check is run
    Then the check gives no finding


Feature: The check that a crossover under CTC is detected

  Background:
    Given a mains band with two main tracks and a method band CTC
    And a gang of two switches, one on each main track
    And a section, tagged "main track", that joins their reverse ends
    And no track circuit covers the section

  Scenario: It gives a finding for a dark crossover
    When the check is run
    Then the file is valid
    And the check gives a finding whose item is the section

  Scenario: The check on sidings does not read a crossover as a siding
    When the check that a siding under CTC is detected is run
    Then that check gives no finding
```

The features enter the gate when the type is built.

### EXAMPLE: Five checks of a design

The IDs are illustrative.

| Its ID | What it checks |
| :--- | :--- |
| `crew switch on CTC main track` | A switch with two ends or more on main track under CTC is not `CREW`. |
| `OS section` | A track circuit covers each switch and derail that the dispatcher works or releases ([`Object:SWITCH`](#2-objectswitch)). |
| `dark siding under CTC` | A track circuit covers each siding under CTC. |
| `dark crossover under CTC` | A track circuit covers each crossover under CTC. |
| `main track section` | A section carries the ID of one main track at most. |

## 37. `Object:FINDING`
*What a validation check says of one object.*

### ROLE

`finding`: the result of a validation check for one object, its item. At this point it seems correct that a finding is
information, and that a designer fixes it, dismisses it or ignores it (owner, 2026-12-22;
[Data Model](DataModel.md) 4.3).

**A finding is derived.** Running the checks gives the findings, and running them again gives them again.

**A finding has one item.** Its check and its item identify it. A check that involves two objects gives two findings, one
on each.

**The designer dismisses or ignores a finding in Studio.** These are actions of Studio, and no commands of the finding. A
dismissed finding is cleared from what Studio shows, and running its check gives it again. An ignored finding is put on
the layout's list by its check and its item, with a reason where the designer gives one
([`Object:LAYOUT`](#25-objectlayout)).

**An ignore whose finding does not arise is deleted silently.** That is when its check runs and does not give the finding.
What becomes of the ignores of a disabled check is open ([Roadmap](Roadmap.md) 6, item 26). *Proposed, and not yet ruled:*
Studio is what deletes the ignore, and a tool that only reads the design leaves the list as it is.

A finding is a named type: it has no commands, no events and no operating state.

### TYPES

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its check | The ID of a validation check | Derived | The check that gives it ([`Object:VALIDATION_CHECK`](#36-objectvalidation_check)). |
| Its item | The ID of an object | Derived | The one object that it is about. |
| What it says | `string` | Derived | *Proposed, and not yet ruled.* What the check says of the item, for people. |
| Ignored | `bool` | Derived | `true` where the layout lists the check and the item among its ignored findings. |
| Its reason | `string` | Derived. None where the list states none. | Of an ignored finding. The reason that the layout's list states. |

### BEHAVIOR

```gherkin
Feature: A finding

  Background:
    Given a check "crew switch on CTC main track"
    And a design in which switch 829 breaks its rule
    And the check has been run

  Scenario: A fixed finding does not arise again
    When switch 829 is changed so that it keeps the rule
    And the check is run
    Then the check gives no finding

  Scenario: A dismissed finding returns
    When the designer dismisses the finding
    And the check is run
    Then the check gives a finding whose item is switch 829

  Scenario: An ignored finding stays ignored
    When the designer ignores the finding with the reason "a stand-in for now"
    And the check is run
    Then the finding is ignored
    And its reason is "a stand-in for now"

  Scenario: An ignore whose finding does not arise is deleted
    Given the designer has ignored the finding
    When switch 829 is changed so that it keeps the rule
    And the check is run
    Then the layout lists no ignored finding

  Scenario: A check that involves two objects gives two findings
    Given a check that two current-sensing track circuits do not stand between the same insulated joints
    And two track circuits that break its rule
    When that check is run
    Then it gives two findings
    And each of the two track circuits is the item of one of them
```

The features enter the gate when the type is built.

### EXAMPLE: An ignored finding

The finding is illustrative.

| Field | Value |
| :--- | :--- |
| Its check | `crew switch on CTC main track` |
| Its item | Switch `829` at Corporal |
| Ignored | `true` |
| Its reason | A stand-in for now |

## 38. `Object:LAYER`
*One row of the layout's table of layers.*

### ROLE

`layer`: what an object is drawn on, so that a view can show it, hide it and draw it with others. The layout contains one
table of layers, and each row is a layer. At this point it seems correct that a layout has both layers and tags, and that a
layer is a means of drawing and filtering (owner, 2026-12-22). The tracks, the speed bands, the bands of method and the names
could each be on one.

What an object is, or belongs to, is a tag ([`Object:TAG`](#35-objecttag)).

*Proposed, and not yet ruled:* an object states one layer at most, and one that states none is on no layer. No equation, no
route and no validation check reads a layer.

A layer is a named type: it has no commands, no events and no operating state.

### TYPES

The set of fields is proposed, and not yet ruled.

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it on the layout. An object that is on the layer states it. |
| `name` | `string` | None | A label. |
| Its description | `string` | None | What is drawn on it, for people. |

### BEHAVIOR

```gherkin
Feature: The layers of a layout

  Background:
    Given a layout with the layer "notes"
    And an annotation on the layer "notes"

  Scenario: A view shows and hides by layer
    When a view hides the layer "notes"
    Then the view does not show the annotation

  # Proposed, and not yet ruled.
  Scenario: No logic reads a layer
    When a switch is put on the layer "notes"
    Then every route of the line is as it was
```

The features enter the gate when the type is built.

### EXAMPLE: An annotation on a layer

The layer is illustrative.

| Object | Its layer |
| :--- | :--- |
| The annotation of the Highway 101 overpass at Corporal | `notes` |

## 39. `Object:RECIPE`
*A saved show and hide of Studio.*

### ROLE

`recipe`: what a view of Studio shows, saved so that Studio can show it again ([Studio](Studio.md) 7). *Proposed, and not yet
ruled:* the layout contains its recipes, and what is expanded and shown of the root view is saved as one. The root view is the layout with its subdivisions, and a
subdivision has mainlines, industries, offices and places. What it opens to beside its lines and places is open.

**A recipe has no meaning to the logic.** No equation, no route and no validation check reads it.

A recipe is a named type: it has no commands, no events and no operating state.

### TYPES

Every type and field is proposed, and not yet ruled.

| Type | Values or fields |
| :--- | :--- |
| `Selection` | `types`: a list of object types. `tags`: a list of tags. `layers`, `groups`, `places`: a list of IDs each. |

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | *Proposed.* What identifies it on the layout. |
| `name` | `string` | None | *Proposed.* A label. |
| `shows` | `Selection` | None | *Proposed.* What the view shows. |
| `hides` | `Selection` | None | *Proposed.* What the view hides. |
| `expands` | A list of IDs of subdivisions and places | None | *Proposed.* What is open in the root view: the subdivisions that are opened, and the places that are expanded. Every other subdivision is closed, and every other place is collapsed to its box. |

### BEHAVIOR

```gherkin
Feature: A recipe

  Background:
    Given a layout with the subdivisions Coast and Hollister
    And a recipe that hides the tag "beet trains" and expands the subdivision Coast and the place Corporal
    And the root view of the layout with every subdivision closed

  Scenario: A view shows what the recipe says
    When the recipe is applied to the view
    Then the subdivision Coast is open
    And the subdivision Hollister is closed
    And the place Corporal is expanded
    And the place Sargent is collapsed
    And the view shows nothing that is tagged "beet trains"

  Scenario: No logic reads it
    When the recipe is deleted
    Then every route of the line is as it was
```

The features enter the gate when the type is built.

### EXAMPLE: The Coast with Corporal and Sargent expanded

The recipe is illustrative.

| Field | Value |
| :--- | :--- |
| `name` | Corporal and Sargent |
| `expands` | Coast, Corporal, Sargent |

## 40. `Object:MAST`
*A post beside the track that carries heads and governs movement in one direction.*

### ROLE

`mast`: one signal mast, such as `830WAB`. It stands at an insulated joint, and it governs the track on one side of that
joint. A signal works one mast or more ([`Object:SIGNAL`](#11-objectsignal)).

**A mast is asked for an Indication.** The field unit sends the indication, and the mast shows it as an aspect and reports it.
The aspects, and how each head is driven, are the mast appliance's own ([`Object:SIGNAL`](#11-objectsignal),
[`Appliance:SIGNALMAST`](appliances/README.Appliances.md#appliancesignalmast)).

**The designer states what the mast is:**

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it (section 1). It is unique within its place and kind: `830WAB`. |
| `name` | `string` | None | A label. |
| `kind` | `CONTROLLED`, `ABSOLUTE`, `PERMISSIVE` | None. Its absence is a finding. | What a train does that meets it at stop. [`Object:SIGNAL`](#11-objectsignal) has the three kinds. |
| `signal` | The ID of a signal | None. Its absence is a finding where the mast is `CONTROLLED`. | The signal that works it. The automatic signal of an `ABSOLUTE` or a `PERMISSIVE` mast is made by the loader, one for each such mast and with its ID ([File Form](FileForm.md) 3.14). |
| `direction` | `left`, `right` | None. Its absence is a finding. | The way that a train moves past it. The mast governs the track on that side of its joint. |
| `heads` | An unsigned integer, at least 1 | None. Its absence is a finding. | How many heads it has. At this point it seems correct that this is a count with no upper limit in the model (owner, 2026-12-23). The heads are known by their order from the top: `A`, `B`, `C` and on. |
| `grade plate` | `bool` | `false` | Of a `PERMISSIVE` mast. It carries the "G" plate. |
| `form` | An enumeration: the forms of its family in the table of the rulebook, such as `1 head`, `2 heads` and `2 heads with lunar` ([File Form](FileForm.md) 3.15, 3.25) | What the family and the number of heads give | What kind of mast its heads make. A mast states it where its heads do not say it, as with a marker lamp or a dwarf. |
| `mast family` | An enumeration, as in [`Object:LAYOUT`](#25-objectlayout) | That of the subdivision, and then of the layout | The family of this mast, where it differs. |
| Its joint | An insulated joint | Derived | Where it stands. The joint lists it. |
| Its routes | A list of routes | Derived | Every route that begins at it ([`Object:ROUTE`](#12-objectroute)). |

At this point it seems correct that `form` and `mast family` are enumerations, as `kind` is, and no names of things (owner,
2026-12-23).

**The joint lists its masts**, and a mast does not say where it stands ([Data Model](DataModel.md) 3.4). A mast that no joint
lists is a finding, and so is one that two joints list. The location of a mast is that of its joint.

### COMPOSED CLUSTERS

Those of its appliance:

- [`Cluster:MAST`](clusters/README.Clusters.md#clustermast) *(required)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*
- [`Cluster:GROUPS`](clusters/README.Clusters.md#clustergroups) *(optional)*
- [`Cluster:APB`](clusters/README.Clusters.md#clusterapb) *(optional, on a mast that is `ABSOLUTE` or `PERMISSIVE`)*

### BEHAVIOR

```gherkin
Feature: A signal mast

  Background:
    Given the mast 830WAB, CONTROLLED, of the signal 830, with the direction left and 2 heads
    And the insulated joint J3 lists it

  Scenario: It is asked for an indication and reports it
    When the field unit asks the mast for APPROACH
    Then the mast reports APPROACH after every head shows its aspect

  Scenario: A change of its name disturbs no reference
    When the name of the mast is changed to "F.830WAB"
    Then the joint J3 still lists the mast
    And the mast is still of the signal 830

  Scenario: A mast that no joint lists is a finding
    When the mast is removed from the list of the joint J3
    Then the design has a finding on the mast

  Scenario: A mast that two joints list is a finding
    When the insulated joint J6 lists the mast as well
    Then the design has a finding on the mast
```

The features enter the gate when the type is built.

### EXAMPLE: A mast of signal 830 at Corporal

| Field | Value |
| :--- | :--- |
| Its ID | `830WAB` |
| `kind` | `CONTROLLED` |
| `signal` | `830` |
| `direction` | `left` |
| `heads` | `2` |
| Its joint | `J3` |

## 41. `Object:SIGN`
*A post beside the track with something for a train to read.*

### ROLE

`sign`: one sign beside the track, such as the speed sign where a limit changes. It is at level 2
([Data Model](DataModel.md) 3.2): it belongs to a place, and stands at a location of the line. At this point it seems correct that a
speed sign stands where a speed limit changes and no switch and no mast stands (owner, 2026-12-23).

**A speed band can begin or end at a sign** ([`Object:BAND`](#18-objectband)). The band states the limit, and the sign says
where it changes. What the sign shows follows from the bands that begin and end at it.

**A sign faces one direction of travel.** Trains the other way read another sign, which can stand at the same location. A band can begin or end at either.

A milepost and a block limit sign are signs of the prototype too. Whether each is a kind of this object is open
([Roadmap](Roadmap.md) 6, item 24). An annotation is another thing: a view draws it, and it serves no train ([`Object:ANNOTATION`](#20-objectannotation)).

A sign is a named type: it has no commands, no events and no operating state.

### TYPES

Every field is proposed, and not yet ruled.

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | *Proposed.* What identifies it (section 1). It is unique within its place and kind. |
| `name` | `string` | None | *Proposed.* A label. |
| `kind` | `SPEED_LIMIT` | None. Its absence is a finding. | *Proposed.* What the sign is for. `SPEED_LIMIT`: a speed limit changes here. |
| `direction` | `left`, `right` | None. Its absence is a finding. | *Proposed.* The way that a train moves that reads it. |
| Its location | A location ([`Object:LOCATION`](#28-objectlocation)) | That of its place | *Proposed.* Where it stands on the line. |
| What it shows | The limits | Derived | *Proposed.* From the speed bands that begin and end at it. |

### BEHAVIOR

```gherkin
Feature: A sign

  Background:
    Given a place at 85.0 with the sign L1, of the kind SPEED_LIMIT for the direction right
    And L1 refers to a location at 85.2

  Scenario: It is at its own location
    Then the sign is at 85.2

  Scenario: With no location of its own it is at that of its place
    When L1 refers to no location
    Then the sign is at 85.0

  Scenario: A speed band ends where the sign stands
    Given a passenger speed band that ends at L1
    When L1 is moved to a location at 85.4
    Then the band ends at 85.4
```

The features enter the gate when the type is built.

### EXAMPLE: A speed sign

The sign is illustrative.

| Field | Value |
| :--- | :--- |
| Its ID | `L1` |
| `kind` | `SPEED_LIMIT` |
| `direction` | `right` |
| Its location | `MP 85.2` |

## 42. `Object:EDGE`
*Where the layout's track stops.*

### ROLE

`edge`: the end of the last section, and what is beyond it. It belongs to a place, and it is a thing of track: it carries the tag of its line
([`Object:LINE`](#27-objectline)). At this point it seems correct that one object stands wherever the layout's track stops, and that `leads to`
says which case it is (owner, 2026-12-24):

| `leads to` | What is beyond | What it is |
| :--- | :--- | :--- |
| None | Nothing. The track ends there. | A bumper. |
| Not stated | The track goes on, and the designer has not said where, or does not know yet. | The edge of the layout. |
| A subdivision of the layout | That subdivision ([`Object:SUBDIVISION`](#26-objectsubdivision)). | A junction: where the two subdivisions connect. |

"None" is a value that the designer states, and the file writes it as `null` ([File Form](FileForm.md) 3.12).

**An edge that states no `leads to` is complete.** At this point it seems correct that what is not drawn can stay ambiguous, and that the edge
has no finding (owner, 2026-12-24). Its `name` is a label for what is beyond: "Santa Clara", "Yard storage lead". Nothing refers to it.
The layout stops there for now, and more track of the line can be added past the edge.

**An edge that leads to a subdivision that the layout does not define has a finding.** At this point it seems correct that the finding says
that the design is not finished (owner, 2026-12-22 and 2026-12-24), and that `leads to` is a subdivision or none (owner,
2026-12-23 and 2026-12-24). Whether the file can write it as an object is open ([Roadmap](Roadmap.md) 6, item 26).

**One edge joins two subdivisions.** It is of the line that it carries the tag of, and the track of the other line goes on past it. A band of
its own line can begin or end at it, and a band of the other line names a location of that line ([`Object:BAND`](#18-objectband)). How a path goes on through it is open
([Roadmap](Roadmap.md) 6, item 26).

**A view draws what the edge states**: a bumper post where `leads to` is none, an off-sheet arrow with the name of the edge where it is not
stated, and an off-sheet arrow with the name of the subdivision where it is one.

An edge is a named type: it has no commands, no events and no operating state.

### TYPES

| Field | Type | Default | Behavior |
| :--- | :--- | :--- | :--- |
| Its ID | `string` | What Studio assigns | What identifies it (section 1). It is unique within its place and kind. |
| `name` | `string` | None | A label. |
| `track` | An end of a section ([`Object:SECTION`](#33-objectsection)) | None. Its absence is a finding. | The section end that it stands on. |
| `leads to` | The ID of a subdivision, or none | Not stated | What is beyond the edge. |
| Its location | A location ([`Object:LOCATION`](#28-objectlocation)) | That of its place | Where it stands on the line. |

### BEHAVIOR

```gherkin
Feature: An edge

  Background:
    Given the subdivision Coast, and the edge E1 past the reverse end of its switch 797
    And the subdivision Hollister

  Scenario: An edge that leads to none ends the track
    When E1 leads to none
    Then the design has no finding on E1
    And a view shows a bumper post at E1

  Scenario: An edge that does not say where it leads is complete
    When E1 has the name "Hollister Branch" and states no leads to
    Then the design has no finding on E1
    And a view shows an off-sheet arrow at E1 with "Hollister Branch"

  Scenario: An edge that leads to a subdivision is a junction with it
    When E1 leads to Hollister
    Then the design has no finding on E1
    And a view of the Coast shows an off-sheet arrow to Hollister at E1

  Scenario: An edge that leads to a subdivision that the layout does not define is a finding
    When E1 leads to Hollister
    And the subdivision Hollister is taken from the layout
    Then the file is valid
    And the design has a finding whose item is E1

  Scenario: No logic reads its name
    When the name of E1 is changed
    Then every route of the line is as it was
```

The features enter the gate when the type is built.

### EXAMPLE: Five edges

| The edge | `name` | `leads to` |
| :--- | :--- | :--- |
| The bumper at the end of a spur | Not stated | None, stated: a bumper |
| `E1` at Corporal | end of layout | Not stated |
| `E1` at Shark | Santa Clara | Not stated |
| `E1` at Michael | Yard storage lead | Not stated |
| `E1` at Carnadero, past the `reverse` end of switch 797 | Not stated | `Hollister`: a junction |

## `Cluster:TAGS`
*The tags that an object carries.*

### TYPES

None.

### COMMANDS

None.

### EVENTS

None.

### ATTRIBUTES

The attribute is read under the name of its object: `switch.tags`.

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `tags` | `list<string>`, NV config, `RW` | `[]` | The words that the object carries, each the word of a tag of the layout, or the ID of a line or of a main track, which is the word of its tag ([`Object:TAG`](#35-objecttag)). An object can carry any number of them. |

**Proposed, and not yet ruled:** a tag says what an object belongs to or is counted among, and a fact with a value of its
own on the object is an attribute.

---

## `Cluster:SWITCH_CONTROL`
*A rotary SPDT with the positions normal and reverse, and two lamps.*

### TYPES

None.

### COMMANDS

| Command Signature | Gate | Writes | Behavior |
| :--- | :--- | :--- | :--- |
| `normal_lamp.on()` | Operational | `switch_control.normal_lamp` | Lights the normal lamp. |
| `normal_lamp.off()` | Operational | `switch_control.normal_lamp` | Puts the normal lamp out. |
| `reverse_lamp.on()` | Operational | `switch_control.reverse_lamp` | Lights the reverse lamp. |
| `reverse_lamp.off()` | Operational | `switch_control.reverse_lamp` | Puts the reverse lamp out. |

### EVENTS

| Event | Behavior |
| :--- | :--- |
| `FaultEvent` | That of the lever ([`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever)): raised when the lever has been in transit for longer than `switch_control.lever.settle_ms`. |

### ATTRIBUTES

The lever is a [`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever) of two
positions. Each position is an instance of
[`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff), named for what it is. Its
value is `ON` or `OFF`. It takes no command: it follows the device. The lever's own
attributes are read under `lever`:

| Of the lever | Kind | Behavior |
| :--- | :--- | :--- |
| `switch_control.lever.in_transit` | `OnOff`, volatile, `RO` | Computed. The lever states no position. |
| `switch_control.lever.settle_ms` | `duration_ms`, NV config, `RW` | How long the lever may be in transit before that is a fault. |

Each lamp is an instance of [`Cluster:LAMP`](clusters/README.Clusters.md#clusterlamp),
which wraps an `ON/OFF` and adds the blink. The lamp's name alone reads whether it is
`ON` or `OFF`. The lamp has that cluster's commands and attributes under its own name
as well, and the tables below do not repeat them for each lamp:

| Of each lamp | Kind | Behavior |
| :--- | :--- | :--- |
| `normal_lamp.blink()`, `normal_lamp.steady()` | Commands | The lamp blinks while it is on, or is steady. |
| `switch_control.normal_lamp.blink` | `OnOff`, volatile, `RW` | The lamp is asked to blink. |
| `switch_control.normal_lamp.flash_hz` | `hz`, NV config, `RW` | The rate of the blink. |
| `switch_control.normal_lamp.FL` | `OnOff`, volatile, `RO` | Computed. The flasher, from the tick clock. |
| `switch_control.normal_lamp.lit` | `OnOff`, volatile, `RO` | Computed. What the lamp shows at this tick. |

All the lamps of a panel that have one `flash_hz` blink together, because each
takes the flasher from the tick clock.

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `switch_control.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). It is unique within its place and kind. |
| `switch_control.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `switch_control.normal_lever` | `OnOff`, volatile, `RO` | `OFF` | The lever stands at normal. It follows the device. |
| `switch_control.reverse_lever` | `OnOff`, volatile, `RO` | `OFF` | The lever stands at reverse. It follows the device. |
| `switch_control.normal_lamp` | `OnOff`, volatile, `RW` | `OFF` | The normal lamp is lit. Written by `normal_lamp.on()` and `normal_lamp.off()`, or directly. |
| `switch_control.reverse_lamp` | `OnOff`, volatile, `RW` | `OFF` | The reverse lamp is lit. Written by `reverse_lamp.on()` and `reverse_lamp.off()`, or directly. |

**The lever stands at a position when that position alone is `ON`.** That is the
rule of [`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever), which also states
the fault.

| Lever | `normal_lever` | `reverse_lever` | `lever.in_transit` |
| :--- | :--- | :--- | :--- |
| At normal | `ON` | `OFF` | `OFF` |
| At reverse | `OFF` | `ON` | `OFF` |
| In transit | `OFF` | `OFF` | `ON` |
| In transit | `ON` | `ON` | `ON` |

No intent can be read from a lever in transit.

**The two lamps are independent.** What they show is the concern of the logic that
sets them.

---

## `Cluster:SIGNAL_CONTROL`
*A rotary SP3T with the positions left, stop and right, and three lamps.*

### TYPES

None.

### COMMANDS

| Command Signature | Gate | Writes | Behavior |
| :--- | :--- | :--- | :--- |
| `left_lamp.on()` | Operational | `signal_control.left_lamp` | Lights the left lamp. |
| `left_lamp.off()` | Operational | `signal_control.left_lamp` | Puts the left lamp out. |
| `stop_lamp.on()` | Operational | `signal_control.stop_lamp` | Lights the stop lamp. |
| `stop_lamp.off()` | Operational | `signal_control.stop_lamp` | Puts the stop lamp out. |
| `right_lamp.on()` | Operational | `signal_control.right_lamp` | Lights the right lamp. |
| `right_lamp.off()` | Operational | `signal_control.right_lamp` | Puts the right lamp out. |

### EVENTS

| Event | Behavior |
| :--- | :--- |
| `FaultEvent` | That of the lever ([`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever)), as in [`Cluster:SWITCH_CONTROL`](#clusterswitch_control). |

### ATTRIBUTES

The positions of the lever and the lamps are instances, as in
[`Cluster:SWITCH_CONTROL`](#clusterswitch_control): each lamp has `blink()`, `steady()`,
`.blink`, `.flash_hz`, `.FL` and `.lit` of [`Cluster:LAMP`](clusters/README.Clusters.md#clusterlamp).
The lever is a [`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever).

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `signal_control.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). It is unique within its place and kind. |
| `signal_control.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `signal_control.left_lever` | `OnOff`, volatile, `RO` | `OFF` | The lever stands at left. It follows the device. |
| `signal_control.stop_lever` | `OnOff`, volatile, `RO` | `OFF` | The lever stands at stop. It follows the device. |
| `signal_control.right_lever` | `OnOff`, volatile, `RO` | `OFF` | The lever stands at right. It follows the device. |
| `signal_control.left_lamp` | `OnOff`, volatile, `RW` | `OFF` | The left lamp is lit. Written by `left_lamp.on()` and `left_lamp.off()`, or directly. |
| `signal_control.stop_lamp` | `OnOff`, volatile, `RW` | `OFF` | The stop lamp is lit. Written by `stop_lamp.on()` and `stop_lamp.off()`, or directly. |
| `signal_control.right_lamp` | `OnOff`, volatile, `RW` | `OFF` | The right lamp is lit. Written by `right_lamp.on()` and `right_lamp.off()`, or directly. |

**The lever stands at a position when that position alone is `ON`.** With none on, or
with more than one, `signal_control.lever.in_transit` is `ON`, and after
`signal_control.lever.settle_ms` that is a fault.

---

## `Cluster:LOCK_CONTROL`
*An SPST with the position release, and two lamps.*

### TYPES

None.

### COMMANDS

| Command Signature | Gate | Writes | Behavior |
| :--- | :--- | :--- | :--- |
| `released_lamp.on()` | Operational | `lock_control.released_lamp` | Lights the released lamp. |
| `released_lamp.off()` | Operational | `lock_control.released_lamp` | Puts the released lamp out. |
| `request_lamp.on()` | Operational | `lock_control.request_lamp` | Lights the request lamp. |
| `request_lamp.off()` | Operational | `lock_control.request_lamp` | Puts the request lamp out. |

### EVENTS

None. A lever of one position is on or off, and neither is a fault.

### ATTRIBUTES

The positions of the lever and the lamps are instances, as in
[`Cluster:SWITCH_CONTROL`](#clusterswitch_control): each lamp has `blink()`, `steady()`,
`.blink`, `.flash_hz`, `.FL` and `.lit` of [`Cluster:LAMP`](clusters/README.Clusters.md#clusterlamp).
The lever is a [`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever).

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `lock_control.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). It is unique within its place and kind. |
| `lock_control.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `lock_control.release_lever` | `OnOff`, volatile, `RO` | `OFF` | The lever stands at release. It follows the device. |
| `lock_control.released_lamp` | `OnOff`, volatile, `RW` | `OFF` | The released lamp is lit. Written by `released_lamp.on()` and `released_lamp.off()`, or directly. |
| `lock_control.request_lamp` | `OnOff`, volatile, `RW` | `OFF` | The request lamp is lit. Written by `request_lamp.on()` and `request_lamp.off()`, or directly. |

---

## `Cluster:MAINTAINER_CALL`
*An SPST with the position call, and one lamp.*

### TYPES

None.

### COMMANDS

| Command Signature | Gate | Writes | Behavior |
| :--- | :--- | :--- | :--- |
| `call_lamp.on()` | Operational | `maintainer_call.call_lamp` | Lights the call lamp. |
| `call_lamp.off()` | Operational | `maintainer_call.call_lamp` | Puts the call lamp out. |

### EVENTS

None.

### ATTRIBUTES

The positions of the lever and the lamps are instances, as in
[`Cluster:SWITCH_CONTROL`](#clusterswitch_control): each lamp has `blink()`, `steady()`,
`.blink`, `.flash_hz`, `.FL` and `.lit` of [`Cluster:LAMP`](clusters/README.Clusters.md#clusterlamp).
The lever is a [`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever).

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `maintainer_call.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). An example is `1`. It is unique within its place and kind. |
| `maintainer_call.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). Its house is a relationship ([`Object:HOUSE`](#22-objecthouse)). |
| `maintainer_call.call_lever` | `OnOff`, volatile, `RO` | `OFF` | The call is asked for. It follows the device. |
| `maintainer_call.call_lamp` | `OnOff`, volatile, `RW` | `OFF` | The call lamp is lit. Written by `call_lamp.on()` and `call_lamp.off()`, or directly. |

---

## `Cluster:CODE`
*A momentary SPST pushbutton.*

### TYPES

None.

### COMMANDS

None.

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `code.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). It is unique within its place and kind. |
| `code.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `code.button` | `OnOff`, volatile, `RO` | `OFF` | The button is pressed. It follows the device. |

---

## `Cluster:OFFICE`
*What is provisioned for an office as a whole, and what it holds of each station.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `NotCurrent` (`NONE` \| `OFFICE_OFFLINE` \| `NEVER_RECEIVED` \| `MALFORMED` \| `DOWN`) | Why a station is not current. `NONE`: it is current. |

### COMMANDS

| Command Signature | Gate | Writes | Behavior |
| :--- | :--- | :--- | :--- |
| `online()` | Operational | `office.online` | The office works its stations. |
| `offline()` | Operational | `office.online` | The office sends nothing and shows nothing. |

A person works the railroad through the office's controls, not through a command of
the office.

### EVENTS

| Event | Behavior |
| :--- | :--- |
| `StationNotCurrentEvent` | Raised once when `station.current` of a station drops. It carries the station and `station.why`. |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `office.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). It is unique on the layout. |
| `office.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `office.bell` | `bool`, NV config, `RW` | `false` | The bell is struck once when an OS section becomes occupied. |
| `office.activity_ms` | `duration_ms`, NV config, `RW` | `0` | How long the activity lamp is lit after a packet is sent or received. `0`: there is no activity lamp. |
| `office.online` | `bool`, volatile, `RO` | `true` | Written by `online()` and `offline()`. It is the office's status on its code line: `ONLINE` or `OFFLINE`. |

Of each station of the office:

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `station.current` | `term`, volatile, `RO` | `UNASSERTED` | Computed. The office is online, the station is not down, and its last indication packet was valid. |
| `station.why` | `NotCurrent`, volatile, `RO` | `NEVER_RECEIVED` | Why the station is not current. |
| Each indication of the station, under its spelling (`829NWK`) | `term`, volatile, `RO` | `UNASSERTED` | The indication, as last received. It is the office's only state about the railroad, beside a traffic lamp that holds itself while its section is occupied. |
| `station.received_ms` | `uint32`, volatile, `RO` | | When the last valid indication packet came, on the tick clock. |
| Each control of the station, under its spelling (`829NWS`) | `term`, volatile, `RO` | `UNASSERTED` | The control, as last sent. No equation reads it: it is held for a tool that watches the office. |
| `station.sent_ms` | `uint32`, volatile, `RO` | | When the last control packet was sent. |
| `station.sent`, `station.received`, `station.discarded` | `uint32`, volatile, `RO` | `0` | Counts of control packets sent, and of indication packets received and discarded, since the office started. |

The wiring of lever positions to controls and of indications to lamps is a
relationship, and is stated with the controls. A control packet is made from the
levers at each press, and what was last sent is kept only to be looked at.

**Not built yet.** `online()`, `offline()` and what is held for a tool: [plocher/Codeline#41](https://github.com/plocher/Codeline/issues/41).

---

## `Cluster:CODE_LINE`
*The status of the ends of a code line.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `EndStatus` (`ONLINE` \| `OFFLINE` \| `DOWN`) | The status of one end of a code line. `ONLINE`: working. `OFFLINE`: present, and deliberately not working. `DOWN`: not heard from. |

### COMMANDS

None. An end's status is written by that end's own commands (`office.online()`, `office.offline()`, `interlocking.outOfService()`, `interlocking.inService()`).

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `code_line.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). It is unique on the layout. |
| `code_line.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `code_line.encoding` | `string`, derived, `RO` | `"AAR"` | The encoding of the binding that the office's processor states ([`Object:TRANSPORT`](#23-objecttransport)): how terms are spelled, and what a station is ([Code Line Interface](codeline/README.CodeLine.md) 7.1). |
| `code_line.office_status` | `EndStatus`, volatile, `RO` | `DOWN` | The status of the office, as last announced. |
| `code_line.office_note` | `string`, volatile, `RO` | `""` | The health or the reason that came with it. |
| `code_line.office_hold_ms` | `duration_ms`, NV config, `RW` | `30000` | How long the office may be `DOWN` before it is taken as lost. |
| `code_line.office_lost` | `bool`, volatile, `RO` | `false` | Computed. The office is `OFFLINE`, or has been `DOWN` for longer than the hold. |

Of each station on the code line:

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `station.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). An example is `Corporal`. |
| `station.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `station.status` | `EndStatus`, volatile, `RO` | `DOWN` | The status of the station, as last announced. `OFFLINE` while its interlocking is out of service. |
| `station.note` | `string`, volatile, `RO` | `""` | The health or the reason that came with it. |

A code line holds no packet. The indications as last received are the office's
([`Cluster:OFFICE`](#clusteroffice)), and a control is acted on or not when it arrives.

**Not built yet.** As built, only a station has a status and only for failure: its
last will stands in for the indication packet, which is retained. As built, every
packet also opens with the word `CHART` and an identity of the station's packets;
neither is needed. [plocher/Codeline#41](https://github.com/plocher/Codeline/issues/41).

---

## `Cluster:INTERLOCKING`
*What is provisioned for the safety logic of one interlocking as a whole.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `Operator` (`DISPATCHER` \| `TOWER`) | Who works the interlocking: a dispatcher from a distance, or an operator at the place. |
| `WithoutOffice` (`HOLD` \| `CREWS`) | What the interlocking does while its office is not `ONLINE`. `HOLD`: its demands stay as last accepted. `CREWS`: it is released to the crews. |

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `outOfService()` | Maintenance | A maintainer takes the interlocking. |
| `inService()` | Maintenance | The maintainer gives it back. |

No operating command addresses the safety logic. What reaches it from outside is
read, as the objects are, and is not a command (my statement; the code that runs the
catalog has input methods for them): the controls that the code line delivers, the
crew's levers of the field unit, and the H and D that another place gives.

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `interlocking.id` | `string`, NV config, `RW` | The ID of its place | It identifies the object, and every reference holds it (section 1). A place has at most one interlocking. |
| `interlocking.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `interlocking.out_of_service` | `bool`, volatile, `RO` | `false` | A maintainer has the interlocking. Written by `outOfService()` and `inService()`. It is the interlocking's state about itself. Beside it the interlocking holds its provisioning, and no operating state about any object. |
| `interlocking.without_office` | `WithoutOffice`, NV config, `VITAL` | `HOLD` | The layout's choice, stated once and given to every interlocking. |
| `interlocking.report_delay` | `duration_ms`, NV config, `VITAL` | `100` | The layout's value, stated once and given to every interlocking. The longest time that a report may take to reach the logic, and a requirement on every binding in use. The track relay, the proofs of a switch and of a signal at stop, and `H` onto track whose H another place gives are slow to pick up by it ([`Object:INTERLOCKING`](#9-objectinterlocking), "The report delay"). |
| `interlocking.operator` | `Operator`, NV config, `VITAL` | `DISPATCHER` under CTC, `TOWER` otherwise | Who works the interlocking, and so where its levers and lamps are. |
| `interlocking.released_to_crews` | `bool`, volatile, `RO` | `false` | Computed, from `code_line.office_lost` and the preference. No office works the interlocking, and the crews have it ([`Object:INTERLOCKING`](#9-objectinterlocking)). |

---

## `Cluster:TRACK_CIRCUIT`
*Whether one block is occupied.*

### TYPES

None.

### COMMANDS

Only the interlocking calls these:

| Command Signature | Gate | Writes | Behavior |
| :--- | :--- | :--- | :--- |
| `shunt()` | Operational | `SH` | The track circuit reads occupied, whatever its detection reports. |
| `unshunt()` | Operational | `SH` | It follows its detection again. |

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `track_circuit.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). It is unique within its place and kind. |
| `track_circuit.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `track_circuit.SH` | `term`, volatile, `RO` | `UNASSERTED` | Input. The track is shunted. Written by `shunt()` and `unshunt()`. |
| `track_circuit.TR` | `term`, volatile, `RO` | `UNASSERTED` | Computed. The track relay: every detector of the block has reported vacant for `interlocking.report_delay`, and the track is not shunted. It drops at once ([`Object:TRACK_CIRCUIT`](#10-objecttrack_circuit)). |
| `track_circuit.occupied` | `bool`, volatile, `RO` | `true` | `NOT TR`. A train is in the block. It follows the reports of its detectors, at once to occupied and after the report delay to vacant. `true` until a first report, and `true` while the report of any detector is lost: the appliance that makes it cannot be reached. Also `true` while the track circuit is shunted. |

**Occupied is the restrictive state**, and a track circuit that knows nothing says occupied
([Codeline](Codeline.md#engineering-principles) 1, "Fail-Safe Restrictiveness & Positive Control"), so that nothing moves and nothing clears over track that is not known to be vacant.

---

## `Cluster:SIGNAL`
*What is asked of the signal masts of one place, what the interlocking consents to, and what the signal holds.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `SignalKind` (`ABSOLUTE` \| `AUTOMATIC_BLOCK`) | The kind of signal. `ABSOLUTE`: a dispatcher asks, with a signal lever, and the routes hold switches. `AUTOMATIC_BLOCK`: nobody asks, and its mast has one route with no switches that choose it. |
| `SignalDemand` (`LEFT` \| `STOP` \| `RIGHT`) | A direction of the signal, or stop. `LEFT`: movement to the left. `RIGHT`: movement to the right. `STOP`: no movement. |

### COMMANDS

| Command Signature | Gate | Writes | Behavior |
| :--- | :--- | :--- | :--- |
| `left()` | Operational | `LHS`, `RHS`, `FL` | Asks to allow movement to the left. |
| `right()` | Operational | `LHS`, `RHS`, `FL` | Asks to allow movement to the right. |
| `stop()` | Operational | `LHS`, `RHS`, `FL` | Asks to stop all movement. |
| `fleet()` | Operational | `FL` | Fleets the signal. Ignored where `signal.kind` is `AUTOMATIC_BLOCK`. |
| `stick()` | Operational | `FL` | Ends fleeting: the signal is a stick signal again. |

Only the interlocking calls these. Each pair asserts and drops one input term:

| Commands | Writes | What the interlocking tells the signal |
| :--- | :--- | :--- |
| `allow()`, `deny()`, of one route | `RC` | It consents to this route, or it does not. |
| `osVacant()`, `osOccupied()` | `TP` | Whether a train is on the OS section. |
| `approachVacantLeft()`, `approachOccupiedLeft()`, and the same for `Right` | `LAR`, `RAR` | Whether a train is on the approach. |
| `aheadProceedLeft()`, `aheadStopLeft()`, and the same for `Right` | `LD`, `RD` | Whether what is in front shows approach or better. |

The Structured Text of each command is in [`Object:SIGNAL`](#11-objectsignal).

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `signal.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). It is unique within its place and kind. |
| `signal.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `signal.kind` | `SignalKind`, NV config, `VITAL` | `ABSOLUTE` | The kind of signal. |
| `signal.time` | `duration_ms`, NV config, `VITAL` | *(none)* | The length of the time element. It is stated for each signal, and Studio suggests it. A signal that states none is a finding, and the time is never taken as zero. |

The terms. Each is `term`, volatile, `RO`, and starts `UNASSERTED`:

| Term | Kind | Prototype | Asserted when |
| :--- | :--- | :--- | :--- |
| `signal.LHS`, `signal.RHS` | Written | `LHSR`, `RHSR` | The signal is asked for this direction. |
| `signal.FL` | Written | `FLR` | The signal is fleeted. Indicated as `FLK`. |
| `RC`, of each route | Input | `RCR`, with the switch contacts that choose a head | The interlocking consents to the route. |
| `signal.TP` | Input | `TPR` | The OS section is vacant. |
| `signal.LAR`, `signal.RAR` | Input | `AR` | The approach is vacant. |
| `signal.LD`, `signal.RD` | Input | The line, `HDR` | What is in front shows approach or better. |
| `signal.LRC`, `signal.RRC` | Computed | `RCR` | The interlocking consents to a route of this direction. |
| `signal.LAS`, `signal.RAS` | Computed | `LASR`, `RASR` | Nothing of this direction is cleared, and what was cleared is released. |
| `signal.LGP`, `signal.RGP` | Computed | `RGPR` | Every mast of this direction is proven at stop. Slow to pick up by `interlocking.report_delay`. |
| `signal.TE` | Computed | `TER` | The time has run. A timer, fed while a direction waits to be released. |
| `H`, `D`, of each route | Computed | `HR`, `DR`. The drawings, which are route signaling, have one `HR` for each head (`AHR`, `CHR`). | The route allows better than stop; better than approach. |
| `signal.SR` | Computed | `SR` (`22SR`), the directional (APB stick) relay | Where `signal.kind` is `AUTOMATIC_BLOCK`: a train passed the signal and is still in its block. |

The prototype has one route check relay for a direction, and the contacts of the
switches then choose among its home relays. A signal does not read a switch, so the
interlocking makes that choice and consents to one route. How the heads of a mast show
the route, by route or by speed, is the rulebook's table and not a term.

The logical attributes. Each is volatile, `RO`, and is read from the terms:

| Attribute | Type | At start | Read from |
| :--- | :--- | :--- | :--- |
| `signal.demanded` | `SignalDemand` | `STOP` | `LHS`, `RHS`. What is asked. |
| `signal.direction` | `SignalDemand` | `STOP` | `H` of the routes. The direction for which a mast may show better than stop. Indicated as `LGK`, `RGK`. |
| `signal.timing` | `bool` | `false` | The timer `TE` is fed and has not run out. Indicated as `TEK`. |
| `signal.fleeting` | `bool` | `false` | `FL`. |

**Stop is the restrictive state.** A signal about which nothing has been asked asks for
stop.

---

## `Cluster:SWITCH`
*Points that lie at one of two ends: who may ask for them, how they move, where they are asked to be, where they are proven, and what holds them. A switch and a derail compose it.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `Authorization` (`DISPATCHER` \| `DUAL` \| `LOCKED` \| `CREW`) | Who may ask for the points to move, as [Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4 says for each word. A dispatcher releases a `LOCKED` switch, with an office's lock lever; a `LOCKED` or `DUAL` switch with no such lever is a mistake in the design. |
| `Operation` (`POWER` \| `SPRING` \| `AUTOMATIC` \| `VARIABLE` \| `MANUAL`) | How the points move. `POWER`: a motor moves them on demand. `SPRING`: they return to normal by themselves. `AUTOMATIC`: they return on a trigger. `VARIABLE`: they stay where a train leaves them. `MANUAL`: a person throws them by hand, and there is no motor. |
| `SwitchDirection` (`NORMAL` \| `NEITHER` \| `REVERSE`) | An end of the switch, or neither. `NEITHER`: nothing was asked, or the points are not proven at an end. |
| `Location` | The ID of a location of a line ([`Object:LOCATION`](#28-objectlocation)). |
| `Indication` (`CLEAR` \| `MEDIUM_CLEAR` \| `APPROACH` \| `RESTRICTING` \| `STOP`) | A word of the rulebook for what a signal shows, ranked by the `permissiveness` reference table. |
| `Hand` (`LH` \| `RH` \| `EQ` \| `LHC` \| `RHC`) | The side to which the diverging track leaves, standing at the point of switch and looking toward the frog. `LH`: left. `RH`: right. `EQ`: both tracks diverge equally. `LHC`, `RHC`: left or right, where the main track is itself on a curve. |

**In code, a logical attribute is an enumeration, and that is what is wanted.** A code
line carries the terms themselves, under the names the code line gives them
([Code Line Interface](codeline/README.CodeLine.md) 3).

### COMMANDS

| Command Signature | Gate | Writes | Behavior |
| :--- | :--- | :--- | :--- |
| `normal()` | Operational | `NWS`, `RWS` | Asks for the points at `NORMAL`. Nothing happens while `LR` is dropped, or where `switch.operation` is `MANUAL`. |
| `reverse()` | Operational | `NWS`, `RWS` | Asks for the points at `REVERSE`. The same. |
| `enable()` | Operational | `LR` | The points may be asked to move. Only the interlocking calls it. |
| `disable()` | Operational | `LR` | The points are held where they are asked to be. Only the interlocking calls it. |
| `unlock()` | Operational | `WLS` | Gives the switch to a crew. Nothing happens while `LR` is dropped, or unless `switch.authorization` is `LOCKED` or `DUAL`. |
| `lock()` | Operational | `WLS` | Ends the release, at once, on any switch: it has no gate. The switch is locked against a crew when the crew's lock is also in place (`NOT WL`). |
| `open()`, `close()` | Operational | `WL` | The crew's lock is opened, and put back. Only the interlocking calls them. `open()` does nothing unless the switch is released (`WLS`). |

A command names what it asks for. It has no `set` prefix, because every command sets
something. The Structured Text of each command is in
[`Object:SWITCH`](#2-objectswitch).

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `switch.id` | `string`, NV config, `RW` | What Studio assigns | It identifies the object, and every reference holds it (section 1). It is unique within its place and kind. |
| `switch.name` | `string`, NV config, `RW` | `""` | It is a label: what the user calls the object. Nothing refers to it, and nothing is read out of it (4.2). |
| `switch.authorization` | `Authorization`, NV config, `VITAL` | None. Its absence is a finding, unless the switch follows another ([File Form](FileForm.md#38-switch) 3.8). | Who may ask for the points to move. `DISPATCHER`, `DUAL` or `LOCKED` is refused while `switch.operation` is `MANUAL`. |
| `switch.operation` | `Operation`, NV config, `VITAL` | None. Its absence is a finding ([File Form](FileForm.md#38-switch) 3.8). | How the points move. A switch that follows another has a motor, so `MANUAL` on it is a finding. `MANUAL` on a switch that is `DISPATCHER`, `DUAL` or `LOCKED` is a finding as well ([Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4). |
| `switch.location` | `Location`, NV config, `RW` | *(none)* | Where the switch is. |
| `switch.retries` | `uint8`, NV config, `RW` | `3` | How many times the switch repeats its command to the turnout while the points are not at the demand. After that it gives the points up until the next demand ([Codeline](Codeline.md) 4, "Kinds of Switches"). |
| `switch.hand` | `Hand`, NV config, `RW` | *(none)* | The hand of the switch. A drawing needs it ([Data Model](DataModel.md) 3.4). |
| `switch.speed.normal` | `uint16` *(mph)*, NV config, `VITAL` | *(none)* | The speed limit of the path from `common` to `normal`. With none, the switch sets no limit of its own. |
| `switch.speed.reverse` | `uint16` *(mph)*, NV config, `VITAL` | *(none)* | The speed limit of the diverging path, from `common` to `reverse`. Optional. With none, it is the speed that the rulebook gives for `switch.size` ([Data Model](DataModel.md#speed) 3.4). |
| `switch.freight.normal` | `uint16` *(mph)*, NV config, `VITAL` | *(the path's speed)* | The limit of the path from `common` to `normal` for a freight train, where it is lower than `switch.speed.normal`. |
| `switch.freight.reverse` | `uint16` *(mph)*, NV config, `VITAL` | *(the path's speed)* | The limit of the diverging path for a freight train, where it is lower than `switch.speed.reverse`. |
| `switch.distance` | `float` *(miles)*, NV config, `RW` | *(none)* | What the switch is named by: its name is the distance in tenths of a mile, and 82.9 gives `829`. A switch that states none is named by its ID. A follower has the distance of its leader ([Data Model](DataModel.md#where-a-thing-is-installed) 3.4). |
| `switch.letter` | `string`, NV config, `RW` | *(none)* | What the name of a follower adds to the number of its leader: `D` in `827D`. |
| `switch.size` | `TINY` \| `SMALL` \| `DEFAULT` \| `MEDIUM` \| `LARGE`, NV config, `RW` | `DEFAULT` | The size of the switch. The rulebook gives the speed of the diverging path for it, where `switch.speed.reverse` states none ([Data Model](DataModel.md#speed) 3.4). |
| `switch.ceiling.normal` | `Indication`, NV config, `VITAL` | *(none)* | The most that a signal may show for a route over the path from `common` to `normal`. With none, the switch sets no ceiling. |
| `switch.ceiling.reverse` | `Indication`, NV config, `VITAL` | *(none)* | The same for the path from `common` to `reverse`. |

The terms. Each is `term`, volatile, `RO`, and starts `UNASSERTED`:

| Term | Kind | Prototype | Asserted when |
| :--- | :--- | :--- | :--- |
| `switch.NWS`, `switch.RWS` | Written | `NWSR`, `RWSR` | The points are asked to be at `NORMAL`, at `REVERSE`. |
| `switch.LR` | Input | `LR` | The points may be asked to move. |
| `switch.WLS` | Written | The electric switch lock's control | The dispatcher's release, as it was delivered. |
| `switch.WL` | Input | `WL`, the lock at the switch | The crew's lock is open. |
| `switch.NWC`, `switch.RWC` | Computed | `NWCR`, `RWCR` | The switch is proven at `NORMAL`, at `REVERSE`. Slow to pick up by `interlocking.report_delay`. Indicated as `NWK`, `RWK`. |
| `switch.WLK` | Computed | The lock's indication | The switch is in local hands: released to a crew, the crew's lock open, or its turnout out of service. |

The logical attributes. Each is volatile, `RO`, and is read from the terms:

| Attribute | Type | At start | Read from |
| :--- | :--- | :--- | :--- |
| `switch.demanded` | `SwitchDirection` | `NEITHER` | `NWS`, `RWS`. Where the points are asked to be. |
| `switch.position` | `SwitchDirection` | `NEITHER` | `NWC`, `RWC`. Where the points are proven. |
| `switch.enabled` | `bool` | `false` | `LR`. |
| `switch.locked` | `bool` | `true` | `NOT WLS AND NOT WL`. It has meaning where `switch.authorization` is `LOCKED` or `DUAL`. |

**Speed and ceiling are facts of the drawing, read when the routes are computed.**
They are not terms, and nothing changes them while the layout runs. The ceiling is
written on the switch's symbol as two words, normal and reverse (`STOP/RESTRICTING` on
derail `827D`). The speed is what the route generator's heuristics read to derive a
ceiling where none is drawn ([#37](https://github.com/plocher/Codeline/issues/37)).
Whether they should also be adjustable in the field, without computing the routes
again, is a tradeoff that is not decided. `Indication` is a word of the rulebook
(`CLEAR`, `MEDIUM_CLEAR`, `APPROACH`, `RESTRICTING`, `STOP`), ranked by the
`permissiveness` reference table.

**Enabled and locked are two things.** `switch.enabled` is what the interlocking
finds at this moment: nothing holds the points. `switch.locked` is the dispatcher's
authority: the switch is not given to a crew. Neither is the point lock, which a
layout does not have.

**A switch starts disabled.** Every term starts `UNASSERTED`, so nothing moves until
the interlocking has found the points free and called `enable()`.

**Authorization and operation are two facts.** A `LOCKED` or a `CREW` switch can have a
motor. It is then crew operated, and the crew asks with a lever. With `MANUAL` it is
hand thrown. The prototype calls a `DISPATCHER` switch a powered switch ([Background](Background.md) 5.3).

**A switch about which nothing has been said grants nothing.** It states no authorization and no operation, which is a finding, and nothing is presumed about who
works it or about how its points move (owner, 2026-12-26).
