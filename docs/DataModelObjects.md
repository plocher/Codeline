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
- [4. `Object:CONTROL`](#4-objectcontrol)
  - [ROLE](#role-2)
  - [COMPOSED CLUSTERS](#composed-clusters-2)
  - [BEHAVIOR](#behavior-2)
  - [EXAMPLE: The column for Alder on the office's panel](#example-the-column-for-alder-on-the-offices-panel)
- [`Cluster:CONTROL`](#clustercontrol)
- [`Cluster:SWITCH`](#clusterswitch)
  - [TYPES](#types)
  - [COMMANDS](#commands)
  - [EVENTS](#events)
  - [ATTRIBUTES](#attributes)

</details>

This document is the catalog of the objects in the [Functional Data Model](DataModel.md).
Section numbers and test numbers such as 4.2 and T1 refer to that document.

Three objects are written: the switch, the derail and the control. The others follow
their form.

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

A switch is **proven** at an end when `switch.reported` equals `switch.demanded` and
is `NORMAL` or `REVERSE`.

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
    And switch.occupied is false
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

  Scenario: It is read
    When the points are reported REVERSE
    Then switch.reported is REVERSE

  Scenario: A dispatcher cannot work points that have no motor
    When switch.authorization is written DISPATCHER
    Then switch.authorization is CREW
```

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

## 4. `Object:CONTROL`
*A control that a person works, and the lamps that belong to it.*

### ROLE

`control`: one lever, plate or pushbutton on a panel or a fascia, with its lamps. It is
an appliance. A designer provisions it with three things:

| Provisioned | Meaning |
| :--- | :--- |
| Positions | The words of its inputs. Each is one input, `in.<word>`. |
| Mechanism | `MAINTAINED`: the control stays where a person puts it. `MOMENTARY`: it returns when the person lets go. |
| Lamps | The words of its outputs. Each is one lamp, `out.<word>`. |

Every control on an office's panel and on a fascia is this one appliance:

| Use | Positions | Mechanism | Lamps |
| :--- | :--- | :--- | :--- |
| Switch lever, or switch plate | `normal`, `reverse` | `MAINTAINED` | `normal`, `reverse` |
| Signal lever | `left`, `stop`, `right` | `MAINTAINED` | `left`, `stop`, `right` |
| Lock lever, or lock plate | `release` | `MAINTAINED` | `released` |
| Maintainer call | `call` | `MAINTAINED` | `call` |
| CODE button | `code` | `MOMENTARY` | None |
| Two pushbuttons for a switch | `normal`, `reverse` | `MOMENTARY` | `normal`, `reverse` |
| A lamp alone | None | | `lamp` |

Panel or fascia is not a kind of control. It is where the control stands, and it
decides which logic reads it: the office's, or the field unit's. A crew can have a
switch plate and a lock plate on the fascia that are the same as the office's, or
pushbuttons. Switch, signal or lock is not a kind of control either. It is the words
of the control and what it works. Both are stated by relationships
([Data Model](DataModel.md) 3.5).

A control does not know what it works. It decides nothing, and its lamps do not follow
its inputs. A logic reads the inputs and sets the lamps. A lamp is on or off, and a
lamp that blinks is switched on and off by that logic.

### COMPOSED CLUSTERS

- [`Cluster:CONTROL`](#clustercontrol) *(required)*
- [`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff) *(one instance for
  each position and one for each lamp)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

An instance of ON/OFF is named for its direction and its word. An attribute of an
instance has the name of the instance before it: `in.normal.onoff.on`.

| Instance | Direction | `onoff.on` | `setOn()` |
| :--- | :--- | :--- | :--- |
| `in.<word>` | Input | Follows the device. `RO`. | None. |
| `out.<word>` | Output | Written by `setOn()`. | Sets the lamp. |

An input and an output with the same word belong together.

### BEHAVIOR

The inputs together state where the control stands. No instance knows another, so the
control states it:

| Mechanism | Positions | The inputs state |
| :--- | :--- | :--- |
| `MAINTAINED` | Two or more | A position, with exactly one input on. With none on, or with more than one, they state no position. |
| `MAINTAINED` | One | On or off. |
| `MOMENTARY` | Any | Each input is on while it is pressed. None on is the control at rest. |

**A maintained control that states no position is at fault.** The lever of a CTC
machine snaps over and is held by a detent, so that it does not stop between its
positions. No intent can be read from a lever that has stopped there, or from one with
two inputs on. The control raises a fault for the maintainer when its inputs have
stated no position for longer than a lever takes to snap over. A lever that passes
between its positions raises nothing. The fault is a `FaultEvent` of
`Cluster:MAINTENANCE`, and it stands until the maintainer clears it, as that cluster
states. Its type and the time are not named yet.

**A press can be more than on and off.** A short press, a long press and a double tap
are things that happen once. They would be events of an input, made by the control
from the same ON/OFF. None is defined: no use needs one yet.

```gherkin
Feature: A maintained control with two positions

  Background:
    Given a control created with:
      | attribute         | value           |
      | control.positions | normal, reverse |
      | control.mechanism | MAINTAINED      |
      | control.lamps     | normal, reverse |

  Scenario: Nothing is lit before a logic says so
    Then out.normal.onoff.on is false
    And out.reverse.onoff.on is false

  Scenario: The inputs state where the lever stands
    When the lever is moved to normal
    Then in.normal.onoff.on is true
    And in.reverse.onoff.on is false
    When the lever is moved to reverse
    Then in.normal.onoff.on is false
    And in.reverse.onoff.on is true

  Scenario: A lever that passes between its positions raises nothing
    When the lever is moved to reverse
    Then no fault is raised

  Scenario: A lever that states no position is a fault for the maintainer
    When the lever is held between normal and reverse
    And the time of a snap-over has passed
    Then in.normal.onoff.on is false
    And in.reverse.onoff.on is false
    And a fault is raised

  Scenario: A lamp is lit by a command and by nothing else
    When the lever is moved to reverse
    Then out.reverse.onoff.on is false
    When out.reverse.setOn(true)
    Then out.reverse.onoff.on is true
    And out.normal.onoff.on is false


Feature: A momentary control

  Background:
    Given a control created with:
      | attribute         | value     |
      | control.positions | code      |
      | control.mechanism | MOMENTARY |

  Scenario: It is on while it is pressed
    When code is pressed
    Then in.code.onoff.on is true
    When code is let go
    Then in.code.onoff.on is false

  Scenario: At rest it is not at fault
    When the time of a snap-over has passed
    Then in.code.onoff.on is false
    And no fault is raised


Feature: A lamp alone

  Background:
    Given a control created with:
      | attribute     | value |
      | control.lamps | lamp  |

  Scenario: It is lit and put out by a command
    When out.lamp.setOn(true)
    Then out.lamp.onoff.on is true
    When out.lamp.setOn(false)
    Then out.lamp.onoff.on is false
```

The features enter the gate when the object is built.

### EXAMPLE: The column for Alder on the office's panel

The office that works Alder has, for switch 1 at Alder North, a switch lever, and for
the station a maintainer call and a CODE button. The office's logic binds each
instance to one function of the station on the code line:

| Control | Instance | Function | Spelled |
| :--- | :--- | :--- | :--- |
| Switch lever 1 | `in.normal` | Control: switch `1`, `NORMAL` | `1NWS` |
| | `in.reverse` | Control: switch `1`, `REVERSE` | `1RWS` |
| | `out.normal` | Indication: switch `1`, `NORMAL` | `1NWK` |
| | `out.reverse` | Indication: switch `1`, `REVERSE` | `1RWK` |
| Maintainer call | `in.call` | Control: maintainer call | `1MCS` |
| | `out.call` | Indication: maintainer call | `1MCK` |
| CODE button | `in.code` | None. A press is the trigger. | |

**When CODE is pressed**, the office's logic reads every control of the station and
states its controls in one frame. A switch lever at reverse gives `(1NWS) 1RWS`.

**When an indication frame is received**, the office's logic sets the lamps. For the
switch lever it uses the indication and where the lever stands. `N` is an input that is
on, or a lit lamp. `(N)` is one that is off, or a dark lamp. `*N*` is a blinking lamp.

| Indication | Lever: `in.normal`, `in.reverse` | Lamps: `out.normal`, `out.reverse` |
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

The dispatcher moves the switch from normal to reverse:

| Step | Lever | Lamps |
| :--- | :--- | :--- |
| The switch is at normal. | `N (R)` | `N (R)` |
| The dispatcher moves the lever. | `(N) R` | `*N* (R)` |
| The dispatcher presses CODE. | `(N) R` | `*N* (R)` |
| The points start to move. | `(N) R` | `(N) (R)` |
| The points move. | `(N) R` | `(N) (R)` |
| The points finish the move. | `(N) R` | `(N) R` |

**A signal lever** is bound in the same way. The words are those of the functions,
without the name of the signal:

| Instance | Function |
| :--- | :--- |
| `in.left` | Control `WGS`: the signal for a westward train. |
| `in.right` | Control `EGS`: the signal for an eastward train. |
| `in.stop` | Control `HS`: stop. |
| `out.left` | Indication `WGK`. |
| `out.right` | Indication `EGK`. |
| `out.stop` | No indication of its own. The office's logic lights it while neither `WGK` nor `EGK` is asserted. |

While time is running (`TEK`), the office's logic blinks a lamp of the signal lever.

**A lamp alone** on the track diagram shows that a track is occupied. The office's
logic sets it from the indication of that track's occupancy. Another shows activity on
the code line. No indication states that: the office's logic lights the lamp by itself.

---

## `Cluster:CONTROL`
*What a control is made of: its positions, its mechanism and its lamps.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `Mechanism` (`MAINTAINED` \| `MOMENTARY`) | How the control holds a position. `MAINTAINED`: it stays where a person puts it. `MOMENTARY`: it returns when the person lets go. |

### COMMANDS

None.

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `control.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `control.positions` | list of `string`, NV config, `VITAL` | *(empty)* | The words of the inputs. The control has one ON/OFF input, `in.<word>`, for each. |
| `control.mechanism` | `Mechanism`, NV config, `VITAL` | `MAINTAINED` | How the control holds a position. |
| `control.lamps` | list of `string`, NV config, `VITAL` | *(empty)* | The words of the outputs. The control has one ON/OFF output, `out.<word>`, for each. |

**The state of a control is in its instances of ON/OFF.** This cluster has no state of
its own.

---

## `Cluster:SWITCH`
*Points that lie at one of two ends: who may ask for them, how they move, where they are asked to be, where they are, and whether a train is on them. A switch and a derail compose it.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `Authorization` (`DISPATCHER` \| `DUAL` \| `LOCKED` \| `CREW`) | Who may ask for the points to move. `DISPATCHER`: the dispatcher. `DUAL`: the dispatcher or a crew. `LOCKED`: a crew, after the dispatcher releases the lock. `CREW`: a crew, and the dispatcher has no part. |
| `Operation` (`POWER` \| `SPRING` \| `AUTOMATIC` \| `VARIABLE` \| `MANUAL`) | How the points move. `POWER`: a motor moves them on demand. `SPRING`: they return to normal by themselves. `AUTOMATIC`: they return on a trigger. `VARIABLE`: they stay where a train leaves them. `MANUAL`: a person throws them by hand, and there is no motor. |
| `Direction` (`NORMAL` \| `REVERSE` \| `IN_TRANSIT` \| `UNKNOWN`) | Where the points are. `NORMAL` and `REVERSE` are the two ends. `IN_TRANSIT`: they are between the ends, moving. `UNKNOWN`: nothing says where they are. |

| `Hand` (`LH` \| `RH` \| `EQ` \| `LHC` \| `RHC`) | The side to which the diverging track leaves, standing at the point of switch and looking toward the frog. `LH`: left. `RH`: right. `EQ`: both tracks diverge equally. `LHC`, `RHC`: left or right, where the main track is itself on a curve. |

`Direction` has the values of the Cluster Reference's `TurnoutState`.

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
| `switch.demanded` | `Direction`, volatile, `RO` | `UNKNOWN` | Where the points are asked to be: `NORMAL`, `REVERSE`, or `UNKNOWN` until a first demand. Written by `normal()` and `reverse()`. |
| `switch.reported` | `Direction`, volatile, `RO` | `UNKNOWN` | Where the points are reported to be. It follows the report and never the demand. `UNKNOWN` where nothing reports the points, or the report cannot be trusted. |
| `switch.occupied` | `bool`, volatile, `RO` | `false` | A train is on the switch. It follows the report of the detection. `true` where the detection cannot be trusted. |
| `switch.locked` | `bool`, volatile, `RO` | `true` | The switch lock holds the crew's hand lever. It has meaning where `switch.authorization` is `LOCKED` or `DUAL`. Written by `lock()` and `unlock()`. |

**The switch lock is not the safety logic.** On the prototype a switch lock is a
mechanical lock that keeps a crew from using the hand lever. The logic that refuses an
unsafe change to the points is the safety logic's, above the switch ([Codeline](Codeline.md) 7).

**Authorization and operation are two facts.** A `LOCKED` or a `CREW` switch can have a
motor. It is then crew operated, and the crew asks with a lever. With `MANUAL` it is
hand thrown. The prototype calls a `DISPATCHER` switch a powered switch ([Background](Background.md) 5.3).

**The defaults describe a switch about which nothing has been said.** A crew throws it
by hand and the dispatcher has no part. It grants nothing.
