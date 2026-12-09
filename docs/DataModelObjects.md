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
- [4. `Object:PANEL_SWITCH`](#4-objectpanel_switch)
  - [ROLE](#role-2)
  - [COMPOSED CLUSTERS](#composed-clusters-2)
  - [BEHAVIOR](#behavior-2)
  - [EXAMPLE: Lever 1 at the office that works Alder](#example-lever-1-at-the-office-that-works-alder)
- [5. `Object:PANEL_SIGNAL`](#5-objectpanel_signal)
- [6. `Object:MCALL`](#6-objectmcall)
- [7. `Object:CODE`](#7-objectcode)
- [8. `Object:PANEL_LAMP`](#8-objectpanel_lamp)
- [`Cluster:SWITCH`](#clusterswitch)
  - [TYPES](#types)
  - [COMMANDS](#commands)
  - [EVENTS](#events)
  - [ATTRIBUTES](#attributes)

</details>

This document is the catalog of the objects in the [Functional Data Model](DataModel.md).
Section numbers and test numbers such as 4.2 and T1 refer to that document.

Seven objects are written: the switch, the derail, and five panel appliances (the
panel switch, the panel signal, the maintainer call, the CODE button and the panel
lamp). The others
follow their form.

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

**A panel appliance is one, two or three inputs and outputs, each an instance of
[`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff).** All panel appliances
name their instances in one way:

| Instance | Direction | `onoff.on` | `setOn()` |
| :--- | :--- | :--- | :--- |
| `in.<word>` | Input: a throw of the device behind a lever, or a pushbutton. | Follows the device. `RO`. | None. |
| `out.<word>` | Output: a lamp. | Written by `setOn()`. | Sets the lamp. |

The word is the railroad's word for what the instance states: `normal`, `left`,
`call`. An input and an output with the same word belong together. An attribute of an
instance has the name of the instance before it: `in.normal.onoff.on`.

A panel appliance decides nothing. A logic reads its inputs and sets its outputs, and
a lamp is on or off. A lamp that blinks is switched on and off by that logic.

The levers and lamps on a fascia, which a field unit's logic reads and sets, follow
the same pattern: the same devices and the same instances of ON/OFF. They differ
mostly in their names. A momentary pushbutton on a fascia is not a CODE button. None
of them is written yet.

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

## 4. `Object:PANEL_SWITCH`
*The appliance behind a switch lever on a panel: a rotary SPDT device and two lamps.*

### ROLE

`panel_switch`: the appliance behind a switch lever on a panel. A person turns the
lever to ask for the points of one switch, and the lamps show where the points are.
The appliance is backed by three devices:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| Rotary SPDT, behind the lever | `in.normal` | Input | The throw that is closed while the lever stands at normal. |
| | `in.reverse` | Input | The throw that is closed while the lever stands at reverse. |
| Lamp | `out.normal` | Output | Lit to show the points at normal. |
| Lamp | `out.reverse` | Output | Lit to show the points at reverse. |

The panel switch does not know the switch. It decides nothing, and its lamps do not
follow its lever. A logic reads the throws and sets the lamps.

### COMPOSED CLUSTERS

- [`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff) *(required, four
  instances: `in.normal`, `in.reverse`, `out.normal`, `out.reverse`)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

The instances are named and used as section 1 states.

### BEHAVIOR

The two throws together state where the lever stands. Neither instance knows the
other, so the panel switch states it:

| Lever | `in.normal` | `in.reverse` |
| :--- | :--- | :--- |
| At normal | on | off |
| At reverse | off | on |
| No position, a fault: the lever has stopped between the two | off | off |
| No position, a fault: the device or a wire | on | on |

The panel switch raises a fault for the maintainer when its inputs have stated no
position for longer than a lever takes to snap over. A lever that passes between its
positions raises nothing. The fault is a `FaultEvent` of
[`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance), and it stands
until the maintainer clears it, as that cluster states. Its type and the time are not
named yet.

The two lamps are independent. What they show is the concern of the logic that sets
them.

```gherkin
Feature: A panel switch

  Background:
    Given a panel switch created with:
      | attribute | value |

  Scenario: Nothing is lit before a logic says so
    Then out.normal.onoff.on is false
    And out.reverse.onoff.on is false

  Scenario: The throws state where the lever stands
    When the lever is moved to normal
    Then in.normal.onoff.on is true
    And in.reverse.onoff.on is false
    When the lever is moved to reverse
    Then in.normal.onoff.on is false
    And in.reverse.onoff.on is true

  Scenario: A lever that has stopped between its positions closes neither throw
    When the lever is held between normal and reverse
    Then in.normal.onoff.on is false
    And in.reverse.onoff.on is false

  Scenario: A lever that passes between its positions raises nothing
    When the lever is moved to reverse
    Then no fault is raised

  Scenario: A lever that states no position is a fault for the maintainer
    When the lever is held between normal and reverse
    And the time of a snap-over has passed
    Then a fault is raised

  Scenario: A lamp is lit by a command and by nothing else
    When the lever is moved to reverse
    Then out.reverse.onoff.on is false
    When out.reverse.setOn(true)
    Then out.reverse.onoff.on is true
    And out.normal.onoff.on is false

  Scenario: Both lamps can be dark
    Given out.normal.setOn(true)
    When out.normal.setOn(false)
    Then out.normal.onoff.on is false
    And out.reverse.onoff.on is false
```

The features enter the gate when the object is built.

### EXAMPLE: Lever 1 at the office that works Alder

Lever 1 works switch 1 at Alder North. The office's logic binds its four instances to
the code line. Each instance is one function of the station:

| Instance | Function | Spelled |
| :--- | :--- | :--- |
| `in.normal` | Control: switch `1`, `NORMAL` | `1NWS` |
| `in.reverse` | Control: switch `1`, `REVERSE` | `1RWS` |
| `out.normal` | Indication: switch `1`, `NORMAL` | `1NWK` |
| `out.reverse` | Indication: switch `1`, `REVERSE` | `1RWK` |

**When CODE is pressed**, the office's logic reads `in.normal` and `in.reverse`
and states the two controls. A lever at reverse gives `(1NWS) 1RWS`.

**When an indication frame is received**, the office's logic sets the two lamps from
`1NWK` and `1RWK` and from where the lever stands:

`N` is an instance that is on, or a lit lamp. `(N)` is one that is off, or a dark
lamp. `*N*` is a blinking lamp.

| Indication | Lever: `in.normal`, `in.reverse` | Lamps: `out.normal`, `out.reverse` |
| :--- | :--- | :--- |
| `1NWK (1RWK)` | `N (R)` | `N (R)` |
| `1NWK (1RWK)` | `(N) R` | `*N* (R)` |
| `(1NWK) 1RWK` | `(N) R` | `(N) R` |
| `(1NWK) 1RWK` | `N (R)` | `(N) *R*` |
| `(1NWK) (1RWK)` | `N (R)` or `(N) R` | `(N) (R)` |
| Any | `(N) (R)` or `N R` | As the indication says, steady. The panel switch raises a fault. |

The lamp of the end that is indicated is lit. It blinks while the lever stands at the
other end: the lever asks for one end and the points are at the other. Both lamps are
dark while no end is indicated.

A lever with neither input on, or with both on, states no position. It is a fault
of the office machine, and no intent can be read from it. The lever of a CTC machine
snaps over and is held by a detent, so that it does not stop between its positions.
The panel switch raises a fault for the maintainer (BEHAVIOR). The lamps go on
showing where the points are, because a display of the fault on them would hide that.

The dispatcher moves the switch from normal to reverse:

| Step | Lever | Lamps |
| :--- | :--- | :--- |
| The switch is at normal. | `N (R)` | `N (R)` |
| The dispatcher moves the lever. | `(N) R` | `*N* (R)` |
| The dispatcher presses CODE. | `(N) R` | `*N* (R)` |
| The points start to move. | `(N) R` | `(N) (R)` |
| The points move. | `(N) R` | `(N) (R)` |
| The points finish the move. | `(N) R` | `(N) R` |

## 5. `Object:PANEL_SIGNAL`
*The appliance behind a signal lever on a panel: a rotary SP3T device and three lamps.*

### ROLE

`panel_signal`: the appliance behind a signal lever on a panel. A person turns the
lever to ask for a signal in one direction or for stop. The appliance is backed by
four devices:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| Rotary SP3T, behind the lever | `in.left` | Input | The throw that is closed while the lever stands at left. |
| | `in.stop` | Input | The throw that is closed while the lever stands at stop. |
| | `in.right` | Input | The throw that is closed while the lever stands at right. |
| Lamp | `out.left` | Output | The left lamp. |
| Lamp | `out.stop` | Output | The stop lamp. |
| Lamp | `out.right` | Output | The right lamp. |

### COMPOSED CLUSTERS

- [`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff) *(required, six
  instances, as above)*
- [`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance) *(required)*

### BEHAVIOR

The features of [`Object:PANEL_SWITCH`](#4-objectpanel_switch) hold, with three throws
and three lamps. The lever states a position with exactly one input on. With none on,
or with more than one on, it states no position, and the panel signal raises a fault
for the maintainer as the panel switch does.

### EXAMPLE

A signal lever at the office that works Alder. The words are those of the functions,
without the name of the signal.

| Instance | Function |
| :--- | :--- |
| `in.left` | Control `WGS`: the signal for a westward train. |
| `in.right` | Control `EGS`: the signal for an eastward train. |
| `in.stop` | Control `HS`: stop. |
| `out.left` | Indication `WGK`. |
| `out.right` | Indication `EGK`. |
| `out.stop` | No indication of its own. The office's logic lights it while neither `WGK` nor `EGK` is asserted. |

While time is running (`TEK`), the office's logic blinks a lamp of the lever. The
panel signal does not know of it: its lamps are switched on and off.

## 6. `Object:MCALL`
*The maintainer call appliance: an SPST device and one lamp.*

### ROLE

`mcall`: the maintainer call on a panel. A person closes it to call the maintainer to
a station, and the lamp shows that the call stands there. The appliance is backed by
two devices:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| SPST | `in.call` | Input | Closed while the call is asked for. |
| Lamp | `out.call` | Output | Lit to show the call. |

### COMPOSED CLUSTERS

- [`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff) *(required, two
  instances, as above)*

### BEHAVIOR

```gherkin
Feature: A maintainer call

  Background:
    Given a maintainer call created with:
      | attribute | value |

  Scenario: The device states whether the call is asked for
    When the device is closed
    Then in.call.onoff.on is true
    When the device is opened
    Then in.call.onoff.on is false

  Scenario: The lamp is lit by a command and by nothing else
    When the device is closed
    Then out.call.onoff.on is false
    When out.call.setOn(true)
    Then out.call.onoff.on is true
```

The features enter the gate when the object is built.

### EXAMPLE

At the office that works Alder, `in.call` is the control `1MCS` and `out.call` is
the indication `1MCK`, read and set as the panel switch's are.

## 7. `Object:CODE`
*The CODE button: an SPST momentary pushbutton, with no lamp.*

### ROLE

`code`: the CODE button of a station's column on a panel. A person presses it to send
what the levers of that station say. The appliance is backed by one device:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| SPST momentary pushbutton | `in.code` | Input | Closed while the button is pressed. |

### COMPOSED CLUSTERS

- [`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff) *(required, one
  instance, as above)*

### BEHAVIOR

```gherkin
Feature: A CODE button

  Background:
    Given a CODE button created with:
      | attribute | value |

  Scenario: It is on while it is pressed
    When the button is pressed
    Then in.code.onoff.on is true
    When the button is let go
    Then in.code.onoff.on is false
```

The features enter the gate when the object is built.

### EXAMPLE

The CODE button has no function on the code line. A press is the trigger: the
office's logic then reads every lever appliance of the station and sends one control
frame ([`Object:PANEL_SWITCH`](#4-objectpanel_switch), example).

## 8. `Object:PANEL_LAMP`
*One lamp on a panel.*

### ROLE

`panel_lamp`: a lamp on a panel that belongs to no lever. The appliance is backed by
one device:

| Device | Instance | Direction | What it is |
| :--- | :--- | :--- | :--- |
| Lamp | `out.lamp` | Output | Lit to show what its logic says. |

### COMPOSED CLUSTERS

- [`Cluster:ON/OFF`](clusters/README.Clusters.md#clusteronoff) *(required, one
  instance, as above)*

### BEHAVIOR

```gherkin
Feature: A panel lamp

  Background:
    Given a panel lamp created with:
      | attribute | value |

  Scenario: It is dark before a logic says so
    Then out.lamp.onoff.on is false

  Scenario: It is lit and put out by a command
    When out.lamp.setOn(true)
    Then out.lamp.onoff.on is true
    When out.lamp.setOn(false)
    Then out.lamp.onoff.on is false
```

The features enter the gate when the object is built.

### EXAMPLE

A lamp on the track diagram of the office that works Alder shows that a track is
occupied. The office's logic sets it from the indication of that track's occupancy.
Another lamp shows activity on the code line. No indication states that: the office's
logic lights the lamp by itself.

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
