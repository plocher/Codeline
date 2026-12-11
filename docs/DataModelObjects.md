[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ [Data Model](DataModel.md) · **▸ Objects** · [Glossary](Glossary.md)
---

# The Functional Data Model: Objects

<details>
<summary>Contents</summary>

- [1. The form of an entry](#1-the-form-of-an-entry)
- [2. `Object:SWITCH`](#2-objectswitch)
  - [ROLE](#role)
  - [COMPOSED CLUSTERS](#composed-clusters)
  - [BEHAVIOR](#behavior)
  - [EXAMPLE: Switch 1 at Alder North](#example-switch-1-at-alder-north)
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
- [`Cluster:SWITCH_CONTROL`](#clusterswitch_control)
- [`Cluster:SIGNAL_CONTROL`](#clustersignal_control)
- [`Cluster:LOCK_CONTROL`](#clusterlock_control)
- [`Cluster:MAINTAINER_CALL`](#clustermaintainer_call)
- [`Cluster:CODE`](#clustercode)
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

Eleven objects are written: the switch, the derail, five controls of a panel or a
fascia (the switch control, the signal control, the lock control, the maintainer call
and the CODE button), and the interlocking with its safety logic, as far as a switch
alone allows. The track circuit, the signal and the route make eleven. The others follow their form.

A crew uses the fascia's versions of the switch plate and the lock plate. A pushbutton,
a single switch and a single lamp that have no meaning of their own are generic inputs
and outputs. Nothing binds them to a railroad object yet, and they have no entry.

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
| EXAMPLE | The object on the Alder siding. |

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

**The attributes are the state.** The set of a cluster's attributes is, by definition,
the complete functional state of the object. An attribute's classes say who writes it:

| Classes | Written by |
| :--- | :--- |
| `NV config`, `VITAL` or `RW` | A designer or a maintainer. |
| `volatile`, `RO` | The object alone: from a command, from a report of the world, or from its other attributes. |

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

A switch has three ends and two paths:

| End | Path | Open when the points are at |
| :--- | :--- | :--- |
| `common` | | |
| `normal` | `common` to `normal` | `NORMAL` |
| `reverse` | `common` to `reverse` | `REVERSE` |

### COMPOSED CLUSTERS

- [`Cluster:SWITCH`](#clusterswitch) *(required)*

### BEHAVIOR

A switch is **proven** at an end when its points are reported there, and that is where
they were asked to be:

```
proven at NORMAL  := switch.reported = NORMAL  AND switch.demanded = NORMAL;
proven at REVERSE := switch.reported = REVERSE AND switch.demanded = REVERSE;
```

The end that is proven is the end that is indicated (`NWK`, `RWK`).

What the equations say:

- **On the prototype, proven also means locked in place.** The points are reported in
  position, and the point lock holds them so that they cannot move. Points that are
  in position and not locked are not proven. A layout turnout has no point lock:
  spring tension holds the points, and the report may come from the limits of the
  motor's throw and not from the points themselves. The report is the only
  information there is, so the layout simplifies the prototype and takes the report
  as the proof.
- **Correspondence is agreement, not position.** Points that lie at an end where they
  were not asked to be are proven at neither end.
- **Neither end is proven** while the points move and while nothing reports them.
  Neither end is then indicated,
  and a signal over the switch is at stop ([`Object:ROUTE`](#12-objectroute)).
- **The switch lock is not in these equations.** A switch that the dispatcher has
  given to a crew goes on reporting, and its ends go on being indicated as the crew
  moves the points. What holds the signals at stop then is the route's own term for
  the switch lock.
- **A hand-thrown switch sets its demand from its report.** It has no motor and
  nobody asks it, so where its points are reported at an end, that end is its demand.
  This is the opposite of the usual case, and it leaves one equation for every switch:
  a hand-thrown switch with feedback is proven where its points lie.

**A dark switch is proven at neither end.** A switch whose points nothing reports has
`switch.reported` at `UNKNOWN`, and nothing is added to make it look proven. On dark
track that costs nothing: no signal and no route asks for the proof.

**In signaled track a switch that cannot be proven is not safe, and it is a finding**
(a conflict, [Studio](Studio.md) 5):

| The switch | Why it is a conflict | The way forward |
| :--- | :--- | :--- |
| Is in a route of a signal, and reports nothing | The route can never check. | Make the switch `LOCKED` or `DUAL`, with points that are reported. |
| Is in the block of an automatic block signal, and reports nothing | The block can never know that the switch is lined and locked for the main track. | The same. |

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
attribute that the table leaves out has its default.

```gherkin
Feature: A switch about which nothing has been said

  Background:
    Given a switch created with:
      | attribute | value |

  Scenario: It grants nothing
    Then switch.authorization is CREW
    And switch.operation is MANUAL
    And switch.demanded is UNKNOWN
    And switch.reported is UNKNOWN
    And switch.locked is true


Feature: A power switch that the dispatcher works

  Background:
    Given a switch created with:
      | attribute            | value      |
      | switch.name          | 1          |
      | switch.authorization | DISPATCHER |
      | switch.operation     | POWER      |
    And normal()
    And the points are reported NORMAL

  Scenario: A demand is followed to proof
    When reverse()
    Then switch.demanded is REVERSE
    And switch.reported is NORMAL
    When the points are reported IN_TRANSIT
    Then switch.reported is IN_TRANSIT
    When the points are reported REVERSE
    Then switch.reported is REVERSE
    And switch.demanded is REVERSE

  Scenario: The report is believed, whatever was demanded
    When the points are reported REVERSE
    Then switch.reported is REVERSE
    And switch.demanded is NORMAL

  Scenario: Points that cannot be trusted are reported UNKNOWN
    When the report of the points is lost
    Then switch.reported is UNKNOWN


Feature: A dual-control switch

  Background:
    Given a switch created with:
      | attribute            | value |
      | switch.name          | 7     |
      | switch.authorization | DUAL  |
      | switch.operation     | POWER |

  Scenario: It starts locked
    Then switch.locked is true

  Scenario: The dispatcher gives it to a crew and takes it back
    When unlock()
    Then switch.locked is false
    When lock()
    Then switch.locked is true


Feature: A hand-thrown switch

  Background:
    Given a switch created with:
      | attribute            | value  |
      | switch.name          | 5      |
      | switch.authorization | CREW   |
      | switch.operation     | MANUAL |

  Scenario: It takes no demand
    When reverse()
    Then switch.demanded is UNKNOWN

  Scenario: Its demand follows its points
    When the points are reported REVERSE
    Then switch.demanded is REVERSE
    And the switch is proven at REVERSE
    When the points are reported IN_TRANSIT
    Then the switch is proven at neither end

  Scenario: It is read
    When the points are reported REVERSE
    Then switch.reported is REVERSE

  Scenario: A dispatcher cannot work points that have no motor
    When switch.authorization is written DISPATCHER
    Then switch.authorization is CREW

  Scenario: Dark, it is proven at neither end
    Given nothing reports the points
    Then switch.reported is UNKNOWN
    And the switch is proven at neither end
```

The two conflicts above are rules of the layout model, not behavior of one switch. They
are checked where a design is validated, and no feature here states them.

The features enter the gate when the object is built.

### EXAMPLE: Switch 1 at Alder North

![Switch 1 at Alder North, with what it is related to](datamodel/switch.svg)

| Attribute | Switch 1 |
| :--- | :--- |
| `switch.name` | `1` |
| `switch.authorization` | `DISPATCHER` |
| `switch.operation` | `POWER` |
| `switch.location` | Alder North |

Switch 3 at Alder South is the same, at Alder South.

A dispatcher who wants a train to take the siding moves lever 1 to reverse.
`reverse()` reaches the switch, and `switch.demanded` becomes `REVERSE`. The
points move and are reported: `switch.reported` becomes `IN_TRANSIT` and then
`REVERSE`. The switch is then proven at reverse.

## 3. `Object:DERAIL`
*A device that puts a car off the rails before it can foul another track.*

### ROLE

`derail`: a derail (`827D`). It has two ends and one path:

| End | Path | Open when the derail is at |
| :--- | :--- | :--- |
| `common` | | |
| `normal` | `common` to `normal` | `NORMAL` |

At `REVERSE` there is no path, and a car that passes the derail leaves the rails.

### COMPOSED CLUSTERS

- [`Cluster:SWITCH`](#clusterswitch) *(required)*

### BEHAVIOR

The features of [`Object:SWITCH`](#2-objectswitch) hold for a derail.

### EXAMPLE

None. The Alder siding has no derail.

## 4. `Object:SWITCH_CONTROL`
*A switch lever or switch plate, with its two lamps.*

### ROLE

`switch_control`: the control with which a person asks for the points of one switch,
and the lamps that show where the points are. It is an appliance, backed by three
devices:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| Rotary SPDT, behind the lever | `lever.normal` | Input | The throw that is closed while the lever stands at normal. |
| | `lever.reverse` | Input | The throw that is closed while the lever stands at reverse. |
| Lamp | `lamp.normal` | Output | The normal lamp. |
| Lamp | `lamp.reverse` | Output | The reverse lamp. |

A switch control stands on an office's panel or on a fascia. That is not a kind of
switch control. It is where the control stands, and it decides which logic reads it:
the office's, or the field unit's. A crew can have a switch plate on the fascia that is
the same as the office's.

A switch control does not know the switch. It decides nothing, and its lamps do not
follow its lever. A logic reads the inputs and sets the lamps. A lamp is on or off, and
a lamp that blinks is switched on and off by that logic.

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
    Then lamp.normal.onoff.on is false
    And lamp.reverse.onoff.on is false

  Scenario: The inputs state where the lever stands
    When the lever is moved to normal
    Then lever.normal.onoff.on is true
    And lever.reverse.onoff.on is false
    When the lever is moved to reverse
    Then lever.normal.onoff.on is false
    And lever.reverse.onoff.on is true

  Scenario: A lever that passes between its positions raises nothing
    When the lever is moved to reverse
    Then no fault is raised

  Scenario: A lever that states no position is a fault for the maintainer
    When the lever is held between normal and reverse
    And the time of a snap-over has passed
    Then lever.normal.onoff.on is false
    And lever.reverse.onoff.on is false
    And a fault is raised

  Scenario: A lamp is lit by a command and by nothing else
    When the lever is moved to reverse
    Then lamp.reverse.onoff.on is false
    When lamp.reverse.setOn(true)
    Then lamp.reverse.onoff.on is true
    And lamp.normal.onoff.on is false
```

The features enter the gate when the object is built.

### EXAMPLE: Switch lever 1 at the office that works Alder

Lever 1 works switch 1 at Alder North. The office's logic binds each instance to one
function of the station on the code line:

| Instance | Function | Spelled |
| :--- | :--- | :--- |
| `lever.normal` | Control: switch `1`, `NORMAL` | `1NWS` |
| `lever.reverse` | Control: switch `1`, `REVERSE` | `1RWS` |
| `lamp.normal` | Indication: switch `1`, `NORMAL` | `1NWK` |
| `lamp.reverse` | Indication: switch `1`, `REVERSE` | `1RWK` |

**When CODE is pressed**, the office's logic reads `lever.normal` and `lever.reverse` and
states the two controls. A lever at reverse gives `(1NWS) 1RWS`.

**When an indication frame is received**, the office's logic sets the two lamps from
the indication and from where the lever stands. `N` is an input that is on, or a lit
lamp. `(N)` is one that is off, or a dark lamp. `*N*` is a blinking lamp.

| Indication | Lever: `lever.normal`, `lever.reverse` | Lamps: `lamp.normal`, `lamp.reverse` |
| :--- | :--- | :--- |
| `1NWK (1RWK)` | `N (R)` | `N (R)` |
| `1NWK (1RWK)` | `(N) R` | `*N* (R)` |
| `(1NWK) 1RWK` | `(N) R` | `(N) R` |
| `(1NWK) 1RWK` | `N (R)` | `(N) *R*` |
| `(1NWK) (1RWK)` | `N (R)` or `(N) R` | `(N) (R)` |
| Any | `(N) (R)` or `N R` | As the indication says, steady. The control is at fault. |

The lamp of the end that is indicated is lit. It blinks while the lever stands at the
other end: the lever asks for one end and the points are at the other. Both lamps are
dark while no end is indicated. For a lever at fault the lamps go on showing where the
points are, because a display of the fault on them would hide that.

The lamps follow the indication and the lever as they are now, and nothing that went
before. The normal lamp goes dark when `1NWK` is no longer asserted, whatever the
points do. If `1NWK` is asserted again while the lever does not stand at normal, the
normal lamp blinks again.

The dispatcher moves the switch from normal to reverse:

| Step | Indication | Lever | Lamps |
| :--- | :--- | :--- | :--- |
| The switch is at normal. | `1NWK (1RWK)` | `N (R)` | `N (R)` |
| The dispatcher moves the lever. | `1NWK (1RWK)` | `(N) R` | `*N* (R)` |
| The dispatcher presses CODE. | `1NWK (1RWK)` | `(N) R` | `*N* (R)` |
| The points start to move. | `(1NWK) (1RWK)` | `(N) R` | `(N) (R)` |
| The points move. | `(1NWK) (1RWK)` | `(N) R` | `(N) (R)` |
| The points finish the move. | `(1NWK) 1RWK` | `(N) R` | `(N) R` |

## 5. `Object:SIGNAL_CONTROL`
*A signal lever, with its three lamps.*

### ROLE

`signal_control`: the control with which a person asks for a signal in one direction or
for stop, and its lamps. It is an appliance, backed by four devices:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| Rotary SP3T, behind the lever | `lever.left` | Input | The throw that is closed while the lever stands at left. |
| | `lever.stop` | Input | The throw that is closed while the lever stands at stop. |
| | `lever.right` | Input | The throw that is closed while the lever stands at right. |
| Lamp | `lamp.left` | Output | The left lamp. |
| Lamp | `lamp.stop` | Output | The stop lamp. |
| Lamp | `lamp.right` | Output | The right lamp. |

It is the same as a switch control, with an SP3T and one more lamp.

### COMPOSED CLUSTERS

- [`Cluster:SIGNAL_CONTROL`](#clustersignal_control) *(required)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

### BEHAVIOR

The features of [`Object:SWITCH_CONTROL`](#4-objectswitch_control) hold, with three
inputs and three lamps.

### EXAMPLE: A signal lever at the office that works Alder

The words are those of the functions, without the name of the signal.

| Instance | Function |
| :--- | :--- |
| `lever.left` | Control `WGS`: the signal for a westward train. |
| `lever.right` | Control `EGS`: the signal for an eastward train. |
| `lever.stop` | Control `HS`: stop. |
| `lamp.left` | Indication `WGK`. |
| `lamp.right` | Indication `EGK`. |
| `lamp.stop` | No indication of its own. The office's logic lights it while neither `WGK` nor `EGK` is asserted. |

While time is running (`TEK`), the office's logic blinks a lamp of the lever.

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
| SPST, behind the lever | `lever.release` | Input | Closed while the lever stands at release. |
| Lamp | `lamp.released` | Output | The released lamp. |
| Lamp | `lamp.request` | Output | The request lamp. |

It stands on an office's panel or, as a lock plate, on a fascia.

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
    Then lever.release.onoff.on is true
    When the lever is moved back
    Then lever.release.onoff.on is false

  Scenario: A lamp is lit by a command and by nothing else
    When the lever is moved to release
    Then lamp.released.onoff.on is false
    When lamp.released.setOn(true)
    Then lamp.released.onoff.on is true
    And lamp.request.onoff.on is false
```

The features enter the gate when the object is built.

### EXAMPLE: A lock lever at an office

The Alder siding has no locked switch. The words are those of the functions, without
the name of the lock.

| Instance | Function | Spelled |
| :--- | :--- | :--- |
| `lever.release` | Control: lock, `RELEASE` | `WLS` |
| `lamp.released` | Indication: lock, `RELEASED` | `WLK` |
| `lamp.request` | Indication: lock, `REQUEST`. A crew asks for the release. | `WLQK` |

When CODE is pressed, the office's logic reads `lever.release` and states the control.
When an indication frame is received, it sets the two lamps from `WLK` and `WLQK`.
What the lamps show while the lever and `WLK` disagree is not stated.

**A lock plate on a fascia** has other words. A crew's lever goes between locked and
unlock requested, and its lamps say locked and unlocked. The field unit's logic reads
the lever and sets the lamps. `L` is a lit lamp, `(L)` a dark one and `*U*` a blinking
one:

| Step | Lever | Lamps: locked, unlocked |
| :--- | :--- | :--- |
| The switch is locked. | Locked | `L (U)` |
| The crew moves the lever. The field unit indicates `REQUEST`. | Unlock requested | `L *U*` |
| The dispatcher grants the request and unlocks the switch. | Unlock requested | `(L) U` |

From the last step the crew's switch plate works the switch. Until then it does
nothing. This plate is not written as an entry of its own yet.

## 7. `Object:MAINTAINER_CALL`
*The maintainer call lever, with its lamp.*

### ROLE

`maintainer_call`: the control with which a person calls the maintainer to a station,
and the lamp that shows the call. It is an appliance, backed by two devices:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| SPST, behind the lever | `lever.call` | Input | Closed while the call is asked for. |
| Lamp | `lamp.call` | Output | The call lamp. |

### COMPOSED CLUSTERS

- [`Cluster:MAINTAINER_CALL`](#clustermaintainer_call) *(required)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

### BEHAVIOR

The features of [`Object:LOCK_CONTROL`](#6-objectlock_control) hold, with the one input
`lever.call` and the one lamp `lamp.call`.

### EXAMPLE: The maintainer call for Alder

| Instance | Function | Spelled |
| :--- | :--- | :--- |
| `lever.call` | Control: maintainer call, `CALL` | `1MCS` |
| `lamp.call` | Indication: maintainer call, `CALL` | `1MCK` |

The office's logic lights `lamp.call` while `1MCK` is asserted: the call is lit at the
field unit.

## 8. `Object:CODE`
*The CODE button of a station.*

### ROLE

`code`: the button that a person presses to send what the levers of one station say.
It is an appliance, backed by one device:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| SPST momentary pushbutton | `button.code` | Input | Closed while the button is pressed. |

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
    Then button.code.onoff.on is true
    When the button is let go
    Then button.code.onoff.on is false
```

The features enter the gate when the object is built.

### EXAMPLE: The CODE button for Alder

The CODE button has no function on the code line. A press is the trigger: the office's
logic then reads every control of the station and states its controls in one frame.

## 9. `Object:INTERLOCKING`
*The safety logic for the switches, signals and track circuits of one or more related control points.*

### ROLE

`interlocking`: one or more related control points, and the safety logic that works
them. A field unit holds it, whole ([Data Model](DataModel.md) 3.5).

The safety logic stands between everything that asks and the objects that act. For a
switch it is the only caller of `normal()`, `reverse()`, `lock()` and `unlock()`. It
has no commands of its own, and it sends no refusal: a demand that is not allowed does
not become a command, and the indication is the only answer.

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

**The arbiter** decides by `switch.authorization` and `switch.locked`. The switch does
not know who asks.

| `switch.authorization` | `switch.locked` | The demand that counts |
| :--- | :--- | :--- |
| `DISPATCHER` | | The dispatcher's control. |
| `DUAL` | `true` | The dispatcher's control. |
| `DUAL` | `false` | The crew's lever. |
| `LOCKED` | `false` | The crew's lever. |
| `CREW` | | The crew's lever. |

**The vital lockings** follow the AREMA relay logic, as [Codeline](Codeline.md) 4 and
[Background](Background.md) 4 state it. Where this entry and those circuits differ,
the circuits are right. The requirements, by what they protect:

| | Requirement | Relay |
| :--- | :--- | :--- |
| | **The points of a switch** | |
| 1 | A demand moves the points only while the points are free: the OS section is vacant, and no route, approach or time locking holds the switch. | `LR` |
| 2 | Where the points are is known only from what the turnout reports. While the points move, are out of correspondence, or, on the prototype, are not held by the point lock, neither end is indicated, and a signal over the switch goes to stop. | `NWKR`, `RWKR` |
| 3 | No signal over a switch clears until every switch of the route is proven. | |
| | **A signal** | |
| 4 | A signal mast shows better than stop only while every term of its route's equation holds: each signal of the route at the position the route needs, each switch proven, each lock locked, each track circuit vacant, each opposing signal mast proven at stop with no time running, and H from what is in front ([`Object:ROUTE`](#12-objectroute)). | `HR`, `RGKR`, `ASR` |
| 5 | The home relay gives the basic proceed. The distant relay raises it when the next signal is at proceed, and feeds the signal in rear. | `HR`, `DR` |
| | A signal does not go from one direction to the other in one step. It is first brought to stop, and the release runs ([`Object:SIGNAL`](#11-objectsignal)). | |
| 6 | A signal is indicated as cleared only when its mast is confirmed to display proceed. | |
| | **The release of a route** | |
| 7 | When a signal drops, for any reason, the locks hold until the mast is proven at stop by a report that follows the command. | `RGKR` |
| 8 | Then, with the approach proven vacant, the locks release at once. With the approach occupied or not known, a time runs first, and it is indicated while it runs. | `ASR`, `TER` |
| 9 | A mast that never proves stop holds the locks without limit. | |
| 10 | A route with a train on it holds its locks, and releases them section by section behind the train. | |
| | **The dispatcher's unlock of a switch** | |
| 11 | The unlock is refused while a route over the switch is not idle or a signal over it is not proven at stop. An unlock stands until the dispatcher takes it back with a control; a crew that locks the switch again in the field does not end it. | |
| | **Track circuits and memory** | |
| 12 | A track circuit reads occupied when a train shunts it, and when nothing is known. | `TR` |
| 13 | The direction of a train is remembered. It holds the opposing signals at stop and releases the blocks behind the train. | `SR` |
| | **Start** | |
| 14 | At start, every signal is taken to have just dropped, and time locking applies wherever an approach is occupied or not known. | |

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
None is defined.

**A control from the dispatcher is a request.** The safety logic decides whether it is
acted on, in three steps. A control that fails a step is not acted on, and the other
controls of the same frame are judged on their own:

| Step | What is checked | When it fails |
| :--- | :--- | :--- |
| 1. The frame | It is for this station, it is well formed, and it is intact. | The whole frame is discarded. No control in it is acted on. |
| 2. Across objects | What the control needs of other objects: the route locking, approach locking and time locking on a switch, the routes over a lock, the release of a signal that was cleared. | That control is not acted on. A control that depends on it does not happen either: a signal does not clear over a switch that was not allowed to move. A gang is one switch here: if any member may not move, none does. |
| 3. The object itself | The object's own rule, which looks only inward: the track circuit that covers this switch is vacant, this lever states one position. | That control is not acted on. |

Step 2 comes before step 3 because it rules out the most, and it leaves each object a
simple check of its own.

Three rules stand beside the steps:

- **A control toward stop is always acted on.** Stop and cancel are never held back.
  What follows them, the release of the locks, is governed by time.
- **Indications are sent in response to a control, and when the state of any of the
  interlocking's indications changes.** They show what is true and never what was
  asked. A control that was not acted on is seen at the office as a lever that
  disagrees with its lamps.
- **Nothing that was not acted on is kept**, with the one exception below. The
  dispatcher presses CODE again.

**A signal asked for the other direction while it is cleared** is the exception, and
it is a provisioning choice of the interlocking (`interlocking.direction_change`),
because railroads did both. Where one field unit holds several interlockings, each is
set by itself:

| Choice | What the safety logic does with `LEFT` while the signal is cleared for `RIGHT` |
| :--- | :--- |
| `refuse` | It does not act on the control. The signal stays as it was. The rules require the dispatcher to code stop first. |
| `stop_first` | It keeps the `LEFT`, puts the signal to `STOP`, waits until the masts are proven at stop and the time has run where it must, and then asks for the `LEFT` as a new demand, which is checked as any other. |

`stop_first` needs logic in the field unit that early relay systems did not have,
which is why `refuse` exists. In neither case does a signal go from one direction to
the other in one step.

### COMPOSED CLUSTERS

- [`Cluster:INTERLOCKING`](#clusterinterlocking) *(required)*

The cluster holds what is provisioned for the logic as a whole. The facts that the
safety logic uses are owned by the objects it works: the switch owns where its points
are asked to be and where they are, and a route, a signal and a track circuit own
theirs.

### BEHAVIOR

The points of a switch are **free** when the track circuit that covers the switch is
not occupied and no route, approach or time locking holds the switch. A switch does not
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
whether one field unit holds both or not.

| H and D say | H | D |
| :--- | :--- | :--- |
| Do not enter: the track in front is not known to be safe | Not given | |
| Enter, and expect the next signal at stop | Given | Not given |
| Enter, and the next signal shows approach or better | Given | Given |

Each giver owns what goes into its H:

| The giver, in front | It gives H while | It gives D while |
| :--- | :--- | :--- |
| An automatic block signal | Its own block is vacant. Each hand-thrown switch in the block is proven at `NORMAL`, locked, with no release requested. And it gets H from in front, or it remembers the direction of a train ([`Object:SIGNAL`](#11-objectsignal)). | Its mast shows approach or better. |
| An interlocking, for the track that leads to it | The track between that it detects is vacant, and none of its signals is asked for, or not yet released from, a movement onto that track toward the receiver. | Its mast that faces the arriving train shows approach or better. |

So everything that takes H away is the giver's own: a train in the block, a crew's
request to unlock a switch, a movement that the giver has cleared the other way. The
receiver needs to know none of it.

Not stated: what is given at the end of signaled track, toward dark track or a yard.

**A gang is treated as one switch, in everything.** A gang is a set of switches that
move together on one demand: the two ends of a crossover, a switch and its derail. One
of them is the leader only because its name stands for the whole set, on a lever and
on the code line. It has no other standing. Wherever this logic speaks of a switch, a
gang is every one of its members together:

| For one switch | For a gang |
| :--- | :--- |
| The points are free. | The points of every member are free. If one is not, no member moves. |
| A demand becomes a command. | It becomes a command to every member. |
| It is proven at an end. | Every member is proven at that end. If one is not, the gang is proven at neither end and neither end is indicated. |
| It is a term of a route. | The gang is the term, for a route over any member. |
| Its switch lock is released. | The release is for the gang. |

**The vital logic, as equations.** The safety logic is the library that joins the
objects. Each object owns its facts. The logic reads them, keeps two memories of its
own, and is the only caller of the objects' commands. Its equations are Structured
Text (IEC 61131-3) over Codeline's facts. The AREMA circuits settle what the equations
must say ([notes](AREMA/aar-relay-logic.md)). A layout has none of those relays, and
the last column names the prototype's relay only for a reader who knows it.

| Fact | Whose | It is `TRUE` while | Prototype |
| :--- | :--- | :--- | :--- |
| `checked(route)` | Computed | Every term of the route's equation holds ([`Object:ROUTE`](#12-objectroute)). | `RCR` |
| `released(S, direction)` | The logic's memory | Nothing of that direction of signal `S` is cleared, and what was cleared is released. | `ASR` |
| `released(section)` | The logic's memory | No train that took the route is in that section or in rear of it. | Route locking stick relay |
| `free(W)` | Computed | The points of switch `W` may move. | `LR` |
| `allows(route)` | Computed | `STOP`, `APPROACH` or `CLEAR`. | `HR`, `DR` |
| `signal.demanded`, `signal.timing` | The signal | | `HSR`, `TER` |
| Proven at an end, `switch.demanded` | The switch | | `NWCR`, `RWCR`; `NWSR`, `RWSR` |
| `switch.locked` | The switch | | The electric switch lock |

In each tick, in this order. `L` and `R` are the two directions of a signal `S`, and
the equations for `R` are the same with the letters exchanged:

```
(* 1. Each route: does its equation hold? *)
checked(route) := every term of the route's equation;

(* 2. Each direction of each signal: the release. *)
released(S, L) := at_stop(S, L) AND NOT checked(any route of S for L)
                  AND (timed_out(S)             (* the time has run *)
                       OR approach_vacant(S, L) (* no train can have seen the indication *)
                       OR entered(S, L)         (* the train has taken the signal *)
                       OR released(S, L));      (* it stays released *)

(* 3. The one time element of each signal. *)
signal.timing(S) := (NOT released(S, L) OR NOT released(S, R))
                    AND at_stop(S, L) AND at_stop(S, R)
                    AND NOT checked(any route of S);
timed_out(S)     := signal.timing(S) has been TRUE for signal.time;

(* 4. Each section of each route, in order from the mast. *)
released(section 1) := released(S, the route's direction)
                       AND (section 1 vacant OR released(section 1));
released(section k) := released(section k-1)
                       AND (section k vacant OR released(section k));

(* 5. Each switch: are the points free? *)
free(W) := released(S, direction) of each direction of each signal with a route over W,
               and of each automatic block signal that governs the block W is in
           AND released(section) of each section, of any route, that holds W
           AND NOT track_circuit.occupied of the OS section of W;

(* 6. Each route: what it allows. The mast clears only when its locking holds. *)
locked_in(route) := checked(route)
                    AND NOT released(S, the route's direction)
                    AND NOT signal.timing of each signal of the route
                    AND NOT free(W) of each switch of the route;
allows(route)    := CLEAR if locked_in(route) AND D from what is in front,
                    APPROACH if locked_in(route), otherwise STOP;
```

| Input | It is `TRUE` while |
| :--- | :--- |
| `at_stop(S, L)` | Every mast of `S` for `L` has reported `STOP` since it was last commanded `STOP`. |
| `approach_vacant(S, L)` | The approach of the mast that was cleared is known to be vacant. |
| `entered(S, L)` | The first track circuit of the route that was cleared is occupied. |

Then the logic calls the commands:

| When | The logic calls |
| :--- | :--- |
| A control for a direction is acted on | `left()` or `right()` of the signal. |
| A demand does not check once the switches that were asked for with it have finished moving | `stop()` of the signal. An unfulfilled demand is not kept ([Code Line Interface](codeline/README.CodeLine.md) 5.1, rule 1). |
| A control for stop is acted on, or a mast that the signal cleared goes to stop for any reason | `stop()` of the signal. With `signal.fleeting`, not when the reason is the train that took the signal. |
| The control for fleeting is acted on | `fleet()` of the signal. |
| The demand that counts asks for an end, and `free(W)` | `normal()` or `reverse()` of the switch. |
| The dispatcher's release is acted on, and `free(W)` | `unlock()` of the switch. |
| The lock has no lever at any office, the crew requests the release, and `free(W)` | `unlock()` of the switch. |
| The lock has no lever at any office, and the crew's lock plate goes back to locked | `lock()` of the switch. |
| The dispatcher's control states the lock locked | `lock()` of the switch. |
| Each tick | Each mast is commanded the best of what its routes allow, through the signal's tables. |

What the equations say:

- **A mast clears in two stages.** A route that checks takes away the release of its
  direction (2). That takes away the release of its sections (4) and the freedom of
  its switches (5). Only then does the route allow better than stop (6). In Codeline
  that is one tick.
- **A signal that drops is not released at once.** Its direction stays unreleased
  until every mast of it is proven at stop, and then until the approach is known
  vacant, the train has entered, or the time has run.
- **A train that enters is held by the sections.** The route no longer checks, and the
  mast drops. The direction is released because the train has taken the signal. Each
  section stays unreleased until it is vacant and the one in rear is released, so the
  switches come free in order behind the train.
- **The opposing direction is locked out** while a route is cleared or releasing: its
  routes need this direction released.
- **A switch control is not stored.** While the points are not free the control does
  nothing, and nothing remembers it. The dispatcher presses CODE again. A crew's lever
  still stands where it was, so it counts when the points are free again.
- **The switch lock is one fact, `switch.locked`.** It is a simulated construct of the
  switch, and this logic writes it. The release is taken only while the points are
  free. While the switch is unlocked the crew's lever counts, the points are reported
  and indicated as they move, and every signal over the switch is at stop, because
  `switch.locked` is a term of each route. A crew that locks the switch again in the
  field does not end the release. The dispatcher ends it.
- **A lock in an automatic block opens when the signals are at stop and no time
  runs.** The crew's request takes H from the signals that govern the block, in both
  directions. An automatic block signal is released by the same equation (2) as any
  other, with its one route. Two cases follow from it:

  | The crew | What the signals did | The lock |
  | :--- | :--- | :--- |
  | Came on the main track and stopped short of the switch | They were already at stop, because the train occupies the block. Nothing was taken away, so they stay released. | Opens at once. The switch's own track circuit is vacant. |
  | Came on the spur | They are put to stop by the request. Where a train is on an approach it may have seen a proceed indication, and the time runs. | Opens when the signals are at stop, and after the time where it ran. |

- **Every switch on a main track that a crew works has the same two things**: a lock
  plate, with which the crew requests the release, and a switch plate, with which it
  asks for the points. `DUAL` and `LOCKED` switches differ in how the two are used,
  and a lock differs in who grants the request: a dispatcher, where an office has a
  lever for it, or this logic alone, where none has. A layout can add the
  dispatcher's lever later without changing the switch.
- **The layers repeat each other on purpose.** Proven, locked and free each cover the
  failure of another.
- **At start both memories are `FALSE`.** Every route is releasing, and the time runs
  once the masts report stop, unless the approach is known vacant.

What a layout leaves out of the prototype:

- **The point lock.** The report of the points is the proof.
- **The door, latch and magnet of an electric switch lock.** The lock is
  `switch.locked`, and the signals go to stop when the release is taken.
- **The sensing of a mast at stop.** A mast reports what it was commanded.
- **The check that the time element is back at rest**, and the release of a lock for a
  train that already stands at the switch, without the dispatcher.

Not from the AREMA circuits, or not written:

- The chain of released sections is Claude's extension of the prototype's one route
  locking relay for each direction.
- `stop()` for a cause other than a train entering or a coded stop follows
  `docs/Codeline.md` 4.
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
      | switch.name          | 1          |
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
    Then the indication for switch 1 is NORMAL (REVERSE)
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
      | switch.name          | 7     |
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

  Scenario: While it is unlocked, the crew's lever counts
    Given the dispatcher's control for switch 7 states unlocked
    And switch.locked is false
    When the dispatcher's control for switch 7 states REVERSE
    Then switch.demanded is NORMAL
    When the crew's lever for switch 7 states REVERSE
    Then switch.demanded is REVERSE

  Scenario: Detector locking holds the points against a crew as well
    Given the dispatcher's control for switch 7 states unlocked
    And switch.locked is false
    And track_circuit.occupied is true
    When the crew's lever for switch 7 states REVERSE
    Then switch.demanded is NORMAL


Feature: A switch that only a crew works

  Background:
    Given an interlocking with a switch created with:
      | attribute            | value |
      | switch.name          | 5     |
      | switch.authorization | CREW  |
      | switch.operation     | POWER |
    And the points are reported NORMAL
    And switch.demanded is NORMAL

  Scenario: The crew's lever counts
    When the crew's lever for switch 5 states REVERSE
    Then switch.demanded is REVERSE
```

The features enter the gate when the object is built.

### EXAMPLE: Alder North

Alder North is one control point, with switch 1 and its signals. The eight steps of
[Data Model](DataModel.md) 3.5, "From a control to the points, at the field unit",
follow the dispatcher's control for switch 1 through this logic. Step 3 is the
arbiter and step 4 is the vital lockings.

A train stands on the OS section of switch 1, and the dispatcher moves lever 1 to
reverse and presses CODE. Track circuit `1T` is occupied, so the points are not free. The
switch gets no command, and the indication stays normal. In the office the normal lamp
of lever 1 blinks. When the train has left, the lamp still blinks: the control was not
kept, and the dispatcher presses CODE again.

## 10. `Object:TRACK_CIRCUIT`
*A track section: the piece of track on which one track relay detects a train.*

### ROLE

`track_circuit`: a track section (`1T`). It is the piece of track between insulated
joints on which one track relay detects a train. On the prototype the two rails are
the circuit: the wheels of a train shunt it, and the track relay drops.

A track circuit **covers** the track between its joints: whole switches, and whole
segments or parts of them ([Data Model](DataModel.md) 3.4). The track circuit that
holds a switch is the OS section of that switch. The switch has no fact of its own
about a train: what is asked of the switch is asked of its OS section.

A track circuit says one thing: whether its track is occupied. It does not say which
train is there, where on the section it is, or which way it moves. It is not a
detection block, which is one or more track circuits that the logic treats as one
piece, and it is not an authority block.

A track circuit reads occupied for three reasons. A train is on it. Nothing is known
about it. Or a hand-thrown switch that it covers, and that no route of a signal
chooses, is unlocked or its release is requested: the track circuit reads occupied until the switch is locked
again at `NORMAL`. The unlocked switch also takes H from the signals that govern the
track ([`Object:SIGNAL`](#11-objectsignal)). The two are done together, as the
prototype breaks a circuit and shunts it as well.

### COMPOSED CLUSTERS

- [`Cluster:TRACK_CIRCUIT`](#clustertrack_circuit) *(required)*

### BEHAVIOR

This is requirement 12 of the safety logic
([`Object:INTERLOCKING`](#9-objectinterlocking)): a track circuit reads occupied when
a train shunts it, and when nothing is known.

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
      | track_circuit.name | 1T    |
    And the track is reported vacant

  Scenario: It follows the report
    Then track_circuit.occupied is false
    When the track is reported occupied
    Then track_circuit.occupied is true
    When the track is reported vacant
    Then track_circuit.occupied is false

  Scenario: A report that is lost reads occupied
    When the report of the track is lost
    Then track_circuit.occupied is true

  Scenario: A report that returns is believed
    Given the report of the track is lost
    When the track is reported vacant
    Then track_circuit.occupied is false
```

The features enter the gate when the object is built.

### EXAMPLE: The OS section of switch 1 at Alder North

Track circuit `1T` covers switch 1 and nothing more: the rail joints at the three ends
of the switch are insulated. A sensor appliance reports it.

A train enters the switch. The sensor reports the track occupied,
and `track_circuit.occupied` becomes `true`. The points of switch 1 are then not free, and detector locking holds them, whoever
asks. The field unit indicates the track circuit as occupied, and the office's logic
lights a lamp on its track diagram.

The gaps between the cars of a train are bridged by the sensor appliance, below this
object. The track circuit and the safety logic add no delay of their own.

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

A signal mast is a Smart Appliance
([`Cluster:MAST`](clusters/README.Clusters.md#clustermast)).

**There are two kinds of signal.** The signal does not know who asks, as a switch does
not.

| Kind | Who asks | The routes of a mast | What a proceed indication gives |
| :--- | :--- | :--- | :--- |
| Absolute signal, or home signal | The dispatcher, with a signal lever. | One for each way the switches ahead can lie. | Authority. |
| Automatic block signal | Nobody. It is automatic. | One. There are no switches in it. | Safety information only. The authority comes from the method of operation in force. |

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
better. The chain begins at the home signals at the two ends of the track, and the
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
intermediate signals.

### COMPOSED CLUSTERS

- [`Cluster:SIGNAL`](#clustersignal) *(required)*

### BEHAVIOR

**A signal holds what it was asked.** `left()`, `right()` and `stop()` write
`signal.demanded`, and it stays until the next command. The safety logic is the only
caller. It calls `stop()` when the dispatcher codes stop, and when a mast that the
signal cleared goes to stop for any reason. So a signal does not clear again by
itself: the dispatcher asks again.

**A fleeted signal clears again behind each train.** Fleeting is off unless the
dispatcher turns it on for one signal, with `fleet(true)`. While `signal.fleeting` is
`true`, a train that takes the signal does not end the demand. The mast goes to stop
under the train, as always, and it clears again when its route checks again behind the
train. Fleeting changes nothing else: every term of the route and every lock is as
without it.

**Fleeting lives in the field unit, and the field unit indicates it.** The indication
is `signal.fleeting`, so the dispatcher sees whether the signal will clear again for
the next train. Fleeting is knocked down, and the signal is back to an ordinary
demand, by a coded stop, by a control for the other direction, and at start. A coded
stop also ends the demand, and so does any cause other than the train taking the
signal.

**A signal has one time element**, whether it has masts for one direction or for two.
`signal.timing` is `true` while it runs. While it runs the direction does not matter:
the signal is at stop, and everything that it locks stays locked until the time has
run. When the time runs, and what it releases, is the safety logic's
([`Object:INTERLOCKING`](#9-objectinterlocking)).

**Most of the time the lever is at stop, and every mast of the signal shows `STOP`.**
With `LEFT` demanded, the equations of every mast that governs movement to the right
resolve to `STOP`, and the other way round.

**A signal does not go from `LEFT` to `RIGHT`, or back, in one step.** The dispatcher
first brings the signal to `STOP`. The masts are proven at stop, and the time element
runs where it must. Only then is the other direction asked. A control that asks a
cleared signal for the other direction is either refused, or kept while the field unit
brings the signal to stop first. The interlocking is provisioned for one or the other
([`Object:INTERLOCKING`](#9-objectinterlocking)). The other controls of the same frame
are judged on their own.

**The indication of a mast is chosen by tables and refined by equations.**

| Step | What happens | Decided by |
| :--- | :--- | :--- |
| 1 | The candidates: the indications that this mast can show. | The railroad, the era, the rulebook and the heads of the mast. It is a table. |
| 2 | For each route from the mast, its equation gives the least permissive indication that every condition along the route allows. | The route's equation and the state of the railroad at this tick. |
| 3 | Across the routes of the mast, the most permissive result is taken. A route that is not lined resolves to `STOP`. | The same. |
| 4 | The result is mapped to the aspect that each head of the mast shows. | The rulebook and the heads. |
| 5 | The mast reports what it was commanded. | The mast appliance. |

The candidates differ widely. A railroad with speed signaling has many indications, a
western road with route signaling has fewer, and a lower-quadrant semaphore can show
only clear and stop.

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
      | signal.name | 2     |
    And a mast that governs movement to the left
    And a mast that governs movement to the right

  Scenario: It asks for stop, and every mast shows stop
    Then signal.demanded is STOP
    And every mast of the signal is commanded STOP


Feature: A signal that the dispatcher works

  Background:
    Given a signal created with:
      | attribute   | value    |
      | signal.name | 2        |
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
Feature: An automatic block signal

  Background:
    Given a signal created with:
      | attribute   | value           |
      | signal.name | 12              |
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

The equation of an automatic block signal's one route, over Codeline's facts:

```
home   := H from the block in front
          AND NOT track_circuit.occupied of its own block
          AND each hand-thrown switch in the block is proven at NORMAL, with switch.locked
              and no release of its lock requested;

allows := CLEAR if home AND D from the block in front, APPROACH if home, otherwise STOP;
```

The features for an absolute signal's step 2, and for the release with the time
element, are in [`Object:ROUTE`](#12-objectroute). The features enter the gate when
the object is built.

### EXAMPLE: The signal at Alder North

Alder North has switch 1, where the single track to the left becomes the main track
and the siding to the right. Its signal has three masts:

| Mast | Governs movement | Its routes |
| :--- | :--- | :--- |
| On the single track | To the right | To the main track, with switch 1 normal. To the siding, with switch 1 reverse. |
| On the main track | To the left | To the single track, with switch 1 normal. |
| On the siding | To the left | To the single track, with switch 1 reverse. |

The lever stands at stop, and all three masts show `STOP`.

The dispatcher wants a train to leave the siding. Switch 1 is proven at reverse. The
dispatcher moves the signal lever to left and presses CODE, and the demand becomes
`LEFT`. The mast on the single track governs movement to the right, so it stays at
`STOP`. The route of the mast on the main track needs switch 1 normal, so its equation
resolves to `STOP`. The route of the mast on the siding is lined, and its equation
gives the most that the track ahead allows. One mast of three shows something other
than `STOP`.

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

**A route is a list of sections, in order, and a tail.**

| Part | What it holds |
| :--- | :--- |
| A section | One signal on the way, with the position that the route needs of it (`LEFT` or `RIGHT`), the switches it governs with the position the route needs of each, the locks that must be locked, and its track circuits. |
| The tail | The H and D that the route gets from what is in front of it: the next signal mast, or the block of an automatic block signal. |

The first section is that of the mast's own signal. A route has a further section for
each signal whose switches it runs over before it meets the next mast:

| Where one section meets the next | The route |
| :--- | :--- |
| A signal mast stands there | Ends at that mast. The mast's state is the tail of the route. |
| No signal mast stands there | Runs on. The terms of the next section are terms of this route as well. |

**The sections are why a route releases behind a train piece by piece.** Each switch
is a controlled point of its own, with its own optional signal and optional track
circuit, so a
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
| Each lock | The switch lock is in place: the switch is not given to a crew. This is not the point lock, which is part of the switch being proven. |
| Each track circuit | It is vacant. |
| Each opposing signal mast | Its signal is not asked for that direction, the mast is proven at stop, and what it cleared is released. |
| The time element of each signal of the route | It is at rest. |
| H from what is in front | It is asserted. |

When every term holds, the route allows `APPROACH`. With D from what is in front as
well, it allows `CLEAR`. When any term fails, it allows `STOP`. The signal's tables
turn that into the indication of the mast (`Object:SIGNAL`, steps 1 to 4).

**The opposing signal masts are terms.** An opposing signal mast is a mast of a signal
of the route that governs the other direction over the same track. Its own routes need
the signal at the other position, and one signal is at one position, so those routes
give `STOP`. The equation does not rely on that. It needs each opposing mast proven at
stop by its report and released, as it needs every other term
([`Object:INTERLOCKING`](#9-objectinterlocking), `released`).

**A mast in front, or no mast, is not the same thing for a train.** The terms are the
same and the result differs. With a mast between two sections, an occupied second
section holds that mast at `STOP`, and the mast in rear allows `APPROACH` up to it.
With no mast there, the occupied track circuit is a term of the one route, and the
mast in rear allows `STOP`.

**A route is in one of five states**, and the state says which locks it holds. The
state is not stored. It is what the safety logic's facts amount to:

| State | In the equations | Locks held | It leaves the state when |
| :--- | :--- | :--- | :--- |
| Idle | Not checked, and not asked for. Its direction is released, and so is every section. | None. | Its signal is asked for its direction. |
| Aligning | Asked for, and not checked yet: a switch that was asked for with it is still moving to the end the route needs. | None. The switches move under their own demands. | Every term holds, and it is cleared. Or the switches have finished and it still does not check: the demand is dropped, and it is idle. |
| Cleared | Checked. Its direction is not released. | Route locking on each of its switches. | A train enters it, or its mast is put to `STOP`. |
| Occupied | Not checked. Its direction is released, and a section is not. | The same. They release section by section behind the train. | The train is clear of the route. |
| Releasing | Not checked. Its direction is not released. | The same, until the mast is proven at stop, and then, where the approach is occupied or not known, until the time of the signal has run. | The locks release. |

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
| `Route` | `mast`: the signal mast it starts at. `direction`: `LEFT` or `RIGHT`. `sections`: an ordered list of `RouteSection`, the first being that of the mast's own signal. `tail`: what is in front, which gives H and D. |
| `RouteSection` | `signal`, and the position the route needs of it. `switches`: each with the end the route needs. `locks`: the switch locks that must be in place. `track_circuits`. |
| `RouteState` (`IDLE` \| `ALIGNING` \| `CLEARED` \| `OCCUPIED` \| `RELEASING`) | The state of a route, below. It is read off the safety logic's facts; nothing stores it. |

### BEHAVIOR

**The equation of a route**, as Structured Text (IEC 61131-3) over Codeline's facts.
Each line is one kind of term of the ROLE:

```
checked := signal.demanded of each signal of the route is the route's direction
           AND released(S, the other direction) of each signal S of the route
           AND each switch is proven at the end the route needs
           AND switch.locked of each switch that has a switch lock
           AND NOT track_circuit.occupied of each track circuit
           AND H from what is in front;
```

`released` is the safety logic's memory: the opposing masts of that signal are proven
at stop, and what they cleared is released. What the route allows, and the locks that
it holds, are worked from `checked` by the safety logic, which joins the route to its
signal, its switches and the time element
([`Object:INTERLOCKING`](#9-objectinterlocking), "The vital logic, as equations").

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
    And switch 829 was asked for NORMAL in the same frame and is reported IN_TRANSIT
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
    Given what is in front gives H D
    When lock 827 is unlocked
    Then the route allows STOP

  Scenario: A train in its second section holds it at stop
    Given what is in front gives H D
    When 827T1 is occupied
    Then the route allows STOP


Feature: The locks of a route

  Background:
    Given the route from mast 830WAB of the feature above
    And what is in front gives H D
    And mast 830WAB shows CLEAR

  Scenario: A cleared route holds its switches
    Then the route is cleared
    And the points of switch 829 are not free
    And the points of switch 827 are not free

  Scenario: A train that enters puts the mast at stop, and the route holds
    When 829T1 is occupied
    Then mast 830WAB is commanded STOP
    And the route is occupied
    And the points of switch 829 are not free

  Scenario: The locks release behind the train, section by section
    Given 829T1 is occupied
    And 827T1 is occupied
    When 829T1 is vacant
    Then the points of switch 829 are free
    And the points of switch 827 are not free

  Scenario: Taken away with the approach vacant, it releases when the mast is proven at stop
    Given the approach of the route is vacant
    When signal 830 is put to STOP
    And mast 830WAB reports STOP
    Then the route is idle
    And the points of switch 829 are free

  Scenario: Taken away with the approach occupied, it holds until the time has run
    Given the approach of the route is occupied
    When signal 830 is put to STOP
    And mast 830WAB reports STOP
    Then the route is releasing
    And the points of switch 829 are not free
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
    And the points of switch 829 are not free


Feature: A fleeted signal

  Background:
    Given the route from mast 830WAB of the feature above
    And what is in front gives H D
    And fleet(true) of signal 830
    And mast 830WAB shows CLEAR

  Scenario: The mast goes to stop under the train, and the demand stays
    When 829T1 is occupied
    Then mast 830WAB is commanded STOP
    And signal.demanded of 830 is LEFT

  Scenario: It clears again when the route checks again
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
    Given fleet(false) of signal 830
    When 829T1 is occupied
    Then signal.demanded of 830 is STOP


Feature: A route at start

  Scenario: It is releasing
    Given a route about which nothing is known
    Then the route is releasing
```

The features enter the gate when the object is built.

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

What `830WAB` shows, with both signals at `LEFT`, both switches proven and both track
circuits vacant:

| From Christopher | `830WAB` allows |
| :--- | :--- |
| No H: the track between is occupied | `STOP` |
| H, no D: the track between is vacant, and Christopher's mast is at `STOP` | `APPROACH` |
| H and D: the track between is vacant, and Christopher's mast shows approach or better | `CLEAR` |

**Signal 828 is put to stop while `830WAB` shows clear and a train is on its
approach.** Both signals are at `LEFT`, which at Corporal is westward. The facts are
those of the safety logic's equations:

| Step | What happens | Facts |
| :--- | :--- | :--- |
| 1 | The control for 828 at `STOP` is acted on. | `signal.demanded` of 828 is `STOP`. |
| 2 | The route of `830WAB` has lost a term. | The route is not checked. It allows `STOP`, and `830WAB` is commanded `STOP`. |
| 3 | The mast that 830 cleared has gone to stop. | `signal.demanded` of 830 is `STOP`. Both `830WGK` and `828WGK` go out. |
| 4 | `830WAB` reports `STOP`. | The westward masts of 830 are at stop. |
| 5 | The approach of `830WAB` is occupied and the train has not entered. | The westward direction of 830 is not released. `signal.timing` of 830 is `true`, and `830TEK` is indicated. |
| 6 | While the time runs. | No section of the route is released, and the points of 829 and 827 are not free: neither switch moves, and the lock of 827 is not released. No route for the other direction checks. |
| 7 | The time has run. | The westward direction of 830 is released. The sections are released, the points are free, and the route is idle. |

Signal 828 has no westward mast on the main track, so it has no approach of its own
there and `828TEK` is not indicated. Switch 827 and its lock are held through the
release of 830. If the track plan had a track circuit and a mast between the two
switches, 828 would have its own release and its own time for that mast.

If a mast `828WA` stood between the two switches, the same track would be two routes.
The route of `830WAB` would be section 1, and its tail would be the state of `828WA`.
The route of `828WA` would be section 2, with the tail from Christopher.

### EXAMPLE: The mast on the siding at Alder North

The mast on the siding governs movement to the left, onto the single track. It has one
route, of one section: the signal at `LEFT`, switch 1 at `REVERSE`, and the track
circuit that covers switch 1. Its tail is the H and D of the single track to the left.

## `Cluster:SWITCH_CONTROL`
*A rotary SPDT with the positions normal and reverse, and two lamps.*

### TYPES

None.

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `lamp.normal.setOn(on: bool)` | Operational | Lights the normal lamp or puts it out. |
| `lamp.reverse.setOn(on: bool)` | Operational | Lights the reverse lamp or puts it out. |

### EVENTS

| Event | Behavior |
| :--- | :--- |
| `FaultEvent` | Raised when the inputs have stated no position for longer than a lever takes to snap over. It is the `FaultEvent` of [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance), and it stands until the maintainer clears it. Its type and the time are not named yet. |

### ATTRIBUTES

Each input and each lamp is an instance of
[`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff), and its attribute has
the name of the instance before it.

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `switch_control.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `lever.normal.onoff.on` | `bool`, volatile, `RO` | `false` | The lever stands at normal. It follows the device. |
| `lever.reverse.onoff.on` | `bool`, volatile, `RO` | `false` | The lever stands at reverse. It follows the device. |
| `lamp.normal.onoff.on` | `bool`, volatile, `RO` | `false` | The normal lamp is lit. Written by `lamp.normal.setOn()`. |
| `lamp.reverse.onoff.on` | `bool`, volatile, `RO` | `false` | The reverse lamp is lit. Written by `lamp.reverse.setOn()`. |

**Exactly one input is on.** The device has one pole, and the lever stands at one
position. That is a constraint of this cluster: two independent toggle switches could
not implement it.

| Lever | `lever.normal` | `lever.reverse` |
| :--- | :--- | :--- |
| At normal | on | off |
| At reverse | off | on |
| No position, a fault: the lever has stopped between the two | off | off |
| No position, a fault: the device or a wire | on | on |

The lever of a CTC machine snaps over and is held by a detent, so that it does not
stop between its positions. A lever that passes between them raises nothing. No intent
can be read from a lever that states no position.

**The two lamps are independent.** What they show is the concern of the logic that
sets them.

---

## `Cluster:SIGNAL_CONTROL`
*A rotary SP3T with the positions left, stop and right, and three lamps.*

### TYPES

None.

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `lamp.left.setOn(on: bool)` | Operational | Lights the left lamp or puts it out. |
| `lamp.stop.setOn(on: bool)` | Operational | Lights the stop lamp or puts it out. |
| `lamp.right.setOn(on: bool)` | Operational | Lights the right lamp or puts it out. |

### EVENTS

| Event | Behavior |
| :--- | :--- |
| `FaultEvent` | As in [`Cluster:SWITCH_CONTROL`](#clusterswitch_control). |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `signal_control.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `lever.left.onoff.on` | `bool`, volatile, `RO` | `false` | The lever stands at left. It follows the device. |
| `lever.stop.onoff.on` | `bool`, volatile, `RO` | `false` | The lever stands at stop. It follows the device. |
| `lever.right.onoff.on` | `bool`, volatile, `RO` | `false` | The lever stands at right. It follows the device. |
| `lamp.left.onoff.on` | `bool`, volatile, `RO` | `false` | The left lamp is lit. Written by `lamp.left.setOn()`. |
| `lamp.stop.onoff.on` | `bool`, volatile, `RO` | `false` | The stop lamp is lit. Written by `lamp.stop.setOn()`. |
| `lamp.right.onoff.on` | `bool`, volatile, `RO` | `false` | The right lamp is lit. Written by `lamp.right.setOn()`. |

**Exactly one input is on**, as in [`Cluster:SWITCH_CONTROL`](#clusterswitch_control).
With none on, or with more than one, the lever states no position, and that is a fault.

---

## `Cluster:LOCK_CONTROL`
*An SPST with the position release, and two lamps.*

### TYPES

None.

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `lamp.released.setOn(on: bool)` | Operational | Lights the released lamp or puts it out. |
| `lamp.request.setOn(on: bool)` | Operational | Lights the request lamp or puts it out. |

### EVENTS

None. One input is on or off, and neither is a fault.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `lock_control.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `lever.release.onoff.on` | `bool`, volatile, `RO` | `false` | The lever stands at release. It follows the device. |
| `lamp.released.onoff.on` | `bool`, volatile, `RO` | `false` | The released lamp is lit. Written by `lamp.released.setOn()`. |
| `lamp.request.onoff.on` | `bool`, volatile, `RO` | `false` | The request lamp is lit. Written by `lamp.request.setOn()`. |

---

## `Cluster:MAINTAINER_CALL`
*An SPST with the position call, and one lamp.*

### TYPES

None.

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `lamp.call.setOn(on: bool)` | Operational | Lights the call lamp or puts it out. |

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `maintainer_call.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `lever.call.onoff.on` | `bool`, volatile, `RO` | `false` | The call is asked for. It follows the device. |
| `lamp.call.onoff.on` | `bool`, volatile, `RO` | `false` | The call lamp is lit. Written by `lamp.call.setOn()`. |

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
| `code.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `button.code.onoff.on` | `bool`, volatile, `RO` | `false` | The button is pressed. It follows the device. |

---

## `Cluster:INTERLOCKING`
*What is provisioned for the safety logic of one interlocking as a whole.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `DirectionChange` (`refuse` \| `stop_first`) | What is done with a control that asks a cleared signal for the other direction. `refuse`: the control is not acted on, and the signal stays as it was. `stop_first`: the control is kept, the signal is put to stop, and when the masts are proven at stop and the time has run where it must, the direction is asked as a new demand. |

### COMMANDS

None. Nothing addresses the safety logic.

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `interlocking.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `interlocking.direction_change` | `DirectionChange`, NV config, `VITAL` | `refuse` | What is done with a control that asks a cleared signal for the other direction ([`Object:INTERLOCKING`](#9-objectinterlocking)). |

**`refuse` is the default** because it adds nothing: the control is simply not acted
on, as any other control that is not safe.

---

## `Cluster:TRACK_CIRCUIT`
*Whether one track section is occupied.*

### TYPES

None.

### COMMANDS

None.

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `track_circuit.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `track_circuit.occupied` | `bool`, volatile, `RO` | `true` | A train is on the track section. It follows the report of the detection. `true` until a first report, and `true` while the report is lost: the appliance that makes it cannot be reached. Also `true` while a hand-thrown switch that it covers, and that no route of a signal chooses, is not locked at `NORMAL`. |

**Occupied is the restrictive state.** A track circuit that knows nothing says
occupied, so that nothing moves and nothing clears over track that is not known to be
vacant.

---

## `Cluster:SIGNAL`
*What is asked of the signal masts of one place, who asks, and whether its time runs.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `SignalKind` (`ABSOLUTE` \| `AUTOMATIC_BLOCK`) | The kind of signal. `ABSOLUTE`: a dispatcher asks, with a signal lever, and the routes hold switches. `AUTOMATIC_BLOCK`: nobody asks, each mast has one route with no switches, and its equation is a function of H and D. |
| `SignalDemand` (`LEFT` \| `STOP` \| `RIGHT`) | What is asked. `LEFT`: allow movement to the left. `RIGHT`: allow movement to the right. `STOP`: stop all movement. |

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `left()` | Operational | Asks to allow movement to the left. |
| `right()` | Operational | Asks to allow movement to the right. |
| `stop()` | Operational | Asks to stop all movement. |
| `fleet(on: bool)` | Operational | Turns fleeting on or off. Ignored where `signal.kind` is `AUTOMATIC_BLOCK`. |

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `signal.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `signal.kind` | `SignalKind`, NV config, `VITAL` | `ABSOLUTE` | The kind of signal. |
| `signal.time` | `duration_ms`, NV config, `VITAL` | *(the layout's)* | The length of the time element. |
| `signal.demanded` | `SignalDemand`, volatile, `RO` | `STOP` | What is asked. Written by `left()`, `right()` and `stop()`. |
| `signal.timing` | `bool`, volatile, `RO` | `false` | The time element is running. |
| `signal.fleeting` | `bool`, volatile, `RO` | `false` | A train that takes the signal does not end the demand. Written by `fleet()`, and set to `false` by `stop()` and by a command for the other direction. It is what is indicated. |

**Stop is the restrictive state.** A signal about which nothing has been asked asks for
stop.

---

## `Cluster:SWITCH`
*Points that lie at one of two ends: who may ask for them, how they move, where they are asked to be, and where they are. A switch and a derail compose it.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `Authorization` (`DISPATCHER` \| `DUAL` \| `LOCKED` \| `CREW`) | Who may ask for the points to move. `DISPATCHER`: the dispatcher. `DUAL`: the dispatcher or a crew. `LOCKED`: a crew, after the lock is released. A dispatcher releases it where an office has a lock lever for it; where none has, the safety logic releases it on the crew's request. `CREW`: a crew, and the dispatcher has no part. |
| `Operation` (`POWER` \| `SPRING` \| `AUTOMATIC` \| `VARIABLE` \| `MANUAL`) | How the points move. `POWER`: a motor moves them on demand. `SPRING`: they return to normal by themselves. `AUTOMATIC`: they return on a trigger. `VARIABLE`: they stay where a train leaves them. `MANUAL`: a person throws them by hand, and there is no motor. |
| `SwitchDirection` (`NORMAL` \| `REVERSE` \| `IN_TRANSIT` \| `UNKNOWN`) | Where the points are. `NORMAL` and `REVERSE` are the two ends. `IN_TRANSIT`: they are between the ends, moving. `UNKNOWN`: nothing says where they are. |

| `Hand` (`LH` \| `RH` \| `EQ` \| `LHC` \| `RHC`) | The side to which the diverging track leaves, standing at the point of switch and looking toward the frog. `LH`: left. `RH`: right. `EQ`: both tracks diverge equally. `LHC`, `RHC`: left or right, where the main track is itself on a curve. |

`SwitchDirection` has the values of the Cluster Reference's `TurnoutState`.

**A typed attribute is an enumeration; on the code line the same fact is a set of
assertions.** In the field unit, `switch.reported` has one value of `SwitchDirection`.
A frame does not carry that value. It states each function of the switch, asserted or
not: `NORMAL (REVERSE)`, `(NORMAL) REVERSE`, or `(NORMAL) (REVERSE)` while neither end
is proven. The same holds for `SignalDemand` and for every other type whose values are
words on the code line
([Code Line Interface](codeline/README.CodeLine.md) 3).

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `normal()` | Operational | Asks for the points at `NORMAL`. Ignored where `switch.operation` is `MANUAL`. |
| `reverse()` | Operational | Asks for the points at `REVERSE`. Ignored where `switch.operation` is `MANUAL`. |
| `lock()` | Operational | Locks the switch against a crew. Ignored unless `switch.authorization` is `LOCKED` or `DUAL`. |
| `unlock()` | Operational | Gives the switch to a crew. Ignored unless `switch.authorization` is `LOCKED` or `DUAL`. |

A command names what it asks for. It has no `set` prefix, because every command sets
something.

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `switch.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `switch.authorization` | `Authorization`, NV config, `VITAL` | `CREW` | Who may ask for the points to move. `DISPATCHER` or `DUAL` is refused while `switch.operation` is `MANUAL`. |
| `switch.operation` | `Operation`, NV config, `VITAL` | `MANUAL` | How the points move. |
| `switch.location` | `Location`, NV config, `RW` | *(none)* | Where the switch is. |
| `switch.hand` | `Hand`, NV config, `RW` | *(none)* | The hand of the switch. A drawing needs it ([Data Model](DataModel.md) 3.4). |
| `switch.speed.normal` | `uint16` *(mph)*, NV config, `VITAL` | *(none)* | The speed limit of the path from `common` to `normal`. With none, the switch sets no limit of its own. |
| `switch.speed.reverse` | `uint16` *(mph)*, NV config, `VITAL` | *(none)* | The speed limit of the path from `common` to `reverse`. |
| `switch.demanded` | `SwitchDirection`, volatile, `RO` | `UNKNOWN` | Where the points are asked to be: `NORMAL`, `REVERSE`, or `UNKNOWN` until a first demand. Written by `normal()` and `reverse()`. Where `switch.operation` is `MANUAL`, it is set from `switch.reported` when the points are reported at an end. |
| `switch.reported` | `SwitchDirection`, volatile, `RO` | `UNKNOWN` | Where the points are reported to be. It follows the report and never the demand. `UNKNOWN` where nothing reports the points, or the report cannot be trusted. |
| `switch.locked` | `bool`, volatile, `RO` | `true` | The switch lock holds the crew's hand lever. It has meaning where `switch.authorization` is `LOCKED` or `DUAL`. Written by `lock()` and `unlock()`. |

**The switch lock is not the safety logic.** On the prototype a switch lock is a
mechanical lock that keeps a crew from using the hand lever. The logic that refuses an
unsafe change to the points is the safety logic's, above the switch ([Codeline](Codeline.md) 7).

**Authorization and operation are two facts.** A `LOCKED` or a `CREW` switch can have a
motor. It is then crew operated, and the crew asks with a lever. With `MANUAL` it is
hand thrown. The prototype calls a `DISPATCHER` switch a powered switch ([Background](Background.md) 5.3).

**The defaults describe a switch about which nothing has been said.** A crew throws it
by hand and the dispatcher has no part. It grants nothing.
