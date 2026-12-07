[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ Data Model**
---

# The Data Model

This document describes Codeline's data model from the big picture down. It is
incomplete on purpose: a part is written when it is mature enough to state, and a part
that is not yet written says so.

A line marked *(mine)* is Claude's proposal and awaits the owner's confirmation.

## 1. Context, Problem and Scope

### 1.1 The problem

A model railroad that operates as the prototype does needs one description of itself
that every person and every program can use: what the railroad is, how it is
controlled, and how it behaves. The data model is that description.

### 1.2 Who uses it

| Person | Uses the model to |
| :--- | :--- |
| Layout designer | State the railroad: its lines, its places, its control. |
| Builder and electrician | Know what to install and how to wire it. |
| Maintainer | Find what is at fault. |
| Dispatcher | Control traffic from the office. |
| Crew | Know where an instruction takes force, and work switches on the ground. |

### 1.3 Scope

In scope: the logical model of a layout, which is everything a simulated layout needs
to operate.

Out of scope for this document:

- The wiring of an appliance (section 2.2). It has its own layer.
- A file representation. It is defined when the model is complete.
- A saved snapshot of a running layout's state.

### 1.4 Requirements

- **The model is a set of objects, not a file.** It can be drawn on a whiteboard.
- **A layout is valid at every stage of its growth** (section 2.3), and it can be
  simulated at every stage.
- **The same model serves a design tool on a host computer and a field unit on a small
  processor.**
- **Correct before anything else.**

## 2. System Context and High-Level Architecture

### 2.1 Model, views and controllers

![The logical model in its context](datamodel/context.svg)

The objects and their relationships are the model.

- A **controller** turns a person's action into a command on an object: the
  dispatcher's lever and CODE button, a crew's lever, the designer's work in Studio.
- A **view** reads attributes and receives events: a track plan, a machine face, a
  model board, a chart, a wiring list.

A CTC machine is both. It is a machine with lamps and levers, and it is the office unit
where the office logic is.

### 2.2 The contract and the wiring

The logical model ends at the Smart Appliance contract. It assumes that every appliance
answers as a Smart Appliance.

Below the contract is the **wiring**: for each appliance, optionally, how the contract
is met in one place. Examples are processor pins and I2C devices, a C/MRI node, and
JMRI. An appliance that speaks MQTT itself has no wiring.

A layout made only of Smart Appliances on MQTT is complete with no wiring. So is a
simulated layout.

### 2.3 How a layout grows

![The model grows from the thin line](datamodel/layers.svg)

- **A. The thin line.** The backbone of the layout, with switches where the owner wants
  stations, industries and branches, and the first location names.
- **B. Regimes.** The rulebook authority on each part of the thin line.
- **C. Detail.** Signals, switches, passing sidings, industry spurs, animation,
  lighting.
- **D.** Stages A to C are above the contract. Each can be simulated as it stands.
- **E. Wiring.** Wiring, proxies, field units and firmware follow from A to C.

An existing layout is imported in the reverse order. The importer finds the thin line
in its source. Where it cannot, it asks a person.

## 3. Objects

### 3.1 The form of an object

The data model is a set of objects. An object has one or more capability clusters, and
each cluster has:

- **attributes**, which are its state;
- **commands**, which change its attributes;
- **events**, which tell others that an attribute changed.

An object supports one or more functional patterns (clusters), as a light bulb is an
on/off device, a level device and a colour device at once.

An object owns its logic. A value that follows from other values is an attribute that
only the object writes.

### 3.2 Relationships

A relationship is a line between two objects. It has a kind, and it can be followed
from either end where both ends need it. A relationship that has attributes or
behaviour of its own is an object. *(mine)* The joint between two pieces of track is
such an object.

Most of the model's logic comes from relationships, so the blocks that hold that logic
are objects themselves.

### 3.3 The thin line

The thin line is the layout as the control operator sees it: the main lines and branch
lines, with the sidings the dispatcher controls.

It has these objects *(mine, the names)*:

- A **line**: a main or a branch.
- A **location**: a place name on a line (San Jose, Gilroy). It is often the name of a
  building or of a railroad presence there.
- A **span**: the part of a line between two locations.

A **regime** is the rulebook authority in force: CTC, DTC, track warrant control,
current of traffic, and others. A regime belongs to a span. Every track in that span,
single or double, takes it.

![Regimes as spans of the thin line](datamodel/regimes.svg)

A track has a position along its line, and the tracks side by side at one position are
known to be so. A sign at one place along a track drawing therefore speaks for every
track at that place. *(mine)* The position along the line belongs to the model. The
sheet, the page and the spacing of a drawing belong to a view.

A track that is not on the thin line, such as an industry track under rule 6.28,
carries its own rulebook designation.

In DTC or track warrant territory there can be automatic block signals. They give
safety, not authority. The rulebook's operating limits there do not show directly in
the track diagram.

### 3.4 Control points and interlockings

- A **control point** is one point where absolute signals control traffic.
- An **interlocking** is one or more related control points. One control point alone,
  such as Sargent, is an interlocking.
- Control points and interlockings take names from locations, so that crews and the
  dispatcher can say exactly where an instruction takes force. The place Gilroy gives
  "Gilroy North" and "Gilroy South".

The limits of an interlocking are set by its home signals: the absolute masts that
protect the routes into and through its trackwork. In the simplest case they are the
three signals around one switch in automatic block territory.

![Interlocking limits set by home signals](datamodel/interlocking.svg)

Any switch on a main line under CTC has signals, even where only a crew works the
switch.

| | Regime | Interlocking |
| :--- | :--- | :--- |
| Is on | the thin line | the full track diagram |
| Is bounded by | locations along the line | home signals, track by track |
| Covers | all tracks side by side | the track between its signals |

### 3.5 The switch

A switch answers three questions. A crew can always work it.

| Question | In the model | Behind it on a layout |
| :--- | :--- | :--- |
| Can it be worked from a distance? | It has a motor. | A turnout motor. Without one, the crew moves the points by hand, as on the prototype. |
| Is it safe? | It is locked, and its points are proven. | A fascia switch plays the lock: a request to unlock, or a statement that the crew has unlocked. Point feedback is used where it exists. |
| Is it occupied? | An optional relationship to a track circuit. | A detector. |

On a layout, a fascia switch into the field unit lets the local crew use the same
motor.

Where the points cannot be fully proven, the layout still operates. The shortfall is a
maintenance matter.

The words `dispatcher`, `locked`, `dual` and `crew` are mapped onto these answers.

The Switch is the model's object. The Smart Appliance that implements it meets that
contract.

### 3.6 Other objects

Not yet written: the signal and its masts, the track circuit, the track itself in
detail, the office unit and its parts, the code line, the field unit.

## 4. Flows

Not yet written. This section will show, step by step, how a demand becomes a command,
a changed attribute and an event, and what happens when a step fails.

## 5. Supporting Parts

| Part | State |
| :--- | :--- |
| Interfaces | The Smart Appliance contract is in [Smart Appliances](SmartAppliances.md), with its bindings in [C++](bindings/Cpp.md) and [MQTT](bindings/MQTT.md). The code line is in [the code line interface](codeline/README.CodeLine.md). The interfaces of the other objects are not yet written. |
| Decisions and trade-offs | Not yet written. |
| Deployment and operation | Not yet written. |
| File representation | Not yet written. It follows the model. |

## 6. Open

- The mapping of the four `Authorization` words onto the switch's three questions.
- How a track off the thin line carries its rulebook designation.
- Whether an object's given values can change during its life, or the object is built
  again. *(mine)* On a field unit it is built once.
- How the KiCad Railroad symbols inform the kinds of object. They are one input, and
  changes to them are pending.
