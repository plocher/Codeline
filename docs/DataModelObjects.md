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

| Part | Contents |
| :--- | :--- |
| What it is | One statement, in the prototype's terms. |
| Given | What a designer states. No command changes it. |
| Clusters | Each capability the object can have, with its attributes, commands and events. |
| Computed | What the object works out from its own values and from what it asks of others. |
| Relationships | The objects it is tied to, and what each tie is for. |
| Contract | What is true after each command, what the object requires, and what it does when a requirement is not met. |
| What it must have | The rules of 4.8, applied to this kind of object. |
| Findings | The conflicts and gaps that validation reports for it. |
| Example | The object on the Alder siding. |

## 2. Switch

### 2.1 What it is

A switch is the place where one track becomes two. Its points lie at normal or at
reverse and so decide which of the two a train takes.

A switch answers three questions:

| Question | Answered by |
| :--- | :--- |
| Can the points be moved from a distance? | The drive cluster. |
| Is it safe to run a train over it? | The position report cluster, and the lock where there is one. |
| Is a train on it? | The OS section that covers its points. |

### 2.2 Given

| Given | Values | Meaning |
| :--- | :--- | :--- |
| Name | A label, unique on the layout. | Optional where nothing refers to the switch. |
| Shape | The track at the points, the track by normal, the track by reverse. | What makes it a switch. |
| Position on the line | A line and a place along it. | Stated for a switch on a main track. Any other switch is placed by its ties. |
| Who asks | `dispatcher`, `dual`, `locked`, `crew` | Who may ask for the points to move. |
| How the points move | `power`, `spring`, `automatic`, `variable` | Stated with the drive cluster. `spring` returns to normal by itself, `automatic` returns on a trigger, and `variable` stays where a train leaves it. |

**Who asks** has four values:

| Value | Who may ask | The dispatcher's part |
| :--- | :--- | :--- |
| `dispatcher` | The dispatcher. | Works the switch. |
| `dual` | The dispatcher, or a crew. | Works the switch, and so can a crew. |
| `locked` | A crew, after the dispatcher releases the lock. | Releases the lock. |
| `crew` | A crew. | None. |

The design (2.3) calls a `dispatcher` switch a powered switch, as the prototype does.

Who asks and whether a motor moves the points are two facts. A `locked` or a `crew`
switch can have a motor: the switch is then crew operated, and the crew asks with a
lever. Without a motor it is hand thrown.

### 2.3 Clusters

A switch has two clusters, and each is optional.

**Drive.** A motor moves the points.

| | Name | Meaning |
| :--- | :--- | :--- |
| Attribute, given | How the points move | See 2.2. |
| Attribute, state | Demand | `NORMAL` or `REVERSE`: where the points are asked to be. |
| Command | Set demand | Sets the demand. |
| Event | Demand changed | |

**Position report.** The points report where they are.

| | Name | Meaning |
| :--- | :--- | :--- |
| Attribute, state | Reported position | `NORMAL`, `REVERSE`, or neither. Neither means that the points are in transit, or that nothing has been reported yet. |
| Event | Reported position changed | |

The position report has no command. It changes by what the appliance reports.

A switch with a drive always has a position report, because its Smart Appliance
reports where it holds the points to be. Whether contacts at the points stand behind
that report is a matter for the implementation model.

A hand-thrown switch can have a position report alone: contacts at the points, and no
motor. A hand-thrown switch with neither cluster promises nothing to a field unit.

### 2.4 Computed

| Computed | From | Meaning |
| :--- | :--- | :--- |
| Proven normal, proven reverse | The reported position, the demand, and the other members of its gang. | The points are known to be at that position. With a drive, the report must equal the demand. In a gang, every member must be proven there. |
| Held | The OS section, the routes over the switch, and the lock. | The points must not move now. |
| On a main track | The tracks of its shape. | Decides whether the rule of 2.3 of the design applies. |
| Regime | The track at its points. | The regime that governs a move over it. |

### 2.5 Relationships

| Related object | The tie | What it is for |
| :--- | :--- | :--- |
| Track | Three ties: at the points, by normal, by reverse. | The shape. A track is tied to the linear structure through them (4.4). |
| Control point | The switch is at it. | Its location and its home signals. |
| OS section | Covers the points. | The switch asks it whether a train is on the points. |
| Lock | Holds the points against a crew. | A `locked` switch has one. One lock can hold several switches. |
| Gang | The switch is a member. | Members move together on one demand. |
| Signal | Protects a route over the switch. | The signal asks the switch whether it is proven. |
| Lever and lamps | Work the switch, in the office or on the fascia. | See 2.7. |
| Control and indication | Carry the demand and the proven position on the code line. | See 2.7. |
| Field unit | Holds the safety logic for the switch. | Reaches the clusters through a Smart Appliance. |

The OS section and the lock are objects and not clusters of the switch. The prototype
names each, and each has ties of its own (T1): a lock can hold several switches, and
an OS section is a track circuit like any other.

A **gang** is a relationship with behavior of its own, so it is an object (T2). It
takes the one demand and gives it to every member. Each member has its own drive and
its own position report. The gang is proven at a position only when every member is.
Levers, lamps, controls, indications and routes are tied to the gang and see it as one
switch.

### 2.6 Contract

After **set demand**:

- The demand is the value asked for.
- If the switch is not held, the drive is commanded to that position.
- If the switch is held, the demand stands and the points stay. When the hold ends,
  the drive is commanded to the demand.

The switch is **held** while any of these is true:

- a train is on its OS section;
- a route over it is lined or locked;
- it is `locked`, and the lock is not open in a crew's hands.

The switch **requires**:

- of its Smart Appliance, that it reports its state and its health;
- of its OS section and its lock, that each answers when asked.

When a requirement is not met, the switch **fails safe**:

- With no report, or with an appliance that reports itself unhealthy, the switch is
  proven at neither position.
- With an OS section that cannot be trusted, the switch is held.
- With a lock that cannot be trusted, no route over the switch is proven.

Points that have a motor do not move by themselves. Points that are not at the demand
are a fault for the maintainer, and the appliance reports it. The switch repeats its
command a small number of times, only while it is not held, and then stops until the
next demand. It never repeats without end.

A switch with no drive is only read. It is proven at whichever position it reports.

### 2.7 What it must have

The rules of 4.8, by who asks:

| Who asks | In the office | On the code line | At the field unit or on the fascia | Smart Appliance |
| :--- | :--- | :--- | :--- | :--- |
| `dispatcher` | A switch lever, and lamps for normal and reverse. | Controls for normal and reverse, and indications for normal and reverse. | Nothing. | Drive and position report. |
| `dual` | The same. | The same. | A crew's lever and lamps. | The same one, which both use. |
| `locked` | A lock lever and a lamp. | A control and an indication for the lock. | The lock. With a motor, a crew's lever and lamps. | Position report, and the drive if there is a motor. |
| `crew`, with a motor | Nothing. | Nothing. | A crew's lever and lamps. | Drive and position report. |
| `crew`, hand thrown | Nothing. | Nothing. | Nothing. | Position report, if a field unit reads the points. Otherwise none. |

### 2.8 Findings

| Finding | Kind |
| :--- | :--- |
| A switch on a CTC main track is `crew`. | Conflict (2.3 of the design). |
| A switch on a CTC main track has no home signals. | Conflict. |
| A `dispatcher` or `dual` switch has no drive. | Conflict. The dispatcher cannot work points that have no motor. |
| A `locked` switch has no lock. | Gap. |
| A switch lacks a lever, a lamp, a control, an indication or a Smart Appliance that 2.7 names. | Gap. |
| A switch with a drive is tied to no field unit. | Gap. |
| A switch has fewer than three track ties. | Gap. |

### 2.9 Example: Switch 1 at Alder North

![Switch 1 at Alder North, with what it is related to](datamodel/switch.svg)

| Part | Switch 1 |
| :--- | :--- |
| Shape | At the points: MT, to the north. By normal: MT. By reverse: the siding. |
| Position on the line | At Alder North. |
| Who asks | `dispatcher` |
| Clusters | Drive (`power`) and position report. |
| OS section | One, over the points. |
| Signals | Three home signals: one facing the points, one on MT and one on the siding. |
| Office | Lever 1, a lamp for normal and a lamp for reverse. |
| Code line | Two controls and two indications. |
| Field unit | The one for Alder North. |

Switch 3 at Alder South is the same, with the points to the south.

A dispatcher who wants a train to take the siding moves lever 1 to reverse. The office
sends the control for reverse. The field unit sets the demand of Switch 1. Nothing
holds the switch, so the drive is commanded, and the points move. The Smart Appliance
reports reverse. The switch is then proven reverse, the indication for reverse goes to
the office, and the lamp for reverse lights. A signal that protects the route into the
siding can now ask the switch and find it proven.
