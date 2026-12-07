[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ Data Model**
---

# The Functional Data Model

This document describes Codeline's Functional Data Model from the big picture down. A
part is written when it is mature enough to state, and a part that is not yet written
says so.

A line marked *(mine)* is Claude's proposal and awaits the owner's confirmation.

## 1. Context, Problem and Scope

### 1.1 The problem

We are building a model railroad layout design tool that supports historical
prototypical railroad operation. It will validate and simulate the design, and it will
generate derivative artifacts from the design, including builder plans, wiring
diagrams, operational documentation and firmware source code.

The architectural design of this system is based on functional objects that combine an
API with a behavioural contract. These are collected into:

- a **Functional Data Model**, which describes the layout at a logical or functional
  level; and
- an **implementation model**, which describes the relationships of those logical
  objects to the physical devices, sensors and actuators that are used on the layout.

### 1.2 Scope

This document is about the design of the Functional Data Model. When the model is
defined, its form in the filesystem will be fixed. Other documents will address the
implementation model and the design tool.

### 1.3 Who uses the design

| Person | Uses it to |
| :--- | :--- |
| Layout designer | State the railroad: its lines, its places, its control. |
| Builder and electrician | Know what to install and how to wire it. |
| Maintainer | Find what is at fault. |
| Dispatcher | Control traffic from the office. |
| Crew | Know where an instruction takes force, and work switches on the ground. |

### 1.4 Requirements

*(mine, all of this section: a draft from our discussion, for the owner to correct. The
measures are proposals.)*

Each requirement gives its reason and the measure that shows it is met.

| # | Requirement | Reason | Measure |
| :--- | :--- | :--- | :--- |
| R1 | **One owner for each fact.** A fact about the railroad is given once, to the object that owns it. | A fact given in two places can disagree with itself, and every reader must then choose which to believe. | For a complete reference layout, the count of facts given in more than one place is zero. |
| R2 | **An object owns its behaviour.** A question about the layout is answered by an attribute or a command of the object that the question is about. An object that needs another's answer asks that object. | The knowledge of how to answer stays with the data it needs. A change to one kind of object does not reach into another. | Each generated artifact (plans, wiring diagrams, operating documents, firmware) is produced through the objects' APIs alone. |
| R3 | **Function and implementation are apart.** The Functional Data Model makes no statement about a physical device. | The same railroad can be simulated, built with one kind of hardware, or rebuilt with another. Each person in 1.3 reads the layer that concerns them. | A layout with an empty implementation model validates and simulates. A change of implementation changes no functional object. |
| R4 | **A design is usable at every stage.** A partial design validates and simulates. What is absent is reported as absent. | A designer starts with a few lines on a page and adds to them for months. The tool must be of use on the first day. | The design simulates after each stage of section 2.4. |
| R5 | **The prototype is the reference.** The model states a historical railroad's operation in the railroad's own terms. | The purpose is prototypical operation. A model that cannot say what the prototype did will be worked around. | The reference layouts are stated in full with nothing held outside the model. |
| R6 | **One model, large and small.** The same objects serve the design tool on a host computer and a field unit on a small processor. | Two models of one railroad are two things to keep in agreement. | One interlocking's objects run on the smallest supported processor. |

Limits that the design does not cross:

- **The functional model states positions and aspects, never a bit, a level or a pin.**
  Those belong to the implementation model.
- **Safety logic acts on what an appliance reports**, never on what was commanded.

The Functional Data Model is done when every requirement's measure is met for the
reference layout, SPCoast from Gilroy to Watsonville.

Not yet stated: which processor is the smallest supported one (R6), and whether a
second reference layout is required (R5).

## 2. System Context and High-Level Architecture

### 2.1 Command and control

![Command and control](datamodel/command.svg)

The railroad is controlled as a prototype CTC installation is:

- The **office** is where the dispatcher works. It sends controls and shows
  indications.
- The **code line** carries controls from the office and indications to it, as frames.
- A **field unit** holds the vital logic for its part of the railroad. It decides what
  is safe, commands its appliances and reads their state.
- The **appliances** are the things on the railroad that act or sense: switch
  machines, signals, detectors.

A crew on the ground is a second source of demands on a field unit.

[Codeline](Codeline.md) describes this architecture in full.

### 2.2 The model, its views and its controllers

![The Functional Data Model in its context](datamodel/context.svg)

The objects and their relationships are the model.

- A **controller** turns a person's action into a command on an object: the
  dispatcher's lever and CODE button, a crew's lever, the designer's work in the design
  tool.
- A **view** reads attributes and receives events: a track plan, the face of a CTC
  machine, a model board, a chart, a wiring list.

A CTC machine in the office is both. It is a machine with lamps and levers, and it is
the office unit where the office logic is.

### 2.3 The functional and the implementation model

An appliance is reached through a typed interface, the Smart Appliance contract
([Smart Appliances](SmartAppliances.md)). The Functional Data Model ends at that
contract. It assumes that every appliance meets it.

The implementation model is below the contract. For each appliance it says how the
contract is met in one place. Examples are processor pins and I2C devices, a C/MRI
node, and JMRI. An appliance that speaks MQTT itself needs no entry.

A layout made only of Smart Appliances on MQTT is complete with an empty implementation
model. So is a simulated layout.

### 2.4 How a design grows

![The model grows from the linear structure](datamodel/layers.svg)

- **A. The linear structure** (section 3.3), with switches where the owner wants
  stations, industries and branches, and the first location names.
- **B. Regimes.** The rulebook authority on each part of the linear structure.
- **C. Detail.** Signals, switches, passing sidings, industry spurs, animation,
  lighting.
- **D.** Stages A to C are the Functional Data Model. Each can be simulated as it
  stands.
- **E. The implementation model.** Wiring, proxies, field units and firmware follow
  from A to C.

An existing layout is imported in the reverse order. The importer finds the linear
structure in its source. Where it cannot, it asks a person.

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

### 3.3 The linear structure

The logical model is a linear view of the railroad. It follows the geographical
progression of the railroad's main lines and branch lines, sidings and industrial
spurs. It is the anchor for the details that describe control points and
interlockings, appliances, and everything else in the model.

It has these objects *(mine, the names)*:

- A **line**: a main or a branch.
- A **location**: a place name on a line (San Jose, Gilroy). It is often the name of a
  building or of a railroad presence there.
- A **span**: the part of a line between two locations.

A **regime** is the rulebook authority in force: CTC, DTC, track warrant control,
current of traffic, and others. A regime belongs to a span. Every track in that span,
single or double, takes it.

![Regimes as spans of a line](datamodel/regimes.svg)

A track has a position along its line, and the tracks side by side at one position are
known to be so. A sign at one place along a track drawing therefore speaks for every
track at that place. *(mine)* The position along the line belongs to the model. The
sheet, the page and the spacing of a drawing belong to a view.

An industrial spur, for example one under rule 6.28, carries its own rulebook
designation.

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
| Is on | the linear structure | the full track diagram |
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
| Form in the filesystem | Not yet written. It follows the model. |

## 6. Open

- The mapping of the four `Authorization` words onto the switch's three questions.
- How an industrial spur carries its rulebook designation.
- Whether an object's given values can change during its life, or the object is built
  again. *(mine)* On a field unit it is built once.
- How the KiCad Railroad symbols inform the kinds of object. They are one input, and
  changes to them are pending.
