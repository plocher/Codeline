[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ [Data Model](DataModel.md) · [Objects](DataModelObjects.md) · **▸ Layout File** · [Glossary](Glossary.md)
---

# The Layout File

A layout's design is held in one file: the line and its stations, the track, the detection of
trains, and the signals. This document says what that description is for and how its parts
work together, and then how it is written. It is for a developer who writes a program that
reads or writes the file, or a JSON schema that checks it.

<details>
<summary>Contents</summary>

- [1. The Design and Its File](#1-the-design-and-its-file)
- [2. From the Design to the File](#2-from-the-design-to-the-file)
- [3. Reference by Kind](#3-reference-by-kind)
- [4. References and Connections](#4-references-and-connections)
- [5. Reading a File](#5-reading-a-file)
- [6. Writing a File](#6-writing-a-file)
- [7. CP Corporal, from Track to File](#7-cp-corporal-from-track-to-file)

</details>

## 1. The Design and Its File

### 1.1 The problem that the file solves

A model railroad that runs as the prototype did is one design with many faces. The builder
sees track to lay. The dispatcher sees a track diagram with levers. The safety logic sees
switches, blocks and signals, and the person with the soldering iron sees wires. When each
of these has a drawing, a table or a program of its own, the same facts are in all of them.
A signal is moved on one, the others are not corrected, and after a while nobody can say
which is right.

**The layout file gives the design one home.** It describes the railroad once, and
everything else is made from that description, as a program is made from its source code. A
change starts in the file, and every track plan, simulation, wiring list and program that is
made from it changes with it.

That lets each of its users do something that a set of separate drawings does not:

| Who | Can | Because the file |
| :--- | :--- | :--- |
| The designer | Start with a list of stations, draw one place at a time over years, and simulate what there is so far. | Accepts an unfinished design, and a program can say what is still missing. |
| The designer | Correct a fact in one place and have it right everywhere. | States each fact once. |
| Someone with a layout drawn in another program | Bring it in, and go on from there. | Holds what is known, and leaves out what is not. |
| A view, a simulation, a generator | Answer its own questions: what a train can reach, which signal protects a switch, what the dispatcher sees. | States how things are joined, so that the rest can be worked out and nobody has to enter it. |
| Two people who work on one design | See exactly what the other one changed. | Is always written in the same order. |

### 1.2 How a layout is described

A railroad is described in layers. Each layer answers one question, and can be drawn before
the next one exists. The first is the line. The others are one drawing of the track, which
gains detail: the rails come first, then detection and signals are added to them.

**The line: where are we, and what holds here?** A line is the spine of the layout: its
stations in order, as a timetable lists them. Some facts hold for miles, such as how many
main tracks there are and by what method trains are given authority.
Each is laid along the line as a **band**, from one station to another. The line asks nothing
of the other layers. A timetable alone is a layout. Drawn with its main tracks it is the
simplest diagram of the railroad, and the rows after it look closely at one station.

![The line: two stations, with bands between them and double track from one to the other](datamodel/layer-line.svg)

**The track: what is joined to what?** At each **place** along the line are the rails
themselves: pieces of track, switches, derails, crossings and ends of track, each joined end
to end to the next. This layer tells a program every way that a train can go. It asks one
thing of the line, which is the class of its main track, so an ordinary piece of track does not
say how fast a train may go on it. Nor does it say that it is main track, because that follows
from the switches: main track goes on wherever the dispatcher directs trains.

![The track: the rails at the station, with a switch and a spur](datamodel/layer-track.svg)

**Detection: where is a train?** **Insulated joints** cut the rails into sections, and a
detector watches each section. A **block** is one section or several that the dispatcher sees
as one. Detection is a property of the track and not another thing beside it, so a drawing
shows it in how the track itself is drawn: here, detected track is thick and solid, and dark
track, which has no detector, is hollow. Detection asks the track how far a section runs, so
the designer names one thing in the block and not everything in it.

![Detection added: solid track is detected, hollow track is dark](datamodel/layer-detection.svg)

**Signals: may a train go?** A **mast** stands at an insulated joint and governs the track
beyond it. It is drawn on the right-hand side of the track, as the engineer of an
approaching train sees it, so a drawing shows which way each mast governs. A **signal** is
what the dispatcher works with one lever, and it can have several masts. Signals ask the
track for the ways beyond the mast, and they ask detection whether the blocks on that way
are vacant.

![Signals added: a mast at each joint around the switch](datamodel/layer-signals.svg)

**The insulated joint holds the layers together.** It ends a piece of track, it bounds a
section, and masts stand at it. The three layers therefore meet at the same points, and no
layer has to measure where another one is.

**What follows from them** is not described, because it can be worked out. The masts give
the limits of the interlocking. A route runs from a mast over the track that it governs, with
one route for each way through the switches. One switch between three masts has four: from the
left to the main track or to the spur, and from each of those back to the left.

![Derived: the limits of the interlocking, and the four routes through it](datamodel/layer-derived.svg)

| Derived | From |
| :--- | :--- |
| Which track is main track. A view of the main line alone needs no more. | A starting point, who may ask for each switch, and the signs where a method of operation ends. |
| The limits of each interlocking. | The signal masts, and the track between them. |
| The routes from each mast, with the switches and the blocks that each one needs. | The track, the blocks and the masts. |
| Findings: what is missing from the design, and what contradicts. | All of it. |

**A whole railroad is described in the same way.** Here are two lines: the Coast Line from Lick to Watsonville, and the
branch to Hollister, which leaves it just before Luchessa. Its mileposts and car counts are illustrative:

![Two lines, with seven stations, double track, two sidings, and a branch under DTC](datamodel/railroad.svg)

A timetable says the same as a table of stations. Neither is drawn or typed by hand, because both come from the one
description, and a correction of a milepost changes both:

| Line | Milepost | Station | Siding holds | To the next station | By |
| :--- | ---: | :--- | ---: | :--- | :--- |
| Coast | 51.6 | Lick | | One main track | CTC |
| | 77.8 | Gilroy | 20 cars | One main track | CTC |
| | 78.4 | Luchessa | | Double track | Current of traffic |
| | 81.5 | Christopher | | Double track | Current of traffic |
| | 83.0 | Corporal | | One main track | CTC |
| | 83.5 | Sargent | 24 cars | One main track | CTC |
| | 99.1 | Watsonville | | | |
| Hollister | 0.0 | Carnadero | | One main track | DTC |
| | 10.0 | Hollister | | | |

Section 3.3 shows how its lines are written.

**The description ends at the appliance.** It says that switch 829 is moved by a motor and
that the dispatcher may ask for it. It does not say which wire reaches the motor. A
[Smart Appliance](SmartAppliances.md) carries out what the switch asks for, and the
office, the code line, the field units and the wiring are further layers that join on at
that point. They are levels 3 and 4 of the [Data Model](DataModel.md) (3.2). Studio records all of it in
this one file. So far the form has the railroad itself, which is levels 1 and 2, and from the levels above it
the maintainer call (3.14). The rest has no form yet, and will be added to this one.

### 1.3 What changes when something is edited

The layers are kept apart so that an edit stays small:

| The designer | Changes in the description | What follows with no further edit |
| :--- | :--- | :--- |
| Corrects the milepost of a station. | One number. | Every band that begins or ends at the station. |
| Moves a mast to another joint. | The lists of the two joints. | The limits of the interlocking, and the routes. |
| Cuts a block with an insulated joint. | The track becomes two pieces with the joint between them, and the block names both. | A second detector. The dispatcher still sees one block. |
| Ends a block at that joint instead. | Each piece gets a block of its own. | Two blocks to see, and a point where automatic signals can stand. |
| Draws the next place. | The new place, and what lies beyond the joint at its edge. | The routes run on into it, and the findings about the open joint go. |
| Lets the dispatcher work a switch that has a motor. | One fact of the switch. | Nothing about the track changes. |

### 1.4 The choices, and what they cost

Other forms could hold the same design. These choices give the file its shape, and most rules
later in this document follow from one of them.

#### What belongs in the file

**The file is a schematic of the railroad, and not a picture of it.** It states what the parts
are, how they are joined and how they work. The test for a fact is whether it would still be true
of the railroad if nobody drew it. The hand of a switch, a milepost and the river that the line
crosses all pass. The level at which a siding is drawn does not, and neither does a bend that makes
room on a crowded page, or the space between two stations.

So a view draws the whole plan from the schematic, by rules of its own, and the same file always
gives the same picture. The cost: nobody can move a track on a drawing to make it look better. If a
plan looks wrong, either a fact in the file is wrong or the rules of the view need to be improved,
and better rules improve every plan.

#### Where a fact is stated

**One file, and not a file for each place or each kind.** A design is saved, compared and
shared as one thing, and no part of it can be lost or be out of step. The cost: a large
layout is a large file. The order of the file is therefore fixed, so that a small edit is
still a small difference.

**A fact is stated once, and an absent fact has its default.** Two copies can disagree, and
then a program has to guess. So the file holds only what somebody decided, and an ordinary
thing has a very short record. The cost: a record cannot be fully understood without the
table of its kind, which gives the defaults. There is one such table for each kind. No place,
line or file sets a default for what is inside it, so a record means the same wherever it
stands.

**What holds along a line is a fact of the line, and not of each piece of track.** The class of its main
track is said once. What changes along the way is a band, said once for the whole stretch, as a
railroad's track chart says it. The cost: a program that wants to know what holds at a piece has to go
from the piece to its line.

**A band ends at a station, and not at a milepost.** The milepost is stated at the station
alone, so a correction disturbs nothing else. A band can also end at a thing, such as the joint where
CTC ends, or at a milepost where nothing marks the spot.

**Things are grouped by place, and do not each state their place.** This is shorter, and a
person sees the whole of Corporal together. The cost: a thing belongs to exactly one place,
and the designer has to choose one for the track between two.

#### How things are related

Four choices say which record names which. This is the place where the single track begins at Corporal, and below it the
records of the same six things. An arrow goes from the record that states a fact to the thing that it names:

![Switch 829 and joint J3 name each other, and every other fact is stated on one side](datamodel/relations.svg)

**The ends of things state what they join, and there are no separate records for
relationships.** A graph is often stored as a list of things and a list of the links between
them. On a track plan the symbols already show what is joined, and the file does as the plan
does, with one record less for every joint. The cost: a reader has to follow the references to
get the graph. A separate record suits a thing whose connections are not part of it, such as a
field unit and its ports.

**The thing that does not move states what is installed on it.** Rails stay where they are,
and signals are added, moved and taken away. So the joint lists its masts, and a mast does not
say where it stands. The cost: to find where a mast stands, a program looks through the
joints.

**Where a switch meets an insulated joint, both state it.** This is the one fact that is
stated twice. Each of the two can then be read alone, as a person reads them. The cost: they
can disagree, so a loader checks them.

**A name is a label, and what it suggests is stated in fields.** To a railroader `830WAB` says
signal 830, westward, heads A and B, and another railroad does it differently. A program that
took names apart would work for one railroad. So the signal, the direction and the heads are
each stated, and a reference is a structure and never a path to be split. The cost: more text,
which a design tool can mostly write for the designer.

The railroad's naming is still worth a great deal at the moment when a design is entered. A
design tool or an importer that knows the practice can work out that 3, 3A, 3B and 3C are the
four switches of a complete crossover, and that `827D` is the derail of 827. It fills in the
fields, and the designer can correct them. From then on the fields are the fact, and every
other program reads them and not the name.

#### What the designer has to say

**The designer places blocks, and not detectors.** In the usual case a block is one piece of
track with one detector, and a name is all that it takes. The cost: track with no detector,
which railroaders call dark, has to say so.

**An unfinished design is a valid file.** A design takes years, and it has to be saved, opened
and simulated on every day of them. A file can hold a timetable and nothing else, or one
switch that is joined to nothing. The cost: every program that uses a design has to cope with
missing parts. To help it, a loader tells an **error of form**, where the text cannot be read
as a design, from a **finding**, where the design is incomplete or mistaken.

**What is derived is saved in the file, and never read back.** A person or a script can look
up a route without a program that derives routes. The cost: after an edit by hand, the derived
part can be out of date. It carries a fingerprint of what it was made from, so that anyone can
tell.

### 1.5 What this document assumes

The words of the railroad are defined in the [Data Model](DataModel.md) and the
[Glossary](Glossary.md). What each object does, and the meaning of each attribute such as
`switch.authorization`, is in [Objects](DataModelObjects.md). This document says how they are
written.

**Not built yet.** No program reads or writes this form. The programs of this repository
read `tools/spcoast.layout.json`, which has another form
(`schema/layout-model/v0.0.1.json`).

What has no form yet, such as the office and the wiring, is listed in the
[Roadmap](Roadmap.md) 6, item 16.

## 2. From the Design to the File

### 2.1 The four parts

The file divides the description where section 1 divides it. What runs the length of the
railroad is in one part, what stands at a place is in another, and what was worked out is
kept away from both, so that nobody takes it for a decision of the designer.

| Part | What it is for |
| :--- | :--- |
| `version` | Tells a program which edition of this form the file follows, before it reads the rest. It is not the version of the design. |
| `layout` | Says which railroad this is, and holds the line layer. What is stated here holds for long stretches, and the track at every place along them can rely on it. |
| `places` | Holds the track, detection and signal layers, one place at a time, as the designer draws them. |
| `derived` | Gives the routes and the findings to a reader that cannot work them out. |

The first three are the **stated part**: every value in it is there because a designer, or an
importer on the designer's behalf, put it there.

![The layout file, and what reads and writes it](datamodel/file.svg)

A program that uses a design never works on the text. A loader reads the stated part and
builds a model in memory, with every reference followed and every default filled in. Views,
the simulation and the generators work on that model. A save goes the other way, and writes
the derived part anew. No arrow leads from the derived part to the model, because no loader
reads it.

The file is one JSON object with these four keys. Here is a piece of CP Corporal, cut short:

```json
{
 "version": "0.1",
 "places": {
  "Corporal": {
   "irj": {
    "J3": {"left": {"switch": "829", "end": "common"}, "right": "832T", "masts": ["830WAB"]}
   },
   "mast": {
    "830WAB": {"kind": "CONTROLLED", "signal": "830", "direction": "left", "heads": ["A", "B"]}
   }
  }
 }
}
```

It reads: at Corporal there is an insulated joint (`irj`) `J3`. On its left is the common
end of switch 829, and on its right is track `832T`. Signal mast `830WAB` stands at it.
That mast belongs to signal 830, governs movement to the left, and has two heads.

Only the version has to be there. Each of the other parts can wait until there is something
to put in it:

| Part | JSON type | If it is absent |
| :--- | :--- | :--- |
| `version` | string: `"0.1"` (6.3) | An error of form, because a reader cannot know how to read the rest. |
| `layout` | object, below | The design does not say what railroad it is, and has no lines yet. |
| `places` | object | The design has no track yet. |
| `derived` | object | No program that derives has saved the file. Nothing is lost. |

**`layout` says which railroad this is.** These facts are true of the whole layout, and they are the
ones that the Railroad symbol of a drawing carries:

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `name` | name | Expected | | The layout's name. |
| `railroad` | text | Optional | Not known | The prototype railroad. |
| `region` | text | Optional | Not known | The part of it that the layout follows. |
| `era` | text | Optional | Not known | The year or years: `"1992"`, `"1960+"`. |
| `rulebook` | name | Optional | Not known | The rulebook, which gives the aspects of the signals. |
| `car length` | whole number, scale feet | Optional | `50` | The standard car that this era counts in: `40` for steam and midcentury, `50` for modern. |
| `directions` | object: `left` and `right`, each text | Optional | Left and right | The timetable's words for the two directions. |
| `preferences` | object, below | Optional | The default of each | How Studio and the importers fill in what the designer leaves to them. |
| `line` | object: name to line (3.1) | Optional | No lines yet | The lines of the layout. |

```json
"layout": {
 "name": "SPCoast",
 "railroad": "Southern Pacific",
 "region": "Coast Line",
 "era": "1992",
 "rulebook": "GCOR",
 "directions": {"left": "West", "right": "East"},
 "preferences": {"mast names": "${signal}${direction}${heads}"}
}
```

**Facts and preferences are kept apart.** A fact says what the railroad is: its name, its rulebook,
which way is left. A preference says how this designer likes things to be filled in, and there will be
more of them:

| In `preferences` | Type | Default | What it guides |
| :--- | :--- | :--- | :--- |
| `mast names` | text | None | The name of a new mast. |
| `main track numbers` | `"top down"` or `"bottom up"` | `"top down"` | The names of the main tracks (3.1). |
| `trains keep to` | side | `"right"` | The direction of each track of `Double` (3.1). |
| `new track` | `"detected"` or `"dark"` | `"detected"` | Whether track that the designer places has track circuits (3.5). |

Any program can read both. Studio and the importers write what follows from a preference on the things
themselves, so a program does not have to work it out again, and a change to a preference changes
nothing that is already in the design.

**A line states what differs from the layout.** A layout can run through several divisions, each with
its own count of mileposts, or have a branch whose timetable has other direction words. Each such
stretch is a line (3.1), and a line can state any of these facts and any preference for itself. What it
does not state is the layout's:

```json
"layout": {
 "name": "Three Divisions",
 "rulebook": "GCOR",
 "preferences": {"mast names": "${signal}${direction}${heads}"},
 "line": {
  "Division A": {"stations": [{"name": "X", "milepost": 4.1}, {"name": "Y", "milepost": 9.7}]},
  "Division B": {
   "region": "Division B",
   "preferences": {"mast names": "B.${signal}${direction}${heads}"},
   "stations": [{"name": "Y", "milepost": 112.0}, {"name": "Z", "milepost": 118.3}]
  }
 }
}
```

### 2.2 Place, kind, name

A railroader finds a thing by asking where it is, what it is, and which one: at Corporal, the
switch, 829. The file is arranged by the same three questions, so a person can find a thing in
it, and a program can refer to a thing, without any other identifier.

```json
"places": {
 "Corporal": {
  "switch": {
   "829": {"common": {"irj": "J3"}, "normal": {"irj": "J5"}, "reverse": {"irj": "J2"}}
  }
 }
}
```

| Question | Key | What it gives |
| :--- | :--- | :--- |
| Where is it? | The place: `Corporal` | Everything at one place is together. A reference to something at the same place can leave the place out (4.1). |
| What is it? | The kind: `switch` | Tells a program which facts to expect, and what is meant by the absence of one. Section 3 has a table for each kind. |
| Which one? | The name: `829` | Tells it from the others of its kind at that place. |

What the three lead to is the thing's **record**: the facts about this one thing. In `layout`
there is no place to ask for, and a line is found by its kind and its name: `line`, `Coast`.

### 2.3 What a place is

A **place** gathers what a designer thinks of together, usually the track at one station. It
is a name to group things by. A track between two places belongs to one of them, as the designer
chooses, and that choice changes how the track is found and nothing about how the railroad works. A signal
and its masts belong to the place whose interlocking they are part of.

An industry can be a place of its own, and so can a collection of track that is not joined to
anything yet. It needs only a name that no other place has, and a made-up one such as `Group 1` will
do until it has a better one. The names within it are its own (3.0).

**A place can be at a location.** Three words are kept apart:

| Word | What it is | Examples |
| :--- | :--- | :--- |
| Location | A point on a line (4.4). | Switch 829, a mast, the joint where CTC ends, milepost 86.4. |
| Station | An item of the timetable and of the dispatcher, at a location (3.2). | Corporal, at milepost 83.0. |
| Place | A collection of things, which may be at a location. | Corporal, the Beet Loader, `Group 1`. |

Here the station and the two places are drawn apart. Each place is at a location on the line:

![The line with a station and a milepost, and the two places that are there](datamodel/place.svg)

A place states its location beside its kinds:

```json
"Beet Loader": {
 "location": {"line": "Coast", "milepost": 83.2},
 "track": {"Loader 1": {}, "Loader 2": {}}
}
```

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `location` | location, with `line` | Optional | The station with the same name as the place, where exactly one line has one | Where the place is. |

A place with no location and no station of its name is nowhere yet. The location tells a program which
line the place is on, and so whose rulebook, direction words and preferences hold there (2.1).

**A place has at most one interlocking**, and the interlocking has the name of the place. No kind stands
for it. A place with a controlled mast (3.13) has one, and its limits are derived from all such masts of the
place (5.5).

**Each signal is a control point.** Signals control the movement of trains, so an interlocking has as many
control points as it has signals: Luchessa has one, signal 784, and Corporal has two, 828 and 830. A signal
can govern many switches, and a switch is governed by at most one signal (3.12).

An interlocking is worked by a dispatcher or by a tower operator
([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). A place says which, beside its
`location`, only where the default is wrong:

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `operator` | `DISPATCHER` or `TOWER` | Optional | `DISPATCHER` where the method of operation is CTC, `TOWER` elsewhere | Who works the interlocking of this place. |

A control point has no name of its own in the file: the number of its signal tells it apart. The names West
and East, or North and South, belong to the telephone bungalows at the two ends of an interlocking, where a
maintainer answers a call. Each is a record with a name and a location (3.14).

**Every track into an interlocking has a home signal**, a `CONTROLLED` mast that a train meets before the first switch.
Trains can run in both directions on any track, and that includes double track, where a movement against the current
of traffic needs the dispatcher's special permission because no automatic signal protects it. The interlocking still
has a mast for it. So the masts give the limits on every side (5.5), and a track with none is a finding. At Corporal,
`828EA` and `830EAB` stand on the two main tracks from Christopher, and one of them faces trains that come against the
current.

## 3. Reference by Kind

Each kind has one job in the description, and the sections below begin with it: what the
thing is for, and what follows when it is stated. The table after it gives the exact fields.

| Layer | Kind | What it states | Section |
| :--- | :--- | :--- | :--- |
| Line | `line` | The stations in order, and what holds between them. | 3.1 to 3.4 |
| Track | `track` | One piece of track. | 3.5 |
| | `switch` | Where one track becomes two, and who may move the points. | 3.6 |
| | `derail` | Protection against a car that rolls out. | 3.7 |
| | `crossing` | Two tracks that cross and do not connect. | 3.8 |
| | `bumper` | An end of track. | 3.10 |
| All three | `irj` | An insulated joint, where the layers meet. | 3.9 |
| Detection | `block` | What the dispatcher sees occupied or vacant. | 3.11 |
| Signals | `signal` | What one signal lever works. | 3.12 |
| | `mast` | A signal mast, and the way that it governs. | 3.13 |
| Calling the maintainer | `maintainer call` | A call lamp at a telephone bungalow. | 3.14 |

### 3.0 Notation

**Columns of the tables**

| Column | What it says |
| :--- | :--- |
| Field | The key, exactly as written. Case and spaces count. |
| Type | The JSON type, or one of the types below. |
| Need | **Required**: its absence is an error of form. **Expected**: its absence is a finding, because the design is not finished. **Optional**: its absence means the default. |
| Default | What an absent optional field means. "None" means that the fact is not stated, and a program does not invent one. |

**Types**

| Type | What it is | Example |
| :--- | :--- | :--- |
| name | A string that names a thing. | `"830"` |
| text | A string that people read and no program does. | `"Westbound Main"` |
| milepost | A number, in miles and tenths, along one line. A second decimal is an error of form. | `83.0` |
| side | `"left"` or `"right"`. Along a line, left is toward decreasing mileposts, unless the line says otherwise (3.1). At a joint or a crossing it is one of the two sides of that thing, below. | `"left"` |
| location | One point of a line (4.4). | `{"station": "Corporal"}` |
| reference to ... | Section 4.1. | `"832T"`, `{"irj": "J3"}` |
| connection | What an end of track meets (4.2). | `{"switch": "829", "end": "common"}` |

**Lists.** An **ordered** list is kept as it is. An **unordered** list is a set: a reader
ignores its order, and the writer sorts it (6.1).

**Fields with a dot** are attributes of the catalog, under their catalog names:
`switch.authorization`, `signal.time`. Their meaning, type and default are the catalog's
([Objects](DataModelObjects.md)), and the tables repeat them for convenience. Only
attributes of class `NV config` are in the file. Operating state, such as where the
points lie, never is. A field without a dot belongs to this form.

**Closed lists of words** are written as the tables show them: `left` and `right` in lower
case, the catalog's words in capitals.

**Left and right are local to a joint.** On a wye or a balloon track a train comes back facing the
other way, so no left can hold for a whole layout. A joint's `left` and `right` name its own two sides,
and the `direction` of a mast is one of the sides of its joint. Where the track belongs to a line, the
designer uses the line's left. Where it turns around, either choice is sound, and the designer picks the
one that agrees with the lever. No program compares the left of one joint with the left of another: it
follows the connections.

**Drawings.** Every drawing of track in this document uses one style, and left is toward
decreasing mileposts:

| Drawn | It means |
| :--- | :--- |
| A thin line | Track, where its detection is not the subject. |
| A thick, solid line | Detected track. |
| A hollow line | Dark track. |
| A green line | Main track, where that is the subject. |
| A short bar across the track | An insulated joint. |
| A circle on a stem | A signal mast, on the right-hand side of the track as the engineer of an approaching train sees it. |
| A circle on the track | A switch that the text names. |
| A triangle on the track | A derail, filled where it puts a car off. |
| A small box on a stem | A sign. |
| A bar above the line | A band. |

**Names.** A name is a string with at least one character, and any character is allowed.
Names are compared exactly, so `J1` and `j1` are two names. Two kinds at one place can use
the same name: Corporal has a track `832T` and a block `832T`. A pattern such as
`${signal}${direction}${heads}` is a design tool's help for suggesting a name. The file
holds the finished name and never the pattern, and a suggestion never replaces a name that
the designer gave. A program that renames a thing changes its key and every reference to it
in one step.

A name is unique within its place and kind ([Data Model](DataModel.md) 4.2). Corporal and
Sargent can each have a switch `1`, and a reference from one place to the other says which place
it means (4.1).

### 3.1 `line`

A line gives the layout its order. Stating one tells a program what comes after what, which
way is left and which is right, and what holds from one station to the next. A view can draw
the railroad from it as a timetable does, before any track exists. Every piece of track on
the line then gets its method of operation from here, and main track its class. The line also says
where its main track starts.

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `railroad`, `region`, `era`, `rulebook`, `car length`, `directions` | as in the layout (2.1) | Optional | The layout's | What differs on this line. |
| `preferences` | object, as in the layout (2.1) | Optional | The layout's, one by one | The preferences that differ on this line. |
| `mileposts rise to` | side | Optional | `"right"` | The side toward which the mileposts of this line increase. |
| `stations` | list of stations (3.2), ordered as the mileposts rise | Optional | No stations | The bare timetable of the line. |
| `main track` | reference to a track | Expected, once the line has track | | One piece of its main track. The rest is found from it, below. A line is at no place, so the reference always states `at`. |
| `track class` | whole number, 1 to 9 | Optional | `3` | The class of its main track, which sets how fast trains may go on it (3.5). A branch is mostly `2`. |
| `mains` | list of bands (3.3), unordered | Optional | Nothing stated | How many main tracks there are, how they are used, and where. |
| `method` | list of bands, unordered | Optional | Nothing stated | The method of operation, and where. |
| `annotations` | list of annotations (3.4), unordered | Optional | None | What a view draws along the line. |

```json
"line": {
 "Coast": {
  "stations": [
   {"name": "Corporal", "milepost": 83.0},
   {"name": "Watsonville", "milepost": 99.1}
  ],
  "main track": {"at": "Corporal", "track": "832T"},
  "mains": [
   {"from": {"station": "Corporal"}, "to": {"station": "Watsonville"}, "is": "MT"}
  ]
 }
}
```

**Main track is found, and no piece of track has to say that it is main track.** Main track is the track that trains
occupy by authority, under any method of operation: CTC, DTC, track warrants, or timetable and
train order. Where the dispatcher works a switch, trains are directed both ways through it and
both are main track. A crew takes the other kind of switch to leave the main track, and there it
goes on along `normal` only. A program starts at the piece that `main track` names and follows
the track in every direction:

![From the start, main track passes both ways through switches that the dispatcher works](datamodel/main-track.svg)

| It comes to | Main track goes on |
| :--- | :--- |
| A derail, or any other insulated joint | To the other side. |
| A switch whose `switch.authorization` is `DISPATCHER` or `DUAL` | To all three ends. For a switch that follows another, the leader's counts (3.6). |
| A switch whose `switch.authorization` is `LOCKED` or `CREW` | Between `common` and `normal`. |
| A crossing | Straight across, on the same track. |
| An insulated joint that states a method on one side only (3.9) | No further. A yard or staging begins there, even where the dispatcher works the switches that lead to it. |
| An insulated joint that states a method on each side | To the other side, under the other method. |
| A bumper | No further. |

Three things follow:

- **A crossover that the dispatcher works is main track**, and so is the track between its
  switches.
- **A passing siding that the dispatcher works is main track, on both legs.** One train takes one
  leg and one takes the other, and neither leaves the main track.
- **Double track cannot end at a switch that a crew throws.** Where main track comes to the
  `reverse` end of a `LOCKED` or `CREW` switch, the track is a spur that is joined at its far end,
  or a crossover is missing. It is a finding.

Where a diagram draws the track has no part in this.

**A main track has its name on the track itself.** One piece states it, in `main` (3.5), and the
name runs from there in both directions: through joints and derails, and along `normal` at each
switch. It stops at the `reverse` end of a switch, and at the first switch that it meets in a place where
its `mains` band ends. Where the band ends at a joint or another thing of the track, it stops there. No other piece
repeats it:

```json
"819T": {"main": "MT1", "direction": "left"},
"820T": {"main": "MT2", "direction": "right"}
```

![The names MT1 and MT2 run from the piece that states them to the switches at A and B](datamodel/main-names.svg)

**An insulated joint never changes the name of a main track.** A joint that cuts `819T` in two leaves
both pieces `MT1`, and so is every other piece along that track. The file writes the name once, and
a program gives it to all of them. A design tool that cuts or removes the piece that holds the name
keeps it on one that remains.

A crossover joins two main tracks `reverse` to `reverse`, so neither name passes over it. The track
between its switches is main track with no name.

Where a band says `MT`, nothing is written, and the name is `MT`. Where it says `2MT` or `Double`, a
stretch without two names is a finding.

**On `Double`, the same piece states the current of traffic** of the track, in `direction`,
and it holds as far as the name does. Trains can run against it, with the dispatcher's special permission, and
without automatic signals to protect them. `MT` and `2MT` have no current of traffic, and a direction there
is a finding. So is a track of `Double` with none, or two tracks with the same one.

How a railroad numbers its main tracks, such as 1, 2, 3 from the top down, is a property of the
layout (2.1), and so is whether trains keep to the right or to the left. Studio and the importers
read both, and write the name and the direction on the track. A designer can write any others there.
Every other program reads `main` and `direction`, and knows nothing of the properties.

### 3.2 A station of a line

A station is a point on the line that other things can refer to. Its milepost is stated here
and nowhere else, so bands that end at the station move with it.

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `name` | name | Required | | What the timetable calls it. |
| `milepost` | milepost | Optional | None | Where the station is on this line. |

```json
"stations": [
 {"name": "Gilroy"},
 {"name": "Corporal", "milepost": 83.0},
 {"name": "Watsonville", "milepost": 99.1}
]
```

**The order of the list is the order of the stations**, as it is in a timetable or on a diagram of the line. The first
one is at the end where the mileposts are least. So a designer can draw a whole railroad before anything is measured,
and a program knows at any time what comes after what.

A milepost says how far, and not in what order. The mileposts that are stated rise along the list, and one that does not
is a finding: mostly it is a typing error, and the station stays where the list has it. Two stations of one line with
one name are a finding too.

A station on two lines is listed under each, with its milepost on each.

### 3.3 A band

A band says what holds over a stretch, so that no piece of track in the stretch has to. A
`mains` band says how many main tracks there are and how trains use them. A `method` band says how
trains are given authority there, and by which office. It is
[`Object:BAND`](DataModelObjects.md#18-objectband).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `from` | location | Required | | Where the band begins: the end with the lesser milepost. |
| `to` | location | Required | | Where it ends. |
| `is` | by the list, below | Expected | | The value. |
| `office` | name | Expected in `method`, except for `"Yard Limits"` | | The office that grants the authority. In `method` only. |
| `DTC blocks` | list of DTC blocks, below, unordered | Expected where the method is `"DTC"` | | The blocks that the dispatcher grants. In `method` only. |
| `main` | name | Optional | Every main track of the stretch | The one main track that the band is for, by its name (3.1). In `method` only. |

| In the list | `is` |
| :--- | :--- |
| `mains` | `"MT"`: one main track, used in both directions. `"2MT"`: two, each signaled in both directions. `"Double"`: two, each with automatic signals for its current of traffic only. `"Staging"`: none. |
| `method` | `"TT&TO"`, `"DTC"`, `"TWC"`, `"CTC"`, `"Current of Traffic"` or `"Yard Limits"` ([Background](Background.md) 5.2). |

`office`, `DTC blocks` or `main` in another list than `method` is an error of form.

Both are required because a band with one end has no extent, and nothing
sensible can be assumed for the other.

A band whose `from` lies after its `to` is a finding. Two bands of one list may meet at a
point. They may not share a stretch, unless each is for a different main track, and that is a finding too.

Three rules follow from what a band is:

- **A band that ends at a station is silent inside it.** A band from Lick to Luchessa and
  another from Luchessa on say nothing about the track within Luchessa. Where the number
  of main tracks changes, the bands meet at a station whose switches make the change.
- **Bands of one kind do not cut bands of another.** One main track can become two in the
  middle of a stretch of CTC.
- **On a line that is a loop**, one station at both ends means the whole loop.

The three bands of `mains` in this drawing meet at A and at B, where the switches are, and none
of them speaks for the track within a station:

![Bands meet at stations A and B, with double track between them](datamodel/layer-line.svg)

```json
"mains": [
 {"from": {"end": "left"}, "to": {"station": "A"}, "is": "MT"},
 {"from": {"station": "A"}, "to": {"station": "B"}, "is": "Double"},
 {"from": {"station": "B"}, "to": {"end": "right"}, "is": "MT"}
]
```

**Each method of operation needs other things**, and the method says what they are:

| Method | What it needs | Where the file has it |
| :--- | :--- | :--- |
| `TT&TO` | A timetable of the scheduled trains with their running times, and a rulebook that says which train waits. | The stations and the rulebook are here. The trains have no form yet. |
| `DTC` | Named blocks, a sign at the limits of each, and a radio. | The blocks are listed in the band, below. The radio is the crew's, and the file does not state it. |
| `TWC` | Locations that the dispatcher and the crew both know, for a warrant to run between, and a radio. | Every station, milepost, switch, sign and other named thing on the line. Nothing more is stated. |
| `CTC` | An office, a code line, field units, and interlockings with signals. | The interlockings and signals are here, and the office by its name. The rest has no form yet. |
| `Current of Traffic` | Two main tracks, each with a direction, and automatic signals. | `Double`, the directions on the track (3.1) and the masts. |
| `Yard Limits` | Nothing. No authority is needed, and so no office. | The band alone. |

A reader keeps a word that it does not know, and reports it as a warning.

**A stretch of DTC is one band, and its blocks are inside it.** One dispatcher has the whole stretch, and gives each
crew authority for one or more of the named blocks in it. So the band states the office once, and lists the blocks:

```json
"method": [
 {"from": {"station": "Carnadero"}, "to": {"end": "right"}, "is": "DTC", "office": "Branch", "DTC blocks": [
  {"name": "Carnadero", "from": {"milepost": 0.4}},
  {"name": "Hollister", "from": {"milepost": 7.0}}
 ]}
]
```

| Field of a DTC block | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `name` | text | Expected | | The name by which the dispatcher grants it. |
| `from` | location | Required | | Where it begins: the end with the lesser milepost. |
| `to` | location | Optional | Where the next block begins, or else where the band ends | Where it ends. |

![One DTC band with two blocks, and a sign where each of them begins](datamodel/dtc.svg)

**The designer chooses the limits with care**, because they decide what the dispatcher can do: where trains can meet,
whether a train of the usual length fits in a block or a siding, and whether a crew can work an industry without
holding more of the line than it needs. Under track warrants the same choice is made for each warrant, at any location
that both sides can identify. Under DTC it is made once, in the design.

**A block limit sign stands at each limit of a DTC block.** The crew has to see exactly where its authority ends, so a
limit is a specific location: a milepost, or a thing of the track such as a switch or a joint. A station is too wide,
and a block that begins or ends at one is a finding. Here one sign stands at milepost 0.4 and one at 7.0. The limit is
the statement of the sign, and nothing else states it. The end of the line's track needs no sign. A milepost serves on
dark track, which has no insulated joint to name.

A block mostly states where it begins and no more, so each sign is written once, and moving it is one change. The last
block states `to` where the band ends at a station. A block that reaches outside its band is a finding, and so are two
that share a stretch.

**The office of an interlocking** is the one that a `method` band names, where the band covers the station of the
interlocking or ends at it, on the line of its place (2.3). So where a branch leaves, the office of the line that it
leaves works the switch, and a `method` band of the branch has no say in it.

**Two offices on one line never share a station.** The band of each ends at the last interlocking that it works, and
the track between the two interlockings belongs to neither. Its automatic blocks work by themselves, with the home
signals of the two interlockings at its ends:

```json
"method": [
 {"from": {"end": "left"}, "to": {"station": "A"}, "is": "CTC", "office": "North"},
 {"from": {"station": "B"}, "to": {"end": "right"}, "is": "CTC", "office": "South"}
]
```

![Two interlockings worked by two offices, with automatic blocks between them](datamodel/two-offices.svg)

Here North works the interlocking at A and South the one at B. Two bands that name two offices and cover or end at
one station are a finding.

No band covers the track between A and B, and none is needed. A train gets its authority there from the absolute
signal that lets it out of A or of B, and those signals are in the file
([Data Model](DataModel.md#territories) 3.5).

**A band holds for every main track of its stretch**, because side by side they usually have the same method. Where
they differ, each track has a `method` band of its own, which names it in `main`:

```json
"method": [
 {"from": {"station": "A"}, "to": {"station": "B"}, "is": "CTC", "office": "North", "main": "MT1"},
 {"from": {"station": "A"}, "to": {"station": "B"}, "is": "Current of Traffic", "office": "North", "main": "MT2"}
]
```

Where the method ends at a different spot on each track, the joints say so (3.9).

**An office has no record yet**, since offices belong to level 3. A reader keeps the name
in `office` as written and does not look for the thing it names.

**The railroad of 1.2, in full**, has these two lines. Nothing in them needs any track to exist:

```json
"line": {
 "Coast": {
  "stations": [
   {"name": "Lick", "milepost": 51.6},
   {"name": "Gilroy", "milepost": 77.8},
   {"name": "Luchessa", "milepost": 78.4},
   {"name": "Christopher", "milepost": 81.5},
   {"name": "Corporal", "milepost": 83.0},
   {"name": "Sargent", "milepost": 83.5},
   {"name": "Watsonville", "milepost": 99.1}
  ],
  "mains": [
   {"from": {"station": "Lick"}, "to": {"station": "Luchessa"}, "is": "MT"},
   {"from": {"station": "Luchessa"}, "to": {"station": "Corporal"}, "is": "Double"},
   {"from": {"station": "Corporal"}, "to": {"station": "Watsonville"}, "is": "MT"}
  ],
  "method": [
   {"from": {"station": "Lick"}, "to": {"station": "Luchessa"}, "is": "CTC", "office": "Dispatcher"},
   {"from": {"station": "Luchessa"}, "to": {"station": "Corporal"}, "is": "Current of Traffic", "office": "Dispatcher"},
   {"from": {"station": "Corporal"}, "to": {"station": "Watsonville"}, "is": "CTC", "office": "Dispatcher"}
  ]
 },
 "Hollister": {
  "stations": [
   {"name": "Carnadero", "milepost": 0.0},
   {"name": "Hollister", "milepost": 10.0}
  ],
  "track class": 2,
  "mains": [
   {"from": {"station": "Carnadero"}, "to": {"station": "Hollister"}, "is": "MT"}
  ],
  "method": [
   {"from": {"station": "Carnadero"}, "to": {"end": "right"}, "is": "DTC", "office": "Branch", "DTC blocks": [
    {"name": "Carnadero", "from": {"milepost": 0.4}},
    {"name": "Hollister", "from": {"milepost": 7.0}}
   ]}
  ]
 }
}
```

The sidings are track, so their lengths are on the track at Gilroy and at Sargent (3.5).

### 3.4 An annotation

An annotation helps a person recognize where they are: a tunnel, a river, a highway. A view
draws it beside the line. No logic reads it, so it can be added or removed with no effect on
how the railroad works. It is
[`Object:ANNOTATION`](DataModelObjects.md#20-objectannotation).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `kind` | text | Expected | | An open word, such as `"tunnel"`. A view draws the kinds it knows, and a plain label for any other. |
| `name` | text | Expected | | What the view writes. |
| `at` | location | Expected, or `from` and `to` | | Its position, where it is one point. |
| `from`, `to` | location | Expected, or `at` | | Its position, where it has an extent. |

`at` together with `from` or `to` is an error of form, and so is one of `from` and `to`
without the other.

```json
"annotations": [
 {"kind": "river", "name": "Pajaro River", "at": {"milepost": 86.4}}
]
```

### 3.5 `track`

A piece of track is what trains run on and stand on between other things. Stating one gives
a train somewhere to go from whatever stands at each of its ends, and gives a block
something to cover. It has two ends and no branch. It runs from one switch, derail,
crossing, bumper or insulated joint to the next. A siding that insulated joints cut in three
is three records.

**The pieces between one switch and the next are one segment**, and the file does not have to say so. Track has no
branch between its switches, so a program follows the pieces from joint to joint, past any derail, until it comes to
a switch, a crossing or a bumper at each end. The siding in three records is one segment by its shape alone:

![A siding of three pieces between two switches is one segment](datamodel/segment.svg)

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `milepost` | milepost | Optional | None | The milepost of its end with the lesser one. |
| `track circuits` | list of names, unordered | Optional | One, named by the block (3.11) | The detectors of its section. `[]` is dark track: it has none. |
| `track class` | whole number, 1 to 9 | Optional | On main track the line's (3.1), and on any other `1` | The class of this piece, where it differs. |
| `name` | text | Optional | None | What people call the segment that the piece is in, below. |
| `length` | whole number, scale feet | Optional | Not known | The length of the segment that the piece is in, below. |
| `main` | name | Optional | None | The name of the main track that the piece is part of. One piece states it for the whole stretch (3.1). |
| `direction` | `left` or `right` | Expected beside `main` on `Double` | No current of traffic | The current of traffic of the main track (3.1). |

**A track does not say what it connects to.** The thing at each of its ends names it
(4.2). A track that fewer than two ends name is unfinished, and that is a finding.

```json
"track": {
 "832T": {},
 "Beet Loader": {"track circuits": []}
}
```

**A track does not say where a diagram draws it.** A view works that out from the connections and
the hands of the switches ([Data Model](DataModel.md#the-lane-of-a-track) 3.4).

**Only the track says that it is dark.** A designer can choose dark for a whole line, as for a branch under DTC.
That choice is the preference `new track` (2.1), and Studio then writes `"track circuits": []` on each piece that is
placed there. A program that asks whether a piece is dark reads the piece and not the preference.

**A track has a class, and not a speed limit.** The class stands for how well the track is built and kept, and a table
gives the fastest that freight and passenger trains may go on it ([Data Model](DataModel.md#speed) 3.4). Most layouts
never write one on a piece of track: main track has the class of its line, which is the line that its place is on
(2.3), and spurs and yard tracks are class 1. A piece states a class only where it differs, such as a worn stretch of
the main track:

```json
"832T": {"track class": 2}
```

**The class is information, and no lock depends on it.** Its one effect on the signals is through the routes. What a
route may show at most is worked out from the track that it runs over: the ceiling or the speed of each switch (3.6),
and the class of each piece. A route into a class 1 spur can so be held to a slow indication with nothing drawn. What
the signals do not say, the railroad's rulebook tells the crew. Which word a speed or a class gives is not settled
([#37](https://github.com/plocher/Codeline/issues/37)), and until it is, neither gives one.

**A segment can have a name**, such as that of a siding or a yard track. Any one of its pieces states it, and it holds
for the whole segment. It is a label for people, which a view and a timetable show, and no logic reads it. It says
nothing about which pieces belong together:

```json
"814T": {"name": "Aromas Siding"}
```

A switch ends the name because it ends the segment. Where a spur leaves the middle of a siding, the siding is two
segments, and each can state the name. Two names in one segment are a finding. Main track keeps its name in `main`,
which runs on through the switches (3.1).

**A segment can have a length**, and any one of its pieces states it, as with the name. It matters most for sidings and
industry tracks, where the question is how many cars fit. Can a train of 20 cars meet one of 30 here, if the siding is
clear? It can where the siding holds the shorter one. The length is of the track that is built, from switch to switch,
in feet at the scale of the layout:

```json
"814T": {"name": "Aromas Siding", "length": 1200}
```

A railroad counts in cars of a standard length for its era, so people read and enter cars, and a program works them
out from the feet and the layout's `car length` (2.1), rounded down. This siding holds 24 cars of 50 feet, engines
included. A timetable shows that number, and so does the model board's thin-line diagram of the railroad. A
change of era changes the number of cars and not the track. Mileposts cannot give the length, because a
layout is shorter than the miles that it stands for. No lock or signal reads it.

### 3.6 `switch`

A switch gives a train a choice of two ways, and its record answers two separate questions.
What is joined to its three ends lets a program follow each way. Who may ask for the points to
move, and whether a motor moves them, lets the safety logic decide which demands to accept.
The switch reaches out to the rail joints at its three ends. It is
[`Object:SWITCH`](DataModelObjects.md#2-objectswitch).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `common` | connection | Expected | | What meets the end that both paths share. |
| `normal` | connection | Expected | | What meets the end that a train takes at `NORMAL`. |
| `reverse` | connection | Expected | | What meets the end that a train takes at `REVERSE`. |
| `follows` | reference to a switch | Optional | It moves on a demand of its own | The leader of its gang: the switch whose demand it shares. |
| `milepost` | milepost | Optional | None | One for the whole switch. |
| `track circuits` | list of names, unordered | Optional | One, named by the block | The detectors of its section. |
| `switch.authorization` | `DISPATCHER`, `DUAL`, `LOCKED` or `CREW` | Optional | `CREW`, or the leader's where it follows a switch | Who may ask for the points to move. |
| `switch.operation` | `POWER`, `SPRING`, `AUTOMATIC`, `VARIABLE` or `MANUAL` | Optional | `MANUAL` | How the points move. Every word but `MANUAL` means that there is a motor. |
| `switch.retries` | whole number, 0 to 255 | Optional | 3 | How often a command is repeated to points that do not arrive. |
| `switch.hand` | `LH`, `RH`, `EQ`, `LHC` or `RHC` | Optional | None | The side to which the diverging track leaves, as seen from the points. |
| `switch.frog` | number | Optional | None | The frog number. |
| `switch.speed.normal`, `switch.speed.reverse` | whole number, mph | Optional | None | The speed limit of each path. |
| `switch.ceiling.normal`, `switch.ceiling.reverse` | `CLEAR`, `MEDIUM_CLEAR`, `APPROACH`, `RESTRICTING` or `STOP` | Optional | None | The most that a signal may show for a route over that path. |

![The three ends of a switch, and a left-hand and a right-hand switch](datamodel/switch-ends.svg)

The two defaults together describe a switch that a person throws by hand. A switch that
the dispatcher works has to say both that the dispatcher may ask for it and that it has a
motor. `DISPATCHER` or `DUAL` with `MANUAL` is a finding.

The frog number and the speeds are related on the railroad. Neither is worked out from the
other: where one is absent, it is not known.

The catalog's `switch.name` and `switch.location` are not fields. They are the name and
the place in the path.

```json
"829": {"common": {"irj": "J3"}, "normal": {"irj": "J5"}, "reverse": {"irj": "J2"}, "switch.authorization": "DISPATCHER", "switch.operation": "SPRING", "switch.hand": "LH"}
```

**Switches that move together are a gang.** One lever works both ends of a crossover, or a
switch and its derail. One of them is the leader, and each of the others states that it
`follows` the leader. What each record then says:

| Fact | Stated by |
| :--- | :--- |
| Who may ask for the points to move | The leader only, for the whole gang. |
| How the points move, and how often a command is repeated | Each member, for its own machine. |
| What is joined at the ends | Each member. |

The gang has one demand. It is proven at an end only when every member is proven there
([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). The leader does not list
its followers. A follower names the leader itself and not another follower, so a gang has one
leader and no chain.

Here one lever works a crossover between two main tracks:

![Switches 3 and 3A, joined reverse to reverse, are one gang](datamodel/gang-crossover.svg)

```json
"switch": {
 "3": {"common": "MT1 west", "normal": "MT1 east", "reverse": {"switch": "3A", "end": "reverse"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH"},
 "3A": {"common": "MT2 east", "normal": "MT2 west", "reverse": {"switch": "3", "end": "reverse"}, "follows": "3", "switch.operation": "POWER", "switch.hand": "RH"}
}
```

The names suggest the gang, and a design tool or an importer can fill in `follows` from them
(1.4). A loader goes by the field alone: without it, 3 and 3A are two switches that each move
by themselves.

**Each path can state a speed**, and one that states none sets no limit of its own. The normal path seldom needs one,
since it is mostly the straight one. The routes over a switch take its limits into the most that their mast may show
([`Object:ROUTE`](DataModelObjects.md#12-objectroute)).

### 3.7 `derail`

A derail protects one track from a car that rolls out of another: it puts the car off the
rails first. Stating one makes a route past it depend on its position, as it does for a
switch, and stating that it follows a switch makes the two move on one demand. At `NORMAL`
it derails, and at `REVERSE` a car passes between `common` and `reverse`. It is
[`Object:DERAIL`](DataModelObjects.md#3-objectderail).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `common` | connection | Expected | | What meets one end. |
| `reverse` | connection | Expected | | What meets the other. |
| `follows` | reference to a switch | Optional | It is independent | The leader of its gang (3.6). |
| Every field of a `switch` from `milepost` on | | | | As for a switch. |

![A derail at NORMAL puts the car off the rails, and at REVERSE it lets the car pass](datamodel/derail.svg)

There is no `normal` field, and one is an error of form: at `NORMAL` the path leads off the
rails, and nothing can be joined there.

A derail that follows a switch is a member of a gang like any other: it has no demand and no
authorization of its own, and it states its own `switch.operation`.

```json
"827D": {"common": {"irj": "J4"}, "reverse": {"switch": "827", "end": "reverse"}, "follows": "827", "switch.operation": "POWER"}
```

### 3.8 `crossing`

A crossing lets two tracks share a piece of ground with no way from one to the other: a
diamond on a drawing. Stating one tells a program to go straight through it on each track, and
that a train on either track occupies both. It is
[`Object:CROSSING`](DataModelObjects.md#19-objectcrossing).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `tracks` | list of two `{"left": connection, "right": connection}`, ordered | Expected | | The two tracks through it. The first is track 1 and the second is track 2. |
| `milepost` | milepost | Optional | None | Its milepost. |

`left` and `right` are the two ends of that track (3.0). A reference to an end
gives the number of the track (4.2).

![Crossing X1, with the two ends of each of its tracks](datamodel/crossing.svg)

```json
"X1": {"tracks": [{"left": "MT1", "right": "MT2"}, {"left": "Branch 1", "right": "Branch 2"}]}
```

**A crossing is always in an interlocking**, with at least two signals: one for each of the lines that cross. The
interlocking keeps two trains apart, and the file states nothing more for it, because two routes that pass one
crossing on its two tracks conflict ([`Object:CROSSING`](DataModelObjects.md#19-objectcrossing)). One office or one
tower works all the signals of it, as of any interlocking (2.3). A block that names a crossing covers both of its
tracks. A crossing with a track that no signal of its interlocking governs is a finding.

### 3.9 `irj`

An insulated joint is where the layers meet (1.2). Stating one ends a track section and begins
the next, so a program can tell on which side a train is. It also gives a signal mast a place
to stand. The joint therefore states what is on each side of it and which masts stand at it.

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `left` | connection | Expected | | What meets its left side (3.0). |
| `right` | connection | Expected | | What meets its right side. |
| `milepost` | milepost | Optional | None | Its milepost. |
| `masts` | list of references to masts, unordered | Optional | None stand there | The masts that stand at the joint. |
| `method` | object: `left`, `right` or both, each the word for a method of operation (3.3) | Optional | The method does not change here | The method on each side of the joint. A side that is left out has none: no authority is needed there. |
| `track circuits` | list of names, unordered | Optional | None | The track circuits at the joint itself, below. |

**Only a joint where the method changes states `method`**, and an ordinary joint does not. The
railroad marks such a joint with signs, and they follow from the field. An engineer sees the sign
on the right-hand side of the track, as with a mast, so one joint has two: an engineer who enters
CTC sees BEGIN CTC, and one who leaves it there sees END CTC.

Where a staging track begins, CTC is on one side and nothing is on the other, so main track ends
(3.1). Where a branch goes over to another method, both sides have one, and main track goes on:

```json
"J20": {"left": {"switch": "3", "end": "normal"}, "right": "Staging 1", "method": {"left": "CTC"}},
"J21": {"left": "Branch 1", "right": "Branch 2", "method": {"left": "CTC", "right": "DTC"}}
```

![The two signs at J21, one for each way that a train can pass it](datamodel/joint-signs.svg)

The joint is exact on each track. A `method` band that ends at a station is silent inside it, and a
band that ends at the joint speaks for one track. Where a station has several tracks, only the joints
say where CTC ends on each. A joint that contradicts the bands beside it is a finding.

A joint never connects to another joint: there is always a track between two.

A joint does not say whether it divides a block or ends one. That follows from the block
records (3.11).

```json
"J3": {"left": {"switch": "829", "end": "common"}, "right": "832T", "masts": ["830WAB"]}
```

**A detector at a joint is a track circuit like any other**, and it is named like any other. It counts in the block on each
side of the joint, and holds the block behind a train until the last car has passed:

```json
"J5": {"left": {"switch": "827", "end": "normal"}, "right": {"switch": "829", "end": "normal"}, "track circuits": ["0829T"]}
```

Whether a track circuit is an optical detector or one that senses current is a matter of its appliance, with the wiring,
and nothing in this file says it. So is how long it holds.

### 3.10 `bumper`

A bumper says that the track stops here by intention. Without one, the open end of a piece of
track is a finding, because a program cannot tell the end of a spur from track that nobody has
drawn yet.

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `track` | reference to a track | Expected | | The track that it ends. |
| `milepost` | milepost | Optional | None | Its milepost. |
| `leads to` | text | Optional | None: the track stops on the prototype too | Where the track goes on the prototype, if the layout ends first. |

```json
"B1": {"track": "Beet Loader"},
"B2": {"track": "771T", "leads to": "Lick"}
```

**Track that leaves the layout ends at a bumper that says where it leads.** The rails stop there, so to a train and to
the safety logic it is a bumper like any other, and a route ends at it. A view draws an arrow with the text in place
of the bumper. The text names nothing in the file, and no program looks for a place of that name.

### 3.11 `block`

A block makes detected track report to somebody. Stating one gives the dispatcher a lamp to
see and the safety logic a fact to test: the track is occupied, or it is vacant. The block
stays one thing to both of them however many detectors it takes. It is
[`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit).

Three words are kept apart, because the track, the detector and the report are three things:

| Word | What it is | In the file |
| :--- | :--- | :--- |
| Section | The track between insulated joints. | Not a record. A block points into it. |
| Track circuit | A detector. | A name, stated only where the default is wrong. |
| Block | One section or more, reported as one. | A `block` record. |

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `sections` | list of `{"track": name}`, `{"switch": name}`, `{"derail": name}` or `{"crossing": name}`, ordered along the track | Optional | `[{"track": <the block's own name>}]` | One thing in each section. |

**One thing is enough to find a section.** The section runs out from it, in every
direction, to the nearest insulated joints or ends of track. It takes in every switch and
every piece of track on the way. So `829T1` names switch 829 and nothing more.

**The default is for the ordinary case**, a block of one section that is one piece of
track with the same name. Block `832T` is written `{}` and covers track `832T`.

**Each section has one track circuit**, unless a record in it says otherwise. Its name
follows from the block:

| The block | Its track circuits |
| :--- | :--- |
| `829T1`, one section | `829T1` |
| `832T`, cut in two | `01832T` and `02832T`, in the order of `sections`, with two digits |

**A joint in detected track either cuts a block or ends it**, and the block records say which.
Where one block has both sides, the dispatcher still sees one block, with two track circuits:

![A joint that cuts block 832T into two sections](datamodel/block-cut.svg)

Where each side has a block of its own, the joint is the boundary between them:

![A joint where block 832T ends and block 834T begins](datamodel/block-boundary.svg)

A `track circuits` list on a track, a switch or a derail speaks for the whole section, and
it is the complete set: it adds nothing to the default. It is enough to state it on one
record of the section, and two records that state different lists are a finding. A section
with an empty list is dark, and no block claims it. So an OS section with two detectors states both:
`"track circuits": ["01829T", "02829T"]` on switch 829.

A section that no block claims still has its one track circuit, unless it is dark. It is
detected track that reports to nobody, and that is a finding.

```json
"block": {
 "827T1": {"sections": [{"switch": "827"}]},
 "832T": {}
}
```

"Section" alone always means this, a section of track. A **route section** is another thing: one signal on the way of a
route, with its switches and blocks (6.4).

### 3.12 `signal`

A signal is how the dispatcher lets trains through a place: one lever with left, stop and
right. Stating one gives the masts that name it a common demand, so that only one direction
can be asked for at a time. It is
[`Object:SIGNAL`](DataModelObjects.md#11-objectsignal).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `signal.time` | whole number, milliseconds | Expected | | The length of its time element. Studio suggests one. An absent time is never taken as zero. |

A signal does not list its masts. Each mast names its signal, and there is no limit to
their number.

```json
"830": {"signal.time": 2000}
```

**The switches of a signal follow from its masts**, and nobody states them. They are the switches in the
first section beyond each mast: from its joint, in its direction, out to the next insulated joints. At
Corporal switch 827 is signal 828's and 829 is 830's. At Luchessa the masts of signal 784 lead into the
sections of 783, 795 and 799, so all three are its own.

![Signal 828 governs the section of switch 827, and signal 830 the section of switch 829](datamodel/signal-governs.svg)

**A route needs every signal whose switches it runs over**, each at the direction of the train:

| The train at Corporal | Runs over | Needs at `LEFT` |
| :--- | :--- | :--- |
| From the single track to main track 1 | 829, then 827 | 830 and 828 |
| From the beet loader to main track 1 | 827 | 828. Signal 830 can be at stop, or at right for another train. |

The first row is how the prototype deals with a mast that there is no room for. Signal 828 would have a
westward mast between 829 and 827, and the two switches are too close together. So the route of `830WAB`
takes on everything that the missing mast would have protected: signal 828, switch 827 and its lock, and
its track circuit ([`Object:ROUTE`](DataModelObjects.md#12-objectroute)). Nobody has to state that a
mast is missing. The route runs on until it meets one.

A switch with no mast at its section, such as one in the middle of a crossover or a ladder, belongs to no
signal. A route over it still needs it in position, and needs no further signal for it.

**An automatic mast has no signal record.** A signal is a lever that gives permission, and a mast that is `ABSOLUTE`
or `PERMISSIVE` (3.13) needs none: it gives no authority, and shows by itself how safe the route ahead is. The
catalog's signal of the kind `AUTOMATIC_BLOCK` is made by the loader, one for each such mast and with its name. So
`signal.kind` is not a field, and every signal in the file is one that a person works.

### 3.13 `mast`

A mast speaks to the engineer of a train. Stating one gives the safety logic a point where a
route begins and where the route before it ends. The mast says which way it governs, and which
signal works it, if any. What it can show is its appliance's matter
([`Cluster:MAST`](clusters/README.Clusters.md#clustermast)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `kind` | `CONTROLLED`, `ABSOLUTE` or `PERMISSIVE` | Expected | | What a train does at it, and who works it, below. |
| `signal` | reference to a signal | Expected where `CONTROLLED` | | The signal that works it. |
| `direction` | side | Expected | | The way that a train moves past it. The mast governs the track on that side of its joint. |
| `heads` | list of names, ordered from top to bottom | Expected | | Its heads. |
| `grade plate` | `true` or `false` | Optional, where `PERMISSIVE` | `false` | Whether it carries the "G" plate, below. |

The insulated joint where the mast stands lists it (3.9). A mast that no joint lists is a
finding, and so is a mast that two joints list.

**A mast states its kind, and nothing is inferred**: not from its name, and not from where it stands. The designer
places one kind of mast or another.

| `kind` | What it is | At stop | `signal` |
| :--- | :--- | :--- | :--- |
| `CONTROLLED` | A dispatcher or a tower operator works it. It belongs to an interlocking. | A train stays until it clears. | Expected |
| `ABSOLUTE` | It works by itself and has no number plate, as at the head block of an APB stretch. | A train stays until it clears. | Not used |
| `PERMISSIVE` | It works by itself, and a number plate is fixed to it. | A train stops, and then may go on at restricted speed. | Not used |

![A controlled mast at each limit of an interlocking, permissive masts with plates, and absolute masts at a siding](datamodel/mast-kinds.svg)

A `CONTROLLED` mast with no signal is a finding, and so is either of the others with one, or with a powered switch on
its route.

```json
"830WAB": {"kind": "CONTROLLED", "signal": "830", "direction": "left", "heads": ["A", "B"]}
```

An automatic block follows from its masts: permissive masts between two ends make one
([`Object:AUTOMATIC_BLOCK`](DataModelObjects.md#16-objectautomatic_block)).

**A grade plate spares a heavy train a stop on a hill**, where it might not get started again. A train may pass such a
mast at stop without stopping first, at restricted speed. The mast is otherwise permissive like any other: it works by
itself, has its number plate and makes automatic blocks. Only the crew reads the plate, and a view draws it. On a mast
of another kind it is a finding.

```json
"mast": {
 "8301": {"kind": "PERMISSIVE", "direction": "left", "heads": ["A"], "grade plate": true}
}
```

### 3.14 `maintainer call`

A maintainer call is a lamp that the dispatcher lights to call the signal maintainer. It stands at a bungalow
with a telephone, where the maintainer answers. The two ends of a siding can be a mile or more apart, so a place
can have several, each with the name of its bungalow. The name and the number of bungalows say nothing about the
signals. It is [`Object:MAINTAINER_CALL`](DataModelObjects.md#7-objectmaintainer_call).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `location` | location, with `line` (4.4) | Optional | The location of its place (2.3) | Where the bungalow stands. |

```json
"Christopher": {
 "maintainer call": {
  "East": {"location": {"line": "Coast", "milepost": 81.9}},
  "West": {"location": {"line": "Coast", "milepost": 80.8}}
 }
}
```

The mileposts here are illustrative. A place with one bungalow at its station needs only the name: `"maintainer call": {"Corporal": {}}`. One record
stands for the whole call: the lamp at the bungalow, and the lever and the lamp on the panel of the office that
works the place. So a call that is added on the panel and one that is added on the track plan are written alike.
Where the lever sits on a panel is not stated, because the view orders a panel by the locations of the
interlockings ([Studio](Studio.md#5-views-of-the-data-model) 5). Which output drives the lamp has no form yet (1.2).

## 4. References and Connections

The layers of section 1 hold together because records name each other. A joint names the
switch beside it, a mast names its signal, a block names the track that it covers. A program
that follows these references gets from the text the one thing that the text cannot show: the
railroad as a whole, with every way through it.

### 4.1 The forms of a reference

Most things refer to something near them, of a kind that the field already implies. So the
common reference is a bare name, and a longer form is used only where a name is not enough.
The field says which kind it expects, and the reference says only what the field does not.

| The thing is | Written | Example |
| :--- | :--- | :--- |
| Of the expected kind, at the same place | A string: its name | `"830"` |
| Of another kind, at the same place | An object with one key, the kind | `{"irj": "J3"}` |
| A switch or a derail, at one of its ends | With `end`: `"common"`, `"normal"` or `"reverse"` | `{"switch": "829", "end": "common"}` |
| A crossing, at one of its ends | With `track`, 1 or 2, and `end`, `"left"` or `"right"` | `{"crossing": "X1", "track": 2, "end": "left"}` |
| At another place | Any of the object forms, with `at` | `{"at": "Christopher", "track": "MT1"}` |

At another place the kind is always written, even where it is the expected one. A string
is always at the same place. A reader accepts `{"track": "832T"}` where `"832T"` would do,
and the writer writes the string.

The string is the whole name. A reader never splits it, trims it or looks for a near
match.

| Field | Expected kind, written as a string |
| :--- | :--- |
| A connection: `common`, `normal`, `reverse`, `left`, `right` | `track` |
| `track` of a bumper | `track` |
| `masts` | `mast` |
| `signal` | `signal` |
| `follows` | `switch` |
| `main track` of a line | None. `at` and the kind are always written. |
| `sections` | None. The kind is always written. |

To resolve a reference `r` that is found at the place `here`:

```
if r is a string:   place = here,                     kind = the field's expected kind,  name = r
if r is an object:  place = r.at, or here if absent,  kind = the key that names a kind,  name = its value
```

In the reference to a crossing the key that names a kind is `crossing`, and `track` is a
number.

### 4.2 What may join what

A **connection** is a reference to what meets an end of track. A train moves along
connections, so they have to describe track that can be built.

| At | It may be |
| :--- | :--- |
| An end of a switch, a derail or a crossing | A track, an insulated joint, or an end of another switch, derail or crossing. |
| A side of an insulated joint | A track, or an end of a switch, derail or crossing. |
| `track` of a bumper | A track. |

Anything else is an error of form: a joint at the side of a joint, a bumper at the end of a
switch, a switch without its `end`, a track with one, the `normal` end of a derail.

Every end meets at most one thing, and a track is named by exactly two ends. A track that
a third end names is a finding.

### 4.3 Records that must agree

A switch can be read alone, and so can the joint beside it: each shows everything that it
meets. So where two things meet directly, each with a record that states its own ends, both
state the connection:

| These meet | The connection is in |
| :--- | :--- |
| A switch, derail or crossing and an insulated joint | Both records. |
| Two ends of switches, derails or crossings | Both records. |
| Anything and a track | The record that is not the track. |

Switch 829 and joint `J3` show the pair, as in the drawing of 1.4:

```json
"switch": {"829": {"common": {"irj": "J3"}}},
"irj":    {"J3":  {"left": {"switch": "829", "end": "common"}}}
```

In memory this is one connection. The two records disagree when one names the other and is
not named back, and when they name different ends. Either is a finding, because it is a
mistake in the design and not in the text. A loader does not repair it: it cannot know
which of the two is right. Until the designer corrects it, the two ends are treated as not
connected.

### 4.4 Locations

A **location** is a point on a line. It says where a band begins or ends, where an annotation is and
where a place is. A location is named by what marks the spot, the most lasting thing first, so that a
corrected number has to be corrected once:

| Written with | It is at | Used where |
| :--- | :--- | :--- |
| `station` | A station of the line | The usual case. The milepost stays with the station. |
| `at` and a kind: `switch`, `derail`, `crossing`, `irj` or `mast` | That thing | Something changes just there, as CTC does at the joint where its sign stands. `at` is always written, because a line is at no place. |
| `milepost` | That milepost on the line | Nothing marks the spot. |
| `end` | The line's last track on that side | The line stops and no station is there, as at the edge of the benchwork. |

```json
{"station": "Corporal"}
{"at": "Corporal", "switch": "829"}
{"milepost": 78.3}
{"end": "left"}
```

![A line with its ends, a station, a switch and a milepost](datamodel/locations.svg)

In a line, a location is on that line. Anywhere else it also states which one:
`{"line": "Coast", "station": "Corporal"}`.

The milepost of a thing is the one that its record states, and a mast has that of its joint. A thing
with none is still a location, but a program cannot order it along the line, and that is a finding.

**A line has one unbroken count of mileposts.** Where a railroad's count jumps to another figure, one
line ends and another begins, and the two meet at a station that each lists with its own milepost. The
point where a count is zero is never stated, so it need not be on the layout.

**Where the count runs the other way** on the next line, that line says `"mileposts rise to": "left"`. A
train that goes left on the one then goes left on the other, and a dispatcher's lever means the same on
both.

## 5. Reading a File

A loader stands between the text and every program that uses the design. They rely on it for
three things: a model with every reference followed and every default filled in, a list of
everything that is missing or mistaken, and a firm answer when the text cannot be trusted at
all. A designer relies on it to open a half-finished design and to say what is left to do.

### 5.1 The passes

A loader works in five passes. Each one needs what the pass before it made.

| Pass | It does | Problems it reports |
| :--- | :--- | :--- |
| 1. Parse | Reads the text as JSON, and keeps the line number of each value. | Errors of form |
| 2. Check the form | Reads the version (6.3). Checks each record against its table, and fills in the defaults. | Errors of form, warnings |
| 3. Resolve | Follows each reference to its record, and joins the two records of each connection into one. | Findings |
| 4. Derive | Works out what follows from the records (5.5). | Findings |
| 5. Report | Gives the model, with every problem that was met. | |

**A loader does not stop at the first problem.** It finishes the pass, so that a person
can correct everything at once. Text that is not JSON is the exception, since nothing after
the mistake can be trusted. After an error of form in pass 1 or 2 it stops at the end
of pass 2: the text has no certain meaning, and no model is made from it. Findings never
stop it.

**Every problem says where it is**: the line in the file, and the path (`places`,
`Corporal`, `irj`, `J4`, `left`).

A JSON library often keeps only the last of two equal keys, and says nothing. A loader
has to see both, so this is worth a test before a library is chosen.

### 5.2 Errors of form

An error of form means that a program would have to guess what the text says. A guess about a
railroad's signals is not safe, so the file is not valid, and it is not loaded.

| Error | Example |
| :--- | :--- |
| The text is not JSON, or the whole is not an object. | A missing comma. |
| A key is written twice in one object. | Two records `J3` in one `irj`. |
| `version` is missing, or is not a version. | |
| A required field is missing. | A band with no `to`. |
| A value has the wrong type. | `"milepost": "83.0"` |
| A word is not in its closed list. | `"direction": "west"` |
| A reference or a location has a form that the tables do not allow. | `{"switch": "829"}` as a connection, with no `end`. |
| A kind or a field is not known to the version that the file states. | `"swich"`, `"switch.authorisation"` |

**An unknown field is an error, and not a warning**, in a file of a version that the loader knows. Suppose that a
person writes `switch.authorisation` by hand. A loader that passed over it would give the switch the default, `CREW`,
and a switch of the dispatcher would belong to crews without a word to anybody. The error names the line and the field,
so it is quickly mended. In a file of a newer version an unknown field is expected, and is kept (6.3).

### 5.3 Findings

A finding tells the designer what to do next. The text is clear, and the design that it states
is incomplete or contradicts itself. The file is valid, the model is made, and the simulation
runs with what there is.

| Finding | Example |
| :--- | :--- |
| An expected field is missing. | A joint with nothing on its left. |
| A reference names a thing that does not exist, of any kind. | A mast whose signal has no record. |
| The two records of a connection disagree. | 4.3 |
| A track is named by other than two ends. | `832T` at Corporal, until the next place is drawn. |
| A mast is listed by no joint, or by two. | |
| The pieces of one segment state two names or two lengths. | 3.5 |
| A mast states no kind, or a signal or a grade plate that does not agree with its kind. | 3.13 |
| A section has a track circuit, and no block claims it. | A new track with no block. |
| Two blocks claim one section, or a block claims dark track. | |
| A line has track and names no piece of its main track, or main track comes to the `reverse` end of a `LOCKED` or `CREW` switch. | 3.1 |
| A `2MT` or `Double` band has other than two names on its tracks, or two names meet on one track. | 3.1 |
| A track of `Double` states no direction, or both state the same one. A direction is stated on `MT` or `2MT`. | 3.1 |
| A switch or a derail follows itself or a follower, or states an authorization of its own while it follows. | 3.6 |
| Two bands that name two offices cover or end at one station. | 3.3 |
| No signal governs one of the tracks of a crossing. | 3.8 |
| The masts of two places cover the same track, or a track leads into an interlocking with no `CONTROLLED` mast of its place on it. | 5.5 |
| A switch stands in the first section beyond the masts of two signals. | 3.12 |
| The mileposts of a line's stations do not rise along its list, or two of them have one name. | 3.2 |
| Two bands of one list share a stretch of the same main track, or a band runs backward. | 3.3 |
| A DTC block begins or ends at a station, reaches outside its band, or shares a stretch with another. | 3.3 |
| Facts contradict each other. | `DISPATCHER` with `MANUAL`. A joint that states DTC on a side where the band says CTC. |

The [Data Model](DataModel.md) decides what is a sound design, and it will add to this
list. A new finding never makes a valid file invalid.

The words of a finding are not fixed. A test that compares two loaders compares the rule and
the path of each finding. A disagreement between two records is one finding and not two.

A finding states what is missing and what would mend it. "`irj J1`: nothing on its left"
is enough for a person who knows the form, and a design tool can say more.

### 5.4 Warnings

A warning is about the file and not about the design: a newer version, a word for a method
that the loader does not know. The loader goes on.

### 5.5 What a loader works out

This is where the layers are combined (1.2). None of these is stated in the file, and a
program that needs one derives it:

| Derived | From |
| :--- | :--- |
| The connections of a track | The two ends that name it (4.2). |
| A segment, its name and its length | The pieces between two switches, crossings or bumpers, followed through joints and derails (3.5). |
| How many cars a segment holds | Its length, and the `car length` of its line (3.5). |
| A section | The thing that a block names, followed out to the insulated joints (3.11). |
| Whether a joint divides a block or ends it | The same block on both sides divides it. A block on each side ends one and begins the other. |
| The names of the track circuits | The block's name and the number of its sections. |
| The members of a gang | The leader, and every switch and derail that follows it (3.6). |
| Whether a piece is main track | The piece that the line names, who may ask for each switch on the way from it, and the joints where a method of operation ends (3.1). |
| The name of a main track, and its direction on `Double` | The piece that states them, followed along `normal` to the first switch of a place where its band ends (3.1). |
| The class of a piece of track | Its own, or else its line's where it is main track, or else 1 (3.5). |
| An automatic block | The permissive masts, and the track between two ends (3.13). |
| The limits of an interlocking | The controlled masts of its place, as below. |
| The routes of a mast | The connections, the switches, the class of the track, the blocks and the masts ([`Object:ROUTE`](DataModelObjects.md#12-objectroute)). |

**To find the limits of an interlocking**, start at each `CONTROLLED` mast of the place and follow the
track from its joint in the mast's direction. Take every path that a train could take
through a switch, and stop at a joint where another mast stands that is `CONTROLLED` or `ABSOLUTE`, whichever way it
faces, or where the track ends. The track that was covered is the interlocking. It can be in several
pieces that do not touch, as at Watsonville, where switch 837 and the two ladders are apart. Track that the
masts of two places both cover is a finding. At Corporal the search covers switches
827 and 829 and derail `827D`, and it stops at `J1`, `J2`, `J3` and `J4`.

## 6. Writing a File

A writer has two duties to the people who share a design. A saved file says what the designer
decided and nothing else, and two saves of the same design are the same text. Then a
difference between two versions is always a difference between two designs.

### 6.1 The order of the file

The same model always gives the same text, byte for byte. Each record has a line of its own, so
a version control system shows a moved signal as the few lines of the things that it touched.

| What | Rule |
| :--- | :--- |
| Characters | UTF-8, with a newline after each line and after the last. A character outside ASCII is written as itself and not as an escape. |
| Indentation | One space for each level. |
| Spacing in a line | One space after each colon and each comma, and none inside brackets. |
| Parts | `version`, `layout`, `places`, `derived`. |
| Kinds, places and names | Sorted by character code. |
| The fields of the layout and of a line | In the order of the tables in 2.1 and 3.1, each on a line of its own. |
| The fields of a record | In the order of its table. A place writes its `location` and its `operator` before its kinds. The keys of a reference: `line`, then `at`, then the kind, then `track`, then `end`. |
| A record, a station, a band, an annotation, a route, a finding | On one line each, whatever its length. |
| An unordered list of names or references | The strings first, by character code. Then the objects, by their text. |
| An unordered list of bands, DTC blocks or annotations | By where each begins along the line: first the end with the lower mileposts, then the stations in their order, with a milepost after the last station that has a lesser or equal one, then a thing of the track that states no milepost, then the other end. Equal ones by their milepost, and then by their text. |
| An ordered list | As the model has it. |
| A whole number | With no decimal point: `40`. |
| A milepost | With one decimal: `83.0`. |
| A frog number | With as few decimals as it needs: `8`, `8.5`. |

### 6.2 What is written and what is left out

A reader of the file should be able to tell a decision from a default. So a writer writes
what the designer stated. A value that the designer stated is written even where it equals
the default, and a value that came from a default is not. The model therefore has to
remember which it is.

Not written to the stated part: a default, a derived value, operating state, and the name
of a thing inside its own record.

### 6.3 Versions

The form will grow, and a design has to outlive the program that made it. The version lets a
program tell what it can read in full and what it must not overwrite. It is two whole
numbers with a point between them, and each is compared as a number: `0.10` is newer than
`0.9`.

| The file's version is | The program |
| :--- | :--- |
| The same as its own | Reads and writes it. |
| Older | Reads it, with the same behavior as before, and writes it in its own version. |
| Newer | Reads it, keeps the kinds and fields that it does not know, simulates and works with it, and does not save over that file. It says only which version it knows, and that the file is newer. |

So the form grows under three rules, from the first file that someone outside this
repository has:

- A field is only added, and its default gives the behavior of a file without it.
- A meaning never changes.
- A field that is renamed keeps its old name as an alias.

Until there is such a file, the form is changed in place, together with every file.

### 6.4 The derived part

The derived part answers the questions that people and small scripts ask most, which are what
the routes are and what is wrong, without a program that can work them out. A program that
saves a design derives first, and writes what it found.

| Field | Type | Meaning |
| :--- | :--- | :--- |
| `of` | string | The fingerprint of the stated part that it was made from. |
| `findings` | list of text | What the derivation reported for the lines. Left out where there is nothing. |
| `places` | object: place to the two fields below | |
| `route` | object: name to route | The routes of that place ([`Object:ROUTE`](DataModelObjects.md#12-objectroute)). |
| `findings` | list of text | What the derivation reported for that place. |

A route as it is written:

| Field | Type | Meaning |
| :--- | :--- | :--- |
| `mast` | name | Where it begins. |
| `direction` | side | Which way it goes. |
| `sections` | list, ordered | For each signal on the way: `signal`, `switches` (each with the position that the route needs) and `blocks`. A gang is written as its leader. |
| `approach` | name | The block in rear of its mast. |

**A loader never reads this part**, and a schema should accept anything in it. Its form can
therefore change without harm to any file. How a derived route gets its name is not fixed.

**The fingerprint** tells whether the derived part still belongs to the stated part:

1. Take the file's object without `derived`, with each unordered list sorted as 6.1 says.
2. Write it as JSON with the keys of every object sorted by character code, no spaces and
   no newlines, numbers as 6.1 writes them, and characters outside ASCII as themselves, in
   UTF-8.
3. Take the SHA-256 of those bytes.
4. Write `sha256:` and the first 16 hexadecimal digits, in lower case.

A mismatch is not an error. It means that someone changed the file by other means, and it
has to be saved again before its derived part is used.

## 7. CP Corporal, from Track to File

CP Corporal is where two main tracks from Christopher become the single track to
Watsonville. This section builds its [file](examples/corporal.design.json) layer by layer, as
a designer would. The file is valid after every step. The mileposts in it are illustrative.

![CP Corporal, with the names that the file uses](datamodel/corporal-file.svg)

The thick track is detected, and the hollow track is dark. The thin track at the left is not in
the file yet.

### 7.1 The line

The designer begins with the timetable. Two stations on the Coast line are a complete
layout file:

```json
{
 "version": "0.1",
 "layout": {
  "line": {
   "Coast": {
    "stations": [
     {"name": "Corporal", "milepost": 83.0},
     {"name": "Watsonville", "milepost": 99.1}
    ]
   }
  }
 }
}
```

Two bands then say what holds from one station to the other: one main track, and
CTC worked from the office `Dispatcher`. The line states no class, so its main track is class 3: 40 miles
per hour for freight trains and 60 for passenger trains.

```json
"mains": [
 {"from": {"station": "Corporal"}, "to": {"station": "Watsonville"}, "is": "MT"}
],
"method": [
 {"from": {"station": "Corporal"}, "to": {"station": "Watsonville"}, "is": "CTC", "office": "Dispatcher"}
]
```

### 7.2 The main track

Two switches stand in a row. Their ends are found by asking what a train meets:

| Switch | `common` | `normal` | `reverse` |
| :--- | :--- | :--- | :--- |
| 829, where the two main tracks join | `J3`, toward the single track | `J5`, main track 1 | `J2`, main track 2 |
| 827, where the beet loader's track leaves main track 1 | `J1`, from Christopher | `J5`, on along main track 1 | The derail |

Joint `J5` lies between the switches, so a train on one does not hold the other. Switch and
joint meet directly, and each names the other:

```json
"switch": {
 "829": {"common": {"irj": "J3"}, "normal": {"irj": "J5"}, "reverse": {"irj": "J2"}, "switch.authorization": "DISPATCHER", "switch.operation": "SPRING", "switch.hand": "LH"}
},
"irj": {
 "J5": {"left": {"switch": "827", "end": "normal"}, "right": {"switch": "829", "end": "normal"}}
}
```

Track `832T` begins at `J3`. The joint names it, and its own record is empty: `"832T": {}`. It
is main track, and the line says so once, so that the rest can be found from it:

```json
"main track": {"at": "Corporal", "track": "832T"}
```

Switch 829 is a spring switch, and the dispatcher can ask for it too. So both tracks from
Christopher are main track. Only a crew
throws 827, so main track goes on along its `normal` leg and the beet loader is a spur.

### 7.3 The beet loader

A crew takes cars to the beet loader through switch 827. The dispatcher unlocks the switch
and the crew throws it with a lever. Derail `827D` stands in the way of a car that rolls
out, and it moves with the switch. The two are joined end to end with no joint between
them:

```json
"switch": {
 "827": {"common": {"irj": "J1"}, "normal": {"irj": "J5"}, "reverse": {"derail": "827D", "end": "reverse"}, "switch.authorization": "LOCKED", "switch.operation": "POWER", "switch.hand": "LH"}
},
"derail": {
 "827D": {"common": {"irj": "J4"}, "reverse": {"switch": "827", "end": "reverse"}, "follows": "827", "switch.operation": "POWER"}
}
```

Beyond joint `J4` is the track itself. It ends at a bumper, and it has no detector:

```json
"track": {"Beet Loader": {"track circuits": []}},
"bumper": {"B1": {"track": "Beet Loader"}}
```

### 7.4 The signals

The dispatcher has a signal lever for each switch: 830 for 829, and 828 for 827. Each
signal has two masts. A mast says which signal works it and which way its trains move, and
the joint where it stands lists it:

| Mast | Stands at | Governs a train that |
| :--- | :--- | :--- |
| `830WAB` | `J3` | Comes from the single track, to the left. |
| `830EAB` | `J2` | Comes along main track 2, to the right. |
| `828EA` | `J1` | Comes along main track 1, to the right. |
| `828WA` | `J4` | Leaves the beet loader, to the left. |

```json
"signal": {"830": {"signal.time": 2000}},
"mast": {"830WAB": {"kind": "CONTROLLED", "signal": "830", "direction": "left", "heads": ["A", "B"]}},
"irj": {"J3": {"left": {"switch": "829", "end": "common"}, "right": "832T", "masts": ["830WAB"]}}
```

The name `830WAB` says "signal 830, westward, heads A and B" to a railroader. The program
reads the same three facts from the three fields.

### 7.5 The blocks

Three pieces of track report to the dispatcher:

```json
"block": {
 "827T1": {"sections": [{"switch": "827"}]},
 "829T1": {"sections": [{"switch": "829"}]},
 "832T": {}
}
```

From switch 827 the section runs out to `J1`, to `J5`, and through the derail to `J4`. So
block `827T1` covers the derail too, and nobody had to say so. Block `832T` is written with
no field, and covers the track of its own name.

### 7.6 What the file does not finish

When the design is saved, the derivation reports three findings:

| Finding | Why |
| :--- | :--- |
| `irj J1: nothing on its left` | Main track 1 toward Christopher is not drawn. |
| `irj J2: nothing on its left` | Main track 2 is not drawn either. |
| `track 832T: named by 1 ends, wants 2` | Nothing is drawn beyond the single track. |

The file is valid, and CP Corporal can be simulated with all three. They go when
Christopher and the track toward Watsonville are added.

The derived part of the example shows one route and not all of Corporal's, because it was
written by hand: no program derives from this form yet. The route is that of mast `830WAB`
to main track 1. It needs switch 829 normal and switch 827 normal, with blocks `829T1` and
`827T1` vacant, and it needs both signals at left.
