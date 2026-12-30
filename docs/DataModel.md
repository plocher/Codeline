[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ Data Model** · [Objects](DataModelObjects.md) · [Layout File](FileForm.md) · [Glossary](Glossary.md)
---

# The Functional Data Model

<details>
<summary>Contents</summary>

- [1. What the Data Model Is](#1-what-the-data-model-is)
- [2. The Objects](#2-the-objects)
- [3. The Relationships](#3-the-relationships)
  - [3.1 A relationship is part of the data model](#31-a-relationship-is-part-of-the-data-model)
  - [3.2 The graph has four levels](#32-the-graph-has-four-levels)
  - [3.3 Level 1: the main line schematic](#33-level-1-the-main-line-schematic)
  - [3.4 Level 2: the track work](#34-level-2-the-track-work)
  - [3.5 Level 3: the office and the field](#35-level-3-the-office-and-the-field)
  - [3.6 Level 4: the implementation](#36-level-4-the-implementation)
- [4. The Form of an Object](#4-the-form-of-an-object)
  - [4.1 An object is an API with a behavioral contract](#41-an-object-is-an-api-with-a-behavioral-contract)
  - [4.2 An object owns its facts and its logic](#42-an-object-owns-its-facts-and-its-logic)
  - [4.3 What changes the data model, and what reads it](#43-what-changes-the-data-model-and-what-reads-it)
  - [4.4 The form in the filesystem](#44-the-form-in-the-filesystem)
- [5. Requirements](#5-requirements)
- [6. Tests](#6-tests)

</details>

## 1. What the Data Model Is

Codeline's data model is the set of railroad objects that a layout is made of, and the
relationships between them.

- The **objects** are the line, the location, the section, the switch, the signal and
  the others of section 2. Each is defined by its attributes, which are its complete
  state, by its commands and events, and by scenarios that state its behavior.
- The **relationships** say what is joined to what. They start from the lines and
  their locations (section 3).

The data model is the **Functional Data Model**: it says what a thing does. A second
model, the **implementation model**, says how it does it, by relating each object to
the physical devices, sensors and actuators on the layout. The data model ends at the
Smart Appliance contract, and the implementation model is below it ([Codeline](Codeline.md) 6).

![The Functional Data Model in its context](datamodel/context.svg)

Three words are kept apart:

- The **layout** is the model railroad that is designed and built.
- The **prototype** is the full-size railroad whose operation the layout follows.
  "Railroad" alone means the prototype's practice, which the layout shares.
- The **data model** is short for the Functional Data Model.

The word "model" is not used alone.

This document is the authority on the data model. It is used to settle a disagreement
about what the data model means, and to judge whether a new idea fits it. Section 6
gives the tests for both.

| Part of the data model | Where it is |
| :--- | :--- |
| What it is, its relationships, the form of an object, its requirements and tests | This document. |
| Each object | [Objects](DataModelObjects.md). |
| Flows: how a demand becomes a command, a changed attribute and an event, and what happens when a step fails | Not written. |
| The form in the filesystem | [The Layout File](FileForm.md), with [CP Corporal](examples/corporal.design.json) as the worked example. Section 4.4 is its summary. |

| About the data model | Where it is |
| :--- | :--- |
| The prototype's terms that the data model uses | [Background](Background.md) 5. |
| How the design tool shows a design, grows it in stages and validates it | [Studio](Studio.md) 5 and 6. |
| How the office, the code line and a field unit use the objects | [Codeline](Codeline.md) 6 and 7. |
| The terms of the project | [Glossary](Glossary.md). |

## 2. The Objects

| Object | What it is | Entry |
| :--- | :--- | :--- |
| Layout | The whole model railroad: its name, its railroad, region, era and rulebook, the direction words of its timetable, and its subdivisions. | [`Object:LAYOUT`](DataModelObjects.md#25-objectlayout) |
| Subdivision | A route of a railroad with a timetable of its own, used for dispatching: what holds on its track where nothing else is stated, and whatever differs from the layout. A branch, a yard or an industrial lead can be a subdivision of its own. | [`Object:SUBDIVISION`](DataModelObjects.md#26-objectsubdivision) |
| Line | A line of a subdivision: its locations in order, its stations, its equations, its bands and its annotations. | [`Object:LINE`](DataModelObjects.md#27-objectline) |
| Band | A value from one point of a line to another: the main tracks, the method of operation, the passenger speed or the freight speed of that stretch (3.3). | [`Object:BAND`](DataModelObjects.md#18-objectband) |
| Annotation | A named thing along a line that a view draws and no logic reads: a tunnel, a river, a highway. | [`Object:ANNOTATION`](DataModelObjects.md#20-objectannotation) |
| Location | A named point of a line, at a distance from the line's origin. Whatever needs a point refers to one (3.3). | [`Object:LOCATION`](DataModelObjects.md#28-objectlocation) |
| Station | An item of the timetable and of the dispatcher, at a location. Strictly it is a control point or an interlocking, and it may have a passenger station or a freight depot. | [`Object:STATION`](DataModelObjects.md#29-objectstation) |
| Platform | Where passengers board, beside one section or between two. It belongs to a station. | [`Object:PLATFORM`](DataModelObjects.md#30-objectplatform) |
| Place | A named collection of objects, which refers to a location (3.4). | [`Object:PLACE`](DataModelObjects.md#31-objectplace) |
| Group | A named set of objects that a designer handles as one. Groups nest, and no logic reads them. | [`Object:GROUP`](DataModelObjects.md#32-objectgroup) |
| Validation check | A rule that a design is checked by. It can be enabled or disabled (4.3). | [`Object:VALIDATION_CHECK`](DataModelObjects.md#36-objectvalidation_check) |
| Finding | What a validation check says of one object. It is derived (4.3). | [`Object:FINDING`](DataModelObjects.md#37-objectfinding) |
| Tag | A row of the layout's table of tags: a word that an object can carry, and what it means (3.3). | [`Object:TAG`](DataModelObjects.md#35-objecttag) |
| Layer | A row of the layout's table of layers: what an object is drawn on. It serves drawing and filtering. | [`Object:LAYER`](DataModelObjects.md#38-objectlayer) |
| Recipe | A saved show and hide of Studio. No logic reads it. | [`Object:RECIPE`](DataModelObjects.md#39-objectrecipe) |
| Section | The rails between two joints: the track between two switches, a siding, an industry track. It is the edge of the track graph (3.4). | [`Object:SECTION`](DataModelObjects.md#33-objectsection) |
| Equation | A point of a line where the count of distance steps from one figure to another. | Not written as an entry. It is a type of [`Object:LINE`](DataModelObjects.md#27-objectline). |
| Insulated joint (IRJ) | A joint that is insulated. Track circuits end at it. It states what is installed at it: its masts, its detector, its location (3.4). | Not written. |
| Crossing | Two tracks that cross at grade and do not connect. | [`Object:CROSSING`](DataModelObjects.md#19-objectcrossing) |
| Edge | Where the layout's track stops, and what is beyond: nothing, a subdivision of the layout, or what the designer has not stated (3.4). | [`Object:EDGE`](DataModelObjects.md#42-objectedge) |
| Method of operation | The way authority is granted on a stretch of a line. It is a band. The subdivision states what holds where no band does. | [`Object:BAND`](DataModelObjects.md#18-objectband) |
| Switch | A railroad track switch. | [`Object:SWITCH`](DataModelObjects.md#2-objectswitch) |
| Derail | A device that puts a car off the rails before it can foul another track. It is independent, or it follows a switch. | [`Object:DERAIL`](DataModelObjects.md#3-objectderail) |
| Switch lock | A lock that keeps a crew from the hand lever of a switch until the dispatcher unlocks it. | Not written. |
| Gang | Switches that move together on one demand. The leader's ID stands for the set; the safety logic treats the set as one switch ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). | Not written as an entry. |
| Signal | The signal masts of one place that are asked for together: a demand of left, right or stop, a time element, and its masts. A dispatcher asks an absolute signal. An automatic block signal has one route with no switches for each mast, and follows the H and D of the block in front. | [`Object:SIGNAL`](DataModelObjects.md#11-objectsignal) |
| Signal mast | A post beside the track that carries heads and governs movement in one direction: its kind, its signal, its direction and its heads. It stands at an insulated joint. | [`Object:MAST`](DataModelObjects.md#40-objectmast) |
| Track circuit | One detector, and the track that it covers: everything between its insulated joints, or the spot of an optical detector. One that covers a switch, at least to its fouling points, is an OS section. | [`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit) |
| Block | One track circuit or more, reported to the dispatcher as one: occupied or vacant (`829T1`). | [`Object:BLOCK`](DataModelObjects.md#34-objectblock) |
| Authority block | The unit of a grant of authority: the track between block signals, a named DTC block, the limits of a track warrant. | Not written. |
| Automatic block | Two or more blocks of signaled main track between two ends, as one named unit: its ends, track circuits, permissive masts and switches. It grants no authority. | [`Object:AUTOMATIC_BLOCK`](DataModelObjects.md#16-objectautomatic_block) |
| Route | The signal-protected track from one signal mast to the next: its sections, each with a signal, its switches, locks and track circuits, and the H and D from what is in front. | [`Object:ROUTE`](DataModelObjects.md#12-objectroute) |
| Control point | A point on the railroad that is controlled with signal authority. Each absolute signal is one, with the switches that it governs. An interlocking is one control point, or several that are managed as a unit. On a US&S machine each control point is a station: one column, with its CODE button. | Not written. |
| Interlocking | One or more related control points, and the safety logic that works them. | [`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking), for a switch. The requirements that need a route have their features in `Object:ROUTE`. |
| Field unit | The holder of the safety logic and the local logic for one or more interlockings. | [`Object:FIELD_UNIT`](DataModelObjects.md#15-objectfield_unit) |
| Code line | The controls and the indications between an office and its stations, and the status of each end. | [`Object:CODE_LINE`](DataModelObjects.md#14-objectcode_line) |
| Office | A CTC machine, with its territory. | [`Object:OFFICE`](DataModelObjects.md#13-objectoffice) |
| Processor | The computer that offices and field units run on, with its I/O. | [`Object:PROCESSOR`](DataModelObjects.md#21-objectprocessor) |
| House | The bungalow at a control point, with its location on the line. | [`Object:HOUSE`](DataModelObjects.md#22-objecthouse) |
| Sign | A post beside the track with something for a train to read, such as a speed limit. It stands at a location, for one direction of travel. | [`Object:SIGN`](DataModelObjects.md#41-objectsign) |
| Transport | What carries messages to and from a processor, and the encodings that bind the code line and the appliance API to it. | [`Object:TRANSPORT`](DataModelObjects.md#23-objecttransport) |
| Lever, lamp | What a dispatcher or a crew works and sees, in the office or on the fascia. | Five controls are written, from [`Object:SWITCH_CONTROL`](DataModelObjects.md#4-objectswitch_control) to [`Object:CODE`](DataModelObjects.md#8-objectcode). A lamp alone is [`Cluster:LAMP`](clusters/README.Clusters.md#clusterlamp). A contact alone, or a lever that belongs to no control, is [`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever). |

The list is the present one. A new kind of object is added by the tests of section 6.

The Smart Appliances (turnout, sensor, signal mast, control, lamp) are not in this
list. They are defined in the [Smart Appliance Catalog](appliances/README.Appliances.md),
and an object of the data model is tied to the appliance that carries it. The signal mast of the list is the railroad's
object, and `Appliance:SIGNALMAST` is its appliance.

## 3. The Relationships

### 3.1 A relationship is part of the data model

*Serves R1, R4.*

A relationship is a line between two objects. It has a kind, and it can be followed
from either end. A relationship that has attributes or behavior of its own, or more
than two ends, is an object.

The objects and their relationships are a graph. Every relationship is of one of four
kinds:

| Kind | What it states | Examples |
| :--- | :--- | :--- |
| **Joins** | One end of a track object meets one end of another. The joints are the track graph (3.4). | A section's end meets the `normal` end of a switch. |
| **Is at** | An object is installed at a thing of the track graph, and faces a direction where that matters. The thing that does not move states it (3.4). | A signal mast at an insulated joint. |
| **Covers** | An object takes in a connected part of the track graph, or a stretch of a line, and so has a boundary. | A track circuit, a block, a band, a territory. |
| **Works** | An object acts on another, or reports it. | A lever, a control, a field unit, a switch, its turnout appliance. |

Most of what the data model computes comes from relationships: which signal masts bound an
interlocking, which method of operation a track is under. The data model holds each
relationship once, and both ends see it.

### 3.2 The graph has four levels

*Serves R1, R3.*

A level is a stage of the design and a view of it. Each level is a diagram that a person reads, and each adds detail
to the one above it; a view of a level leaves out what the later levels add. Level 1 is the view of main track, which
[3.3](#33-level-1-the-main-line-schematic) defines. At a later level a
designer moves a place, changes it or deletes it, and renames a station of the timetable in the same way (owner,
2026-12-21). His example: the designer of SPCoast would remove Perry, Morgan Hill and San Martin, and would move
Aromas and make it Christopher, as part of the work of level 2.

| Level | What it is | It holds |
| :--- | :--- | :--- |
| 1. The main line schematic | A timetable of stations and locations, joined in a basically linear way, and the main line track plan. | Subdivisions, lines, locations, distances, annotations, and the bands: main tracks and methods of operation. Main track (3.3): the main tracks, their crossovers and the sidings. |
| 2. The track work | The detailed graph that a dispatcher or a tower operator needs. | The rest of the track and its switches, signal masts, signs, insulated joints, track circuits, blocks, houses. The bands of passenger speed and of freight speed. |
| 3. The office and the field | The connections between the optional office and the field or the tower, and the logic that manages the appliances. | Levers, lamps, the code line, field units, the safety logic. |
| 4. The implementation | The appliances, their proxies and their wiring, and the processors that the logic runs on. | Processors, and the implementation model, below the Smart Appliance contract. |

**Speed bands are of level 2.** At this point it seems correct that they depend on where the track appliances of level 2
stand, and so belong to that level (owner, 2026-12-23). A limit changes where a train meets something: a switch, a signal
mast, an edge or a speed sign (owner, 2026-12-23; [`Object:BAND`](DataModelObjects.md#18-objectband),
[`Object:SIGN`](DataModelObjects.md#41-objectsign)). The limit of a band is a switch, an edge or a location of its line (owner, 2026-12-24; 3.3), and
whether a speed band can end at a bare location is open ([Roadmap](Roadmap.md) 6, item 26). A design of levels 0 and 1 states no speed band.

**Before the first level come the givens and druthers: level 0.** They are what a designer knows before any track is
laid. The givens are the layout's facts: its name, its railroad, region and era, its rulebook, and the timetable, which
is the stations of each line in order with their distances. The druthers are the designer's preferences
([File Form](FileForm.md) 3.1). Level 0 is a form that a designer fills in, and it has no diagram.

**A distance is an anchor to the prototype.** It says which point of the real railroad a location stands for,
and it measures nothing on the layout: track inside a place is condensed, and track between places is cut short. A
thing that stands in the track is at the location of its place, and most things state no other (3.4). The length that
matters on a layout is that of a section where cars must fit, such as a siding, and it is stated in scale feet
([File Form](FileForm.md) 3.7). Neither is worked out from the other.

A relationship between two levels is held once and followed from either end: given a
line, its sections can be listed. What a level does not know of the level below is how
that level is made. A line is made of sections, and it does not depend on what a
section is made of.

A layout can stop at any level. Levels 1 and 2 alone are a layout, and so is a layout
with no office. A diorama can have one location, and a main track of one section that
leaves the layout at both ends, as the anchor of a switching puzzle. A branch can meet
its parent line at a location, under timetable and train order or under TWC. Nothing
in levels 1 and 2 requires a signal, a control point, a field unit or an office.

All the trackage of a layout is in the data model, including a track that no
dispatcher controls.

**What a design of levels 0 and 1 says of its track.** At this point these rules seem correct (owner, 2026-12-26):

| The subject | What holds |
| :--- | :--- |
| The track on the plan | All of it is main track. |
| A switch on the plan, under CTC | It is the dispatcher's and is powered, and the design states both. Its OS section is the default of such a switch ([`Object:SWITCH`](DataModelObjects.md#2-objectswitch)). |
| What signals the track | What the design has: its track circuits, and its signals where it has them (3.4). The method of operation of the stretch (3.3) and the preference `new track` ([File Form](FileForm.md#31-layout-and-subdivision) 3.1) say what a design tool gives new track, as below. |
| What is not drawn | It is not there. A finding on it says that the designer is not done, and nothing fills the gap. |

| Method of operation | `new track` | A design tool gives new track |
| :--- | :--- | :--- |
| TT&TO | `dark` | No detection. |
| TT&TO | `detected` | Automatic block signals. |
| CTC | Either | Automatic block signals, and CTC at the control points. |

**A default of Studio is a proposal.** At this point it seems correct that exactly two main tracks are double track, the side that trains keep to and the names that Studio
gives are what Studio proposes, and that no check reads them (owner, 2026-12-26).

**A check runs on the things that the design states.** At this point it seems correct that a check belongs to the kind of thing that it validates, and runs when the
design states a thing of that kind (owner, 2026-12-26). A design that states none has none of that kind's findings:

| The design states | The checks that run |
| :--- | :--- |
| Stations, and no track | Those of the stations. None of track. |
| Main track, bands of main tracks and of method | Those of main track and of the bands too. |
| Other things, such as a signal mast or a track circuit | Those of each of these things too. |

An incomplete design is a mix, and each thing in it is checked.

The checks together are every validator, which is the worst case for a design. At this point it seems correct that the user chooses in the end which checks run, by validation
profiles that the user defines and manages (owner, 2026-12-26).

> **Not built yet.** Validation profiles. A layout can disable a check (4.3).

**The first two levels are drawn in layers.** Each layer answers one question, and can be drawn before the next one
exists. The drawings show one station.

*The line: where are we, and what holds here?* Its stations are in order, and a bar shows what holds for miles:

![The line: two stations, with bands between them and double track from one to the other](datamodel/layer-line.svg)

*The track: what is joined to what?*

![The track: the rails at the station, with a switch and a spur](datamodel/layer-track.svg)

*Detection: where is a train?* Insulated joints bound the track circuits. Detected track is drawn thick and solid,
and dark track, which no track circuit covers, is hollow:

![Detection added: solid track is detected, hollow track is dark](datamodel/layer-detection.svg)

*Signals: may a train go?* A mast stands at an insulated joint and governs the track beyond it. It is drawn on the
right-hand side of the track, as the engineer of an approaching train sees it:

![Signals added: a mast at each joint around the switch](datamodel/layer-signals.svg)

The insulated joint holds the layers together: it ends a section, it bounds a track circuit, and masts stand at it.
From all of them the limits of the interlocking and its routes are worked out:

![Derived: the limits of the interlocking, and the four routes through it](datamodel/layer-derived.svg)

### 3.3 Level 1: the main line schematic

*Serves R1, R3.*

The data model begins with the layout's subdivisions, their lines and the locations along
them ([Background](Background.md) 5.1). This is the **linear structure**. It is how the
prototype describes itself, and it is the first thing a designer knows.

**A layout has one or more subdivisions.** A subdivision is a route of a railroad
that has a timetable of its own and is used for dispatching. A branch is a secondary
line that leaves a main route, and it is a subdivision of its own. A division is the
railroad's territory of management above them, and the data model does not hold it:
SPCoast has the Coast Line of the Southern Pacific's Coast Division, and the Hollister
Branch. A layout that holds two railroads has a subdivision for each. The layers are
thin, and neither is a special case.

| Object | It holds |
| :--- | :--- |
| Layout | Its name, its railroad, region, era and rulebook; the direction words of its timetable (west and east, north and south); and its subdivisions. |
| Subdivision | What differs from the layout: another railroad, era or rulebook, or other direction words. Its preferences, its method of operation and its lines. |
| Line | Its locations in order, each with its distance on that line; its stations, each at one of them; its equations; the class of its main track; its bands and its annotations. |

**Subdivisions meet at a place, and one of them works it.** The Coast Line and the
Hollister Branch meet at Carnadero, in the double track that runs from Luchessa to Corporal. At this point it seems correct
that switch 797 there and its signals are the Coast Line's, and that the line of the Hollister Branch begins past that
switch (owner, 2026-12-22; [`Object:LINE`](DataModelObjects.md#27-objectline)).
What stands at a meeting place follows the subdivision that works it: its rulebook,
its direction words, its office.

**Two things can change where subdivisions meet.** The direction words: west and east
on one, north and south on the other. And the dispatching: who grants the
authority, and by which method. Each subdivision has its own, so a train that
passes the meeting place passes from one to the other.

On the prototype crews often change where divisions meet. The data model does not
hold that.

**The office is the object, and a dispatcher is the person who works it.** An office
issues the dispatcher's control demands and shows their results
([`Object:OFFICE`](DataModelObjects.md#13-objectoffice)). At this point it seems correct that
only what the dispatcher controls has an office, so a station with nothing that he controls is
assigned to none (owner, 2026-12-26). A place that is worked from a tower is assigned to none either: a tower's levers and lamps are in the field, and its operator is the
dispatcher of what is inside it. Dark track has none, and a dispatcher under timetable and
train order controls no appliance.
At this point it seems correct that a dispatcher has no record, and that nothing in the
design depends on how many dispatchers there are (owner, 2026-12-26).

**Stations are assigned to an office.** A designer says "a dispatcher works from here to
there" before any lever exists. That statement is an **assignment**: it gives the stations of
a line, from one station to another, to an office. The territory of an office is the
interlockings of its stations. It can be a part of a subdivision, or parts of several.

**An assignment is a thing of the timetable.** It names stations and no distance. A
station has one office at most. Where two territories meet, the split lies in
the signaled track between the last station of the one and the first station of the
other, and never inside a station. A layout with one office assigns nothing, and that
office has every station with something that the dispatcher controls.

**A line is the designer's statement.** A track is a line because the designer says so,
states where it begins and where it ends ([`Object:LINE`](DataModelObjects.md#27-objectline)), and gives it stations of its own in order from an origin. Nothing in its shape makes
a track a line or a spur. A timetable follows from a line: its stations, from the
origin in order of increasing distance to the other end.

**The direction of a line** is that of increasing timetable station order. Two lines can run opposite
ways where they meet, and a wye or a balloon track turns a train around. So no direction holds for a
whole layout: left and right belong to one line, or to one joint, and the logic follows the connections.

**Lines meet at a location.** A line meets other things there: a branch, another
subdivision, an interchange with another railroad, a crossing of another railroad.

**A location is a named point of a line.** At this point it seems correct that locations are points of the linear
picture that the timetable draws, and that anything that needs a point refers to one (owner, 2026-12-22): SAN JOSE DIRIDON, 46.85,
is one. A location belongs to its line, and has an ID, a name and a distance
([`Object:LOCATION`](DataModelObjects.md#28-objectlocation)). It knows nothing of what is there: a station is at a
location, and the station refers to it. Two things at one point refer to one location.

| The thing | Its location |
| :--- | :--- |
| A node of the track graph: a switch, a derail, a crossing, a joint, an edge | It refers to one. |
| A thing beside the track: a station, a platform, a house, a train order signal, a sign | It refers to one. |
| A stretch: a band, an assignment | It has one at each of its two limits. |
| A signal mast | That of the joint where it stands. |
| A section | None. It is the rails between two joints. |

A thing in a place is at the location of its place unless it refers to one of its own (3.4). A thing that has neither is
a finding. The file still reads.

**A distance** is a number: how far a location is along the track from the timetable origin of its line, with the
decimals that the designer states. A preference of the layout, which a subdivision may override, says what the numbers
are: miles, which is the default, kilometers, or miles and chains. The data model uses only the order that they give.
A timetable shows tenths, and the name of a switch
or a mast takes the miles and tenths, which is a number for the name and no surveyed
point (owner, 2026-12-21). There is one rule for every distance:

- A location on a track that is not a line continues the count from the switch where that
  track leaves the main track.
- Where a location can be reached along a main track and along another track, the main
  track's distance prevails. The location of the switch at each end of a siding has its distance along
  the main track.
- Each line has an origin of its own. The switch where the Hollister Branch leaves the Coast Line at Carnadero is the Coast
  Line's, and is at 79.7 on it, measured from San Francisco by way of San Jose. The Hollister Branch counts from an origin
  of its own, which is stated when its subdivision is defined. A division point has a distance on each
  of the lines that meet there.

**A milepost is the sign.** It is a post beside the track with a number on it, and like any other sign it stands at a
location.

**An equation is where the count steps.** A new tunnel takes 20 miles out of a line. The railroad keeps the mileposts
beyond it and notes the difference at one point: 79.0 equals 99.0. The line, its subdivision and its
timetable continue through that point. An equation states the two distances of the point, one by the count on each side.
The track between two locations is as long as the difference of their distances, less the steps between them.

Two ways between the same two places can also differ in length: a siding and the main track beside it, or two main
tracks. There the main track's distance prevails, as above.

Distances are critical items of an engineering track plan. A design can state none,
some or all of them.

**The list of a line's stations is its bare timetable.** It is the simplest view of a
layout, and a design can hold nothing else. A junction station is listed under each of its lines, at a
location of each ([`Object:STATION`](DataModelObjects.md#29-objectstation)).

**What holds along a line is stated in bands.** A band is a value from one point of the
line to another, as a railroad's track chart states it. At this point it seems correct
that four things are bands, each with a list of its own (owner, 2026-12-21): the main tracks, the method of operation,
the passenger speed and the freight speed ([Speed](#speed), 3.4). The first two are stated at level 1, and the two speeds at level 2 (3.2). So a change from one main track to two does not cut
a method of operation in two ([`Object:BAND`](DataModelObjects.md#18-objectband)).

A band states its stretch, by both of its limits. Each is a location, or a thing that is at one, and the limit moves
with that thing. The list that the band is in says which things it may begin and end at
([`Object:BAND`](DataModelObjects.md#18-objectband)).

A band of main tracks and a band of method hold for every main track of their stretch. A speed band holds for the
tracks that it lists, and where it lists none, for every main track of its stretch. Two bands of one list may meet at a
point, and then they share no stretch. Where two share a stretch on one track, each of the two has a finding (4.3).

A band of method that ends at a station says nothing about the track inside that station. On a line that runs in a loop,
it may name one station at both limits, and it then covers the whole loop.

**How the main tracks are used is stated here.** A designer lays it over the line as bands. Each
band lists the main tracks of its stretch. At this point it seems correct that a band of main tracks has no kind (owner,
2026-12-25): the list says how many main tracks there are, and an empty list says that there is none.

**Each main track says which way trains run on it.** At this point it seems correct that its entry in the band states a current of traffic, or states
none (owner, 2026-12-25):

| The entry | The main track |
| :--- | :--- |
| It states no current of traffic. | Trains run on it in both directions. What signals it, if anything, is what stands on the track: its masts and its automatic blocks. |
| It states a current of traffic, `left` or `right`. | Its normal direction. Automatic signals protect only the current, so a move against it needs the dispatcher's authority. An interlocking has a home signal for both directions. |

Of three main tracks, two can have a current of traffic while the third has none. The rules of the prototype for the two are in [Background](Background.md) 5.2.

The prototype has terms for a stretch with more than one main track. **Double track** is two main tracks, each signaled for traffic in one
direction. **Two main tracks**, or more, are main tracks that are each signaled for
traffic in both directions. The timetable's designation of double track is the currents of traffic on the entries of its two tracks (owner, 2026-12-25).

At this point it seems correct that the current of traffic is a fact of the track, so where two bands list one main track, both state the same current, or
both state none (owner, 2026-12-26). A main track whose current changes has an ID for each stretch.

**A band of main tracks names them.** At this point it seems correct that the band carries the names of the
main tracks (owner, 2026-12-22). It begins and ends at a switch, where one track becomes two, at an
edge (3.4), or at a location of the line. The stretch from San
Jose to Coyote can have two main tracks with the names `MT1` and `MT2`, or with the names `SP` and `Caltrain`.

Each main track of the band has an ID as well as a name, and a band that refers to one main track holds the ID, as a speed band
does.

**Each section of a main track carries its ID**, as it carries the tag of its line (below). At this point it seems correct that this is what joins a name in the timetable to
track (owner, 2026-12-25). Main 1 at San Jose and Main 1 at Gilroy are two main tracks with one name, and one main track that runs on from one
band into the next has one ID in both. Which of two main tracks is drawn on top follows from
their sections, and exchanging two names is a change of the band alone.

![A band names two main tracks, and the sections of each carry its ID](datamodel/main-names.svg)

**What a band says of its main tracks is the designer's statement.** At this point it seems correct that the track alone does not say it (owner, 2026-12-25): a passing track, double track and
two main tracks are the same track between the same two switches. No check compares the number of main tracks that the band lists with the track.

*A reading of the chart, and not yet ruled:* a speed band states a limit for each track that it lists, and it can also refer to the section
of a track that is not main track, such as a siding ([`Object:BAND`](DataModelObjects.md#18-objectband)).

**A band covers every track of its line between its two limits.** At this point it seems correct that a limit is a switch, an edge or a location of the line, and that
naming one of several edges at one location chooses no track (owner, 2026-12-24). Where no thing of track stands at the beginning or the end of the
line, or several do, the designer states a location there, and the band names it. A band stays as it is stated, and the designer moves its limits as
the layout grows ([`Object:BAND`](DataModelObjects.md#18-objectband)).

How a railroad numbers its main tracks, and whether trains keep to the right, are properties of the layout. Only Studio
and the importers read them, and they write the names and the current of traffic into the bands.

**Siding and crossover are readings of the validation checks.** Main track is what the designer tagged `main track` (below).
Two checks need more: whether a track circuit covers a
siding under CTC, and whether one covers a crossover (4.3). They read the tagged track in **runs**. A run is the track of one line from a switch to the next switch, or to an edge. The track of a line
is every thing of track that carries its tag (below), so a run ends where the track of its line ends, as at the edge that joins a branch to it. At this point it
seems correct that a joint on the way makes no difference (owner, 2026-12-22): a crossover that an insulated joint cuts is
still read as a crossover.

**A check reads a siding from the bands.** At this point it seems correct that a run with the tag `main track` that begins
further inside a band, and returns to main track of its line, is read as a siding, except the run of a crossover (owner,
2026-12-22).

| The bands | The track beside the main track |
| :--- | :--- |
| One band of one main track runs past the switches at both of its ends. | A siding. |
| The bands are cut at those switches: one main track, two, one. | A main track of the middle band. |
| A band of two main tracks. It is reached from either one through reverse ends and a wye, and returns the same way. | A siding: a center siding. |
| A band of two main tracks. It leaves one of them and comes back to the same one. | A siding. |

**A crossover to another main track is main track.** Its two switches and the run between them carry the tag. *A
reading, and not yet ruled:* what tells a check of a crossover is that the two switches are of one gang, each on a different main
track, and that one run joins their `reverse` ends (3.4).

**Authority is stated here.** A method of operation is on a stretch of a line, and it
governs the main tracks of that stretch ([Background](Background.md) 5.2). It changes
from place to place along a line, and the main tracks do not depend on it: each has bands
of its own.

**A method of operation is an authorization.** At this point it seems correct that the methods are timetable and train order (TT&TO), DTC, TWC, CTC and Yard Limits,
and that automatic block signals and a current of traffic, which is such signals for one direction alone, give no authority (owner, 2026-12-25). Under Yard Limits a train that is allowed in moves by restricting rules, unless block signals govern it,
and often finds other trains there ([Background](Background.md) 5.2).

**A subdivision states what holds where nothing else is stated.** It states one
thing, chosen at the start: its method of operation (timetable and train order, for example). That can follow
from its railroad and its era. Which of its track is dark follows from the track circuits (3.4), and the subdivision
has only a preference for what a design tool gives to new track. So the Coast
Line can be CTC while the Hollister Branch is DTC.

**A method of operation is a band on the line.** The designer states it from one limit to
another, for every main track between them, and it holds in place of the
subdivision's own. The track that it governs follows from its limits. Marking track,
marking a boundary, giving two distances and drawing a box are ways for a design tool to
take the same statement. A band does not say
whether its track is detected or dark: the track circuits do (3.4).

**Each method of operation has someone who grants its authority**: a dispatcher by
signal under CTC, a dispatcher by voice under DTC and track warrants, a dispatcher
through operators under timetable and train order. Yard track and industry track have
nobody. Under CTC the office follows from the assignment (above), and the band
states only the method. So two offices on one CTC railroad are two assignments
under one method, and they meet between two stations.

**A stretch of DTC is one band, with its blocks inside it.** One dispatcher has the whole stretch, and gives crews
authority for the named blocks in it. Each block begins and ends at a location of its own or at a thing of the
track, never at a station, and a block limit sign stands there. The other methods need other things: timetable and train
order its scheduled trains, track warrants any locations that both sides can identify, and CTC its interlockings, signals and offices.

![One DTC band with two blocks, and a sign where each of them begins](datamodel/dtc.svg)

The designer chooses the limits of the blocks with care, because they decide what the dispatcher can do: where trains
can meet, whether a train of the usual length fits in a block or a siding, and whether a crew can work an industry
without holding more of the line than it needs. Under track warrants the same choice is made for each warrant. Under
DTC it is made once, in the design.

Three things follow:

- The levers and lamps of an office follow from the interlockings in its territory. A switch, a
  signal or a maintainer call has one record, and its lever is not a second one. A
  lever for something outside it is a finding.
- **The switch where a branch leaves is worked by the office of the line that it leaves**, and by no other.
  The office of the Coast Line works switch 797 at Carnadero. The switch and the masts of the junction are the Coast
  Line's, and the dispatcher of the Coast Line has them. The two sides coordinate through the
  signals: where the branch has track circuits and block signals, they give H and D to the interlocking, and it gives
  H and D to them. A tower that stands like an island in CTC territory is joined to its neighbors in the same way.
- **Every interlocking has one office.** Along a line, the territory of an office ends with the last interlocking
  that it works, and the territory of the next one begins with another interlocking.
- The territory says what an office works, and not what it sees. A lamp of the model
  board can show track that another office works: the approach from a neighbor, or
  the far end of an automatic block.

**An interlocking is worked by a dispatcher or by a tower operator.** A dispatcher
works it from the office of the method of operation that covers it. A tower operator
works it at the place, from a tower ([`Object:OFFICE`](DataModelObjects.md#13-objectoffice)). The interlocking states which
([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). Under CTC it is
the dispatcher, and otherwise the tower, as before CTC. A band that ends at an
interlocking covers it.

**Main track carries a tag.** Main track is the track that trains occupy by authority, under any method of operation. At
this point it seems correct that the factory tag `main track` says which track that is (owner, 2026-12-22;
[`Object:TAG`](DataModelObjects.md#35-objecttag)). A section, a switch, a derail, a crossing and an edge can carry it. The
two main tracks of double track carry it, and so do a crossover between them and a passing siding. The designer states
it, and Studio proposes it ([Studio](Studio.md) 7).

Level 1 is the view of the track that carries the tag. The file records no level. Level 2 shows all the track.

**The track of a line carries the tag of that line.** Each line gives one tag, whose word is the ID of the line, and a section, a switch, a
derail, a crossing and an edge each state their line by carrying it ([`Object:LINE`](DataModelObjects.md#27-objectline)). The track of a line is every
thing of track that carries its tag, and `main track` beside that tag says whose main track the thing is. A line on which
nothing carries `main track` has no main track. A switching layout or a diorama can be such a line. A section states its main track in the same way, by the ID
of a main track of a band.

**A branch is a subdivision of its own.** At this point it seems correct that the Hollister Branch is a subdivision beside
the Coast, that the junction is where the two join, and that the junction station is in the timetable of both (owner,
2026-12-22). The Coast Line's track past the `reverse` end of switch 797 ends at an edge, which leads to
the subdivision of the branch, and the track of the branch goes on past it ([`Object:EDGE`](DataModelObjects.md#42-objectedge)).

**The kind of a switch is the designer's choice.** `switch.authorization` states one of four kinds, and
[Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4 says who may ask for the points of each and who
drives them. At this point it seems correct that the designer chooses by the work that is done at the switch, and that
the choice says nothing about where main track goes (owner, 2026-12-21):

| Kind | What a move costs | Under CTC it stands | On a layout |
| :--- | :--- | :--- | :--- |
| `DISPATCHER` | The crew asks the dispatcher to line the switch for every move. | On main track. It is the usual switch there. | It has a motor. |
| `DUAL` | The crew asks the dispatcher for each move, or gets authority and lines the switch itself. For work back and forth with many changes of the switch, the second saves dispatcher and radio time. | On main track, where it leads to industry track or other track that is not main track. | It has a motor. |
| `LOCKED` | The crew gets authority, and then does all the work itself. | On main track, where it leads to industry track or other track that is not main track. | It has a motor. |
| `CREW` | The crew does all the work itself. | On yard and industry track. | It is thrown by hand, or it has a motor and a lever on the fascia. |

The levers that each kind has in the office are in [Codeline](Codeline.md#7-one-object-seen-from-the-office-the-code-line-and-the-field-unit) 7, and [Studio](Studio.md) 6 says how the panel and the track plan show one record.

**The beet loader is the worked example.** Switch 827 of SPCoast leads from the main track at Corporal to the beet loader,
and the track comes back to the main track at Sargent. The designer looks at the moves. Beet hoppers run in unit trains,
empties in and loads out:

- The empties come from Watsonville to Sargent and in to the beet loader. The crew cuts the cars off, runs the engine
  around to Sargent, and goes back to Watsonville light.
- When the cars are full, the crew comes out from Watsonville, light or with more empties, couples on to the full cars,
  and leaves by Corporal for the sugar plant at Martinez.

Then the designer counts what each kind costs. There are few switch moves at Sargent and at Corporal, and no work back and
forth. Each of these trains already asks the dispatcher for authority on the main track, and the switch is lined with it.
`DUAL` and `LOCKED` save dispatcher and radio time where a crew changes a switch many times, and there is no such work
here. The analysis leads to `DISPATCHER`.

The kind says who lines the switch. Where main track is, is a statement of its own: switch 827 carries the tag `main
track`, and the track of the beet loader does not.

**Main track goes on where the method of operation changes**, and where the dispatcher changes. CTC can change to DTC on one
main track. An insulated joint where the method changes states the method on each side, and the railroad's signs
(BEGIN CTC, END CTC) follow from it.

![The two signs at J21, one for each way that a train can pass it](datamodel/joint-signs.svg)

A band that ends at a station is silent inside it, and a joint is exact on each track. Where a station has several
tracks, only the joints say where CTC ends on each.

Everything that is not main track has one rule: no authority
is needed, and a train moves prepared to stop.

An industry can have arrangements of its own, such as a locked gate that its owner
opens. They are not in the data model.

**A whole railroad at level 1.** Here are two subdivisions of one line each: the Coast Line from Lick to Watsonville, and the branch to
Hollister, which leaves it at Carnadero. The distances and the car counts are illustrative:

![Two lines, with seven stations, double track, two sidings, and a branch under DTC](datamodel/railroad.svg)

A timetable says the same as a table. Both are views of one design:

| Line | Distance | Station | Siding holds | To the next station | By |
| :--- | ---: | :--- | ---: | :--- | :--- |
| Coast | 51.6 | Lick | | One main track | CTC |
| | 77.8 | Gilroy | 20 cars | One main track | CTC |
| | 78.4 | Luchessa | | Double track | CTC |
| | 79.7 | Carnadero | | Double track | CTC |
| | 81.5 | Christopher | | Double track | CTC |
| | 83.0 | Corporal | | One main track | CTC |
| | 83.5 | Sargent | 24 cars | One main track | CTC |
| | 99.1 | Watsonville | | | |
| Hollister | 0.0 | Carnadero | | One main track | DTC |
| | 10.0 | Hollister | | | |

### 3.4 Level 2: the track work

*Serves R1, R3.*

#### The track graph

A track object has named ends. A joint is where an end of a section meets an end of a switch, a derail, a crossing or another
section, and an end is in at most one joint. The track graph is the track objects
and their joints.

| Track object | Ends | Paths |
| :--- | :--- | :--- |
| Section | `a`, `b` | One, from `a` to `b`. |
| Switch | `common`, `normal`, `reverse` | Two. The points say which one a train can take. |
| Derail | `common`, `normal`, `reverse` | The same two. Nothing is joined to `normal`: at `NORMAL` a car leaves the rails, and at `REVERSE` it passes between `common` and `reverse`. |
| Crossing | Four | Two, which do not connect. |
| Edge | One | None. |

Each of them has an ID, and so has every joint ([Data Model Objects](DataModelObjects.md#1-the-form-of-an-entry) 1).

A track object states its own paths. Following the track through a switch needs only
the switch.

**A joint is a rail joint.** It can be insulated or not.

**A switch is the whole assembly, out to its rail joints.** It holds the points, the
closure rails, the frog and the guard rails, and the track that connects them to the
rail joints at its three ends. It includes the fouling point at each end: a car that
stands clear of the switch fouls neither path.

**A section** is the rails between two joints. At this point it seems correct that it is the edge of the track graph,
and that it is the same on dark and on detected track (owner, 2026-12-22). Switches are connected to each other by
sections, whether or not the joints are insulated: switch, joint, rails, joint, switch. An insulated joint between two
switches makes two sections of the rails there ([`Object:SECTION`](DataModelObjects.md#33-objectsection)).

At this point it seems correct that a siding, a house track or an industry track is one section, with a name, a length and
a class (owner, 2026-12-22). Under CTC its joints are at the switches. Under automatic block signals the joints of a
siding are at the clearance points, and the short fouling pieces between them and the switches belong to the track
circuit of the main track (below).

What becomes of the ID, the name and the length of a section when joints cut it is a question of level 2
([Roadmap](Roadmap.md) 6, item 26). This is a siding under automatic block signals:

![A siding under automatic block signals, which two clearance joints cut into three sections](datamodel/segment.svg)

**A crossover is not an object.** It is two switches joined `reverse` to `reverse`, and
a gang where one lever works both. At this point it seems correct that a crossover under CTC is a gang that the
dispatcher works, and that it lies inside the OS track circuit of its switches (owner, 2026-12-22).

![Switches 3 and 3A, joined reverse to reverse, are one gang](datamodel/gang-crossover.svg)

**An edge** is where the layout's track stops ([`Object:EDGE`](DataModelObjects.md#42-objectedge)). At this point it seems correct that one
object stands there in every case, and that its `leads to` says what is beyond (owner, 2026-12-24): nothing, and the edge is a bumper; a
subdivision of the layout, and the edge is the junction with it; or it is not stated, and the track goes on to where the designer has not said.
An edge that states no `leads to` is complete. No train can pass an edge, except one that is a junction. How a
path goes on there from the one line to the other is open ([Roadmap](Roadmap.md) 6, item 26).

#### Paths and routes

A **path** is a series of track objects, joined end to end, with the way taken through
each. A route is a path, and there are two kinds of route, which [Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4
defines under "Two Kinds of Route":

| Route | Who states it | Begins at | Ends at |
| :--- | :--- | :--- | :--- |
| Reachable route | Computed | Any point. | The end of the track that it follows. |
| Signal-protected route ([`Object:ROUTE`](DataModelObjects.md#12-objectroute)) | Computed | A governing signal mast. | The next governing signal, or a change of regime. |

**The reachable routes between two endpoints are a set.** The Data Model adds this to the definition: at this point it
seems correct that the set is computed, that each route of it is a
list of switches with the end that each is taken at, and that the set covers all track, detected or dark (owner,
2026-12-22). An endpoint is one of these:

| Endpoint | Example |
| :--- | :--- |
| A section | Track 4 at San Jose |
| A location | Tamien |
| A main track at a location | The first main track at Tamien |
| A line | The Hollister Branch |

So a dispatcher can ask for the ways to run a train from Track 5 at San Jose to Tamien, or a freight from Track 1 to the
Hollister Branch.

> **Not built yet.** Nothing computes the reachable routes.

**The direction of a track that is not on a line** is away from the place where it
leaves the line. A spur, an industry track and a yard ladder have this direction. A
crew that works such a track enters it from the main track, and each switch along it
then faces that movement or trails it.

#### Where a thing is installed

**The thing that does not move states what is installed on it.** At this point it seems
correct that the rails state what stands at them, and the installed thing does not say
where it is (owner, 2026-12-15).

| It states | What |
| :--- | :--- |
| An insulated joint | Its masts, its detector, its location, and the method of operation on each side where it changes there. |
| A switch or a derail | Its detector, its location. |
| A crossing or an edge | Its location. |

So a signal mast stands at an insulated joint, and that joint lists it. The signal does
not say where its masts are. A block limit sign is stated by nothing, because it stands at the limit of a DTC block (3.3).

**A switch that the dispatcher sees is named by its distance.** At this point it seems correct that a design grows in
three steps (owner, 2026-12-28):

| Level | What the designer does | What follows |
| :--- | :--- | :--- |
| 0 | Gives each station its milepost. | The places are fixed on the line. |
| 1 | Defines places at the stations and places switches in them. | A switch is at its place, and its order among the things there comes from what it connects to. A dispatcher's switch has a distance, which a design tool suggests. |
| 1 and beyond | Changes the distance of a switch. | The name of the switch changes, and nothing else. |
| 2 | Defines the signals that protect the switches of a control point. | The ID of a signal is tied to its switch, and the masts are tied to their signal. |

Three facts say where a thing is, and each has one source:

| Fact | What it says | Its source |
| :--- | :--- | :--- |
| Position | The location of the line that the thing is at. Several things share one. | The location of its place, or one that the thing states. |
| Order | Which thing comes before which along the track. | How the track connects. |
| Distance | The miles on the line that a switch is named by. | The switch states it. |

The name of a switch is the name of its place and its distance in tenths of a mile: `Corporal:829` for 82.9. A switch
is unique by it within its place. The milepost of a station is one point of reference, a depot or a sign, and the
switches of its places stand around it: Corporal is at 83.0, and its switches have 82.7 and 82.9. On a layout that
compresses its line, a distance is nominal. A milepost that is corrected changes no distance of a switch. A place that
is moved along the line takes its switches with it ([Studio](Studio.md) 7).

**A place that moves past another is taken out of the line and put back.** Its main track is joined to the places
beside it, so the move has three parts: the joins of its main track to its neighbours are opened, and the two
neighbours are joined to each other; the place takes its new location, and its switches their new distances; the join
where it lands is opened, and the place is joined in between. What is inside the place moves as it is: its track, its
signals, its track circuits. The bands of the line that end at a thing of the place keep that thing as their end.

A row of a timetable is a named location, and what stands there is a station, a control point, or both: Morgan Hill
is a station at 67.50, and CP Morgan Hill North and CP Morgan Hill South are places with locations of their own at
68.13 and 70.10. A station states what it serves, passenger trains, freight, or both
([`Object:STATION`](DataModelObjects.md#29-objectstation)).

The dispatcher and the crews call a switch by that name, so the switches with it are the ones the dispatcher sees:
`DISPATCHER`, `DUAL` and `LOCKED`. A local switch, a crew's on track that is no main track, states no distance and is
named by its ID: `Beet Loader:1`.

Three more names follow from the name of a switch, and nothing else is stated for them
([File Form](FileForm.md#38-switch) 3.8, 3.14, 3.15):

| Thing | Its name | Example |
| :--- | :--- | :--- |
| A follower | The number of its leader and the letter that the follower states. | 827D |
| A signal | The number of its switch and one more. Its switch is the one whose points a mast of the signal faces, and of several the one that a train passes to reach the others; on a CTC machine it is the switch in the column of the signal's lever. | 830 |
| A controlled mast | The name of its signal, the letter of its direction and a letter for each head. The masts of one signal for one direction share the letters, which start on the normal route and go on across the tracks. | 830WAB, 836EA and 836EB |

A railroad that signals routes gives the mast at the points of a switch two heads, the upper for the normal route and
the lower for the route that diverges. The other way there is one route from each leg, so a mast with one head stands
at each, and the one on the siding is often a dwarf, which a crew need not see from far off (owner, 2026-12-28).

One more than the switch is right whether the switches of a layout are odd or even. A machine that shows no signal
levers, as an entrance-exit panel does, has the same names and does not show them.

**The ID of a named thing says nothing**: `SW1`, `SG1`, `M1`. A reference names the ID, so a switch that gets another
number changes one value, and its followers, its signal and its masts are renamed with it.

The order of the things of a place on a track plan comes from how the track connects, and a distance moves nothing
there ([The lane of a track](#the-lane-of-a-track)). Two switches of a place state two distances. Where the layout
states `switch names`, the number that a distance gives is odd or even as that preference says
([File Form](FileForm.md#31-layout-and-subdivision) 3.1).

**Tied to a switch** are its followers, its signal and, through the signal, its masts. They are found by what they
state of each other and never by their names. Union Switch & Signal numbered switches odd and signals even, and General
Railway Signal the other way round. A layout states which as a preference, and the signal is one more than its switch
under both.

**One model serves every purpose of a layout.** A layout that follows its prototype closely states the distances of
the prototype. A freelanced layout takes the distances that its design tool suggests, and a place that moves carries
its switches with it: each distance changes by what the milepost of the place changed by.

The ID of a thing is what the references to it name. It can change while the design grows: 825 becomes 827, and
every reference to it follows. What holds is that the design is consistent with itself. The dispatcher's switches and
the absolute signals are what a dispatcher and a crew call by name. A permissive signal, a block, a section and a
track circuit have IDs that nobody reads.

**A place is a named collection of objects**, such as Corporal. It has an ID, everything at a place
nests under it, and an ID is read within its place ([Layout File](FileForm.md#22-place-kind-id) 2.2). A place
has at most one interlocking, which has its ID, and whose limits are derived from the masts of its
absolute signals. Outside
this paragraph and 4.4, "place" has its ordinary meaning in this document.

**A place refers to a location**, and mostly that is the location of the station with the same ID. At this point it
seems correct that a thing in the place is at that location unless it refers to one of its own, and that a thing with
neither is a finding (owner, 2026-12-22). An industry can be a place of its own,
and so can track that is not joined to anything yet. Track between two places belongs to the one that the designer
chooses. Here a station and two places are drawn apart:

![The line with a station and a second location, and the two places that are there](datamodel/place.svg)

Things of the track often refer to one location (3.3). A view orders those by ID, so a drawing comes out
the same every time. A switch has one location for the whole assembly: the few feet
between its points, its frog and its rail joints do not show in tenths of a mile. A section has no location. The
**length** of a section is
a separate fact: how long it is as built, from one end to the other, in scale feet. It is read as a number of
standard cars of the era, 40 feet long or 50, rounded down, on sidings and industry tracks above all. It answers the
dispatcher's question: can a train of 20 cars meet one of 30 here, if the siding is clear? It can where the siding holds
the shorter one. The length is stated and is worked out from no distance, because a layout is shorter than the miles
that it stands for.

The locations along one track agree with the order of their things, except across an equation. Otherwise it is
a finding.

#### Three divisions of the track

The track is divided in three domains. Each division is over the same track graph and
has boundaries of its own.

| Domain | Divides the track into | Boundaries | Says |
| :--- | :--- | :--- | :--- |
| Shape | Sections, switches and crossings | Joints, insulated or not | What is joined to what. |
| Detection | Track circuits, grouped into blocks | Insulated joints | Which track is occupied. |
| Authority | Authority blocks | By method of operation, below | Which track a train has been given. |

A track circuit, a block and an authority block **cover** what lies between
their boundaries.

**Detection has three terms.** At this point it seems correct that the designer places insulated joints and track
circuits, and then groups the track circuits into blocks (owner, 2026-12-22):

| Term | What it is |
| :--- | :--- |
| Track circuit | One detector, and the track that it covers ([`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit)). |
| Block | One track circuit or more, reported to the dispatcher as one, `XXXT`. It is occupied while any of its track circuits is ([`Object:BLOCK`](DataModelObjects.md#34-objectblock)). |
| OS section | A track circuit that covers a switch, at least to its fouling points. It can cover more, as `827T1` at Corporal covers derail `827D` and the track between. |

In this drawing `][` is an insulated joint where a block ends, and `||` is one inside a block:

```
===][==TC1==||==TC2==||==TC3==][===TC4===][===
    [          block          ][  block  ]
```

A track circuit can be short, because the technology limits its length, and three one-mile
track circuits can be one three-mile block.
An authority block (below) is another thing, and is always called by its full name.

A track circuit is current-sensing or optical. A current-sensing one covers all the track between its insulated joints. An
**optical detector** covers the spot where it stands, and is a track circuit named like any other. In an OS section it
belongs to the block of that OS section. At an insulated joint between two blocks it belongs to both, and holds the block
behind a train occupied until the last car has passed the joint ([`Object:BLOCK`](DataModelObjects.md#34-objectblock)).

An insulated joint is a joint of the track graph that is insulated. It stands at the ends of sections and switches,
so a current-sensing track circuit covers whole switches and whole sections.

**CTC and automatic block signals each place the insulated joints of a siding in their own way.** At this point it seems correct that
what changes between CTC and automatic block signals at a switch is the location of the insulated joints (owner,
2026-12-22). At each end of the siding:

| | CTC | ABS or APB |
| :--- | :--- | :--- |
| Insulated joints | On all three legs of the switch: ahead of the points, and past the clearance point on the main track and on the siding. | Past the clearance point on the main track, and at the clearance point on the siding. None stands ahead of the points. |
| The switch | Has a track circuit of its own, the OS section. | Is part of the single-track block, which runs through the points and the frog to the joint on the main track. |
| The single track | A track circuit that ends ahead of the points: the approach. | The same block as the switch. |
| The main track between the switches | A track circuit from OS section to OS section. | A block between the joints past the two clearance points. A short fouling section at the siding is often wired with it. |
| The siding | A track circuit. | Usually dark. *Options of the layout:* a track circuit on the siding, or a siding that reads occupied while the switch is reversed. |
| Who works the switch | It follows from the kind that the designer chooses (3.3). | A crew. |

**A siding under CTC is detected.** At this point it seems correct that a dispatcher who cannot see whether a siding is
clear has no passing siding there (owner, 2026-12-22). A siding under a CTC band that no track circuit covers is a
finding. A dark track that leaves main track at a dispatcher's switch and is not a siding, such as an industry track, is
valid. The signal into it shows no better than the rulebook of the layout gives for leaving signaled track
([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). At this point it seems correct that `SP-1990`, the one
rulebook that Codeline has, is to state `RESTRICTING` there (owner, 2026-12-22).

> **Not built yet.** `SP-1990` has no entry for leaving signaled track, and does not cover `RESTRICTING`: a
> mast that is asked for it shows `STOP` ([plocher/Codeline#76](https://github.com/plocher/Codeline/issues/76)).

How the signals of ABS and APB behave on the prototype is described at
[US signaling: ABS and APB](http://www.lundsten.dk/us_signaling/abs_apb/). A layout may have fewer track circuits than
the prototype, and find the direction of a train in another way.

**Authority is a layer above the track.** An **authority block** is the unit of a grant
of authority, and its limits depend on the method of operation:

| Method of operation | An authority block is |
| :--- | :--- |
| CTC | The track between two control points. The entry to the next control point is an absolute home signal. |
| DTC | A named block between two block limit signs. The dispatcher grants it by name. |
| TWC | The track between two places that a track warrant names. The limits are those of one warrant, and no designer fixes them. A warrant can name any location that the dispatcher and the crew can both identify: a station, a milepost, a switch, a sign. |

**Automatic block signals are not a method of operation.** They are laid over DTC or TWC track, and at this point it seems correct that CTC
overlays them on the single and double track outside control points, which is why their H and D are inputs to an interlocking's route expressions
(owner, 2026-12-25; [`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). They give safety information about the block ahead, and the authority comes
from the method ([Background](Background.md) 5.2).

**A section that no track circuit covers is dark.** At this point it seems correct that dark track is no second kind
of track, and that a design that states no detection is dark (owner, 2026-12-22), outside the OS
sections that its switches have by default ([`Object:SWITCH`](DataModelObjects.md#2-objectswitch)). The track circuits alone say it: the
subdivision and the method of operation do not. A design tool gives new track what the designer prefers for that line
([Studio](Studio.md) 6). Where main track has track circuits, the signals at its ends read them, and a
layout runs on them with no dispatcher. An office, a code line and an interlocking
that a dispatcher works are added to a railroad that already runs.

**Where it is detected, the track between two interlockings is one block until the designer
divides it.** On a layout it is often short: one block, with an absolute mast at each
end and no signal between them. It is the approach of both interlockings, and it is
not automatic block signaling. An insulated joint in it is inside the block or at its boundary. Which
of the two follows from the blocks, and the joint states neither:

| The insulated joint | What it makes |
| :--- | :--- |
| Has the same block on both sides | Two track circuits of one block, with one report. |
| Has a block on each side | A block boundary. Where permissive masts stand at it, the track is an automatic block of two ([`Object:AUTOMATIC_BLOCK`](DataModelObjects.md#16-objectautomatic_block)). |

Putting a joint into a block, and taking one out, is one operation each for a design
tool.

![A joint inside block 832T, with a track circuit on each side](datamodel/block-cut.svg)

![A joint where block 832T ends and block 834T begins](datamodel/block-boundary.svg)

So an automatic block exists only where permissive masts part two or more blocks between
two ends. It follows from the masts, and nobody places it. Space on a layout is dear, and
many layouts have none.

**Detection follows the method of operation.** Track that is signaled is detected, and
track that is not detected is not signaled:

| Track | Detection |
| :--- | :--- |
| Main track under CTC, or with automatic block signals | Covered by track circuits end to end. A gap is a mistake in the design, and a validation check reports it ([plocher/Codeline#43](https://github.com/plocher/Codeline/issues/43)). |
| A siding under CTC | Covered by a track circuit. A dark one is a finding. |
| A crossover under CTC | Inside the OS track circuit of its switches. One that no track circuit covers is a finding. |
| A siding under automatic block signals | Usually dark (above). |
| Main track with no detection | It cannot be CTC and cannot carry automatic block signals. Its method is DTC, TWC or timetable and train order. |
| Track that is not main track: an industry track, a yard track, a spur | Validly undetected, whatever the main track beside it is. The beet loader tracks between Corporal and Sargent are so. |

A siding and a crossover carry the tag `main track`, and their rows say what holds for them.

**A dark section is never read as vacant.** Either its method of
operation needs no detection, or the design is wrong. A track circuit that is in no block is a
finding.

"Block" alone is always the block of the track, and never an authority block.

#### Speed

At this point it seems correct that track states its **class**, and that a line may state the timetable's speed
limits beside it. The class says
how well the track is built and kept, and the Federal Railroad Administration's table (49 CFR 213.9 and
213.307) gives the fastest that a train may go on it, in miles per hour:

| Class | Freight | Passenger | Where it is usual on a layout |
| :--- | :--- | :--- | :--- |
| 1 | 10 | 15 | Yards, spurs and every other track that is not main track. |
| 2 | 25 | 30 | The main track of a branch. |
| 3 | 40 | 60 | The main track of a main line. |
| 4 | 60 | 80 | A busy main line of a large railroad. |
| 5 | 80 | 90 | A fast main line. |
| 6, 7, 8, 9 | 110, 125, 160, 220 | The same | High-speed lines. |

A line states the class of its main track, and it is 3 where nothing is stated. Any other track is class 1. A
section states a class only where it differs. The class is a limit and no target: the rulebook, a
switch or a signal can ask for less.

A timetable states **speed limits** by distance, one for passenger trains and one, usually lower, for freight
trains. A line holds them as two lists of bands, one for each, from level 2 on (3.2; [File Form](FileForm.md#34-a-band) 3.4). They are facts of the prototype, and a
designer chooses whether the layout runs by them: the preference `speed limits` says whether the generated logic and
the simulation use the stated limits, the track class alone, or no limit ([File Form](FileForm.md#31-layout-and-subdivision) 3.1)
(owner, 2026-12-21).

A switch may state its **size**, and a speed for each of its paths, with a lower one for freight trains. A high-speed
switch is long, and a sharp slow one fits in an alley. The size is a word, the same in every scale: `TINY`, `SMALL`, `DEFAULT`, `MEDIUM`, `LARGE`, which in HO are turnouts
of number 4, 6, 8, 10 and 12. A switch that states no size is `DEFAULT`.

The rulebook gives the speed of the diverging path for each size ([File Form](FileForm.md#325-rulebook) 3.25). It is
reference data, as the table of aspects is, and a layout reaches it the same way, through its railroad and its era. The
rulebooks of the three design files give 10, 25, 35, 60 and 80 mph. Where the rulebook has no speed for a size, a switch
of that size has none. A speed that the switch states for its diverging path replaces the one of its
size: two switches of one size can ask for two speeds, as a rulebook with speed signals needs (owner, 2026-12-28).

The class and the speeds are information, and no lock depends on them. They reach the signals in one way: the
most that a route may show, its ceiling, is worked out from the switches that it passes and the class of its track
([`Object:ROUTE`](DataModelObjects.md#12-objectroute)). The rest is in the railroad's rulebook.

What the speed of a switch is for depends on how the railroad signals. Under route signaling, which the Southern
Pacific and the Union Pacific use, a signal shows the route alone: the speed of each switch is in the employee
timetable, and the engineer knows the limit of each route. Under speed signaling, which Conrail and other eastern
railroads chose, the indication carries the limit, so the speed of each switch of the route goes into it.

Rail, curve and grade along the line are facts of a fourth domain, the civil one of the
prototype's track charts, and they are not built.

#### The lane of a track

A track plan is drawn from the schematic, and nothing in the data model says where on the page a
track goes. The view works it
out, with the same result each time.

It uses **lanes**: horizontal levels, with a leg at 45 degrees where a switch leads from one to
another. Lane 0 is in the middle, with negative lanes above it and positive lanes below. A lane
belongs to the view and not to the track. At this point it seems correct that a track stays in its
lane until a switch changes it, and that the diverging leg leads to the next lane, up or down:

![The lanes of a siding and a spur follow from the hands of the switches](datamodel/lanes.svg)

| Along the track, the view passes | The lane |
| :--- | :--- |
| An insulated joint, a derail, or a switch from `common` to `normal` | Stays. |
| A switch from `common` to `reverse` | Changes by one, to the side that the hand gives for a train that meets the points first. For one that moves to the right, `LH` is up and `RH` is down. For one that moves to the left, it is the other way around. `LHC` and `RHC` count as `LH` and `RH`. |
| A switch from `reverse` to `common` | Changes back. |

The view starts in lane 0, at the first switch where a band of main tracks begins or ends. Where none does, it starts at the first edge
where one does, and otherwise at the first thing with the tag `main track` ([Track Plan Method](TrackPlanMethod.md) 3.1).

**One main track route runs straight across the plan.** It need not be the same track all the way, and it need not
be perfect. A main track stays in its lane until a switch changes it, or until the tracks of a station or a yard,
as they are built out, push it aside. A large station is built out from the main track that it stands on: that track
keeps its lane, each track beside it takes the next lane out, and a track that leaves and comes back around others
goes outside them. The other main track is pushed up and around the whole, and it comes back beside the first once the
station is past. At San Jose, Track 5 is Caltrain's main track and keeps its lane; tracks 4, 3 and 2 are built out
above it and 6 to 9 below; and the Southern Pacific's main track swings over the top as Track 1 (owner, 2026-12-21).

The leg that carries a pushed track to its new lane stands near the station, and at least one unit of level track
lies between it and the switch that the track leaves: the leg reads as a turn of the track, and the switch as a
switch. A track takes the nearest lane that is free: a track that moved out for another comes in again when that
other is pushed around.

**Order first, then room.** The plan keeps the order of things along the track; a distance along the line places nothing. The
space between two things is the room that the drawing between them needs. Two tracks that end facing each other
in one lane, as the two leads of Watsonville's yard do, stand apart by the room of the two names of where they lead.

**On main track the normal leg keeps its lane, usually.** A main track that stays level shows the normal path at a
glance. On other track the view may turn the normal leg to 45 degrees where the plan is more compact that way. A yard
lead is the common case: the lead runs on down the slope through the normal end of each switch, each reverse end
runs level as a track of the yard, and the lead turns level at its last track (owner, 2026-12-20). A switch on a
lead stands on the lead's diagonal, so the lead is one straight line from the switch that leaves the main track.

**The width of a lane change is the unit of the plan.** One unit is the width of a 45 degree leg from one lane to
the next, so each connection takes as much of the page as any other.

- **A leg that crosses two lanes is two units wide** and stays at 45 degrees, where its place has the room. Otherwise
  it keeps to one unit and is steeper.
- **Level track between two switches is at least one unit long.** It shortens toward that where its place lacks room.
- **Yard and industry track may be drawn at half size**: half a lane between its tracks and half the length. That
  is track with no dispatcher's switch or signal on it. Its line is thinner too: it is there for reference, and
  the dispatcher does not work it. Main track, its crossovers and its passing sidings keep the
  full size.
- **A view may leave out what the dispatcher does not control**, and say what is there: "to Hollister",
  "Watsonville Yard".

**On a model board each lever has a column, 2 inches wide, and its switch is drawn over it.** The dispatcher checks
the lever under the hand against the track above it, so the columns keep the order of the line. The columns stand side by side: a switch lever, and the lock lever of a `LOCKED` switch, each take one. Track with no lever
takes the room that is free: a yard lead or a stub runs out over the next place's columns where that place has no
track in those lanes. It reaches a unit or two beyond its own columns, and only where it needs to (owner,
2026-12-20).

**The board leaves out what the dispatcher does not work.** A permissive mast and its joint are not drawn. The blocks
of the plain track between two control points have one lamp among them. A place with no lever, no signal and no
detection is one dotted line between the things that it meets, with its name. Over the plain track between two
places stand two traffic lamps between arrows, in the row of the mileposts: they tell the dispatcher that a train is
in that track, and which way it is to move (owner, 2026-12-27).

**A power switch is drawn as a filled triangle** between its normal leg and its reverse leg, as the railroad draws
it.

**The view makes room by itself.** Where a leg leads into a lane that another track has there, the
order of the tracks says which one moves. At this point two rules seem correct:

- **A line is never drawn across another unless the design states a crossing there.** So a leg that
  leaves between the two ends of another track's loop lies inside that loop, and the outer track
  moves one lane further out. Add a spur to the main track under the Beet Loader, and the whole
  loader moves up one lane.
- **A leg that joins two different tracks takes no lane.** It is a crossover, and nothing moves. Join
  the same new switch to a loader track, and the plan stays as it was.

Where no order of the tracks avoids a line across another, the plan cannot be built as it is
stated: a crossing is missing, or the hand of a switch is wrong. It is a finding.

The rules are not complete ([Roadmap](Roadmap.md) 6).

#### The orientation of a switch on a drawing

It is two facts, in the terms of the prototype's engineering plans:

| Fact | Values | Defined | Source |
| :--- | :--- | :--- | :--- |
| Hand | `LH`, `RH`, `EQ`, `LHC`, `RHC` | Standing at the point of switch and looking toward the frog. `RH`: the diverging track curves off to the right of the through track. `LH`: to the left. `EQ`: both tracks diverge equally, and there is no straight through track. `LHC`, `RHC`: the main track is itself on a curve. | Stated on the switch (`switch.hand`). |
| Point | `FP`, `TP` | Moving in the direction of the line, or of the track. `FP`, facing point: a train meets the switch points first. `TP`, trailing point: it meets the frog first. | Derived from the joints and that direction. |

These are terms of the drawing and are fixed. Whether a switch is facing or trailing
to one train is an operating term. It depends on the direction of that train, and it
is not an attribute.

A diagram draws a diverging track above or below the through track from the hand, the
point and which end of the line the diagram puts on the left.

### 3.5 Level 3: the office and the field

*Serves R1, R4.*

Level 3 says who works a thing, and through what. Its relationships are of the kind
"works".

#### The tower, pulled apart

Level 3 begins with the tower ([Background](Background.md) 5.4). In a tower one
operator worked levers that moved the switch points and the semaphore blades, and a
locking bed between the levers prevented an unsafe move. The levers, the logic and the
devices were in one place.

The office and the field unit are that tower pulled apart. The levers went to a remote
office. Relay logic in a bungalow beside the track took the place of the locking bed,
and of the people along the line. A code line joined the two places.

#### An office and a field unit have the same three parts

| | Appliances | Logic | Code line |
| :--- | :--- | :--- | :--- |
| Office | Levers and lamps. | The office's own. It makes controls from where its levers stand, and it sets its lamps from indications. It decides nothing about safety. | The end that sends controls. |
| Field unit | Turnouts, sensors and signal masts, and the levers and lamps of a crew, on the fascia or on a local panel. | The safety logic. | The end that sends indications. |

A lever or a lamp is one kind of object wherever it stands. What differs is the logic
that reads it: the office's, which states intent, or the field unit's, which decides.

**The field unit holds the safety logic.** It is Codeline's form of the prototype's
relay logic. It is above the switch, the signal and the track circuit, and below the
code line, and it is the one place that sees every demand and every report. It decides
which demand becomes a command, it refuses a demand that is unsafe, and it makes each
indication from what an object reports.

**The safety logic follows the AREMA relay logic.** That logic is proven in the field
and robust, and it is the core of the field unit. The aim is that the
locking, the indications of the signal masts and the sequence of an operation can be
checked against it.

**A layout sometimes needs that logic relaxed, or set aside.** One case is an office
that goes offline, and [Codeline](Codeline.md#engineering-principles) 1 says what its field
units fall back to. That fallback is a stated departure from the relay logic. A layout chooses it once, for all its interlockings
([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)).

**A field unit and an interlocking are different things.** A field unit holds the
safety logic and the local logic for one or more interlockings. An interlocking is
never split between field units.

**The local logic** is the logic for what is worked at the place and not from an
office: a lever and lamps on the fascia that work a switch, a control panel for a
garage door that moves, streetlights, an animated stoplight. That logic needs a place
to run, and the field unit is that place. Part of it is defined: the logic of a Smart
Appliance. The rest is not defined yet.

**A lever is a control input, and what it works decides whether the safety logic has
a part.** A lever can ask for something that the safety logic protects, such as the
points of a switch in an interlocking. That demand passes the safety logic as every
other demand does. A lever can also work something that is independent of the safety
logic, or that touches it only in part: a lever for the streetlights, a button that
starts an animation, the selection of a route through a yard by entrance and exit
(N/X), a telephone ringer. Only the local logic reads such a lever.

The interlocking is what most of the safety logic is about: its routes, its home
signals and its limits. A field unit also works what lies outside those limits. A switch beyond
the last signal that a crew works with a lever is the field unit's: the field unit
takes the crew's demand and holds the points while a train is on them.

**A layout adds to the field unit.** On the prototype the relays worked the machines,
and people worked everything else. On a layout many more things are sensors and
actuators, so a field unit also carries their inputs and outputs, and the levers and
lamps of a fascia or a local panel. The safety logic is the same.

The field unit's logic reaches every appliance through the Smart Appliance contract,
whatever stands behind it: a device of its own on the network, or a Smart Appliance
that is generated on top of a remote I/O system or of the field unit's own inputs and
outputs. Level 4 states which (3.6), and the safety logic does not depend on it.

#### Where "works" is stated

"Works" is stated in three places: at each end of the code line, and on the line.

| Place | What works what |
| :--- | :--- |
| The office | A dispatcher works a lever. The office's logic reads its levers and makes the controls of each station from them. It takes the indications of each station and sets its lamps from them. |
| The code line | The code line carries the controls of a station from the office to its field unit, and the indications of that station from the field unit to the office. |
| The field unit | The safety logic takes the controls of its station and the levers of its crews. It commands an object with that object's commands (`normal()`, `reverse()`, `lock()`, `unlock()` for a switch), and it reads that object's attributes. It makes the indications from those attributes, and it sets the crew's lamps. The object works its appliance (3.6). |

**The office never commands a switch.** It states a control, and the field unit decides
whether that control becomes a command. No refusal is sent. The indication is the only
answer, and a lever that disagrees with its lamp is how a dispatcher learns that the
field unit did not act.

**What a lamp shows is made by the office's logic.** An indication states a fact, and
a lamp is on or off. The office's logic stands between the two:

- It lights the stop lamp of a signal lever while neither direction is indicated. No
  indication says stop.
- It blinks the stop lamp of a signal lever while time is running.
- It blinks the lit lamp of a switch lever while the lever does not stand at the end
  that is indicated.
- It does what belongs to one office machine alone: a lamp that shows activity on the
  code line, a bell that rings when an OS section becomes occupied.

These are equations of the office, as the lockings are equations of the interlocking
([`Object:OFFICE`](DataModelObjects.md#13-objectoffice)). A lever and its lamps have no part in this. They are an appliance whose inputs and
lamps are on or off ([`Object:SWITCH_CONTROL`](DataModelObjects.md#4-objectswitch_control)).
The same appliance on a fascia is read by the field unit's logic.

**A crew's lever reaches the field unit with no code line.** It is one more demand
that the safety logic sees.

**An interlocking is joined to the next one along the track.** Each end of the track
between two interlockings is protected by the interlocking at that end, and neither
clears a signal onto that track against the other. The connection is the same whatever
is on the other side: another interlocking that the same dispatcher works, with
automatic block signals between the two; a tower; or a yard, which originates and ends
traffic by itself. It is also the same whether one field unit holds both interlockings
or each has a field unit of its own. The connection is H and D: what the place in
front gives to the signal in rear of it. H says the track in front may be entered, and
D says the next signal shows better than stop. Nothing else passes between the two,
and each giver owns what goes into its H
([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)).

**The track between two interlockings is signaled, or it is worked under an
authority.** Where it is signaled, it is detected end to end (3.4), and H and D join
the two as above. Where the main line between them has no detection and no automatic
block signals, nothing passes between the two interlockings. Trains are kept apart by
the dispatcher's authority (a track warrant, a DTC block, a track authority) and by
what the crews report, and no track circuit proves the track vacant. A mast that
governs movement onto such track, and likewise onto an industry track or into a yard,
has no one in front of it: its H is given by rule, its D is not, and it says only that
its own interlocking is lined and clear
([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)).

**A designer states four things** at this level:

- who may ask for a thing (for a switch, `switch.authorization`);
- the office whose territory holds it;
- the field unit that works it;
- the levers and lamps that someone builds.

The controls and the indications follow from these by rule, and nobody states them
([Code Line Interface](codeline/README.CodeLine.md) 7). A control exists whether or
not a lever is built for it.

[Codeline](Codeline.md) 7 follows these relationships for the switch.

#### From a control to the points, at the field unit

The dispatcher moves switch lever 829 to reverse and presses CODE
([`Object:SWITCH_CONTROL`](DataModelObjects.md#4-objectswitch_control), example).
Switch 829 at CP Corporal is a power switch that the dispatcher works. At the field unit:

| Step | What happens | The switch | The indication |
| :--- | :--- | :--- | :--- |
| 1 | A control packet arrives. The field unit reads it against the control packet of its station. A packet that does not have exactly those terms is ignored as a whole. | `demanded` `NORMAL`, `position` `NORMAL` | `829NWK (829RWK)` |
| 2 | The safety logic judges each control of the packet on its own. A control that is unsafe is not acted on, and every safe one is ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). | | |
| 3 | The arbiter finds the demand that is allowed. `switch.authorization` is `DISPATCHER`, so it is the control `(829NWS) 829RWS`. | | |
| 4 | The safety logic checks the vital lockings of the switch: detector, route, approach and time. None holds, so it has the switch enabled. They are checked whoever asks. | `enabled` | |
| 5 | The safety logic commands the switch: `reverse()`. | `demanded` `REVERSE`, `position` `NEITHER` | `(829NWK) (829RWK)` |
| 6 | The switch works its turnout appliance: it commands the turnout to reverse. Level 4 states what kind of Smart Appliance that is (3.6). | | |
| 7 | The turnout reports that the points move. | `position` `NEITHER` | `(829NWK) (829RWK)` |
| 8 | The turnout reports the points at reverse. The switch is proven. | `position` `REVERSE` | `(829NWK) 829RWK` |

**The indications follow what the switch has proven.** They are the switch's terms
`NWC` and `RWC`: the turnout's report, where it agrees with the demand. They are never
made from the control. The field unit
sends an indication packet after every control packet that it receives, and whenever an
indication changes.

**A vital locking that holds ends the path at step 4.** The switch gets no command,
`switch.demanded` stays `NORMAL`, and the indication stays `829NWK (829RWK)`. Nothing is
sent that says no. In the office, the lever stands at reverse against a normal
indication, and the normal lamp goes on blinking.

**A crew's lever enters at step 3.** The field unit reads the crew's switch control as
the office's logic reads the dispatcher's, and the arbiter finds the allowed demand
among the two ([Codeline](Codeline.md) 7). Steps 4 to 8 are the same, and the field
unit's logic sets the crew's lamps.

#### Territories

The track that one office covers is its **territory**. The office is a CTC machine or
a tower. Within a territory the linear structure gives every view one common axis of
position. An office model board shows this: its overview and its detailed track
diagram are two views, one above the other and aligned along that axis. The overview
is level 1 and the track diagram is level 2. Each shows only what the dispatcher works
through that machine.

A branch is never on the same machine. It is under DTC or TWC, or under timetable and
train order, or it has a CTC machine and a code line of its own. The same dispatcher
can be responsible for both, and a screen can show both. A territory therefore belongs to an office, and a
dispatcher can have more than one.

**Between two territories is track that neither office works.** It runs from the last interlocking of the one to
the first interlocking of the other. It has automatic block signals that work by themselves, and the absolute home
signals of the two interlockings stand at its ends. The people on each side are different, and a train is handed
from one to the other there.

**The authority on that track comes from the absolute signal that lets a train onto it.** One of the two dispatchers
clears that signal, and its state reaches the other end as H. The other end then cannot clear a signal onto the
same track against it. The authority ends at the home signal of the next interlocking. So with the subdivision of the
Hollister Branch defined, a train that returns from the branch is governed by the mast of the Coast Line that protects
switch 797 at Carnadero. It stops at that mast while the mast shows stop, and waits there until the dispatcher of the Coast
Line clears the signal.

![Two interlockings worked by two offices, with automatic blocks between them](datamodel/two-offices.svg)

Neither office works a switch or a signal of the other. They coordinate in two ways:

- By voice: telephone, telegraph or radio. This is not in the data model.
- By signals. The two interlockings at the ends of that track are joined as any two
  interlockings along the track are, above.

The safety logic on each side is in its own field units, and it does not depend on
what the people arrange by voice.

**A tower** ([`Object:OFFICE`](DataModelObjects.md#13-objectoffice)) has the
interlocking that it works as its territory, and its operator coordinates with a dispatcher as above.

The switch where a spur leaves a CTC main line is on both diagrams, because it is
powered, locked or dual ([Background](Background.md) 5.3). A switch further along the
spur that only a crew works is in the data model and on the builder's plan, and is on
neither diagram.

### 3.6 Level 4: the implementation

The implementation model is below the Smart Appliance contract
([Codeline](Codeline.md) 6). An appliance states the object of the data model that it
carries.

**Level 3 says what does the work, and level 4 says what it runs on.** An office and a
field unit are logic. A processor is the board or the computer that runs them, and it
owns the I/O that is wired to it. One processor can run several of them, up to an office
and every field unit of the layout. The processor states what it runs, so a field unit
moves to another board with no change at level 3
([`Object:PROCESSOR`](DataModelObjects.md#21-objectprocessor)).

**A processor implements appliances and states their wiring.** Each appliance is
implemented by one processor, on that processor's own I/O.

**A processor owns its transports and states its bindings.** A transport is a mechanism:
a call inside the program (`LOCAL`), an MQTT broker, a C/MRI serial line or the line wires
of a relay code line. An encoding exists only inside a transport, and it binds the code
line or the appliance API to that carrier. The binding that each connection uses is
derived from what the processors state
([`Object:TRANSPORT`](DataModelObjects.md#23-objecttransport)).

**A design is complete at level 3.** At this point it seems correct that every switch, mast, track circuit, lever
and lamp is an appliance by derivation, and that an appliance with nothing stated below it is simulated: a field unit
or an office that states no processor is hosted by the run (owner, 2026-12-30). Level 4 is a later choice for each
appliance, and the logic above the Smart Appliance contract is the same with it and without it. A missing statement of
level 4 is no finding; a contradiction inside level 4 is one.

**A Smart Appliance is simulated or physical, and a physical one is of three kinds**
([Smart Appliances](SmartAppliances.md#4-realizing--wiring-smart-appliances) 4). A logic uses all of them through the same
API. On a layout the physical kinds are:

| Kind | On a layout | Example |
| :--- | :--- | :--- |
| Stand-alone | A device of its own, which speaks MQTT. | A battery-powered signal mast on WiFi. |
| Proxy | One of a bank on a remote I/O system. | A node on C/MRI or on LocoNet. |
| Local | One of a bank on I2C expanders and the pins of the processor. | A field unit's own expander. |

**An appliance supplies what its hardware cannot sense.** A requirement of the safety
logic that needs a report is met by the appliance. Where a sensor exists, the appliance
reports what it senses. Where none exists, the appliance reports what it was commanded:
a signal mast with no sensor for its lamp, a turnout with one point contact or none.
The safety logic believes only a report, and it never asks which of the two it was
([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)).

**A bank that goes offline takes every appliance on it.** The bank is a node of a
remote I/O system, such as C/MRI, or a local one, such as an I2C expander. One that
does not answer is not one appliance at fault. Nothing on it works and
nothing on it can be controlled, and that can stop a layout. An object that reads its
restrictive state, one by one, is not an answer to that. A robust system tells the
maintainer the root cause once, for a remote node and for a local expander alike:
"node 17 (Watsonville) is offline" can be acted on, and a dozen faults of single
appliances cannot. How that alert is made, and what still
runs, is not defined ([Roadmap](Roadmap.md) 6).

**An appliance on the processor of the logic that uses it is used through `DIRECT` on
`LOCAL`.** The call has no encoding, no broker and no decoding, and so none of their
delay. The appliance is also exposed through each appliance binding that its processor
states, for monitoring and maintenance.

## 4. The Form of an Object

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

An object's entry states what the object is and what it does. The relationships
(section 3) state what it is connected to, and [Codeline](Codeline.md) 7 states how an office and a code
line use it.

The [Cluster Reference](clusters/README.Clusters.md) fixes how a cluster is described,
and the data model uses it for every object. A cluster has these parts:

| Part | What it is |
| :--- | :--- |
| Commands | Typed operations that express intent. A command returns nothing. Its result arrives as a changed attribute. |
| Events | Notices of something that happened once: a fault, a button. |
| Attributes | Named properties, each with a type, a persistence class and an access class. |

**The attributes are the state** ([Cluster Reference](clusters/README.Clusters.md)). The set of an object's attributes is, by definition,
its complete functional state. An attribute's classes say who writes it:

| Classes | Who writes it |
| :--- | :--- |
| `NV config`, with access `VITAL` or `RW` | A designer or a maintainer, when the [access class](clusters/README.Clusters.md#canonical-types--access-classes) allows it. |
| `volatile`, with access `RO` | The object alone: from a command, from a report of the world, or from its other attributes. It starts at its restrictive value. |

How and when a running implementation takes new configuration belongs to that
implementation.

The API says what can be asked. The **contract** says what the object promises:

- what is true after each command;
- what the object requires of the objects it depends on;
- what it does when a requirement is not met.

The contract is written as scenarios that use only the object's commands and
attributes, so that each promise can be tested.

The contract carries the fail-safe rule of [Codeline](Codeline.md#engineering-principles) 1: an
object whose state is ambiguous, or that depends on an object that cannot be trusted, presents its
restrictive state.

### 4.2 An object owns its facts and its logic

*Serves R4, R7.*

Each fact has one owner: the object that the fact is about. A value that follows from
other values is written only by its owner. An object that needs another object's answer asks that
object.

A change to one kind of object therefore stays inside that kind.

**The name is what the user calls a thing, and the ID is what the data model calls it**
([Data Model Objects](DataModelObjects.md#1-the-form-of-an-entry) 1). Every relationship holds an ID, and two things can have the
same name. Neither has a defined structure, so no logic reads anything out of them. Studio shows names and stores IDs.

**An ID has to be unique, and the model requires nothing else of it.** How it is spelled is for the designer and Studio to
choose ([Studio](Studio.md) 7).

**An ID is unique within its place and kind.** At this point that seems correct, because
railroads use a number again: Corporal and Sargent each have a switch 1. The same ID can stand for
two kinds at one place too, as Corporal has a block 832T and a track circuit 832T. So a thing is known by
its place, its kind and its ID together, and a list that covers the whole layout shows all three. The place is written
before the ID, as in `Carnadero:797`. Where a layout has several subdivisions, the subdivision can stand before the place, as
in `Coast:Carnadero:797`.
A thing that is at no place, such as a line, a main track of a band, an office or a field unit, has an ID that is unique
for its kind on the layout. The ID of a location is unique on its line, and a station has the ID of its location. An entry of
the catalog states any other scope: that of a selector is its office or fascia, and that of a transport its processor.

Railroads name things in different ways: one calls a signal mast 124EAB, and another calls
one M123.A. What such a name encodes (that the thing is a signal, its direction, its
heads) is stated as attributes and relationships of the object. A name is optional. A design tool can fill it from a
template over the attributes of the object ([Studio](Studio.md) 7), and the data model states no template.

A railroad is free to keep a naming practice, such as 815 and 815A for two switches
that move together. The data model states the fact itself: the two are members of a
gang, which is a grouping relationship. The design tool, or an importer, can use the practice
as a heuristic: from 3, 3A, 3B and 3C it works out a gang of four, and from 827 and 827D a
switch and its derail. It writes the relationship into the design, where the designer can
correct it, and everything else reads the relationship.

### 4.3 What changes the data model, and what reads it

*Serves R2, R4.*

The objects and their relationships are the data model, and a fact about the layout
is held there and nowhere else. The data model changes all the time. A designer adds,
changes and removes objects and relationships, and operation changes attributes.

Three things change the data model:

- A **controller** turns a person's action into a change. In operation the change is a
  command on an object: a dispatcher's lever, a crew's lever. In the design tool it is
  also the addition, change or removal of an object, a relationship or a configuration
  attribute.
- An **appliance's report** carries a change in the world into the data model: a track
  becomes occupied, or the points reach reverse. No person takes part.
- An **object's own logic** writes its derived values when the values they follow
  from change.

One thing reads the data model:

- A **view** reads attributes and receives events: a track plan, the face of a CTC
  machine, a control and indication chart, a wiring list. A view holds no fact of its
  own.

Validation and each generator are views. A simulation runs the objects as they are. Its
simulated world ([Codeline](Codeline.md) 7) supplies the appliances' reports, and people act on it through
controllers.

A CTC machine is a view and a controller at once.

**The data model is built one step at a time, and it is valid after every step**
(R3). No object has to arrive together with what it needs:

- A switch that a dispatcher works can exist before its OS track circuit, before a
  signal protects it, and with ends that join nothing yet.
- An object can exist with no place on the track. A switch can be stated from its
  controls alone, `1NWS` and `1RWS`, before anyone draws it. It is the same switch, and
  the same record, as one that was drawn first and has no controls yet.
- Whatever is missing is reported by a finding, with a way forward. A finding is not a
  fault: the design simulates as it stands
  ([plocher/Codeline#50](https://github.com/plocher/Codeline/issues/50)).

A design tool can take many steps for the designer at once, and the result is the
same as if each had been taken alone ([Studio](Studio.md) 6).

Each view is defined by a rule that the data model can evaluate. [Studio](Studio.md) 5 defines the
views.

**A finding is the result of a validation check**, and it is information
([`Object:VALIDATION_CHECK`](DataModelObjects.md#36-objectvalidation_check),
[`Object:FINDING`](DataModelObjects.md#37-objectfinding)). A check can be enabled or disabled. At this point it seems
correct that a finding has one of three outcomes (owner, 2026-12-22):

| Outcome | What the designer does | When the checks run again |
| :--- | :--- | :--- |
| Fixed | Changes the design. | The finding does not arise. |
| Dismissed | Clears it from the list. A deleted finding is the same. | The finding returns. |
| Ignored | Accepts it as an exception, with a reason or without one. | The finding is ignored. |

The layout states the checks that are disabled and the findings that are ignored. When the
check of an ignore runs and does not give its finding, the ignore is deleted silently. What becomes of the ignores of a
disabled check is open ([Roadmap](Roadmap.md) 6, item 26). *Proposed, and not yet ruled:* Studio is what deletes the
ignore, and a tool that only reads the design leaves the list as it is.

**An error of form is an error, and it is no finding.** The file cannot be read as a design
([Layout File](FileForm.md#52-errors-of-form) 5.2). At this point it seems correct that no check disables or
ignores it (owner, 2026-12-22). A tool that uses a design refuses the file. [Studio](Studio.md) 7 has the notes on
repairing one.

**The item of a finding is one object.** What it is on track that joints cut into several sections is a question of level 2
([Roadmap](Roadmap.md) 6, item 26).

**What a design of levels 1 and 2 is checked for.** Each of these is a finding, and the design simulates with it. Which of the
checks run on a design follows from the things that it states (3.2). The list grows as the data model does:

| Subject | A finding |
| :--- | :--- |
| A line | The distances of its stations fall along the line with no equation between them, or two stations have one name. |
| An edge | It names a subdivision that the layout does not define. |
| A location | A thing that needs one refers to none, and neither does its place. |
| A thing of track | It carries no line's tag. It is a section or a switch, and carries the tags of two lines. |
| Bands | One runs backward. Two of one list share a stretch of the same track. |
| The main tracks of a band | Two bands list one main track and state different currents of traffic for it, or one states a current and the other none: each of the two has a finding. |
| A section | It carries the IDs of two main tracks. |
| Assignments | One runs backward, or names a station that its line does not have. Two share a station. A layout has several offices, and a station with an interlocking is assigned to none. |
| A DTC block | It begins or ends at a station, reaches outside its band, or shares a stretch with another. |
| Main track | No band of its line and no subdivision gives it a method of operation. |
| A tag | A factory tag is on an object of a type that does not carry it. |
| A siding | It is under a CTC band, and no track circuit covers it. |
| A crossover | It is under a CTC band, and no track circuit covers it. |
| A gang | A member follows itself or a follower, or states an authorization of its own. A follower is `MANUAL`. |
| A switch | It states no operation, or it follows no other and states no authorization ([File Form](FileForm.md#38-switch) 3.8). It is `DISPATCHER`, `DUAL` or `LOCKED`, and it states that it has no track circuit, or nothing that it states covers it ([`Object:SWITCH`](DataModelObjects.md#2-objectswitch)). It is `DISPATCHER` or `DUAL`, and `MANUAL`. It is `CREW`, and two or more of its ends are on main track under CTC. |
| A track circuit | It is in no block. It is in two, and it is not an optical detector at the joint between them. It is current-sensing, and so is another between the same insulated joints. |
| An interlocking | A track leads into it with no home signal. The masts of two places cover the same track. |
| A crossing | No signal governs one of its tracks. |
| A mast | Its signal or its grade plate does not agree with its kind. |
| An insulated joint | The method that it states contradicts the method beside it. |

### 4.4 The form in the filesystem

*Serves R3, R4, R7.*

**One JSON file records a design.** [The Layout File](FileForm.md) defines its form: every
kind with its fields, how one record refers to another, and how a program reads and writes
the file. [CP Corporal](examples/corporal.design.json) is the worked example. The form
covers the four levels: the offices, the field units and the processors are parts of the
same file. The office's panel and the crew's controls have no form yet
([Roadmap](Roadmap.md) 6).

| Part of the file | It holds |
| :--- | :--- |
| `version` | The version of the form, so that a program knows how to read the rest. |
| `layout` | What belongs to no place: the subdivisions and their lines, each with its locations, its stations, its bands and its annotations, and the tags, the layers, the groups and the recipes. |
| `places` | Everything else, by place, then kind, then ID. |
| `derived` | What was worked out from the rest when the file was saved. |

The form keeps these promises to the data model:

- **Each fact has one source** (R4). The file holds what the designer stated. What is
  absent has the default that the catalog states. An editor loads the stated part. A reader such as a view or the
  simulation loads that and the derived part ([Layout File](FileForm.md#21-the-parts) 2.1).
- **The attributes in the file are those of class `NV config`** (4.1), under their catalog
  names. Operating state is never written.
- **A design is a valid file at every stage** (R3). Only a mistake of form makes a file
  invalid. A missing part or a mistake of logic is a finding (4.3).
- **What a name suggests is stated in fields** (4.2). A design tool or an importer can fill
  them in from the railroad's naming. Every other program reads the fields and not the name.
- **The thing that does not move states what is installed on it** (3.4).

## 5. Requirements

The requirements come from the statement of what the project builds:

> We are building a model railroad layout design tool that supports historical
> prototypical railroad operation. It will validate and simulate the design, and it will
> generate derivative artifacts from the design, including builder plans, wiring
> diagrams, operational documentation and firmware source code.
>
> The architectural design of this system is based on functional objects that combine an
> API with a behavioral contract. These are collected into a Functional Data Model and
> an implementation model.

Each requirement has a measure that shows when it is met.

| # | Requirement | From the statement | Measure |
| :--- | :--- | :--- | :--- |
| R1 | **Fidelity.** The data model states a layout's operation in the prototype's own terms. | "historical prototypical railroad operation" | The reference layout is stated in full, with no fact held outside the data model. |
| R2 | **Executable.** The data model contains enough to operate the layout without hardware. | "validate and simulate the design" | The reference layout operates in simulation from the Functional Data Model alone. |
| R3 | **Usable when partial.** A design validates and simulates at every stage of its growth. Each finding is reported with a way forward. | "design tool" | The running example ([Background](Background.md) 5.1) simulates after each stage of [Studio](Studio.md) 6. |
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

These people rely on the data model:

| Person | Relies on it to |
| :--- | :--- |
| Layout designer | State the layout: its lines, its locations, its control. |
| Builder and electrician | Know what to install and how to wire it. |
| Maintainer | Find what is at fault. |
| Dispatcher | Control traffic from the office. |
| Crew | Operate a train over the layout under the authority in force, know where an instruction takes force, and work switches on the ground. |

A crew is an engineer, a conductor and a brakeman. On a layout one person often does
all three jobs.

## 6. Tests

The rules of sections 3 and 4 are applied through seven tests. A disagreement about
what the data model means is settled by the test for its question. A new idea fits the
data model when it passes every test that applies to it.

| # | Question | Test |
| :--- | :--- | :--- |
| T1 | Is it an object, a cluster or an attribute? | It is an **object** if the prototype names it and it has relationships of its own. It is a **cluster** if it is a capability that more than one kind of object can have. It is an **attribute** if it is one fact about one object. |
| T2 | Is a relationship an object? | Yes, if it has an attribute or behavior of its own, or more than two ends (3.1). |
| T3 | Is a fact functional or implementation? | Replace the hardware with a simulation. If the fact is still true, it is functional ([Codeline](Codeline.md) 6). |
| T4 | Which object owns a fact? | The object that a railroader would ask. If the fact can change while that object stays the same, the owner is wrong (4.2). |
| T5 | Which class of attribute is a value? | Every value of an object is an attribute (4.1). It is **configuration** (`NV config`) if a designer or a maintainer chooses it and no command changes it. It is **volatile** and `RO` if it changes in operation, by a command or by a report of the world, or if it follows from other attributes. Then only the object writes it. |
| T6 | Is it data model or view? | If two presentations must agree about it, it is data model. If one presentation can differ, it belongs to that view (4.3). |
| T7 | What is it called? | By the prototype's term where one exists. A term of this project is defined by its function where it first appears. |
