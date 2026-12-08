[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ Data Model**
---

# The Functional Data Model: Design

**Status: draft.** Sections 1 to 6 are the spine of the design. The catalog of
objects and the other parts in section 7 are written against the spine and do not
exist yet. The prototype definitions in section 2 are the owner's. The engineering
argument in sections 3 to 6 is Claude's proposal and stands until the owner overrules
it.

## 1. Purpose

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

It describes the Functional Data Model only. The form of the model in the filesystem
is fixed after the data model is defined. Other documents describe the implementation model
and the design tool.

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

A **line** is a main line or a branch line. Along a line the railroad names
**locations**. A location is a place name (San Jose, Gilroy), often the name of a
building or of a railroad presence there. Positions along a line are measured by
mileposts.

This document uses one small example throughout: a single main line with one passing
siding at the location Alder.

![The running example: Alder siding](datamodel/example.svg)

### 2.2 Authority and regimes

A train occupies main track only with authority. The rulebook gives several ways to
grant authority, and this document calls each a **regime**.

The [General Code of Operating Rules](https://en.wikipedia.org/wiki/General_Code_of_Operating_Rules)
(GCOR) is a widely used U.S. railroad operating rulebook. It sets safety and
operational standards for train movement, signaling, switching and dispatching. The
rule numbers below are GCOR's.

| Regime | GCOR rules | How a train gets authority |
| :--- | :--- | :--- |
| TT&TO, timetable and train order | "Rules for Movement by Train Orders", removed in the Second Edition (1989) | From the timetable's schedule, changed by train orders from the dispatcher. |
| CTC, centralized traffic control | 10.0 | From signals that a dispatcher controls. |
| DTC, direct traffic control | 16.0 | From the dispatcher by voice, for named blocks. |
| TWC, track warrant control | 14.0 | From the dispatcher by a warrant between named points. |
| Current of traffic | 9.14 | On double track, by moving in the assigned direction under block signals. |
| Yard and industry track | 6.28 | None is needed. On track other than main track a train moves prepared to stop. |

DTC and TWC entered North American rulebooks from the late 1970s to the mid-1980s.
They are radio-based alternatives to timetable and train order operation.

All track is under some regime. The railroad assigns a regime to a stretch of a line
between two locations, and every track in that stretch, single or double, is under it.

A regime is stated by intent. It is never read from the shape of the track. A designer
can give a spur or an industry track a regime of its own, and many do.

![Regimes along a line](datamodel/regimes.svg)

In DTC or TWC territory there can be automatic block signals. They give safety, not
authority.

### 2.3 Control points and interlockings

- A **control point** is one point where absolute signals control traffic. An absolute
  signal at stop is one that a train is not allowed to pass, even after it has
  stopped. A grade signal or a permissive signal allows a train to pass it after
  stopping.
- An **interlocking** is one or more related control points. One control point alone
  is an interlocking.
- Both take their names from locations, so that crews and the dispatcher can say
  exactly where an instruction takes force. The passing siding at Alder has two
  control points, "Alder North" and "Alder South".

The limits of an interlocking are set by its **home signals**: the absolute signals
that protect the routes into and through its trackwork. In the simplest case they are
the three signals around one switch.

![Interlocking limits set by home signals](datamodel/interlocking.svg)

Any switch on a main line under CTC has signals, even where only a crew works the
switch.

### 2.4 Command and control

Before there were remote dispatchers, a tower operator controlled an interlocking
directly, with levers that moved the semaphore blades and the switch points. The
mechanical bed that held the levers also held gears, sliding bars and stops. These
interlocked the levers and prevented an unsafe action, and they gave the interlocking
its name.

Relay logic let the levers and the interlocking logic be separated by distance. The
levers moved to a CTC machine, and a code line connected them to a field bungalow that
held the safety logic.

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
| R3 | **Usable when partial.** A design validates and simulates at every stage of its growth. What conflicts is reported, with a way forward. | "design tool" | The running example (2.1) simulates after each stage of 4.7. |
| R4 | **Single source.** Every artifact is generated from the data model, and each fact is in the data model once. | "generate derivative artifacts" | Each artifact is produced through the objects' APIs. No fact of the reference layout is given twice. |
| R5 | **One definition, host and field.** The object that the design tool simulates and the object that runs in a field unit have the same definition. | "firmware source code" | One set of scenarios passes against both. |
| R6 | **Independent of implementation.** The Functional Data Model states nothing about a physical device. | "a Functional Data Model ... and an implementation model" | A change of implementation changes no functional object. |
| R7 | **Extensible by rule.** A new kind of thing is added without a change to the kinds that exist. | "functional objects that combine an API with a behavioral contract" | A new kind of appliance is added, and no existing definition changes. |

Limits that the design does not cross:

- **The Functional Data Model says what, never how.** It states positions and
  aspects. A bit, a level or a pin is how one device carries them, and it belongs to
  the implementation model.
- **Safety logic acts on what an appliance reports.** It does not act on what was
  commanded.

The Functional Data Model is done when every measure is met for the reference layout,
SPCoast from Gilroy to Watsonville.

## 4. Architecture

The design has eight principles. Each names the requirements it serves.

### 4.1 An object is an API with a behavioral contract

*Serves R2, R5, R7.*

The data model is a set of objects, in a pattern inspired by the Matter IoT system.
An object has one or more **clusters**. A cluster is one capability that an object
has, and that other kinds of object can also have. A Matter light bulb shows the
pattern: it is an on/off device, a level device and a color device at once, and each
of those is a cluster.

Each cluster has:

- **attributes**, which are its state;
- **commands**, which change its attributes;
- **events**, which tell others that an attribute changed.

The design takes the pattern from Matter and does not use Matter itself. The Smart
Appliances follow the pattern already ([Smart Appliances](SmartAppliances.md)), and
this design extends it to every object in the data model.

The API says what can be asked. The **contract** says what the object promises:

- what is true after each command;
- what the object requires of the objects it depends on;
- what it does when a requirement is not met.

The prototype is built for safe operation in the face of failures, and the contract
carries that. An object fails safe: where its state is ambiguous, or an object it
depends on cannot be trusted, it presents its restrictive state and never a permissive
one.

### 4.2 An object owns its facts and its logic

*Serves R4, R7.*

Each fact has one owner: the object that the fact is about. A value that follows from
other values is an attribute that only its owner writes. An object that needs another
object's answer asks that object.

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
from either end. A relationship that has attributes or behaviour of its own is an
object.

Most of what the data model computes comes from relationships: which signals bound an
interlocking, which regime a track is under. The data model holds each relationship once,
and both ends see it.

### 4.4 The linear structure anchors everything

*Serves R1, R3.*

The data model begins with the layout's lines and the locations along them (2.1). This
is the **linear structure**. It follows the geographical progression of the main lines
and branch lines, sidings and industrial spurs.

Every other object is placed in relation to it:

- A regime is on a stretch of a line, and all track is under some regime (2.2).
- A control point, with its signal masts and its switch, is at a location.
- Between one control point and the next, the line is one or more tracks side by side:
  single, double or triple track. A stretch of the line states that count.
- Any other track is tied at its switches, and a switch has a position on the line. A
  siding is tied at both ends. A spur is tied at one end, and its other end is the end
  of track.
- A track states its kind (siding, yard track, spur), which says what it is for. That
  two tracks belong side by side is stated in this way, by intent. It is not computed
  from their positions.
- A line meets other things at a location: a branch, another subdivision, an
  interchange with another railroad, a crossing of another railroad.

All the trackage of a layout is in the data model, including a track that no office
controls. The linear structure gives every view one common axis of position. An office
model board shows this: its overview and its detailed track diagram are two views,
one above the other and aligned along that axis. Each shows only what the dispatcher
interacts with, so a spur whose switches only a crew works is in the data model and on
the builder's plan, and is on neither diagram.

This is how the prototype describes itself, and it is the first thing a designer
knows.

### 4.5 One graph, many users

*Serves R2, R4.*

![The Functional Data Model in its context](datamodel/context.svg)

The objects and their relationships are the data model, and a fact about the layout
is held there and nowhere else. The data model changes all the time. A designer adds,
changes and removes objects and relationships, and operation changes attributes. Every
change goes through a controller, and every reader is a view:

- A **controller** turns a person's action into a change of the graph. In operation
  the change is a command on an object: a dispatcher's lever, a crew's lever. In the
  design tool it can also add or remove an object or a relationship.
- A **view** reads attributes and receives events: a track plan, the face of a CTC
  machine, a chart, a wiring list. A view holds no fact of its own.
- Validation, simulation and each generator are views or controllers of the same
  graph.

A CTC machine is a view and a controller at once.

The set of views is open: appliance views, wiring views and maintainer views will join
the ones named here. Each view is defined by a rule that the data model can evaluate.
Four are known now:

| View | Shows |
| :--- | :--- |
| Overview | The track that one office's dispatcher controls or monitors, drawn small to orient a person. |
| Model board | The same track, expanded, with lamps, names and mileposts. |
| Field unit | The track that one field unit manages through its appliances. |
| Everything | All of the data model. It is the basis for the layout's documentation. |

### 4.6 Function above the contract, implementation below

*Serves R5, R6.*

An appliance is reached through a typed interface, the Smart Appliance contract. The
Functional Data Model ends at that contract and assumes that every appliance meets it.

The implementation model is below the contract. For each appliance it says how the
contract is met in one place: processor pins and I2C devices, a C/MRI node, JMRI. This
is the pattern known as ports and adapters. The contract is the port, and each
implementation is an adapter.

A simulated appliance is one more adapter. A simulated layout is therefore the
complete Functional Data Model with an empty implementation model, and it is the proof
that the functional model is sufficient.

### 4.7 A design grows in stages

*Serves R3.*

![The data model grows from the linear structure](datamodel/layers.svg)

- **A.** The linear structure, with switches where the owner wants stations,
  industries and branches.
- **B.** Regimes on the linear structure.
- **C.** Detail: signals, switches, sidings, spurs, animation, lighting.
- **D.** Stages A to C are the Functional Data Model. Each simulates as it stands.
- **E.** The implementation model, and from it the wiring and the firmware.

A design means what it says. The data model takes the stated objects and
relationships as they are and simulates them. A design that can be simulated is not
yet a complete one, and the two are kept apart.
Three masts in a row are a stretch of automatic block signals, whether or not the
designer meant to put a switch among them. The simulation then shows a wrong answer,
and that is how the designer finds the omission.

A thin design is therefore more permissive than a detailed one. A signal with no
detection behind it clears into an occupied block. The prototype's history is the
same: the first railroads had no signals and no track circuits, trains collided, and
each new safeguard was added in answer.

Validation produces findings. It never stops a simulation.

- A finding is a conflict between stated facts: a rule of the prototype that is broken
  (a switch on a CTC main with no signals), or a rule of 4.8 that is unmet (a switch
  that a dispatcher works, with no lever).
- A finding comes with a way forward: a correction that the tool offers, or a stand-in
  that lets the work go on. A stand-in is visible and is listed with its reason.
- A dependency is required only where an object has no meaning without it: a signal
  mast is on a track. Any other dependency is optional. Its absence changes what the
  object does.

Completeness is measured. The data model cannot see a thing that the designer never
drew, but it can count what a drawn thing still lacks: a switch with no field unit, an
appliance with no Smart Appliance behind it, a switch that a dispatcher works with no
lever. A linear structure alone can be simulated, and the count says how far it is from
a layout that can be built. These are findings too. They state what remains, and they
are not errors.

Failing safe (4.1) is about a fault in operation, and an omission in the design is a
different thing. An appliance that stops reporting makes the objects that depend on it
restrictive. A track circuit that was never drawn makes nothing restrictive.

An existing layout is imported in the reverse order. The importer finds the linear
structure in its source. Where it cannot, it asks a person.

### 4.8 One object, seen from the office, the code line and the field

*Serves R3, R4, R5.*

A switch is one object in the data model. What it is depends on where one stands:

- From the field it is a Smart Appliance. The field unit commands it and reads its
  state.
- From the office it is a lever and lamps. These are objects of their own, because
  someone builds, names and wires them. Each has a relationship to the appliance it
  works.
- Between the two it is controls and indications on the code line.

Only some appliances are worked from the office: powered switches, absolute signals,
the maintainer call and selected trackside appliances such as alarms and OS track
circuits. Who works an appliance decides what the data model must hold for it:

- Every appliance that a dispatcher controls or monitors has levers and lamps in the
  office, controls and indications on the code line, and a Smart Appliance reachable
  from the field.
- Every appliance that a crew controls or monitors has levers and lamps at the field
  unit or on the fascia, and a Smart Appliance reachable from the field.
- An appliance that both work, such as a locked or a dual-control switch, has one
  Smart Appliance, and both use it.
- An appliance that is worked entirely by hand and that no field unit drives or reads
  has none of these. A switch with no detection and no point feedback is one, and so
  are the lights of the layout room. Such a thing can be in the data model as a detail
  of the design. The rules above pass over it.

Validation uses these rules to report what is missing. The generators use them to
produce the code line's controls and indications and the face of the machine from the
appliances, so that nobody states them a second time.

The object that the design tool simulates and the logic that runs in a field unit
follow one definition of clusters and contract. A scenario that passes in simulation
is therefore a true statement about the firmware.

## 5. Tests

These tests settle a disagreement and judge a new idea.

| # | Question | Test |
| :--- | :--- | :--- |
| T1 | Is it an object, a cluster or an attribute? | It is an **object** if the prototype names it and it has relationships of its own. It is a **cluster** if it is a capability that more than one kind of object can have. It is an **attribute** if it is one fact about one object. |
| T2 | Is a relationship an object? | Yes, if it has an attribute or behaviour of its own, or more than two ends. |
| T3 | Is a fact functional or implementation? | Replace the hardware with a simulation. If the fact is still true, it is functional. |
| T4 | Which object owns a fact? | The object that a railroader would ask. If the fact can change while that object stays the same, the owner is wrong. |
| T5 | Is an attribute given, state or computed? | **Given**: a designer chooses it, and it does not change in operation. **State**: it changes in operation, by command. **Computed**: it follows from other values, and only its owner writes it. A computed value is never given. |
| T6 | Is it data model or view? | If two presentations must agree about it, it is data model. If one presentation can differ, it belongs to that view. |
| T7 | What is it called? | By the prototype's term where one exists. A term of this project is defined by its function where it first appears. |

## 6. Design Questions

These are the questions that the first draft of the spine left open. Each is now decided or closed, and none is open. They become decision records (section 7).

| # | Question | Outcome |
| :--- | :--- | :--- |
| Q1 | What ties a piece of track to the linear structure? | **Decided (4.4).** Its switches. A switch has a position on the line, and a track is tied where its switches are. Kind and side-by-side are stated by intent. |
| Q2 | Is the object in the design tool the object in the field unit? | **Decided (4.8).** One definition of clusters and contract serves both. The office does not hold the appliance; it holds the levers and lamps that work it. |
| Q3 | Can a given value change during an object's life? | **Closed: out of scope.** The data model says only that no command changes a given value (T5). How and when a realization takes new given values is a matter for that implementation. |
| Q4 | How is an object named? | **Decided (4.2).** A name is a label, unique on the layout. Nothing is read out of it; what it would encode is stated as attributes and relationships. |
| Q5 | What does an object do when another is absent or at fault? | **Decided.** Absent: the design means what it says, and validation reports conflicts without stopping simulation (4.7). At fault in operation: the object fails safe (4.1). |

## 7. Parts Not Yet Written

| Part | Contents |
| :--- | :--- |
| The objects | Each kind of object, with its clusters, its contract and its relationships: line, location, track, regime, control point, interlocking, switch, signal, track circuit, office unit, code line, field unit. |
| Flows | How a demand becomes a command, a changed attribute and an event, and what happens when a step fails. |
| Decision records | Each choice, the alternatives and the reason. |
| Form in the filesystem | How the data model is stored. It follows the data model. |
