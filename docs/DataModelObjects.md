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

An object has these parts:

| Part | Contents |
| :--- | :--- |
| ROLE | What the object is, in the prototype's terms. |
| COMPOSED CLUSTERS | The clusters the object has, required or optional. |
| RELATIONSHIPS | The objects it is tied to, how many of each, and what each tie is for (4.3). |
| BEHAVIOR & INVARIANTS | The contract: what is true after each command, what the object requires, and what it does when a requirement is not met. |
| COUNTERPARTS | The levers, lamps, controls, indications and Smart Appliance that the rules of 4.8 require. |
| FINDINGS | The conflicts and gaps that validation reports (4.7). |
| EXAMPLE | The object on the Alder siding. |

A cluster has four tables, as in the Cluster Reference: COMMANDS, STATE, EVENTS and
ATTRIBUTES. A table that would be empty is left out.

The catalog adds these canonical types:

| Logical Type | Semantics |
| :--- | :--- |
| `Authorization` (`DISPATCHER` \| `DUAL` \| `LOCKED` \| `CREW`) | Who may ask for the points of a switch to move. |
| `Operation` (`POWER` \| `SPRING` \| `AUTOMATIC` \| `VARIABLE` \| `MANUAL`) | How the points of a switch move. |
| `Correspondence` (`NORMAL` \| `REVERSE` \| `NONE`) | Where a switch is proven to be. `NONE`: it is proven at neither position. |
| `LinePosition` (`line`, `location`, `milepost?`) | A place on a line: the line, the location at or after which the place lies, and a milepost where one is known (4.4). |
| `Regime` (`TTTO` \| `CTC` \| `DTC` \| `TWC` \| `CURRENT_OF_TRAFFIC` \| `YARD`) | The regimes of 2.2. |

## 2. `Object:SWITCH`
*The place where one track becomes two.*

### ROLE

`switch`: a switch or a derail (`829`, `827`, `827D`). Its points lie at normal or at
reverse and so decide which of two tracks a train takes.

A switch answers three questions:

| Question | Answered by |
| :--- | :--- |
| Can the points be moved from a distance? | `switch.operation`, and the motor of its `Appliance:TURNOUT`. |
| Is it safe to run a train over it? | `state().proven`, and its lock where it has one. |
| Is a train on it? | Its OS section. |

### COMPOSED CLUSTERS

- [`Cluster:SWITCH`](#clusterswitch) *(required)*

The motor and the point feedback are not clusters of the switch. They belong to its
[`Appliance:TURNOUT`](appliances/README.Appliances.md#applianceturnout), which the
switch is tied to.

### RELATIONSHIPS

| Tie | Other object | Count | What it is for |
| :--- | :--- | :--- | :--- |
| `points`, `normal`, `reverse` | Track | 1 each | The shape of the switch: the track at the points, and the track by each position. A track is tied to the linear structure through them (4.4). |
| `turnout` | `Appliance:TURNOUT` | 0 or 1 | Moves the points, reports them, or both. A hand-thrown switch that no field unit reads has none. |
| `control_point` | Control point | 0 or 1 | Where the switch is, and its home signals. |
| `os` | OS section | 0 or 1 | Says whether a train is on the points. |
| `lock` | Lock | 0 or 1 | Holds the points against a crew. One lock can hold several switches. |
| `gang` | Gang | 0 or 1 | The switches that move with it on one demand. |
| `routes` | Route | 0 or more | The signal-protected routes over the switch. A route asks the switch whether it is proven. |
| `field_unit` | Field unit | 0 or 1 | Holds the safety logic for the switch. |
| `levers`, `lamps` | Office lever and lamps, crew's lever and lamps | 0 or more | See COUNTERPARTS. |
| `controls`, `indications` | Code line control and indication | 0 or more | See COUNTERPARTS. |

The OS section and the lock are objects, and the switch asks them (4.2). The prototype
names each, and each has ties of its own (T1).

A gang is a relationship with behavior of its own, so it is an object (T2). It takes
the one demand and gives it to every member. Levers, lamps, controls, indications and
routes are tied to the gang and see it as one switch.

### BEHAVIOR & INVARIANTS

1. **Startup State**: `state().demand` is `UNCHANGED` and `state().proven` is `NONE`
   until the turnout appliance has reported. Nothing moves at startup. Points that the
   appliance reports at an end are taken as the demand.
2. **A Demand, Followed to Proof**:
   ```text
   Command                 Switch state                    Turnout appliance
   ---------------------   -----------------------------   --------------------------
   —                       demand NORMAL, proven NORMAL    alignment NORMAL
   setDemand(REVERSE)      demand REVERSE, proven NONE     setAlignment(REVERSE) sent
   —                       demand REVERSE, proven NONE     alignment IN_TRANSIT
   —                       demand REVERSE, proven REVERSE  alignment REVERSE
   ```
3. **Held**: `state().held` is `true` while a train is on the OS section, while a route
   over the switch is lined or locked, or while the switch is `LOCKED` and its lock is
   not open in a crew's hands. A demand made while the switch is held stands, and the
   points stay. When the hold ends, the turnout appliance is sent to the demand.
4. **Proven**: `state().proven` is `NORMAL` or `REVERSE` only when the turnout
   appliance reports that alignment, the report equals the demand, and every other
   member of the gang is proven there too. The switch acts on what the appliance
   reports and never on what it commanded.
5. **Fail Safe**: A turnout appliance that reports `IN_TRANSIT` or `UNKNOWN`, that is
   unhealthy, or that cannot be reached gives `proven` `NONE`. An OS section that
   cannot be trusted gives `held` `true`. A lock that cannot be trusted lets no route
   over the switch be proven.
6. **Points That Are Not at the Demand**: Points with a motor do not move by
   themselves. Where they are not at the demand, the turnout appliance raises its own
   fault for the maintainer. The switch repeats `setAlignment` a small number of
   times, only while it is not held, and then stops until the next demand. It never
   repeats without end.
7. **`MANUAL`**: A switch whose operation is `MANUAL` accepts no demand. With a turnout
   appliance it is only read: it is proven at whichever end the appliance reports.
   With none, `proven` stays `NONE`, and the switch promises nothing to a field unit.
8. **Authorization and Operation**: `DISPATCHER` or `DUAL` with `MANUAL` is refused. A
   dispatcher cannot work points that have no motor.

### COUNTERPARTS

The rules of 4.8, by `switch.authorization`:

| Authorization | In the office | On the code line | At the field unit or on the fascia | `Appliance:TURNOUT` |
| :--- | :--- | :--- | :--- | :--- |
| `DISPATCHER` | A switch lever, and lamps for normal and reverse. | Controls for normal and reverse. Indications for normal and reverse. | Nothing. | One, with a motor. |
| `DUAL` | The same. | The same. | A crew's lever and lamps. | The same one. Both use it. |
| `LOCKED` | A lock lever and a lamp. | A control and an indication for the lock. | The lock. With a motor, a crew's lever and lamps. | One. |
| `CREW`, operation not `MANUAL` | Nothing. | Nothing. | A crew's lever and lamps. | One, with a motor. |
| `CREW`, `MANUAL` | Nothing. | Nothing. | Nothing. | One with no motor, if a field unit reads the points. Otherwise none. |

### FINDINGS

| Finding | Kind |
| :--- | :--- |
| A switch on a CTC main track is `CREW`. | Conflict (2.3). |
| A switch on a CTC main track has no home signals. | Conflict (2.3). |
| `DISPATCHER` or `DUAL` with `MANUAL`. | Conflict. |
| Operation is not `MANUAL`, and the switch has no turnout appliance, or one with no motor. | Gap. |
| `LOCKED` with no lock. | Gap. |
| A counterpart that the table above names is missing. | Gap. |
| A turnout appliance and no field unit. | Gap. |
| Fewer than three track ties. | Gap. |

### EXAMPLE: Switch 1 at Alder North

![Switch 1 at Alder North, with what it is related to](datamodel/switch.svg)

| | Switch 1 |
| :--- | :--- |
| `switch.name` | `1` |
| `switch.authorization` | `DISPATCHER` |
| `switch.operation` | `POWER` |
| `switch.position` | The main line, at Alder North. |
| `points`, `normal`, `reverse` | MT to the north, MT to the south, the siding. |
| `turnout` | One `Appliance:TURNOUT`, with a motor. |
| `os` | One OS section, over the points. |
| `control_point` | Alder North, with three home signals: one facing the points, one on MT and one on the siding. |
| `levers`, `lamps` | Lever 1 in the office, with a lamp for normal and a lamp for reverse. |
| `controls`, `indications` | Two controls and two indications. |
| `field_unit` | The one for Alder North. |

Switch 3 at Alder South is the same, with the points to the south.

A dispatcher who wants a train to take the siding moves lever 1 to reverse. The office
sends the control for reverse, and the field unit calls `setDemand(REVERSE)`. Nothing
holds the switch, so it sends `setAlignment(REVERSE)` to its turnout appliance, and
the points move. The appliance reports `REVERSE`. The switch is then proven `REVERSE`,
the indication for reverse goes to the office, and the lamp for reverse lights. The
route into the siding can now ask the switch and find it proven.

---

## `Cluster:SWITCH`
*A switch as the railroad states it: who may ask for its points, how they move, where they are asked to be, and whether they are proven there.*

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `setDemand(cmd: TurnoutCommand)` | Operational | Asks for the points at `NORMAL` or `REVERSE`. `UNCHANGED` leaves the demand as it is. The demand stands while the switch is held, and is carried out when the hold ends. Ignored where `switch.operation` is `MANUAL`. |

### STATE

| State Field | Type | Behavior |
| :--- | :--- | :--- |
| `demand` | `TurnoutCommand` (`NORMAL` \| `REVERSE` \| `UNCHANGED`) | Where the points are asked to be. `UNCHANGED` until a first demand, or until the turnout appliance reports an end at startup. |
| `proven` | `Correspondence` (`NORMAL` \| `REVERSE` \| `NONE`) | Where the points are proven to be. Initialized `NONE`. See BEHAVIOR & INVARIANTS 4 and 5. |
| `held` | `bool` | The points must not move now. See BEHAVIOR & INVARIANTS 3. |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `switch.name` | `string`, NV config, `RW` | `""` | A label, unique on the layout. Nothing is read out of it (4.2). Empty where nothing refers to the switch. |
| `switch.authorization` | `Authorization`, NV config, `VITAL` | `CREW` | Who may ask for the points to move. `DISPATCHER`: the dispatcher. `DUAL`: the dispatcher or a crew. `LOCKED`: a crew, after the dispatcher releases the lock. `CREW`: a crew, and the dispatcher has no part. |
| `switch.operation` | `Operation`, NV config, `VITAL` | `MANUAL` | How the points move. `POWER`: a motor moves them on demand. `SPRING`: they return to normal by themselves. `AUTOMATIC`: they return on a trigger. `VARIABLE`: they stay where a train leaves them. `MANUAL`: a person throws them by hand, and there is no motor. |
| `switch.position` | `LinePosition`, NV config, `RW` | *(none)* | *Present only on a switch on a main track.* Its place on the line. Any other switch is placed by its ties (4.4). |
| `switch.main_track` | `bool`, volatile, `RO` | *(from the ties)* | The track at the points is a main track. |
| `switch.regime` | `Regime`, volatile, `RO` | *(from the ties)* | The regime of the track at the points. |

**Authorization and operation are two facts.** A `LOCKED` or a `CREW` switch can have a
motor. It is then crew operated, and the crew asks with a lever. With `MANUAL` it is
hand thrown. The design (2.3) calls a `DISPATCHER` switch a powered switch, as the
prototype does.

**The defaults describe a switch about which nothing has been said.** A crew throws it
by hand and the dispatcher has no part. It grants nothing.
