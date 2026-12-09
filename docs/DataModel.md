[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ Data Model**
---

# The Functional Data Model: Design

<details>
<summary>Contents</summary>

- [1. Purpose and Scope](#1-purpose-and-scope)
  - [1.1 What we are building](#11-what-we-are-building)
  - [1.2 The design in brief](#12-the-design-in-brief)
  - [1.3 What this document is for](#13-what-this-document-is-for)
  - [1.4 Who relies on the design](#14-who-relies-on-the-design)
- [2. The Prototype in Brief](#2-the-prototype-in-brief)
  - [2.1 Trackage, lines and locations](#21-trackage-lines-and-locations)
  - [2.2 Authority and methods of operation](#22-authority-and-methods-of-operation)
  - [2.3 Control points and interlockings](#23-control-points-and-interlockings)
  - [2.4 Command and control](#24-command-and-control)
- [3. Requirements](#3-requirements)
- [4. Architecture](#4-architecture)
  - [4.1 An object is an API with a behavioral contract](#41-an-object-is-an-api-with-a-behavioral-contract)
  - [4.2 An object owns its facts and its logic](#42-an-object-owns-its-facts-and-its-logic)
  - [4.3 A relationship is part of the data model](#43-a-relationship-is-part-of-the-data-model)
  - [4.4 The linear structure anchors everything](#44-the-linear-structure-anchors-everything)
  - [4.5 One graph, many users](#45-one-graph-many-users)
  - [4.6 Function above the contract, implementation below](#46-function-above-the-contract-implementation-below)
  - [4.7 A design grows in stages](#47-a-design-grows-in-stages)
  - [4.8 One object, seen from the office, the code line and the field unit](#48-one-object-seen-from-the-office-the-code-line-and-the-field-unit)
- [5. Tests](#5-tests)
- [6. Glossary](#6-glossary)
  - [6.1 Words for a request and for its answer](#61-words-for-a-request-and-for-its-answer)
  - [6.2 Terms of the prototype](#62-terms-of-the-prototype)
  - [6.3 Terms of this project](#63-terms-of-this-project)

</details>

## 1. Purpose and Scope

### 1.1 What we are building

We are building a model railroad layout design tool that supports historical
prototypical railroad operation. It will validate and simulate the design, and it will
generate derivative artifacts from the design, including builder plans, wiring
diagrams, operational documentation and firmware source code.

The architectural design of this system is based on functional objects that combine an
API with a behavioral contract. These are collected into:

- a **Functional Data Model**, which describes the layout at a logical or functional
  level; and
- an **implementation model**, which describes the relationships of those logical
  objects to the physical devices, sensors and actuators that are used on the layout.

The Functional Data Model says what a thing does. The implementation model says how it
does it.

Three words are kept apart in this document:

- The **layout** is the model railroad that is designed and built.
- The **prototype** is the full-size railroad whose operation the layout follows.
  "Railroad" alone means the prototype's practice, which the layout shares.
- The **data model** is the set of objects that describes a layout. It is short for
  the Functional Data Model.

The word "model" is not used alone.

### 1.2 The design in brief

The data model describes a layout as a graph of functional objects, anchored to a
linear description of the layout's trackage. Each object is an API with a behavioral
contract. Validation, simulation, the generated artifacts and the firmware all use
that one graph and nothing else.

The rest of this document defends that statement.

### 1.3 What this document is for

This document is the authority on the Functional Data Model. It is used to settle a
disagreement about what the data model means, and to judge whether a new idea fits the
design. Section 5 gives the tests for both.

It states the purpose of the Functional Data Model, the prototype's terms that the
data model uses, the requirements, the principles of the architecture and the tests.
Three parts are written against it and are separate from it:

| Part | Contents |
| :--- | :--- |
| [The objects](DataModelObjects.md) | Each kind of object, with its clusters and its contract: line, location, track, method of operation, control point, interlocking, switch, signal, track circuit, office unit, code line, field unit. |
| Flows | How a demand becomes a command, a changed attribute and an event, and what happens when a step fails. |
| Form in the filesystem | How the data model is stored. It follows the data model. |

The implementation model, the design tool and the simulated world (4.8) are out of
scope for this document.

### 1.4 Who relies on the design

| Person | Relies on it to |
| :--- | :--- |
| Layout designer | State the layout: its lines, its locations, its control. |
| Builder and electrician | Know what to install and how to wire it. |
| Maintainer | Find what is at fault. |
| Dispatcher | Control traffic from the office. |
| Crew | Operate a train over the layout under the authority in force, know where an instruction takes force, and work switches on the ground. |

A crew is an engineer, a conductor and a brakeman. On a layout one person often does
all three jobs.

## 2. The Prototype in Brief

A layout is operated as its prototype is, so the prototype's terms name the things on
a layout. This section gives the terms that the rest of the document uses.

### 2.1 Trackage, lines and locations

A railroad is a transportation system and an operating organization. It moves freight
and passengers in trains over a network of trackage: main lines and branch lines, with
yards, sidings, signaling and rolling stock.

This document is about the layout's network of trackage and the control and signaling
systems on it. Rolling stock, passengers and freight, and the logistics of the trains
are out of scope.

The trackage has these kinds:

| Kind | What it is for |
| :--- | :--- |
| Main line | A primary route between major terminals, for through traffic. |
| Branch line | A secondary route that leaves a main line to serve towns, industries or a terminus. |
| Siding or passing track | A track beside the main track where trains meet and pass. |
| Yard track | A track where cars are sorted, switched and stored. |
| Spur or industrial lead | A track that serves one customer or loading facility. |

A **main track** is a track that extends through yards and between stations and that
a train must not occupy without authority or protection. The rulebooks word it
differently, and their definitions share two elements: where the track runs, and that
a train needs permission or a signal indication to be on it. A railroad designates its
main tracks in its timetable. Every other track is track other than main track.

A main line and a main track are different things. A main line is a route, and it has
one main track or several.

A **line** is a main line or a branch line. Along a line the railroad names
**locations**. A location is a place name (San Jose, Gilroy), often the name of a
building or of a railroad presence there. Positions along a line are measured by
mileposts.

This document uses one small example throughout: a single main line with one passing
siding at the location Alder.

![The running example: Alder siding](datamodel/example.svg)

### 2.2 Authority and methods of operation

A train occupies main track only with authority. The rulebook gives several ways to
grant authority. Each is a **method of operation**, which is the term of the Federal
Railroad Administration and of the rulebooks.

The [General Code of Operating Rules](https://en.wikipedia.org/wiki/General_Code_of_Operating_Rules)
(GCOR) is a widely used U.S. railroad operating rulebook. It sets safety and
operational standards for train movement, signaling, switching and dispatching. The
rule numbers below are GCOR's.

| Method of operation | GCOR rules | What it is |
| :--- | :--- | :--- |
| TT&TO, timetable and train order | "Rules for Movement by Train Orders", removed in the Second Edition (1989) | Procedural authority that combines the timetable's schedule with written orders from the dispatcher. |
| CTC, centralized traffic control | 10.0 | Signal-based authority. Signals and switches that the dispatcher works govern movement directly. |
| DTC, direct traffic control | 16.0 | Procedural authority. The track is divided into named blocks, and the dispatcher grants them by voice, block by block. |
| TWC, track warrant control | 14.0 | Procedural authority. A written or electronic warrant grants movement between named mileposts or stations. |
| Current of traffic | 9.14 | Signal-based authority on double track. Trains move in one designated direction on each track, under automatic block signals. |
| Yard limits | 6.13 | A designated stretch of main track that trains and engines may occupy without authority from the dispatcher. They move at restricted speed, unless block signals govern them. |

DTC and TWC entered North American rulebooks from the late 1970s to the mid-1980s.
They are radio-based alternatives to timetable and train order operation.

A method of operation governs main track. The railroad assigns one to a stretch of a
line between two locations, and a main track has the method of its stretch, whether
the stretch has one main track or several.

Track other than main track needs no authority. A train moves on it prepared to stop
(rule 6.28). A siding whose switches and signals the dispatcher works is stated to be
under the method of its stretch.

A **yard** is a system of tracks, other than main tracks and sidings, used to make up
trains, to store cars and to switch. A main track passes beside a yard or through its
footprint, and it is never part of the yard.

**Yard limits** is a rule for a stretch of main track, not for yard tracks. The
railroad sets yard limits, in its timetable and special instructions. They can be in an
industrial area that has no yard.

- Yard limits on the main track beside or through a yard let yard crews use the main
  track for switching room, and move between the ends of the yard, with no warrant or
  block authority from the dispatcher. A train on main track under yard limits moves at
  restricted speed, unless block signals govern it.
- A yard that has arrival and departure leads of its own leaves the main track alone.
  The main track keeps the method of operation of its stretch, and a through train
  passes at track speed on signal indication.

A method of operation is stated by intent. It is never read from the shape of the
track. A track that nobody has described grants no authority.

A spur serves an industry and is mostly a dead end. A track that joins a second main
line is an interchange between divisions or between railroads (4.4).

![Methods of operation along a line](datamodel/methods.svg)

In DTC or TWC territory there can be automatic block signals. They give safety, not
authority.

### 2.3 Control points and interlockings

- A **control point** is one point where absolute signals control traffic. An absolute
  signal at stop is one that a train is not allowed to pass, even after it has
  stopped. A permissive signal at stop allows a train to pass it after stopping, at
  restricted speed. A grade signal allows a train to pass it at restricted speed
  without stopping first.
- An **interlocking** is one or more related control points. One control point alone
  is an interlocking.
- Both take their names from locations, so that crews and the dispatcher can say
  exactly where an instruction takes force. The passing siding at Alder has two
  control points, "Alder North" and "Alder South".

The limits of an interlocking are set by its **home signals**: the absolute signals
that protect the routes into and through its trackwork. In the simplest case they are
the three signals around one switch.

![Interlocking limits set by home signals](datamodel/interlocking.svg)

Any switch on a main line under CTC has signals, and the dispatcher has a part in
working it. It is one of three kinds:

| Kind | Who works the switch |
| :--- | :--- |
| Powered | The dispatcher. |
| Locked | A crew, after the dispatcher releases its lock. |
| Dual | The dispatcher or a crew. |

A switch on a CTC main line that is unlocked and that the dispatcher does not work
breaks the rules of authority.

### 2.4 Command and control

Before there were remote dispatchers, a tower operator controlled an interlocking
directly, with levers that moved the semaphore blades and the switch points. The
mechanical bed that held the levers also held gears, sliding bars and stops. These
interlocked the levers and prevented an unsafe action, and they gave the interlocking
its name.

Relay logic let the levers and the interlocking logic be separated by distance. The
levers moved to a CTC machine, and a code line connected them to a bungalow beside the
track that held the safety logic. The prototype calls this safety logic vital logic.

Towers and CTC offices worked side by side for many years. The railroad divided
authority by geography: a dispatcher had long stretches of main line, and a tower
operator had a junction, a yard or an interlocking within reach of the levers. Where
the two met, the dispatcher lined a train up to the boundary signal and arranged with
the tower operator, by telephone, telegraph or radio, for the route beyond it. The
tower operator also reported each passing train to the dispatcher, with its number and
its time "on sheet", which is the origin of "OS". Many towers later became named control points on a CTC machine.

![Command and control](datamodel/command.svg)

- The **office** is where the dispatcher works. A CTC machine in the office has levers
  that send controls and lamps that show indications.
- The **code line** carries controls from the office and indications to it.
- A **field unit** holds the safety logic for one interlocking. It decides what is
  safe, commands its appliances and reads their state.
- The **appliances** are the things on the layout that act or sense: switch
  machines, signals, detectors.

A **crew** on the ground is a second source of demands on a field unit. A crew is able
to work a switch by hand or by its lever. It may do so only with authority, and a lock
can prevent it.

[Codeline](Codeline.md) describes command and control in full.

## 3. Requirements

Each requirement comes from the statement in 1.1. Each has a measure that shows when
it is met.

| # | Requirement | From 1.1 | Measure |
| :--- | :--- | :--- | :--- |
| R1 | **Fidelity.** The data model states a layout's operation in the prototype's own terms. | "historical prototypical railroad operation" | The reference layout is stated in full, with no fact held outside the data model. |
| R2 | **Executable.** The data model contains enough to operate the layout without hardware. | "validate and simulate the design" | The reference layout operates in simulation from the Functional Data Model alone. |
| R3 | **Usable when partial.** A design validates and simulates at every stage of its growth. Each finding is reported with a way forward. | "design tool" | The running example (2.1) simulates after each stage of 4.7. |
| R4 | **Single source.** Every artifact is generated from the data model, and each fact is in the data model once. | "generate derivative artifacts" | Each artifact is produced through the objects' APIs. No fact of the reference layout is given twice. |
| R5 | **One definition, host and field unit.** The object that the design tool simulates and the object that runs in a field unit have the same definition. | "firmware source code" | One set of scenarios passes against both. |
| R6 | **Independent of implementation.** The Functional Data Model states nothing about a physical device. | "a Functional Data Model ... and an implementation model" | A change of implementation changes no functional object. |
| R7 | **Extensible by rule.** A new kind of thing is added without a change to the kinds that exist. | "functional objects that combine an API with a behavioral contract" | A new kind of appliance is added, and no existing definition changes. |

Two constraints bind every part of the design:

- **The Functional Data Model says what, never how.** It states positions and
  aspects. A bit, a level or a pin is how one device carries them, and it belongs to
  the implementation model.
- **Safety logic acts on what an appliance reports**, never on what was commanded.

The reference layout is SPCoast, from Gilroy to Watsonville. The Functional Data Model
is done when every measure is met for it.

## 4. Architecture

The data model is one graph of objects and relationships. The diagram shows the graph
in its context.

![The Functional Data Model in its context](datamodel/context.svg)

- The graph holds the linear structure and the layout's objects, which are placed on
  it (4.4).
- Controllers change the graph, and views read it (4.5).
- Below the graph is the Smart Appliance contract. A **Smart Appliance** is an
  appliance as a field unit reaches it: through a typed interface with a contract.
  Below the contract is the implementation model (4.6).

The design has eight principles. Each names the requirements it serves.

### 4.1 An object is an API with a behavioral contract

*Serves R2, R5, R7.*

The data model is a set of objects. The pattern is that of Matter, a standard for
home IoT devices. The design takes the pattern from Matter and does not use Matter
itself. The Smart Appliances are defined in this pattern
([Smart Appliances](SmartAppliances.md)), and the design applies it to every object in
the data model.

An object has one or more **clusters**. A cluster is one capability that an object
has, and that other kinds of object can also have. A Matter light bulb shows the
pattern: it is an on/off device, a level device and a color device at once, and each
of those is a cluster.

A switch shows the same pattern on a layout. Every switch has a shape: its positions,
and the track that each leads to. The common switch has two positions, normal and
reverse. A three-way switch and a slip switch have more, and a design can state one as
a composition of two-position switches.

A switch has one cluster of its own, which holds what the railroad says about it: who
may ask for its points, how they move, where they are asked to be, where they are, and
whether a train is on them. The motor and the point feedback belong to a second
object, its turnout appliance, which has a cluster of its own. A hand-thrown switch
that no field unit reads has no turnout appliance. Nothing can command it, and it
reports nothing. It is a switch like any other.

An object's entry states what the object is and what it does. The linear structure
(4.4) states what it is connected to, and 4.8 states how an office and a code line use
it.

The [Cluster Reference](clusters/README.Clusters.md) fixes how a cluster is described,
and the data model uses it for every object. A cluster has these parts:

| Part | What it is |
| :--- | :--- |
| Commands | Typed operations that express intent. A command returns nothing. Its result arrives as a changed attribute. |
| Events | Notices of something that happened once: a fault, a button. |
| Attributes | Named properties, each with a type, a persistence class and an access class. |

**The attributes are the state.** The set of an object's attributes is, by definition,
its complete functional state. An attribute's classes say who writes it:

| Classes | Who writes it |
| :--- | :--- |
| `NV config`, with access `VITAL` or `RW` | A designer or a maintainer. A `VITAL` attribute is read at any time and written while the object is in maintenance. |
| `volatile`, with access `RO` | The object alone: from a command, from a report of the world, or from its other attributes. It starts at its restrictive value. |

How and when a running implementation takes new configuration belongs to that
implementation.

The API says what can be asked. The **contract** says what the object promises:

- what is true after each command;
- what the object requires of the objects it depends on;
- what it does when a requirement is not met.

The contract is written as scenarios that use only the object's commands and
attributes, so that each promise can be tested.

The prototype is built for safe operation in the face of failures, and the contract
carries that. An object fails safe: where its state is ambiguous, or an object it
depends on cannot be trusted, it presents its restrictive state and never a permissive
one.

### 4.2 An object owns its facts and its logic

*Serves R4, R7.*

Each fact has one owner: the object that the fact is about. A value that follows from
other values is written only by its owner. An object that needs another object's answer asks that
object.

A change to one kind of object therefore stays inside that kind.

A name is a label, and it is unique on the layout. Nothing is read out of a name.
Railroads name things in different ways: one calls a signal 124EAB, and another calls
one M123.A. What such a name encodes (that the thing is a signal, its direction, its
heads) is stated as attributes and relationships of the object. A name is required
where people or other objects refer to the object. Elsewhere it is optional and serves
the documentation: a crew-only switch or a siding can have one.

A railroad is free to keep a naming practice, such as 815 and 815A for two switches
that move together. The data model states the fact itself: the two are members of a
gang, which is a grouping relationship. An importer that meets such a practice in its
source turns it into the relationship.

### 4.3 A relationship is part of the data model

*Serves R1, R4.*

A relationship is a line between two objects. It has a kind, and it can be followed
from either end. A relationship that has attributes or behavior of its own, or more
than two ends, is an object.

Most of what the data model computes comes from relationships: which signals bound an
interlocking, which method of operation a track is under. The data model holds each relationship
once, and both ends see it.

### 4.4 The linear structure anchors everything

*Serves R1, R3.*

The data model begins with the layout's lines and the locations along them (2.1). This
is the **linear structure**. It follows the geographical progression of the main lines
and branch lines, sidings and industrial spurs. This is how the prototype describes
itself, and it is the first thing a designer knows.

Every other object is placed in relation to it:

- A method of operation is on a stretch of a line (2.2).
- A control point, with its signal masts and its switch, is at a location.
- A designer designates each main track, and names it: MT where there is one, MT1 and
  MT2 where there are two.
- A stretch with more than one main track is one of two things, and the prototype has
  a term for each. **Double track** is two main tracks, each signaled for traffic in
  one direction. **Two main tracks**, or more, are main tracks that are each signaled
  for traffic in both directions.
- Two tracks side by side can also be one main track and a siding. The difference
  from the cases above is how the railroad runs traffic on them: a main track for each
  direction, two main tracks that the dispatcher works with crossovers between them,
  or one main track beside a track used for storage or to pass a station. Only the
  designer can say which.
- Any other track is tied at its switches. A siding is tied at both ends. A spur is
  tied at one end, and its other end is the end of track.
- A switch on a main track states its location. Any other switch is found
  by following ties: it is on a track, and that track is tied back to a main track
  through its own switches. A switch in a yard ladder is placed where its track leaves
  the main track, and then by its order along that track.
- A track other than a main track can state its kind (siding, yard track, spur),
  which says what it is for. The design tool can propose a kind from the shape of the
  track, as a proposal. No method of operation depends on it.
- A line meets other things at a location: a branch, another subdivision, an
  interchange with another railroad, a crossing of another railroad.

All the trackage of a layout is in the data model, including a track that no
dispatcher controls.

A position belongs to a line. It is a line and a place along it: at a location, or
between two locations in their order, with a milepost where one is known. A branch is
a line with positions of its own, and it meets its parent at a location.

The track that one office covers is its **territory**. The office is a CTC machine or
a tower. Within a territory the linear structure gives every view one common axis of
position. An office model board
shows this: its overview and its detailed track diagram are two views, one above the
other and aligned along that axis. Each shows only what the dispatcher works through
that machine.

A branch is seldom on the same machine. It is under DTC or TWC, or under timetable and
train order, or it has a CTC machine and a code line of its own. The same dispatcher
can be responsible for both. A territory therefore belongs to an office, and a
dispatcher can have more than one.

Two territories meet at a boundary, which is at a location and is marked by a signal.
The people on each side are different, and a train is handed from one to the other
there. The safety logic on each side is in its own field units and does not depend on
the handoff.

The switch where a spur leaves a CTC main line is on both diagrams, because it
is powered, locked or dual (2.3). A switch further along the spur that only a crew
works is in the data model and on the builder's plan, and is on neither diagram.

### 4.5 One graph, many users

*Serves R2, R4.*

The objects and their relationships are the data model, and a fact about the layout
is held there and nowhere else. The data model changes all the time. A designer adds,
changes and removes objects and relationships, and operation changes attributes.

Three things change the graph:

- A **controller** turns a person's action into a change. In operation the change is a
  command on an object: a dispatcher's lever, a crew's lever. In the design tool it is
  also the addition, change or removal of an object, a relationship or a configuration
  attribute.
- An **appliance's report** carries a change in the world into the graph: a track
  becomes occupied, or the points reach reverse. No person takes part.
- An **object's own logic** writes its derived values when the values they follow
  from change.

One thing reads the graph:

- A **view** reads attributes and receives events: a track plan, the face of a CTC
  machine, a control and indication chart, a wiring list. A view holds no fact of its
  own.

Validation and each generator are views. A simulation runs the objects as they are. Its
simulated world (4.8) supplies the appliances' reports, and people act on it through
controllers.

A CTC machine is a view and a controller at once.

Each view is defined by a rule that the data model can evaluate. Four views are
defined here:

| View | Shows |
| :--- | :--- |
| Overview | The track in one office's territory that its dispatcher or operator controls or monitors, drawn small to orient a person. |
| Model board | The same track, expanded, with lamps, names and mileposts. |
| Field unit | The track that one field unit manages through its appliances. |
| Everything | All of the data model. It is the basis for the layout's documentation. |

The set of views is open. Appliance views, wiring views and maintainer views are added
in the same way, each by its rule.

### 4.6 Function above the contract, implementation below

*Serves R5, R6.*

An appliance is reached through a typed interface, the Smart Appliance contract. The
Functional Data Model ends at that contract and assumes that every appliance meets it.

The implementation model is below the contract. For each appliance it says how the
contract is met in one place: processor pins and I2C devices, a C/MRI node, JMRI. This
is the pattern known as ports and adapters. The contract is the port, and each
implementation is an adapter.

A simulated appliance is one more adapter. It is the adapter that needs no hardware,
so the implementation model has nothing to say about it. An appliance with no entry in
the implementation model is therefore simulated. A layout whose implementation model
is empty is a simulated layout: the complete Functional Data Model and nothing else.
That it operates is the proof that the Functional Data Model is sufficient.

### 4.7 A design grows in stages

*Serves R3.*

![The data model grows from the linear structure](datamodel/layers.svg)

| Stage | What the designer states |
| :--- | :--- |
| A | The linear structure, with switches where the designer wants stations, industries and branches. |
| B | Methods of operation on the linear structure. |
| C | Detail: signals, switches, sidings, spurs, animation, lighting. |
| D | The implementation model, and from it the wiring and the firmware. |

Stages A to C together are the Functional Data Model, and the design simulates as it
stands after each of them. Stage D adds nothing to it.

An existing layout is imported in the reverse order. The importer finds the linear
structure in its source. Where it cannot, it asks a person.

**A design means what it says.** The data model takes the stated objects and
relationships as they are and simulates them. Three masts in a row are a stretch of
automatic block signals, whether or not the designer meant to put a switch among them.
The simulation then shows a wrong answer, and that is how the designer finds the
omission.

A thin design is therefore more permissive than a detailed one. A signal with no
detection behind it clears into an occupied block. The prototype's history is the
same: the first railroads had no signals and no track circuits, trains collided, and
each new safeguard was added in answer.

Failing safe (4.1) answers a fault in operation. An omission in the design is a
different thing, and findings answer it. An appliance that stops reporting makes the
objects that depend on it restrictive. A track circuit that was never drawn makes
nothing restrictive.

**Validation produces findings. It never stops a simulation.**

- A finding is one of two kinds. A **conflict** is a stated design that breaks a rule
  of the prototype: a switch on a CTC main line with no signals, or one that is
  unlocked and that the dispatcher does not work. A **gap** is a thing that a stated
  object still lacks for one of the goals below: a switch that a dispatcher works,
  with no lever.
- A finding comes with a way forward: a correction that the tool offers, or a stand-in
  that lets the work go on. A stand-in is visible and is listed with its reason.
- A dependency is required only where an object has no meaning without it: a signal
  mast is on a track. Any other dependency is optional. Its absence changes what the
  object does.

**Completeness is measured.** A design that can be simulated is not yet a complete
one, and the two are kept apart. The data model cannot see a thing that the designer
never drew, but it can count what a drawn thing still lacks: a switch with no field
unit, a capability with no Smart Appliance to carry it, a switch that a dispatcher
works with no lever. These are the gaps. They state what remains, and they are not
errors.

Completeness is measured against a goal, and there are at least three:

| Goal | The design is complete enough when |
| :--- | :--- |
| To simulate | Always. A linear structure alone can be simulated. |
| To operate from an office | The rules of 4.8 are met. |
| To build | Every appliance has its place in the implementation model. |

The count of gaps differs for each goal, and a designer sees all three. Each count
says how far the design is from its goal.

### 4.8 One object, seen from the office, the code line and the field unit

*Serves R3, R4, R5.*

A switch is one object in the data model, and it is in three places:

- **In the field unit** it is the switch itself: the object of the catalog, held by the
  safety logic. Below it is its turnout appliance, a Smart Appliance, which moves the
  points and reports them. The switch believes only that report.
- **In the office** there is no switch. There is a lever and there are lamps. These are
  objects of their own, because someone builds, names and wires them.
- **Between the two** there are controls and indications on the code line.

The office never commands a switch. It sends a control, and the field unit decides
whether that control becomes a command.

The field unit is the one place that sees every source of demand: a control from the
code line, and a crew's lever at the field unit or on the fascia. The safety logic
above the switch is therefore the arbiter. It passes to the switch only the demand
that is allowed, and the switch does not know who asks:

| `switch.authorization` | `switch.locked` | The demand that reaches the switch |
| :--- | :--- | :--- |
| `DISPATCHER` | | The code line's control. |
| `DUAL` | `true` | The code line's control. |
| `DUAL` | `false` | The crew's lever. |
| `LOCKED` | `false` | The crew's lever. |
| `CREW` | | The crew's lever. |

The arbiter also refuses a demand that is unsafe, by logic and with no lock. The
logic is that of the AREMA relay circuits, which [Codeline](Codeline.md) states in
full. Where this document and those circuits differ, the circuits are right.

| Locking | The points are not to change while |
| :--- | :--- |
| Detector locking | The OS section is occupied. |
| Route locking | A route over the switch is lined, until its signal is proven at stop. |
| Approach locking | That signal has gone back to stop and a train is on its approach, or the approach is not known to be clear. A time then runs before the points are free. |
| Time locking | That time runs. Where there is no approach circuit, it runs every time. |

The dispatcher's unlock of a switch is refused by the same logic: while a route over
the switch is lined, or a signal over it is not proven at stop.

A switch lock is a different thing. It is a mechanical lock that keeps a crew from
using the hand lever, and the dispatcher's unlock releases it.

A switch is released to a crew when the dispatcher unlocks it. From then until it is
restored:

- The home signals that govern movements over the switch show stop. The safety logic
  lets no signal clear into the place where the crew works.
- A movement over the switch is governed by hand signals and by the dispatcher's
  permission. The dispatcher gives that crew authority to pass the signal at stop at
  that location.
- The signals stay at stop until the crew restores the switch, secures it, and reports
  clear to the dispatcher.

The designer states who works a switch, as `switch.authorization`. It is an explicit
choice among four, and the drawing has a switch symbol for each. Each choice fixes
what the dispatcher states and what a crew states:

| Authorization | The dispatcher states | A crew states |
| :--- | :--- | :--- |
| `DISPATCHER` | Normal or reverse. | Nothing. |
| `LOCKED` | Normal or unlocked. | Normal or reverse. *Optional:* an unlock request. |
| `DUAL` | Normal, reverse or unlocked. | Normal or reverse. *Optional:* an unlock request. |
| `CREW` | Nothing. | Normal or reverse. |

The field unit lets a crew's lever work on a locked or a dual-control switch only
while the dispatcher states unlocked.

A dual-control switch differs from the others in that the dispatcher states one of
three things. The office gives the third with a second lever beside the switch lever,
and the code line carries a control and an indication for it.

The crew asks for the unlock, and the dispatcher answers. Operators who use a radio or
a telephone, or who call across the room, need no lever or lamp for that. An owner who
wants the request in band adds a request lever and an "authorized" lamp on the fascia.
They are the same for a locked and for a dual-control switch, and the code line then
carries the request as an indication.

An appliance is defined by what it promises, whatever is behind it. An appliance that
promises nothing to a field unit is still an appliance: a hand-thrown switch with no
point feedback and no detection is one, and so are the lights of the layout room. It
meets its contract, which toward a field unit is empty.

Only some capabilities are worked from the office: the points of a powered switch, an
absolute signal, the maintainer call, and selected trackside appliances such as alarms
and OS track circuits. Who uses a capability decides what the data model must hold for
it:

- Every capability that a dispatcher controls or monitors has a lever or a lamp in the
  office, a control or an indication on the code line, and a Smart Appliance reachable
  from a field unit.
- Every capability that a crew controls or monitors through a field unit has a lever
  or a lamp at the field unit or on the fascia, and a Smart Appliance reachable from a
  field unit.
- An appliance that both work, such as a locked or a dual-control switch, has one
  Smart Appliance, and both use it.
- An appliance with no such capability needs none of these.

For a switch, by `switch.authorization`:

| Authorization | In the office | On the code line | At the field unit or on the fascia | `Appliance:TURNOUT` |
| :--- | :--- | :--- | :--- | :--- |
| `DISPATCHER` | A switch lever, and lamps for normal and reverse. | Controls for normal and reverse. Indications for normal and reverse. | Nothing. | One, with a motor. |
| `DUAL` | The same, and a second lever and lamp for unlocked. | The same, and a control and an indication for unlocked. | A crew's lever and lamps. *Optional:* a request lever and an "authorized" lamp. | The same one. Both use it. |
| `LOCKED` | A lock lever and a lamp. | A control and an indication for unlocked. | The lock. With a motor, a crew's lever and lamps. *Optional:* a request lever and an "authorized" lamp. | One. |
| `CREW`, operation not `MANUAL` | Nothing. | Nothing. | A crew's lever and lamps. | One, with a motor. |
| `CREW`, `MANUAL` | Nothing. | Nothing. | Nothing. | One with no motor, if a field unit reads the points. Otherwise none. |

Where the points of a switch are is a fact of the world. On a built layout the world
is the layout, and the data model holds that fact only where a turnout appliance
reports it. Safety logic uses that report alone.

A simulation has no layout, so it supplies a **simulated world**: points that are
somewhere and trains that are somewhere. Every switch has simulated points there,
whatever clusters it has. The simulated world is on the far side of the appliance
contract, where the physical points are on a built layout:

| | Built layout | Simulation |
| :--- | :--- | :--- |
| Powered switch | The turnout appliance moves a machine and reports the points. | The turnout appliance moves the simulated points and reports them. |
| Hand-thrown switch | A hand moves the points, and nothing reads them. | A simulated hand moves the simulated points, and nothing reads them. |

The simulated world is no part of the switch's clusters. The object that is simulated
and the object in a field unit therefore stay one definition. The definition of the
simulated world is out of scope for this document.

Validation uses these rules to report what is missing. The generators use them to
produce the code line's controls and indications and the face of the machine from the
appliances, so that nobody states them a second time.

The object that the design tool simulates and the logic that runs in a field unit
follow one definition of clusters and contract. A scenario that passes in simulation
is therefore a true statement about the firmware.

## 5. Tests

The principles of section 4 are applied through seven tests. A disagreement about what
the data model means is settled by the test for its question. A new idea fits the
design when it passes every test that applies to it.

| # | Question | Test |
| :--- | :--- | :--- |
| T1 | Is it an object, a cluster or an attribute? | It is an **object** if the prototype names it and it has relationships of its own. It is a **cluster** if it is a capability that more than one kind of object can have. It is an **attribute** if it is one fact about one object. |
| T2 | Is a relationship an object? | Yes, if it has an attribute or behavior of its own, or more than two ends (4.3). |
| T3 | Is a fact functional or implementation? | Replace the hardware with a simulation. If the fact is still true, it is functional (4.6). |
| T4 | Which object owns a fact? | The object that a railroader would ask. If the fact can change while that object stays the same, the owner is wrong (4.2). |
| T5 | Which class of attribute is a value? | Every value of an object is an attribute (4.1). It is **configuration** (`NV config`) if a designer or a maintainer chooses it and no command changes it. It is **volatile** and `RO` if it changes in operation, by a command or by a report of the world, or if it follows from other attributes. Then only the object writes it. |
| T6 | Is it data model or view? | If two presentations must agree about it, it is data model. If one presentation can differ, it belongs to that view (4.5). |
| T7 | What is it called? | By the prototype's term where one exists. A term of this project is defined by its function where it first appears. |

## 6. Glossary

Terms that a section above defines are listed with the section. The others are defined
here.

### 6.1 Words for a request and for its answer

The document uses three words for a request and three for an answer. Each belongs to
one place in command and control (2.4).

| Word | Meaning |
| :--- | :--- |
| Demand | What a dispatcher or a crew asks for: these points reverse, this signal cleared. |
| Control | A dispatcher's demand as the code line carries it from the office to a field unit. |
| Command | What changes an object's attributes (4.1). A field unit sends commands to its appliances. |
| State | The attributes of an object as they are now. An appliance reports its state. |
| Indication | State as the code line carries it from a field unit to the office. |
| Event | The notice that an attribute changed (4.1). |

### 6.2 Terms of the prototype

| Term | Meaning |
| :--- | :--- |
| Absolute signal | See 2.3. |
| Aspect | What a signal shows to a train: the colors or positions of its heads. |
| Automatic block signal (ABS) | A signal that the track circuits ahead of it work, with no person. It protects a block and gives no authority (2.2). |
| Block | A length of track with defined limits, which signals or a dispatcher's authority govern as one piece. |
| Control point, interlocking, home signal | See 2.3. |
| Crossover | Two switches and a short track that join two tracks side by side. |
| Double track, two main tracks | See 4.4. |
| Fascia | The front face of a layout's benchwork. Levers and lamps for a crew are mounted on it, beside the track they work. |
| Gang | Switches that move together on one demand. Each has its own turnout appliance, and the gang is proven at a position only when every member is (4.2). |
| Grade signal | A permissive automatic block signal that carries a "G" plate, the grade marker. A train may pass it at stop without first stopping, at restricted speed. It spares a heavy train a stop on a grade, where it could stall or break in two on starting. |
| Head | One lamp unit of a signal mast. A mast has one head or several. |
| Interchange | A track where two railroads, or two divisions, hand cars to each other. |
| Location, line, main line, main track | See 2.1. |
| Lock | A device that holds the points of a switch against a crew until the dispatcher releases it. A switch that has one is a locked switch (2.3). |
| Maintainer call | A lamp at a field unit's location that the dispatcher lights to call the signal maintainer. |
| Method of operation | See 2.2. |
| OS section | The track circuit over the switch at a control point. The office sees when a train is on it. The letters come from "on sheet": a station recorded a passing train's number and time on its sheet and reported them to the dispatcher by telegraph. Under CTC there is no sheet, and a train "on the switch" at a control point gives the office the same knowledge. |
| Permissive signal | A signal that a train may pass at stop, after stopping, at restricted speed. |
| Restricted speed | A speed at which a train can stop short of another train, a broken rail, an open switch or an obstruction. |
| Powered, locked and dual switch | See 2.3. |
| Restrictive, permissive | Of two states, the restrictive one allows less. A signal at stop is restrictive. A signal at clear is permissive. |
| Signal mast | A post beside the track that carries a signal's heads. "Signal" and "signal mast" name the same object in this document. |
| Station | A place that the timetable names. This document says location. |
| Subdivision | A part of a railroad's line with its own timetable and mileposts. |
| Timetable | The railroad's publication that names its stations, designates its main tracks and states the method of operation of each stretch. |
| Track circuit | The means by which the track detects a train on it. A track circuit covers one length of track and reports it occupied or clear. "Detection" and "detector" refer to it. |
| Vital logic | The prototype's name for the safety logic in the field (2.4). |
| Yard, yard limits | See 2.2. |
| Yard ladder | A track from which the tracks of a yard leave in turn, one switch after another. |

### 6.3 Terms of this project

| Term | Meaning |
| :--- | :--- |
| Appliance, Smart Appliance | See 2.4, section 4 and 4.8. |
| Animation | Scenery on a layout that moves or lights, such as crossing gates. |
| Control and Indication Chart | The table that assigns each control and each indication of one field unit to its place on the code line. The prototype also calls it a code assignment chart, a step assignment chart or a function assignment table, by the kind of code line. |
| C/MRI, JMRI, I2C | Three ways to reach hardware, named in 4.6 as examples. C/MRI is an interface system for model railroads, JMRI is a program that operates one, and I2C is a wiring bus between chips. |
| Cluster, attribute, command, event, contract | See 4.1. |
| Conflict, gap, finding, stand-in | See 4.7. A stand-in is a thing that the design tool supplies in place of one the design lacks, such as an on-screen lever for a switch that has none. |
| Field unit, office, code line | See 2.4. |
| Frame | One complete message on the code line. |
| Host | A computer that runs the design tool or a simulation, as opposed to the processor of a field unit. |
| Linear structure, territory, position | See 4.4. |
| Model board | The panel of a CTC machine that carries the track diagrams and their lamps (4.4). |
| Office unit | The equipment of an office: a CTC machine, or its equivalent on a screen. |
| Reference layout | The layout that measures this design (section 3): SPCoast, a model of the Southern Pacific's Coast Line from Gilroy to Watsonville. |
| Scenario | A test that operates a layout, or part of one, in simulation and checks what happens. |
| Simulated world | See 4.8. |
| Studio | The design tool. |
| View, controller | See 4.5. |
