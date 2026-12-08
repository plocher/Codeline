[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ [Data Model](DataModel.md) **▸ Objects**
---

# The Functional Data Model: Objects

This document is the catalog of the objects in the Functional Data Model. It is
written against [the design](DataModel.md), which defines the terms used here and
gives the principles and tests that each entry follows. Section numbers such as 4.8
and T1 refer to the design.

One object is written: the switch. The others follow its form.

## 1. The form of an entry

The catalog describes an object as the
[Smart Appliance Catalog](appliances/README.Appliances.md) describes an appliance, and
a cluster as the [Cluster Reference](clusters/README.Clusters.md) describes one. It
uses that reference's interaction model, its canonical types, and its persistence and
access classes.

An entry says what the object is and what it does. It does not say what the object is
connected to, or how an office, a code line or the design tool uses it. Those are in
the design (4.3, 4.4, 4.7, 4.8).

An object has these parts:

| Part | Contents |
| :--- | :--- |
| ROLE | What the object is, in the prototype's terms. |
| COMPOSED CLUSTERS | The clusters the object has, required or optional. |
| BEHAVIOR | The contract, as scenarios. A scenario uses only the commands and the attributes of the object's clusters. |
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

`switch`: a railroad track switch (`829`, `827`) or a derail (`827D`). It guides a
train from one track to another. Its parts are:

| Part | What it is |
| :--- | :--- |
| Points | Movable rails that pivot to meet a stock rail and steer the wheel flanges onto one path or the other. |
| Stock rails | The two fixed running rails. They anchor the switch and support the closed point against the wheels. |
| Frog | The casting where the inner rails of the two paths cross, so that wheel flanges can pass through. |
| Switch machine, or switch stand | A motor, or a hand lever, that throws the points between normal and reverse. |
| Point lock | A device that holds the closed point against its stock rail under traffic. |

A switch has three ends and two paths:

| End | Path | Open when the points are at |
| :--- | :--- | :--- |
| `common` | | |
| `normal` | `common` to `normal` | `NORMAL` |
| `reverse` | `common` to `reverse` | `REVERSE` |

A switch is a switch when it is the only thing on the diagram. What is joined to each
end is stated above the switch, in the linear structure (4.4).

### COMPOSED CLUSTERS

- [`Cluster:SWITCH`](#clusterswitch) *(required)*

### BEHAVIOR

A switch is **proven** at an end when `switch.reported` equals `switch.demanded` and
is `NORMAL` or `REVERSE`. The word is shorthand for that comparison. It is not an
attribute.

```gherkin
Feature: A switch

  Scenario: A new switch grants nothing
    Given a new switch
    Then switch.authorization is CREW
    And switch.operation is MANUAL
    And switch.demanded is UNKNOWN
    And switch.reported is UNKNOWN
    And switch.locked is false

  Scenario: A demand is followed to proof
    Given a switch with switch.operation POWER
    And switch.demanded is NORMAL
    And switch.reported is NORMAL
    When setDemand(REVERSE)
    Then switch.demanded is REVERSE
    And switch.reported is NORMAL
    When the points are reported IN_TRANSIT
    Then switch.reported is IN_TRANSIT
    When the points are reported REVERSE
    Then switch.reported is REVERSE
    And switch.demanded is REVERSE

  Scenario: The report is believed, whatever was demanded
    Given a switch with switch.operation POWER
    And switch.demanded is NORMAL
    When the points are reported REVERSE
    Then switch.reported is REVERSE
    And switch.demanded is NORMAL

  Scenario: Points that cannot be trusted are reported UNKNOWN
    Given a switch with switch.reported NORMAL
    When the report of the points is lost
    Then switch.reported is UNKNOWN

  Scenario: Only an end can be demanded
    Given a switch with switch.operation POWER
    And switch.demanded is NORMAL
    When setDemand(IN_TRANSIT)
    Then switch.demanded is NORMAL

  Scenario: A hand-thrown switch takes no demand
    Given a switch with switch.operation MANUAL
    When setDemand(REVERSE)
    Then switch.demanded is UNKNOWN

  Scenario: A hand-thrown switch is read
    Given a switch with switch.operation MANUAL
    When the points are reported REVERSE
    Then switch.reported is REVERSE

  Scenario: A demand made on a locked switch stands
    Given a switch with switch.operation POWER
    And switch.demanded is NORMAL
    When setLocked(true)
    And setDemand(REVERSE)
    Then switch.locked is true
    And switch.demanded is REVERSE

  Scenario: A demand made on an occupied switch stands
    Given a switch with switch.operation POWER
    And switch.demanded is NORMAL
    When the switch is reported occupied
    And setDemand(REVERSE)
    Then switch.occupied is true
    And switch.demanded is REVERSE

  Scenario: A dispatcher cannot work points that have no motor
    Given a switch with switch.operation MANUAL
    When switch.authorization is written DISPATCHER
    Then switch.authorization is CREW
```

The scenarios are the contract. They become behave features in the gate when the
object is built.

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
`setDemand(REVERSE)` reaches the switch, and `switch.demanded` becomes `REVERSE`. The
points move and are reported: `switch.reported` becomes `IN_TRANSIT` and then
`REVERSE`. The switch is then proven at reverse.

---

## `Cluster:SWITCH`
*A switch as the railroad states it: who may ask for its points, how they move, where they are asked to be, where they are, and whether a train is on them.*

### TYPES

| Logical Type | Semantics |
| :--- | :--- |
| `Authorization` (`DISPATCHER` \| `DUAL` \| `LOCKED` \| `CREW`) | Who may ask for the points to move. `DISPATCHER`: the dispatcher. `DUAL`: the dispatcher or a crew. `LOCKED`: a crew, after the dispatcher releases the lock. `CREW`: a crew, and the dispatcher has no part. |
| `Operation` (`POWER` \| `SPRING` \| `AUTOMATIC` \| `VARIABLE` \| `MANUAL`) | How the points move. `POWER`: a motor moves them on demand. `SPRING`: they return to normal by themselves. `AUTOMATIC`: they return on a trigger. `VARIABLE`: they stay where a train leaves them. `MANUAL`: a person throws them by hand, and there is no motor. |
| `Direction` (`NORMAL` \| `REVERSE` \| `IN_TRANSIT` \| `UNKNOWN`) | Where the points are. `NORMAL` and `REVERSE` are the two ends. `IN_TRANSIT`: they are between the ends, moving. `UNKNOWN`: nothing says where they are. |

`Direction` has the values of the Cluster Reference's `TurnoutState`.

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `setDemand(direction: Direction)` | Operational | Asks for the points at `NORMAL` or `REVERSE`. Any other value is ignored. Ignored where `switch.operation` is `MANUAL`. |
| `setLocked(locked: bool)` | Operational | Locks or releases the points. Whatever locks a switch calls it: a route, or a lock that a crew has not been given. |

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `switch.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). |
| `switch.authorization` | `Authorization`, NV config, `VITAL` | `CREW` | Who may ask for the points to move. `DISPATCHER` or `DUAL` is refused while `switch.operation` is `MANUAL`. |
| `switch.operation` | `Operation`, NV config, `VITAL` | `MANUAL` | How the points move. |
| `switch.location` | `Location`, NV config, `RW` | *(none)* | Where the switch is. |
| `switch.demanded` | `Direction`, volatile, `RO` | `UNKNOWN` | Where the points are asked to be: `NORMAL`, `REVERSE`, or `UNKNOWN` until a first demand. Written by `setDemand`. |
| `switch.reported` | `Direction`, volatile, `RO` | `UNKNOWN` | Where the points are reported to be. It follows the report and never the demand. `UNKNOWN` where nothing reports the points, or the report cannot be trusted. |
| `switch.occupied` | `bool`, volatile, `RO` | `false` | A train is on the switch. It follows the report of the detection. `true` where the detection cannot be trusted. |
| `switch.locked` | `bool`, volatile, `RO` | `false` | The points must not move now. Written by `setLocked`. |

**Authorization and operation are two facts.** A `LOCKED` or a `CREW` switch can have a
motor. It is then crew operated, and the crew asks with a lever. With `MANUAL` it is
hand thrown. The design (2.3) calls a `DISPATCHER` switch a powered switch, as the
prototype does.

**The defaults describe a switch about which nothing has been said.** A crew throws it
by hand and the dispatcher has no part. It grants nothing.
