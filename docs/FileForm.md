[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ [Data Model](DataModel.md) · [Objects](DataModelObjects.md) · **▸ Layout File** · [Glossary](Glossary.md)
---

# The Layout File

The [Data Model](DataModel.md) defines the Layout Data Model. This document defines its JSON representation: the parts of
the file, the fields of each record, how one record refers to another, and how a program reads and writes the file.

The model rests on these documents:

| For | Read |
| :--- | :--- |
| The objects and their relationships: lines, bands, main track, segments, blocks, places | [Data Model](DataModel.md) 3 |
| What each object does, and its attributes, such as `switch.authorization` | [Objects](DataModelObjects.md) |
| The prototype's terms | [Background](Background.md) 5 and the [Glossary](Glossary.md) |
| How a design is edited, and the views of it | [Studio](Studio.md) 5 and 6 |

<details>
<summary>Contents</summary>

- [1. What the File Holds](#1-what-the-file-holds)
- [2. The File](#2-the-file)
- [3. The Fields](#3-the-fields)
- [4. References and Connections](#4-references-and-connections)
- [5. Reading a File](#5-reading-a-file)
- [6. Writing a File](#6-writing-a-file)

</details>

## 1. What the File Holds

The Layout Data Model is a functional schematic of the railroad. It captures the appliances and their relationships, their IDs and the behavior that is wanted from them. These are the
same whether the empire is simulated on a computer or built in plywood, plaster and paint.

Each fact is recorded in one place, and used everywhere else by reference. This is the place where the single track
begins at Corporal, and below it the records of the same six things. An arrow goes from the record that states a fact to
the thing that it names:

![Switch 829 and joint J3 name each other, and every other fact is stated on one side](datamodel/relations.svg)

| Relationship | Stated by |
| :--- | :--- |
| What a switch, a derail, a crossing, a bumper or a joint connects to | That thing, at each of its ends. |
| A switch, derail or crossing that meets a joint, or another of the three | Both of them (4.3). |
| Which masts stand at a joint | The joint. |
| Which signal works a mast | The mast. |
| Which track a block covers | The block. |
| Which switch leads a gang | Each follower. |

The file covers the four levels of the [Data Model](DataModel.md#32-the-graph-has-four-levels) (3.2): the line, the
track work, the offices and field units that work it, and the processors that run those, with their transports and the
wiring of their appliances.

**Status: design.** The programs of this repository use the earlier form, `schema/layout-model/v0.0.1.json`, in
`tools/spcoast.layout.json`.

## 2. The File

<a id="21-the-four-parts"></a>

### 2.1 The parts

The file is one JSON object. It has what the designer decided, and beside it what follows from that:

| Part | What it holds | If it is absent |
| :--- | :--- | :--- |
| `version` | The edition of this form that the file follows: `"0.1"` (6.3). | An error of form. |
| `layout` | Which railroad this is, its subdivisions and their lines (3.1 to 3.5). | The design has no lines yet. |
| `railroads` | What each prototype railroad chose, year by year (3.24). | No railroad gives the layout a rulebook or a family of mast. |
| `rulebooks` | Each rulebook, with its table from indication to aspect (3.25). | No mast has a table. |
| `places` | The track, the blocks and the signals, one place at a time (3.6 to 3.17). | The design has no track yet. |
| `offices` | Each office, by ID (3.18). | The design has no office yet. |
| `field units` | Each field unit, by ID, with its interlockings (3.19). | The design has no field unit yet. |
| `processors` | Each processor, by ID, with what it runs, its chips, its transports and its elements (3.20 to 3.23). | Nothing is built yet. |
| `derived` | What was worked out from the other parts (6.4). | Nothing has been derived yet. An editor can open the file, and a reader has no routes to work with. |

Every part but `derived` is the **stated part**, and together they are the model. A designer, or an importer on the designer's
behalf, put every value there. Two sorts of program use the file:

| | An editor | A reader |
| :--- | :--- | :--- |
| For example | Studio, an importer | A view, the simulation, a generator, the safety logic |
| Loads | The stated part | Both parts |
| Then | Changes the model | Uses what it loaded, and changes nothing |
| Saves | The stated part, and a derived part that is worked out anew | Nothing |

![The layout file: an editor loads and saves the model, and a reader loads the model and what was derived](datamodel/file.svg)

<a id="22-place-kind-name"></a>

### 2.2 Place, kind, ID

A thing is found by where it is, what it is and which one: at Corporal, the switch, 829. The file is arranged by the same
three, and they are the thing's whole identity:

```json
"places": {"Corporal": {"switch": {"829": { }}}}
```

What they lead to is the thing's **record**. In `layout`, a subdivision and a line are found by kind and ID. The ID of
a line is unique in the layout, and a reference to a line is its ID alone.

### 2.3 An example: CP Corporal

[The example file](examples/corporal.design.json) holds one place of SPCoast, CP Corporal. Section 3 shows its records
beside their definitions. [`Object:ROUTE`](DataModelObjects.md#12-objectroute) and the [Walkthrough](Walkthrough.md) say
how the place works.

![CP Corporal, with the IDs that the file uses](datamodel/corporal-file.svg)

The thick track is detected, and the hollow track is dark. The main tracks toward Christopher are the next place to draw,
so joints `J1` and `J2` have no `left`. Each gives a finding, and the file is valid.

## 3. The Fields

| Kind | What a record states | Section |
| :--- | :--- | :--- |
| `subdivision` | What differs from the layout, its method of operation, and its lines | 3.1 |
| `line` | The stations in order, and what holds between them | 3.2 to 3.5 |
| `track` | What is stated of a piece of track | 3.7 |
| `switch` | What its three ends meet, and who may move the points | 3.8 |
| `derail` | What its two ends meet, and the switch that it follows | 3.9 |
| `crossing` | What the four ends of its two tracks meet | 3.10 |
| `irj` | An insulated joint: what is on each side, and the masts there | 3.11 |
| `bumper` | Where the rail stops | 3.12 |
| `edge` | Where the rail goes on, beyond what the file holds | 3.28 |
| `block` | What the dispatcher sees occupied or vacant | 3.13 |
| `signal` | The time of one signal | 3.14 |
| `mast` | Its kind, its signal, its direction and its heads | 3.15 |
| `maintainer call` | The house where a call lamp stands | 3.16 |
| `train order` | The faces of a train order signal | 3.26 |
| `ladder` | Where a ladder starts | 3.27 |
| `house` | Where a bungalow stands | 3.17 |
| `office` | Its ID | 3.18 |
| `field unit` | Its interlockings | 3.19 |
| `processor` | Its board, what it runs, its chips and its boards | 3.20 |
| `railroad` | The rulebook and the family of mast that it chose, from each year | 3.24 |
| `rulebook` | Its year, and for each form of mast the aspect of each indication | 3.25 |
| A transport | Its kind, where it connects and its encodings | 3.21 |
| An element | Its kind, the object it serves, its wiring and its settings | 3.22 |
| A device | Its type and its elements | 3.22 |
| `defaults` | The settings that hold below it | 3.23 |

### 3.0 Notation

Each kind has a table: JSON on the left, and the definition of its fields on the right. The JSON is CP Corporal's where
Corporal has the thing, and the file writes each record on one line (6.1). A definition gives, in this order:

| Part | What it says |
| :--- | :--- |
| Field | The key, exactly as written. Case and spaces count. |
| Type | The JSON type, or one of the types below. |
| Need | **Required**: its absence is an error of form. **Expected**: its absence is a finding: the design is unfinished. **Optional**: its absence means the default. |
| Default | What an absent optional field means. "None" means that the fact is unknown. |
| Meaning | What the field states. |

**Types**

| Type | What it is | Example |
| :--- | :--- | :--- |
| name | A string that names a thing. | `"SPCoast"` |
| ID | A string that identifies a thing: a switch at its place, a main track on its line (3.7). | `"830"`, `"1"` |
| text | A string for people to read. | `"Westbound Main"` |
| milepost | A number of miles along one line, with the decimals that the designer states. A view shows tenths. An ID made from a milepost takes its miles and tenths (3.1). | `83.0`, `46.34` |
| side | `"left"` or `"right"`. Along a line, left is toward decreasing mileposts, unless the line says otherwise (3.2). At a joint or a crossing it is one of the two sides of that thing, below. | `"left"` |
| location | One point of a line (4.4). | `{"station": "Corporal"}` |
| reference to ... | Section 4.1. | `"830"`, `{"irj": "J3", "end": "right"}` |
| connection | What an end of track meets (4.2). | `{"switch": "829", "end": "common"}` |

**Lists.** An **ordered** list is kept as it is. An **unordered** list is a set: a reader
ignores its order, and the writer sorts it (6.1).

**Fields with a dot** are attributes of the catalog, under their catalog names. Their meaning, type and default are the catalog's
([Objects](DataModelObjects.md)). The file holds attributes of class `NV config`. A field without a dot belongs to this
form.

**Closed lists of words** are written as the definitions show them: `left` and `right` in lower case, the catalog's words in
capitals.

**Left and right** at a joint or a crossing name the sides of that thing. Where its track belongs to a line, they are
the line's ([Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3).

**IDs.** An ID is a string with at least one character, and any character is allowed. IDs are compared exactly, so
`J1` and `j1` are two IDs. An ID is unique within its place and kind, and a program treats it as a whole
([Data Model](DataModel.md#42-an-object-owns-its-facts-and-its-logic) 4.2). A program that gives a thing another ID changes the ID
and every reference to it in one step.

### 3.1 `layout` and `subdivision`

The layout's head and its stations (3.2, 3.3) are level 0, the givens and druthers
([Data Model](DataModel.md#32-the-graph-has-four-levels) 3.2): what a designer states before any track is laid.
`preferences` holds the druthers, and the other fields are givens.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"name": "SPCoast",
```

</td><td>

**`name`** · name · Expected<br>
The layout's name.

</td></tr>
<tr valign="top"><td>

```js
"railroad": "Southern Pacific",
"region": "Coast Line",
"era": "1992",
```

</td><td>

**`railroad`** · text · Optional · Default: not known<br>
The prototype railroad.

**`region`** · text · Optional · Default: not known<br>
The part of it that the layout follows.

**`era`** · text · Optional · Default: not known<br>
The year or years: `"1992"`, `"1960+"`.

</td></tr>
<tr valign="top"><td>

```js
"rulebook": "SP-1990",
```

</td><td>

**`rulebook`** · ID of a rulebook (3.25) · Optional · Default: that of the railroad in the era (3.24)<br>
The rulebook, which gives the aspects of the signals. A layout states it where it follows another than its railroad
did.

**`mast family`** · name · Optional · Default: the family that the railroad's entries give up to the era (3.24), where they give one<br>
The family of the layout's masts ([`Object:SIGNAL`](DataModelObjects.md#11-objectsignal)): `"mast family": "COLOR_LIGHT"`.
A layout states it where its railroad has had more than one by the era. A layout whose railroad has had several and
that states none is a finding, and so is a family that the railroad has not had by the era.

</td></tr>
<tr valign="top"><td>

```js
"directions":
 {"left": "West", "right": "East"},
```

</td><td>

**`directions`** · object: `left` and `right`, each text · Optional · Default: left and right<br>
The timetable's words for the two directions.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"car length": 50,
```

</td><td>

**`car length`** · whole number, scale feet · Optional · Default: `50`<br>
The standard car that this era counts in: `40` for steam and midcentury, `50` for modern.

</td></tr>
<tr valign="top"><td>

```js
"preferences": { },
"subdivision": { }
```

</td><td>

**`preferences`** · object, below · Optional · Default: the default of each<br>
How Studio and the importers fill in what the designer leaves to them.

**`subdivision`** · object: ID to subdivision, below · Optional · Default: none yet<br>
The subdivisions of the layout.

**`defaults`** · object of settings (3.23) · Optional · Default: the catalog's, one by one<br>
The settings that hold for every processor of the layout. It is written between `preferences` and `subdivision`.

</td></tr>
</table>

A fact says what the railroad is. A preference says how this designer likes things to be filled in. Studio and the
importers write what follows from a preference on the things themselves, and every other program reads the things:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"preferences": {
 "mast names":
  "${signal}${direction}${heads}"
}
```

</td><td>

**`mast names`** · text · Optional · Default: none<br>
The ID of a new mast, made from its signal, its direction letter and its heads.

**An ID that Studio fills in is the designer's to change.** An ID that departs from the preference is valid.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"switch names": "milepost",
"signal names": "switch + 1",
```

</td><td>

**`switch names`** · `"milepost"` · Optional · Default: none<br>
The ID of a new switch. A dispatcher's switch takes the milepost of its place in tenths, as an odd number: the
greatest one at or below the milepost that the place has not used. At Corporal, milepost 83.0, the first is `829` and the
next `827`. A crew's switch takes the least odd number that the place has not used: `1`, `3`, `5`.

**`signal names`** · `"switch + 1"` · Optional · Default: none<br>
The ID of a new signal: the number of the switch that it protects, and one more. The signal of switch `829` is `830`.
A mast then takes its ID from `mast names`: `830WAB`.

</td></tr>
<tr valign="top"><td>

```js
"main track numbers": "top down",
"trains keep to": "right",
"new track": "dark",
"speed limits": "stated"
```

</td><td>

**`main track numbers`** · `"top down"` or `"bottom up"` · Optional · Default: `"top down"`<br>
The IDs of the main tracks (3.7).

**`trains keep to`** · side · Optional · Default: `"right"`<br>
The direction of each track of `Double`.

**`new track`** · `"detected"` or `"dark"` · Optional · Default: `"detected"`<br>
Whether track that the designer places has track circuits (3.7).

**`speed limits`** · `"stated"`, `"track class"` or `"none"` · Optional · Default: `"stated"`<br>
Which speed limits the generated logic and the simulation use. `"stated"`: the `passenger speed` and
`freight speed` bands of a line (3.4) and the speeds of a switch (3.8), and the track class where none of them states one. `"track class"`: the class alone; the stated
speeds stay in the file as facts of the prototype, and a view shows them. `"none"`: no limit by speed.

</td></tr>
</table>

**A subdivision** is a route with a timetable of its own ([Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3).
It states what differs from the layout, and what holds on all its lines:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"Coast": {
 "method": {"is": "CTC"},
```

</td><td>

**`method`** · object: `is`, as in a band (3.4) · Expected<br>
The method of operation where no band of a line states one.

</td></tr>
<tr valign="top"><td>

```js
 "office": "SouthCTC",
 "dispatcher": "Coast",
```

</td><td>

**`office`** · ID of an office (3.18) · Optional · Default: the only office of the layout<br>
The office that has every station of this subdivision, where no assignment of a line says otherwise (3.4).

**`dispatcher`** · name · Optional · Default: the layout has one dispatcher<br>
The dispatcher who has every station of this subdivision, where no assignment of a line says otherwise. A dispatcher is
a name on the timetable, and one dispatcher can have several offices.

</td></tr>
<tr valign="top"><td>

```js
 "line": { }
}
```

</td><td>

**`line`** · object: ID to line (3.2) · Optional · Default: none yet<br>
Its lines.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"region": "Division B",
"directions":
 {"left": "South", "right": "North"},
```

</td><td>

**`railroad`**, **`region`**, **`era`**, **`rulebook`**, **`mast family`**, **`car length`**, **`directions`** · as in the layout · Optional · Default: the layout's, one by one<br>
What differs in this subdivision.

</td></tr>
<tr valign="top"><td>

```js
"preferences": {"new track": "dark"}
```

</td><td>

**`preferences`** · object, as in the layout · Optional · Default: the layout's, one by one<br>
The preferences that differ in this subdivision.

</td></tr>
</table>

Here the second subdivision has its own region, its own IDs for masts and its own method:

```json
"layout": {
 "name": "Two Divisions",
 "rulebook": "GCOR",
 "preferences": {"mast names": "${signal}${direction}${heads}"},
 "subdivision": {
  "Division A": {
   "method": {"is": "CTC"}, "office": "Machine A",
   "line": {"A": {"stations": [{"name": "X", "milepost": 4.1}, {"name": "Y", "milepost": 9.7}]}}
  },
  "Division B": {
   "region": "Division B",
   "preferences": {"mast names": "B.${signal}${direction}${heads}"},
   "method": {"is": "TWC"}, "dispatcher": "Dispatcher B",
   "line": {"B": {"stations": [{"name": "Y", "milepost": 112.0}, {"name": "Z", "milepost": 118.3}]}}
  }
 }
}
```

### 3.2 `line`

[Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3 says what a line is, and how its main track is found.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"stations": [
 {"name": "Corporal",
  "milepost": 83.0},
 {"name": "Watsonville",
  "milepost": 99.1}
],
```

</td><td>

**`stations`** · list of stations (3.3), ordered as the mileposts rise · Optional · Default: no stations<br>
The bare timetable of the line.

</td></tr>
<tr valign="top"><td>

```js
"main track":
 {"at": "Corporal", "irj": "J3",
  "end": "right"},
```

</td><td>

**`main track`** · spot (4.2), with `at` · Optional · Default: main track begins where a switch names the line in `beyond` (3.8), and a line that no switch names has none<br>
A spot on one piece of its main track. The rest follows from the switches ([Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3). A line is at no place, so the spot always states `at`.

</td></tr>
<tr valign="top"><td>

```js
"mains": [
 {"from": {"station": "Corporal"},
  "to": {"station": "Watsonville"},
  "is": "MT"}
]
```

</td><td>

**`mains`** · list of bands (3.4), unordered · Optional · Default: nothing stated<br>
How many main tracks there are, how they are used, and where.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"mileposts rise to": "left",
```

</td><td>

**`mileposts rise to`** · side · Optional · Default: `"right"`<br>
The side toward which the mileposts of this line increase.

</td></tr>
<tr valign="top"><td>

```js
"track class": 4,
```

</td><td>

**`track class`** · whole number, 1 to 9 · Optional · Default: `3`<br>
The class of its main track ([Data Model](DataModel.md#speed) 3.4).

</td></tr>
<tr valign="top"><td>

```js
"equations": [ ],
"method": [ ],
"passenger speed": [ ],
"freight speed": [ ],
"annotations": [ ]
```

</td><td>

**`equations`** · list of equations, ordered along the line · Optional · Default: none<br>
Where the milepost count steps.

**`method`** · list of bands, unordered · Optional · Default: the subdivision's method (3.1)<br>
The method of operation, and where.

**`passenger speed`** · list of speed bands (3.4), unordered · Optional · Default: the limit of the track class<br>
The timetable's speed limits for passenger trains, and where.

**`freight speed`** · list of speed bands (3.4), unordered · Optional · Default: the limit of the track class<br>
The timetable's speed limits for freight trains, and where.

**`office`**, **`dispatcher`** · list of assignments (3.4), unordered · Optional · Default: the subdivision's (3.1)<br>
Which stations each office has, and which each dispatcher has.

**`annotations`** · list of annotations (3.5), unordered · Optional · Default: none<br>
What a view draws along the line.

</td></tr>
</table>

**An equation** joins two counts of mileposts on one line ([Data Model](DataModel.md#33-level-1-the-main-line-schematic)
3.3). The line continues through it, with its stations and its bands. Here a tunnel has taken 20 miles out of the line
beyond Gilroy, and the mileposts after it are the old ones:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"stations": [
 {"name": "Gilroy", "milepost": 77.8},
 {"name": "Sargent", "milepost": 103.5}
],
```

</td><td>

The stations on each side, each with its own milepost.

</td></tr>
<tr valign="top"><td>

```js
"equations": [
 {"after": "Gilroy",
  "left": 79.0,
  "right": 99.0}
]
```

</td><td>

**`after`** · name of a station · Required<br>
The last station before it, in the order of the line's stations.

**`left`** · milepost · Required<br>
The milepost of the point by the count on its left.

**`right`** · milepost · Required<br>
The milepost of the same point by the count on its right.

</td></tr>
</table>

Gilroy and Sargent are 5.7 miles apart: 1.2 to the equation, and 4.5 beyond it.

Two lines can count in opposite directions. The one whose mileposts rise to the left states
`"mileposts rise to": "left"`, and left is the same way on both.

### 3.3 A station

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"stations": [
 {"name": "Corporal",
  "milepost": 83.0}
]
```

</td><td>

**`name`** · name · Required<br>
What the timetable calls it.

**`milepost`** · milepost · Optional · Default: none<br>
Where the station is on this line: its milepost on the prototype, which anchors the layout to it.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
 {"name": "Gilroy",
  "milepost": 77.0,
  "passenger": true}
```

</td><td>

**`passenger`** · `true` or `false` · Optional · Default: `false`<br>
Passenger trains stop here. The track where they stop states the station (3.7).

</td></tr>
</table>

A station is an item of the timetable: a name and a milepost. A place takes its position from the station whose
name is its ID (3.6). A passenger station is track between control points, or a stub beyond one, and that track states it (3.7).

**The order of the list is the order of the stations.** The first one is at the end where the mileposts are least, and the mileposts rise along the list, except across an equation. A station whose milepost is less than that of the station before it, on the same side of every equation, is a finding. A station on two lines is listed under each, with its milepost on
each.

### 3.4 A band

A band is what holds from one point of a line to another ([`Object:BAND`](DataModelObjects.md#18-objectband)). Each
function has a list of its own (owner, 2026-12-21):

| In the list | A band states |
| :--- | :--- |
| `mains` | The stretch, and how many main tracks (`is`). |
| `method` | The stretch, the method (`is`), and its `DTC blocks` where it is DTC. |
| `passenger speed` | The stretch, the limit for passenger trains (`limit`), and the main tracks (`tracks`) where they differ. |
| `freight speed` | The stretch, the limit for freight trains (`limit`), and the main tracks (`tracks`) where they differ. |

**The stretch is what every band states**: two ends on the line.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"mains": [
 {"from": {"station": "Corporal"},
  "to": {"station": "Watsonville"},
  "is": "MT"}
],
```

</td><td>

**`from`** · location · Required<br>
Where the band begins: the end with the lesser milepost.

**`to`** · location · Required<br>
Where it ends.

</td></tr>
</table>

**A band states the fields of its list and no others.** A field of another list, such as `DTC blocks` in a band of `mains`, is an error of form (5.2).

**A band of `mains` or of `method` states a word**, and holds for every main track of its stretch:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"mains": [
 {"from": {"station": "Corporal"},
  "to": {"station": "Watsonville"},
  "is": "MT"}
],
"method": [
 {"from": {"station": "Luchessa"},
  "to": {"station": "Corporal"},
  "is": "Current of Traffic"}
]
```

</td><td>

**`is`** · by the list, below · Expected<br>
How many main tracks there are and how they are used, or the method of operation.

</td></tr>
</table>

| In the list | `is` |
| :--- | :--- |
| `mains` | `"MT"`: one main track, used in both directions. `"2MT"`: two, each signaled in both directions. `"Double"`: two, each with automatic signals for its current of traffic only. `"Staging"`: none. |
| `method` | `"TT&TO"`, `"DTC"`, `"TWC"`, `"CTC"`, `"Current of Traffic"` or `"Yard Limits"` ([Background](Background.md) 5.2). |

A reader keeps a method that it does not know, and reports a warning.

**A speed band states the timetable's limit**, for the main tracks that it lists:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"passenger speed": [
 {"from": {"milepost": 47.1},
  "to": {"milepost": 48.7},
  "limit": 35}
],
```

</td><td>

**`limit`** · whole number, mph · Expected<br>
The limit for a passenger train in `passenger speed`, and for a freight train in `freight speed`.

</td></tr>
<tr valign="top"><td>

```js
"freight speed": [
 {"from": {"milepost": 47.1},
  "to": {"milepost": 48.7},
  "limit": 35},
 {"from": {"milepost": 48.7},
  "to": {"milepost": 49.0},
  "limit": 35, "tracks": ["2"]}
]
```

</td><td>

**`tracks`** · list of IDs of main tracks (3.7), unordered · Optional · Default: every main track of the stretch<br>
The main tracks that the band holds for.

</td></tr>
</table>

A stretch where both limits are 35 is written twice, once in each list. Where no band states a limit,
the track class gives it ([Data Model](DataModel.md#speed) 3.4).

**Two bands of one list that share a stretch on one main track are a finding.** The designer ends one band where the
next begins: bands that meet at a point share no stretch. A band whose `from` lies past its `to` is a finding, and so is
an ID in `tracks` that no entry of `track` (3.7) on the line states as its `main`.

**An assignment gives stations to an office or to a dispatcher.** It is stated beside the bands, in the lists `office`
and `dispatcher` of a line ([Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3):

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"office": [
 {"from": "Lick", "to": "Luchessa",
  "is": "NorthCTC"},
 {"from": "Christopher",
  "to": "Watsonville",
  "is": "SouthCTC"}
],
"dispatcher": [
 {"from": "Lick", "to": "Watsonville",
  "is": "Coast"}
]
```

</td><td>

**`from`**, **`to`** · name of a station of the line · Required<br>
The first station and the last, both included, in the order of the line.

**`is`** · ID of an office (3.18), or name of a dispatcher · Required<br>
The office, or the dispatcher.

</td></tr>
</table>

Each station is in one assignment of each kind. The split between two offices lies in the signaled track between the
last station of the one and the first of the other. A layout with one office states no assignment, and that office has
every station. Here one dispatcher has the whole line and works it from two machines.

**A stretch of DTC is one band, and lists its blocks:**

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"method": [
 {"from": {"station": "Carnadero"},
  "to": {"end": "right"},
  "is": "DTC",
```

</td><td>

**`DTC blocks`** · list of DTC blocks, unordered · Expected where the method is `"DTC"`<br>
The blocks that the dispatcher grants.

</td></tr>
<tr valign="top"><td>

```js
  "DTC blocks": [
   {"name": "Carnadero",
    "from": {"milepost": 0.4}},
   {"name": "Hollister",
    "from": {"milepost": 7.0},
    "to": {"milepost": 9.8}}
  ]}
]
```

</td><td>

**`name`** · text · Expected<br>
The name by which the dispatcher grants it.

**`from`** · location · Required<br>
Where it begins: the end with the lesser milepost.

**`to`** · location · Optional · Default: where the next block begins, or else where the band ends<br>
Where it ends.

</td></tr>
</table>

The limits of a DTC block are locations between the stations. A block without `to` ends where the next one begins.

**The lines of a larger railroad.** These are the two lines that [Data Model](DataModel.md#33-level-1-the-main-line-schematic)
3.3 draws as a diagram and as a timetable. The Coast Line is CTC, and one band states where it is not. The branch is DTC,
and its band lists the blocks:

<details>
<summary><b>The Coast Line and the Hollister Branch</b></summary>

```json
"subdivision": {
 "Coast": {
  "method": {"is": "CTC"},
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
      {"from": {"station": "Luchessa"}, "to": {"station": "Corporal"}, "is": "Current of Traffic"}
     ]
    }
  }
 },
 "Hollister": {
  "method": {"is": "DTC"},
  "line": {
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
      {"from": {"station": "Carnadero"}, "to": {"end": "right"}, "is": "DTC", "DTC blocks": [
       {"name": "Carnadero", "from": {"milepost": 0.4}},
       {"name": "Hollister", "from": {"milepost": 7.0}}
      ]}
     ]
    }
  }
 }
}
```

</details>

### 3.5 An annotation

A thing along the line that a view draws and no logic reads ([`Object:ANNOTATION`](DataModelObjects.md#20-objectannotation)). A view draws it under the track.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"annotations": [
 {"kind": "river",
  "name": "Pajaro River",
  "at": {"milepost": 86.4}},
```

</td><td>

**`kind`** · text · Expected<br>
An open word, such as `"tunnel"`. A view draws the kinds it knows, and a plain label for any other.

**`name`** · text · Expected<br>
What the view writes.

**`at`** · location · Expected, or `from` and `to`<br>
Its position, where it is one point.

</td></tr>
<tr valign="top"><td>

```js
 {"kind": "tunnel", "name": "Tunnel 1",
  "from": {"milepost": 88.0},
  "to": {"milepost": 88.3}}
]
```

</td><td>

**`from`**, **`to`** · location · Expected, or `at`<br>
Its position, where it has an extent.

</td></tr>
</table>

`at` together with `from` or `to` is an error of form, and so is one of `from` and `to` without the other.

### 3.6 A place

A place is an ID that things belong to ([Data Model](DataModel.md#34-level-2-the-track-work) 3.4). It holds one object for each kind, and beside them these fields:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"Beet Loader": {
 "location":
  {"line": "Coast", "milepost": 83.2},
```

</td><td>

**`location`** · location, with `line` · Optional · Default: the station whose name is the ID of the place, where exactly one line has one<br>
Where the place is. The subdivision of its line gives the rulebook, the direction words and the preferences that hold there.

</td></tr>
<tr valign="top"><td>

```js
 "control point": true,
```

</td><td>

**`control point`** · `true` or `false` · Optional · Default: `false`<br>
The place is a control point of the timetable. A view draws its box and writes `CP` before its ID.

</td></tr>
<tr valign="top"><td>

```js
 "operator": "TOWER",
```

</td><td>

**`operator`** · `DISPATCHER` or `TOWER` · Optional · Default: `DISPATCHER` where the method is CTC, `TOWER` elsewhere<br>
Who works the interlocking of this place ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)).

</td></tr>
<tr valign="top"><td>

```js
 "field": {
  "lever": {"HBAK": {}},
  "lamp": {
   "HBA": {"shows": {"lever": "HBAK"}},
   "01TK": {"shows":
     {"track circuit": "01T"}}
  }
 },
 "office": {
  "lamp": {
   "Yard 1": {"shows":
     {"track circuit": "841T"}}
  }
 },
```

</td><td>

**`field`**, **`office`** · object · Optional · Default: none<br>
The levers and the lamps that the designer places, beside those that the rules give (3.18, 3.19). `field` holds those
that are used at the field unit, on the fascia or on a local panel. `office` holds those that are used in the office
that works the place.

**`lever`** · object: ID to lever · Optional<br>
A contact that stands alone ([`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever)): a switch for a work light,
the contact of a hot box detector.

**`lamp`** · object: ID to lamp · Optional<br>
A lamp that stands alone ([`Cluster:LAMP`](clusters/README.Clusters.md#clusterlamp)).

**`shows`** · reference to a track circuit, a block or a lever · Expected<br>
The fact that the lamp shows. The lamp is lit while the track circuit or the block is occupied, or while the lever is
closed. A lever that it names is one of the same section. A lamp over several pieces of track at one field unit shows
the block that has them as its sections (3.13). A track lamp in the field repeats, for a crew that cannot see the
train, the fact that the office's lamp shows.

</td></tr>
<tr valign="top"><td>

```js
 "track": {"Loader 1": {}, "Loader 2": {}}
}
```

</td><td>

Each kind, with its things by ID (3.7 to 3.17).

</td></tr>
</table>

A place with a controlled mast has an interlocking, with the ID of the place.

### 3.7 `track`

A piece of track is the rail from one end to the next: an end of a switch, a derail or a crossing, a side of an
insulated joint, a bumper or an edge ([Data Model](DataModel.md#34-level-2-the-track-work) 3.4). It has no record and no
ID: its two ends state it, and they name each other (4.2).

`track` is the list of what a place states of its pieces of track. Each entry is made at a spot (4.2).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"track": [
 {"on": {"irj": "J8", "end": "right"},
```

</td><td>

**`on`** · spot · Required<br>
A spot on the piece of track that the entry is about.

</td></tr>
<tr valign="top"><td>

```js
  "main": "1",
  "direction": "left"},
```

</td><td>

**`main`** · ID · Optional · Default: none<br>
The ID of the main track that the piece is part of. At this point it seems correct that it identifies the track on the line
(owner, 2026-12-21). The ID is anonymous: it is not a lane number or a
name, and `"32"` and `"81"` would be as valid as `"1"` and `"2"`. One entry states it for the whole stretch.

**`direction`** · `left` or `right` · Expected beside `main` on `Double` · Default: no current of traffic<br>
The current of traffic of the main track.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
 {"on": {"switch": "813", "end": "reverse"},
  "name": "Aromas Siding",
  "length": 1200,
```

</td><td>

**`name`** · text · Optional · Default: none<br>
A label for people on the segment that the piece is in: what they call it.

**`length`** · whole number, scale feet · Optional · Default: not known<br>
The length of the segment that the piece is in, as built. It says how many cars fit, and no milepost gives it.

</td></tr>
<tr valign="top"><td>

```js
 {"on": {"bumper": "B4"},
  "station": "Gilroy",
  "platform": 600,
```

</td><td>

**`station`** · name of a station of the line · Optional · Default: none<br>
Passenger trains of this station stop on this piece of track. Several pieces may state one station.

**`platform`** · whole number, scale feet · Optional beside `station` · Default: not known<br>
The length of the platform beside this piece. The track is longer: the engine stands beyond the platform. A `platform`
without `station` is a finding.

</td></tr>
<tr valign="top"><td>

```js
  "track class": 2}
]
```

</td><td>

**`track class`** · whole number, 1 to 9 · Optional · Default: on main track the line's (3.2), and on any other `1`<br>
The class of this piece, where it differs.

</td></tr>
</table>

**`name` and `length` are those of the whole segment**, and one entry on any of its pieces states them. `main` and
`direction` are those of the main track, and one entry states them for the whole stretch.

**A main track's ID is not its name.** What people call it, "Main 1", is a label (owner, 2026-12-21): a
view shows the `name` that an entry of the track states, and the ID where none does.

**A piece of track that no entry is about has every default.** At this point it seems correct that track is
anonymous (owner, 2026-12-19): a piece of track has no ID, and its two ends state it. `name` identifies nothing, and
nothing in the file refers to it. A block is an object with its own ID (3.13), and a block's ID and a track's `name`
are separate statements (owner, 2026-12-21).

### 3.8 `switch`

A railroad track switch ([`Object:SWITCH`](DataModelObjects.md#2-objectswitch)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"829": {
 "common": {"irj": "J3", "end": "left"},
 "normal": {"irj": "J5", "end": "right"},
 "reverse": {"irj": "J2", "end": "right"},
```

</td><td>

**`common`** · connection · Expected<br>
What meets the end that both paths share.

**`normal`** · connection · Expected<br>
What meets the end that a train takes at `NORMAL`.

**`reverse`** · connection · Expected<br>
What meets the end that a train takes at `REVERSE`.

</td></tr>
<tr valign="top"><td>

```js
 "switch.authorization": "DISPATCHER",
```

</td><td>

**`switch.authorization`** · `DISPATCHER`, `DUAL`, `LOCKED` or `CREW` · Optional · Default: `CREW`, or the leader's where it follows a switch<br>
Who may ask for the points to move.

</td></tr>
<tr valign="top"><td>

```js
 "switch.operation": "SPRING",
```

</td><td>

**`switch.operation`** · `POWER`, `SPRING`, `AUTOMATIC`, `VARIABLE` or `MANUAL` · Optional · Default: `MANUAL`<br>
How the points move. Every word but `MANUAL` means that there is a motor.

</td></tr>
<tr valign="top"><td>

```js
 "switch.hand": "LH"
}
```

</td><td>

**`switch.hand`** · `LH`, `RH`, `EQ`, `LHC` or `RHC` · Optional · Default: none<br>
The side to which the diverging track leaves, as seen from the points.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"follows": "827",
```

</td><td>

**`follows`** · reference to a switch · Optional · Default: it moves on a demand of its own<br>
The leader of its gang: the switch whose demand it shares.

</td></tr>
<tr valign="top"><td>

```js
"beyond": {
 "normal": "other track",
 "reverse": {"line": "Hollister"}},
```

</td><td>

**`beyond`** · object: `common`, `normal` or `reverse`, each to `{"line": ID}` or `"other track"` · Optional · Default: nothing, and every end carries on the main track of the line that reaches the switch<br>
What begins beyond an end: the main track of another line, or track that is not main track ([Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3).

</td></tr>
<tr valign="top"><td>

```js
"milepost": 83.0,
"track circuits": ["01829T", "02829T"],
```

</td><td>

**`milepost`** · milepost · Optional · Default: none<br>
One for the whole switch.

**`track circuits`** · list of IDs, unordered · Optional · Default: one, with an ID from the block (3.13)<br>
The detectors of its section.

</td></tr>
<tr valign="top"><td>

```js
"switch.retries": 3,
"switch.frog": 8,
```

</td><td>

**`switch.retries`** · whole number, 0 to 255 · Optional · Default: 3<br>
How often a command is repeated to points that do not arrive.

**`switch.frog`** · number · Optional · Default: none<br>
The frog number.

</td></tr>
<tr valign="top"><td>

```js
"switch.speed.normal": 60,
"switch.speed.reverse": 25,
```

</td><td>

**`switch.speed.normal`**, **`switch.speed.reverse`** · whole number, mph · Optional · Default: none<br>
The speed limit of each path.

**`switch.freight.normal`**, **`switch.freight.reverse`** · whole number, mph · Optional · Default: the path's speed<br>
The limit of each path for a freight train, where it is lower. A track chart writes the two limits of the diverging
path as `45/40`.

</td></tr>
<tr valign="top"><td>

```js
"switch.ceiling.normal": "CLEAR",
"switch.ceiling.reverse": "MEDIUM_CLEAR"
```

</td><td>

**`switch.ceiling.normal`**, **`switch.ceiling.reverse`** · `CLEAR`, `MEDIUM_CLEAR`, `APPROACH`, `RESTRICTING` or `STOP` · Optional · Default: none<br>
The most that a signal may show for a route over that path.

</td></tr>
</table>

`switch.name` and `switch.location` of the catalog are the ID and the place in the path.

**`beyond` states only the ends where something else begins.** Switch 799 states `"beyond": {"reverse": {"line":
"Hollister"}}`, and switch 827 states `"beyond": {"reverse": "other track"}`. A switch where main track begins at the
common end states `"beyond": {"normal": "other track", "reverse": "other track"}`. A line ID that the file does not have
is an error of form.

**A switch that follows another states its own machine**, in `switch.operation`. The `switch.authorization` of the gang is
stated by its leader. Here is a crossover with one lever:

```json
"switch": {
 "3": {"common": "MT1 west", "normal": "MT1 east", "reverse": {"switch": "3A", "end": "reverse"},
  "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH"},
 "3A": {"common": "MT2 east", "normal": "MT2 west", "reverse": {"switch": "3", "end": "reverse"},
  "follows": "3", "switch.operation": "POWER", "switch.hand": "RH"}
}
```

### 3.9 `derail`

A derail ([`Object:DERAIL`](DataModelObjects.md#3-objectderail)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"827D": {
 "common": {"irj": "J4", "end": "left"},
```

</td><td>

**`common`** · connection · Expected<br>
What meets one end.

</td></tr>
<tr valign="top"><td>

```js
 "reverse":
  {"switch": "827", "end": "reverse"},
```

</td><td>

**`reverse`** · connection · Expected<br>
What meets the other.

</td></tr>
<tr valign="top"><td>

```js
 "follows": "827",
```

</td><td>

**`follows`** · reference to a switch · Optional · Default: it is independent<br>
The leader of its gang (3.8).

</td></tr>
<tr valign="top"><td>

```js
 "switch.operation": "POWER"
}
```

</td><td>

Every field of a `switch` from `milepost` on<br>As for a switch (3.8).

</td></tr>
</table>

A derail has two ends, `common` and `reverse`. `normal` is an error of form, and so is `beyond`.

### 3.10 `crossing`

Two tracks that cross and do not connect ([`Object:CROSSING`](DataModelObjects.md#19-objectcrossing)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"X1": {
 "tracks": [
  {"left": "MT1", "right": "MT2"},
  {"left": "Branch 1", "right": "Branch 2"}
 ],
```

</td><td>

**`tracks`** · list of two `{"left": connection, "right": connection}`, ordered · Expected<br>
The two tracks through it. The first is track 1 and the second is track 2.

</td></tr>
<tr valign="top"><td>

```js
 "milepost": 91.7
}
```

</td><td>

**`milepost`** · milepost · Optional · Default: none<br>
Its milepost.

</td></tr>
</table>

### 3.11 `irj`

An insulated joint ([Data Model](DataModel.md#34-level-2-the-track-work) 3.4).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"J3": {
 "left":
  {"switch": "829", "end": "common"},
 "right":
  {"irj": "J6", "end": "left"},
```

</td><td>

**`left`** · connection · Expected<br>
What meets its left side (3.0).

**`right`** · connection · Expected<br>
What meets its right side.

</td></tr>
<tr valign="top"><td>

```js
 "masts": ["830WAB"]
}
```

</td><td>

**`masts`** · list of references to masts, unordered · Optional · Default: none stand there<br>
The masts that stand at the joint.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"J20": {"left": {"irj": "J19", "end": "right"},
 "right": {"switch": "21", "end": "common"},
 "method": {"left": "CTC"}},
"J21": {"left": {"irj": "J18", "end": "right"},
 "right": {"irj": "J23", "end": "left"},
 "method": {"left": "CTC", "right": "DTC"}},
```

</td><td>

**`method`** · object: `left`, `right` or both, each the word for a method of operation (3.4) · Optional · Default: the method does not change here<br>
The method on each side of the joint. A side that is left out has none: no authority is needed there.

</td></tr>
<tr valign="top"><td>

```js
"J22": {"left": {"irj": "J21", "end": "right"},
 "right": {"irj": "J24", "end": "left"},
 "milepost": 84.6,
 "track circuits": ["J22T"]}
```

</td><td>

**`milepost`** · milepost · Optional · Default: none<br>
Its milepost.

**`track circuits`** · list of IDs, unordered · Optional · Default: none<br>
The track circuits at the joint itself. They count in the block on each side.

</td></tr>
</table>

Two joints that name each other have a piece of track between them. Whether a joint cuts a block or ends one follows from the block records.

**Only a joint where the method of operation changes states `method`.**

### 3.12 `bumper`

Where the rail stops.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"B1": {"track":
  {"irj": "J4", "end": "right"}}
```

</td><td>

**`track`** · connection · Expected<br>
The end that the rail from the bumper reaches.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"B2": {"track":
  {"switch": "3", "end": "reverse"},
 "milepost": 51.6}
```

</td><td>

**`milepost`** · milepost · Optional · Default: none<br>
Its milepost.

</td></tr>
</table>

Where the rail goes on and the file does not hold it, an `edge` stands (3.28).

### 3.13 `block`

What the dispatcher sees occupied or vacant ([`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"827T1": {"sections": [{"switch": "827"}]},
"829T1": {"sections": [{"switch": "829"}]},
```

</td><td>

**`sections`** · list of spots (4.2), ordered along the track · Expected<br>
One spot in each section.

</td></tr>
<tr valign="top"><td>

```js
"832T": {"sections": [
 {"irj": "J3", "end": "right"}]}
```

</td><td>

The block of the piece of track on the right of joint `J3`.

</td></tr>
</table>

**One spot is enough to find a section.** The section runs out from it, in every direction, to the nearest insulated
joints or ends of track.

**Each section has one track circuit**, unless a record in it says otherwise. A block of one section gives it the block's
ID. A block that is cut gives its track circuits two digits and its ID, in the order of `sections`: `01832T` and
`02832T`.

**A `track circuits` list on a switch or a derail speaks for the whole section**, and it is the complete set. One
record of the section states it, and two that state different lists are a finding. An OS section with two detectors states
both, `"track circuits": ["01829T", "02829T"]` on switch 829.

**Track that no block covers is dark.** It has no track circuit, and the dispatcher does not see it.

### 3.14 `signal`

The masts that are asked for together ([`Object:SIGNAL`](DataModelObjects.md#11-objectsignal)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"828": {"signal.time": 2000},
"830": {"signal.time": 2000}
```

</td><td>

**`signal.time`** · whole number, milliseconds · Expected<br>
The length of its time element. Studio suggests one.

</td></tr>
</table>

Each mast names its signal. **A signal that a person works has a record.** The automatic signal of an `ABSOLUTE` or a
`PERMISSIVE` mast is made by the loader, one for each such mast and with its ID.

### 3.15 `mast`

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"830WAB": {
 "kind": "CONTROLLED",
```

</td><td>

**`kind`** · `CONTROLLED`, `ABSOLUTE` or `PERMISSIVE` · Expected<br>
[`Object:SIGNAL`](DataModelObjects.md#11-objectsignal) says what each is.

</td></tr>
<tr valign="top"><td>

```js
 "signal": "830",
```

</td><td>

**`signal`** · reference to a signal · Expected where `CONTROLLED`<br>
The signal that works it.

</td></tr>
<tr valign="top"><td>

```js
 "direction": "left",
```

</td><td>

**`direction`** · side · Expected<br>
The way that a train moves past it. The mast governs the track on that side of its joint.

</td></tr>
<tr valign="top"><td>

```js
 "heads": ["A", "B"]
}
```

</td><td>

**`heads`** · list of IDs, ordered from top to bottom · Expected<br>
Its heads.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"8301": {"kind": "PERMISSIVE",
 "direction": "left", "heads": ["A"],
 "grade plate": true}
```

</td><td>

**`grade plate`** · `true` or `false` · Optional, where `PERMISSIVE` · Default: `false`<br>
Whether it carries the "G" plate.

</td></tr>
<tr valign="top"><td>

```js
"form": "2 heads with lunar"
```

</td><td>

**`form`** · name of a form of the mast's family ([`Object:SIGNAL`](DataModelObjects.md#11-objectsignal)) · Optional · Default: what the family and the number of `heads` give<br>
What kind of mast its heads make. A mast states it where its heads do not say it: a marker lamp beside them, a dwarf.

**`mast family`** · name · Optional · Default: the subdivision's, and then the layout's (3.1)<br>
The family of this mast, where it differs: `"mast family": "POSITION_LIGHT"` on the one mast that was never replaced.

</td></tr>
</table>

The joint where the mast stands lists it (3.11). A mast that no joint lists is a finding, and so is one that two joints
list.

### 3.16 `maintainer call`

A call lamp at a house ([`Object:MAINTAINER_CALL`](DataModelObjects.md#7-objectmaintainer_call)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"maintainer call": {
 "1": {"house": "North"},
 "2": {"house": "South"}
}
```

</td><td>

**`house`** · reference to a house · Expected<br>
Where the lamp stands.

</td></tr>
</table>

The example is Christopher, with a house at each end. One record stands for the whole call: the lamp at the house, and the lever and lamp on the panel of the office.

### 3.17 `house`

The bungalow at a control point ([`Object:HOUSE`](DataModelObjects.md#22-objecthouse)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"house": {
 "North": {"location":
  {"line": "Coast", "milepost": 81.3}},
 "South": {"location":
  {"line": "Coast", "milepost": 81.6}}
}
```

</td><td>

**`location`** · location, with `line` (4.4) · Optional · Default: the location of its place (3.6)<br>
Where it stands.

</td></tr>
</table>

### 3.18 `office`

A CTC machine or a tower ([`Object:OFFICE`](DataModelObjects.md#13-objectoffice)). `offices` holds each office under its
ID, and that ID is the one that a `method` states (3.4).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"offices": {
 "SouthCTC": {}
}
```

</td><td>

An office is its ID. Its stations are those that are assigned to it (3.4), which is every station where the layout
has one office. Its code line follows from them ([`Object:CODE_LINE`](DataModelObjects.md#14-objectcode_line)).

</td></tr>
</table>

**The controls and the lamps of an office follow from the interlockings that it works**, and the file states none of them:

| Control or lamp | One for each |
| :--- | :--- |
| A switch control | Switch or derail that follows no other and is on no ladder, with the authorization `DISPATCHER` or `DUAL` |
| A selector | Ladder (3.27) |
| A signal control | Signal |
| A lock control | Locked switch |
| A maintainer call | `maintainer call` (3.16) |
| A CODE button | Station |
| A track lamp | OS section, and stretch of signaled track between two interlockings (`between`, 6.4) |
| A traffic lamp | Direction of each such stretch |

The rules are those of [`Object:OFFICE`](DataModelObjects.md#13-objectoffice) and of the control objects. An element of a machine
that is built (3.22) names the control or the lamp that it serves by what that controls or shows (4.1). A place states a lamp or a lever that these rules do not give, in its `office` section (3.6).

Each of them is at the place of the thing that it controls or shows, and the office is the one that works that place:
the office that the station of that place is assigned to (3.4).
The track lamp and the two traffic lamps of a stretch between two interlockings are one set, at the line and at
neither end (4.1). Where two offices meet in the stretch, both machines show that set. That is how two dispatchers, or
a tower and a dispatcher, see the traffic that arrives and departs between them.

### 3.19 `field unit`

The holder of the safety logic of one or more interlockings
([`Object:FIELD_UNIT`](DataModelObjects.md#15-objectfield_unit)). `field units` holds each under its ID.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"field units": {
 "Corporal": {"interlockings": ["Corporal"]}
}
```

</td><td>

**`interlockings`** · list of IDs of places, unordered · Expected<br>
The interlockings that it holds. An interlocking has the ID of its place (3.6).

</td></tr>
</table>

Each interlocking is held by one field unit. One that no field unit holds, or that two hold, is a finding.

**The controls of a field unit follow from its interlockings**, as those of an office do (3.18). They are for a crew,
on the fascia or on a local panel:

| Control | One for each |
| :--- | :--- |
| A switch control | Switch or derail that follows no other and that a crew works: the authorization `LOCKED` or `DUAL`, or `CREW` with a motor |
| A lock control | Locked switch |
| A train order control | Face of a train order signal (3.26) |

A crew asks for the release of a locked switch with its lock control, and moves the points with its switch control once
the lock is open ([`Object:LOCK_CONTROL`](DataModelObjects.md#6-objectlock_control)). Switch 827 of Corporal has a lock
control in the office and, in the field, a lock control and a switch control. A place states the levers and the lamps
that these rules do not give, in its `field` section (3.6).

### 3.20 `processor`

One running program on a board or a computer ([`Object:PROCESSOR`](DataModelObjects.md#21-objectprocessor)).
`processors` holds each under its ID.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"processors": {
 "Corporal": {
  "board": "cpNode-Xiao",
```

</td><td>

**`board`** · name of a processor board ([Parts](Parts.md#7-a-processor-board)) · Expected<br>
The board or the computer that it runs on.

</td></tr>
<tr valign="top"><td>

```js
  "runs": [{"field unit": "Corporal"}],
```

</td><td>

**`runs`** · list of `{"office": ID}` or `{"field unit": ID}`, unordered · Optional · Default: none<br>
The offices and the field units that run on it. A processor that runs none and implements one appliance is a Smart Appliance on a
board of its own.

</td></tr>
<tr valign="top"><td>

```js
  "boards": [
   {"type": "cpNode-IOX", "chips":
    {"0x20": {"type": "MCP23017"}}},
   {"type": "cpNode-IOX", "chips":
    {"0x21": {"type": "MCP23017"}}},
   {"type": "cpNode-IOX", "chips":
    {"0x22": {"type": "MCP23017"}}}
  ],
```

</td><td>

**`boards`** · list of boards, unordered · Optional · Default: none<br>
Its I/O boards. A board is chips that come together, and the record states its type and its chips.

**`type`** of a board · name of a board ([Parts](Parts.md#6-a-board)) · Required<br>
The board gives its chips and what it brings. A board whose `chips` differ from those of its type is a finding.

**`chips`** · object: address to chip · Optional · Default: none<br>
The chips, each under its address on the I2C bus of the processor, in hexadecimal. The address names the chip in a
wiring (3.22). A board states its chips, and the processor states under its own `chips` each chip that stands alone.

**`type`** of a chip · name of a chip ([Parts](Parts.md#5-a-chip)) · Required<br>
The chip gives its channels and what each can be. A channel is a number from 0, and the terminal wired to it says
which it is (3.22).

The symbol of the chip in a drawing states the number of each pin, and the importer writes that number. A pin of a
symbol that states no number is a finding.

</td></tr>
<tr valign="top"><td>

Other fields, with example values:

```js
"boards": [
 {"type": "cpNode-IOX-Servo", "chips": {
  "0x40": {"type": "PCA9685"},
  "0x41": {"type": "INA219"}}}
],
"chips": {
 "0x1A": {"type": "MAX7313",
  "defaults": {"sense": "HIGH"}},
 "D2": {"type": "PIXEL_CHAIN"}
},
"defaults":
 {"holdoff.dropout_ms": 2000}
```

</td><td>

**`defaults`** of a chip · object with `sense` (3.23) · Optional · Default: the processor's<br>
The sense of every bit of the chip that has one (3.23).

**A `PIXEL_CHAIN`** is channels at the pin that feeds it, and the pin is its key. Each pixel is a channel, and the chain
is as long as the highest channel that a terminal is wired to. A pixel below that with no terminal stays dark.

**`defaults`** of a processor · object of settings (3.23) · Optional · Default: the layout's, one by one<br>
The settings that hold for everything on the processor.

</td></tr>
<tr valign="top"><td>

```js
  "devices": [ ],
  "elements": [ ]
 },
```

</td><td>

**`elements`** · list of elements (3.22), unordered · Optional · Default: none<br>
The elements that stand alone. The elements of the processor make up the appliances that it implements.

**`devices`** · list of devices (3.22), unordered · Optional · Default: none<br>
The elements that come together as devices.

</td></tr>
<tr valign="top"><td>

```js
 "SouthCTC": {
  "board": "cpNode-Xiao",
  "runs": [{"office": "SouthCTC"}],
  "transports": { }
 }
}
```

</td><td>

**`transports`** · object: ID to transport (3.21) · Optional · Default: `LOCAL` alone<br>
Its connections.

</td></tr>
</table>

A processor runs any number of offices and field units, and each of those runs on one processor. One that two
processors run is a finding. One that no processor runs is a finding too: it is not built, and a run hosts it.

The key of a C/MRI node is open.

### 3.21 A transport

What carries messages to and from a processor, and the encodings on it
([`Object:TRANSPORT`](DataModelObjects.md#23-objecttransport)). A transport is found by its processor and its ID.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"transports": {
 "MQTT": {
  "kind": "MQTT",
```

</td><td>

**`kind`** · `LOCAL`, `MQTT`, `TIMECODE` or `CMRI` · Required<br>
The mechanism.

</td></tr>
<tr valign="top"><td>

```js
  "broker": "192.168.1.21:1883",
```

</td><td>

**`broker`** · text · Expected on `MQTT`<br>
The address of the broker, as host and port.

</td></tr>
<tr valign="top"><td>

```js
  "encodings": {
   "AAR": {"topic":
    "/layout/SPCoast/codeline"}
  }
 }
}
```

</td><td>

**`encodings`** · object: name to encoding · Expected<br>
What a message on this transport contains. The name is one of the encodings of the transport's kind
([`Object:TRANSPORT`](DataModelObjects.md#23-objecttransport)): `AAR`, `BITS`, `Smart Appliance` or `JMRI` on `MQTT`,
`USS506` or `BITS` on `TIMECODE`, `CMRI` on `CMRI`, `DIRECT` on `LOCAL`.

**`topic`** of an encoding · text · Expected on `MQTT`<br>
The root of its topics.

</td></tr>
<tr valign="top"><td>

Other fields, with example values:

```js
"port": "/dev/ttyUSB0",
"baud": 19200,
"nodes": {"17": "SMINI"}
```

</td><td>

**`port`** · text · Expected on `CMRI`<br>
The serial port.

**`baud`** · whole number · Expected on `CMRI`<br>
Its speed.

**`nodes`** · object: address to type · Expected on `CMRI`<br>
The nodes on the line.

</td></tr>
</table>

**Every processor has the transport `LOCAL`, with the encoding `DIRECT`.** A processor with no `transports` has that one,
and a file that states it writes `"LOCAL": {"kind": "LOCAL", "encodings": {"DIRECT": {}}}`.

An encoding of another kind of transport is a finding, and so are two code line encodings beside `DIRECT` on the
processor of one office.

<a id="322-an-appliance"></a>
<a id="322-a-device"></a>

### 3.22 An element and a device

An element is one working part with its terminals, and it serves one railroad object. A device is elements that come
together: the electrical footprint of one thing on the layout. [Parts](Parts.md) defines each element and each device,
and [`Object:PROCESSOR`](DataModelObjects.md#21-objectprocessor) states the rules that the placed ones obey. The sensors
and actuators behind the terminals are products, and a `note` names them. The records are Corporal's, each device and
each element that stands alone on one line in the file.

**An element takes from its device what it does not state itself.** The type of a device gives its elements and their
terminals. The device states `serves`, `wiring` and settings for all of them, and an element listed under it states
what differs. A writer uses the shortest form that says it.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
{"type": "SENSOR",
```

</td><td>

**`type`** of an element · name of an element ([Parts](Parts.md#3-an-element)) · Required<br>
What the element is. The element gives its terminals, what each needs of its channel, the sense of each, and its
settings.

</td></tr>
<tr valign="top"><td>

```js
 "serves":
  {"at": "Corporal",
   "track circuit": "832T"},
```

</td><td>

**`serves`** of an element · reference to a switch, a derail, a track circuit, a mast, or a control or a lamp of an office (4.1) · Required on an element that stands alone · Default: its device's<br>
The one object that the element serves. `at` and the kind are always written. A track circuit has the ID that 3.13 gives it,
and the reference resolves against the track circuits and the detectors of the derived blocks (6.4).

</td></tr>
<tr valign="top"><td>

```js
 "wiring": {"OCC": "0x22/1"},
```

</td><td>

**`wiring`** · object: terminal to channel, or to `{"bit": channel, "sense": sense}` · Optional · Default: none<br>
Where each terminal is wired. A terminal has the name that the appliance of the served object gives it. A channel of a
chip is written `chip/channel`: the address of a chip of the same processor, and a channel number of that chip's type. A
pin of the processor's own board is written bare, as the board prints it: `"D3"`. The terminal is an input or an output
of one form, by its element, and the channel is set up as that. The order of the terminals on the channels
is the designer's.

</td></tr>
<tr valign="top"><td>

```js
 "holdoff.dropout_ms": 1500}
```

</td><td>

**Fields with a dot** · Optional · Default: its device's, then the processor's (3.23)<br>
The settings of the element: attributes of class `NV config` of the clusters of its appliance, under their catalog names
([Cluster Reference](clusters/README.Clusters.md)). The value that holds becomes a stored attribute of the appliance
when the layout is loaded ([`Object:PROCESSOR`](DataModelObjects.md#21-objectprocessor)).

</td></tr>
<tr valign="top"><td>

```js
{"type": "SWITCH_OS",
 "serves": [
  {"at": "Corporal", "switch": "829"},
  {"at": "Corporal",
   "track circuit": "829T1"}],
 "wiring": {
  "M": "0x21/12",
  "N": "0x21/13",
  "OCC": "0x21/15",
  "R": "0x21/14"}}
```

</td><td>

**`type`** of a device · name of a device ([Parts](Parts.md#4-a-device)) · Optional · Default: none<br>
What the device is. The device gives its elements, and a terminal has one name in the whole device. A device with no type lists its `elements` in full.

**`serves`** of a device · a reference, or a list of references to objects of different kinds · Optional · Default: none<br>
What its elements serve. Where it states several objects, the device says which element takes which kind: the `MOTOR` and
the `POINT_CONTACTS` of a `SWITCH_OS` take the switch, and the `SENSOR` the track circuit.

**`wiring`** of a device · as that of an element<br>
The terminals of all its elements.

</td></tr>
<tr valign="top"><td>

```js
{"type": "MAST",
 "serves":
  {"at": "Corporal", "mast": "830EAB"},
 "elements": [
  {"type": "HEAD_3MUX2A",
   "head": "A",
   "wiring": {
    "S0": "0x20/4",
    "S1": "0x20/5"}},
  {"type": "HEAD_3MUX2A",
   "head": "B",
   "wiring": {
    "S0": "0x20/6",
    "S1": "0x20/7"}}]}
```

</td><td>

**`elements`** of a device · list of elements, unordered · Optional · Default: those of its type<br>
The elements that state something of their own, each with what differs from its device: a `serves` of its own, a
setting, a `wiring`. An element of a typed device is the one of the device that has its `type`, and among several of one
type the one whose terminals its `wiring` names.

A `MAST` is a device whose elements are its heads. Its head elements are chosen where it is placed, so the heads are
stated.

**`head`** · ID · Required on a head<br>
The head that the element is: one of the `heads` of the mast that it serves (3.15).

**`type`** of a head · a head element: `HEAD_3MUX2A`, `HEAD_RYG`, `HEAD_RGB`, `HEAD_PIXEL` or `HEAD_ARM`<br>
How the head is driven, inside the mast appliance ([`Object:SIGNAL`](DataModelObjects.md#11-objectsignal)). The heads
of one mast can differ in element.

</td></tr>
<tr valign="top"><td>

```js
{"type": "SWITCH_LEVER",
 "serves":
  {"at": "Corporal",
   "switch control": "829"},
 "wiring": {
  "NWK": "0x1B/0",
  "NWS": "0x1B/7",
  "RWK": "0x1B/1",
  "RWS": "0x1B/6"}}
```

</td><td>

**`serves`**, of a control or a lamp · the control or the lamp, with `at` and `in` (4.1)<br>
A lever is a device: its contacts and its lamps serve one control. `in` says where the control is used, `"office"` or
`"field"`. It is left out on a processor that runs only offices, where it is `"office"`, and on one that runs only
field units, where it is `"field"`. An office with no such records is worked on a screen.

</td></tr>
<tr valign="top"><td>

```js
{"type": "CONTACT",
 "serves": {"code": "Corporal"},
 "wiring": {"CONTACT": "0x1B/12"}}
```

</td><td>

The CODE button of a station is a contact that stands alone, and it is named by its station.

</td></tr>
<tr valign="top"><td>

Other fields, with example values:

```js
{"elements": [
  {"type": "MOTOR",
   "serves":
    {"at": "Christopher", "switch": "815"},
   "wiring": {"M": "0x23/0"}},
  {"type": "MOTOR",
   "serves":
    {"at": "Christopher", "switch": "815A"},
   "wiring": {"M": "0x23/0"}}]}
```

</td><td>

A device with no type states each of its elements, here two `MOTOR` elements, each with the switch that it serves. The motors of
the switches of one gang can share a channel.

</td></tr>
<tr valign="top"><td>

```js
"R": {"bit": "0x21/14",
 "sense": "HIGH"},
"CHAIN": "D2/2",
"note": "Tortoise on a Turtle board, J4"
```

</td><td>

**`sense`** of a terminal · `LOW` or `HIGH` · Optional · Default: the chip's (3.23)<br>
The level at which this bit is asserted (3.23). A terminal that states one is written as an object, and any other as the
channel alone.

A `HEAD_PIXEL` is wired to one pixel of a chain.

**`note`** of an element or a device · text · Optional · Default: none<br>
The designer's words on the products, the connector, the cable and how the thing is built. Nothing reads it.

</td></tr>
</table>

**An appliance is made of every element that serves its object** (6.4). A turnout of a `MOTOR` and `POINT_CONTACTS`
has two feedback bits, and a turnout of a `SERVO` alone has none. A terminal that two elements give to one object is a
finding. Elements on two processors that serve one object are a finding that names the object and both processors. An
object that no element serves is not built.

**The block joins a switch and its track circuit.** A device whose `MOTOR` serves a switch and whose `SENSOR` serves a
track circuit holds an OS section that the block record states (3.13). Where that record has no section with the
switch, the device is a finding.

**Each channel is wired once.** A channel that two terminals name is a finding, except the `MOTOR` elements of the switches of
one gang, which take the same demand. So is a terminal that the element or the device lacks, a channel that the
chip lacks, and a head that the mast lacks.

**A motor is wired.** A `MOTOR` that states no channel is a finding: nothing drives it.

**A channel serves its terminal.** A terminal on a channel that cannot be what the terminal needs is a finding: an input
on a `PCA9685`, a servo on a chip that is set up for lamps.

**One field unit reads every section of a block.** A block whose track circuits are served by elements of two field
units is a finding ([`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit)).

The spelling of a channel of a C/MRI node is open.

### 3.23 `defaults`

A `defaults` object holds settings of level 4 for everything below the record that states it
([`Object:PROCESSOR`](DataModelObjects.md#21-objectprocessor)). The layout and a processor can each have one. A chip has one that holds `sense` alone.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"defaults":
 {"holdoff.dropout_ms": 2000}
```

</td><td>

**Fields with a dot** · Optional · Default: the next level's<br>
A setting of an element, as in 3.22. It holds for each element whose appliance has the attribute.

</td></tr>
<tr valign="top"><td>

Other fields, with example values:

```js
"sense": "HIGH"
```

</td><td>

**`sense`** · `LOW` or `HIGH` · Optional · Default: the next level's<br>
The level at which a bit is asserted. It applies to a digital input, to a digital output, and to a PWM output that
drives a lamp: `LOW` for a lamp wired common anode, `HIGH` for common cathode.

</td></tr>
</table>

**The nearest statement holds.** For a setting of an element, the first of these that states it:

| Level | Stated in |
| :--- | :--- |
| 1. The record | The setting on the element, and then on its device |
| 2. The processor | `defaults` of the processor |
| 3. The layout | `defaults` of the layout |
| 4. The catalog | The default that the element states ([Parts](Parts.md#3-an-element)), and then that of the setting's cluster ([Cluster Reference](clusters/README.Clusters.md)) |

For the sense of a bit:

| Level | Stated in |
| :--- | :--- |
| 1. The terminal | `sense` of the terminal |
| 2. The chip | `defaults` of the chip of the channel |
| 3. The processor | `defaults` of the processor |
| 4. The layout | `defaults` of the layout |
| 5. The catalog | The element states the sense of each of its terminals ([Parts](Parts.md#3-an-element)): `M` of a `MOTOR` is `HIGH`. Any other bit is `LOW`. |

A servo output, an analog input and a pixel have no sense. A terminal of either that states `sense` is a finding, and a default
passes it by.

### 3.24 `railroad`

What a prototype railroad chose, and from when. `railroads` holds each under its ID, the ID that `railroad` of the
layout or of a subdivision states (3.1).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"railroads": {
 "Southern Pacific": [
  {"from": 1990,
   "rulebook": "SP-1990",
   "mast family": "COLOR_LIGHT"}
 ]
}
```

</td><td>

A railroad is a list of entries, ordered by `from`. Each is what the railroad chose from that year on.

**`from`** · whole number, a year · Required<br>
The year from which the entry holds.

**`rulebook`** · ID of a rulebook (3.25) · Expected<br>
The rulebook that the railroad ran under.

**`mast family`** · name · Expected<br>
The family of mast that the railroad put up ([`Object:SIGNAL`](DataModelObjects.md#11-objectsignal)): `COLOR_LIGHT`.

</td></tr>
<tr valign="top"><td>

Other fields, with example values:

```js
{"from": 1996,
 "rulebook": "GCOR",
 "mast family": "COLOR_LIGHT"}
```

</td><td>

A later entry. The Union Pacific bought the Southern Pacific in 1996, and the railroad ran under GCOR from then.

</td></tr>
</table>

**The era selects.** The year is the first one that the `era` of the layout or of the subdivision states (3.1). The entry
that holds is the last one whose `from` is that year or earlier, and it gives the rulebook: a Southern Pacific layout of
1992 runs under `SP-1990`, and one of 1998 under `GCOR`.

**A railroad keeps its old masts.** The families that a layout can have are those of every entry up to the one that
holds. A layout of 1912 and one of 2012 on the same railroad see different lists.

An era earlier than the first entry of the railroad is a finding, and so is a `railroad` that has no record.

### 3.25 `rulebook`

A rulebook and its table from indication to aspect ([`Object:SIGNAL`](DataModelObjects.md#11-objectsignal)). `rulebooks`
holds each under its ID.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"rulebooks": {
 "SP-1990": {
  "from": 1990,
```

</td><td>

**`from`** · whole number, a year · Required<br>
The year in which the rulebook took effect. A layout of an earlier era that names it is a finding.

</td></tr>
<tr valign="top"><td>

```js
  "masts": {
   "COLOR_LIGHT": {
    "1 head": {
     "STOP": ["RED"],
     "APPROACH": ["YELLOW"],
     "ADVANCE_APPROACH":
      ["flashing YELLOW"],
     "CLEAR": ["GREEN"]},
    "2 heads": {
     "STOP": ["RED", "RED"],
     "APPROACH": ["YELLOW", "RED"],
     "CLEAR": ["GREEN", "RED"],
     "DIVERGING_CLEAR":
      ["RED", "GREEN"]}
   }
  }
 }
}
```

</td><td>

**`masts`** · object: family, then form, then indication, to an aspect · Optional · Default: none<br>
The table. Under each family of mast is each of its forms (3.15), and under each form is each indication that a mast of
that form can show, with its aspect.

**An aspect** · list of text, ordered from top to bottom<br>
What each head of the mast shows, in the words of its family: a colour here, the position of an arm on a semaphore.

</td></tr>
</table>

**The table says what a form can show.** A mast of a form shows the indications that the form has an entry for: one head
of `SP-1990` has no `DIVERGING_CLEAR`. A form satisfies a mast when its entries hold every indication that the routes
from the mast require. The indications of a rulebook are those of its table.

**A rulebook can be its year alone.** One that no mast of the layout uses needs no table. A mast whose rulebook has no
entry for its family and its form is a finding that names the mast.

**The aspects are for the mast.** The mast appliance turns an indication into the aspect, and a view draws it. The safety
logic reads the indications alone.

The two sections are in the layout file for now, and any reader of the stated part can use them: a generator of
appliances, a simulation, Studio. No program does yet. The SPCoast that was imported from KiCad and the mast appliance
were both made with what these sections state as a given, and the appliance has its table in `schema/rulebooks`. Where the railroads and the rulebooks that Studio draws on are kept is open
([#62](https://github.com/plocher/Codeline/issues/62)).

### 3.26 `train order`

A train order signal ([`Object:TRAIN_ORDER_SIGNAL`](DataModelObjects.md#24-objecttrain_order_signal)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"train order": {
 "Gilroy": {"faces": ["E", "W"]}
}
```

</td><td>

**`faces`** · list of direction letters, unordered · Required<br>
The faces of the board, each named by the letter of the direction that it speaks to, from the direction words of the
layout (3.1).

</td></tr>
</table>

The board stands at the station of its place. One record stands for the whole signal: each face, and for each face its
lever with its lamps (3.19).

### 3.27 `ladder`

A ladder: the fan of switches that leads from one track to several, which a selector lines
([`Object:SELECTOR`](DataModelObjects.md#17-objectselector)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"ladder": {
 "Departure": {"start":
   {"irj": "J4", "end": "left"}},
 "Arrival": {"start":
   {"block": "839AT"}}
}
```

</td><td>

**`start`** · spot (4.2) · Required<br>
Where the ladder begins. From there the track leads to the points of the ladder's first switch. Any spot in rear of
those points says the same: a side of a joint, the block, the common end of that switch. A spot from which the track
leads to the points of two dispatcher's switches, or of none, is a finding. A spot at the switch survives a later cut
of the block.

</td></tr>
</table>

A ladder states where it starts and nothing else. Its switches, its positions and their numbers follow from the track
(6.4), and its selector at the office follows by rule (3.18).

### 3.28 `edge`

Where the rail goes on and the file does not hold what it reaches. An edge stands at the end of a piece of track, as a
bumper does. When the track beyond is drawn, the edge is replaced by the end that the rail reaches.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"E1": {"track":
  {"irj": "J1", "end": "left"},
```

</td><td>

**`track`** · connection · Expected<br>
The end that the rail from the edge reaches.

</td></tr>
<tr valign="top"><td>

```js
 "milepost": 51.6,
 "leads to": "Lick"}
```

</td><td>

**`milepost`** · milepost · Optional · Default: none<br>
Its milepost.

**`leads to`** · text · Optional · Default: none<br>
Where the track goes on.

</td></tr>
</table>

## 4. References and Connections

Records name each other: a joint names the switch beside it, a mast its signal, a block the spots that it covers.
Together the references make the railroad's graph.

### 4.1 The forms of a reference

A field expects one kind of thing, at the same place. A reference to that is a bare ID, and any other reference states
what differs:

| The thing is | Written | Example |
| :--- | :--- | :--- |
| Of the expected kind, at the same place | A string: its ID | `"830"` |
| Of another kind, at the same place | An object with one key, the kind | `{"irj": "J3"}` |
| A switch or a derail, at one of its ends | With `end`: `"common"`, `"normal"` or `"reverse"` | `{"switch": "829", "end": "common"}` |
| An insulated joint, at one of its sides | With `end`: `"left"` or `"right"` | `{"irj": "J3", "end": "right"}` |
| A crossing, at one of its ends | With `track`, 1 or 2, and `end`, `"left"` or `"right"` | `{"crossing": "X1", "track": 2, "end": "left"}` |
| At another place | Any of the object forms, with `at` | `{"at": "Sargent", "irj": "J1", "end": "left"}` |
| A track circuit | The kind `track circuit`, and its derived ID (3.13) | `{"at": "Corporal", "track circuit": "829T1"}` |
| An office or a field unit | An object with one key, the kind | `{"field unit": "Corporal"}` |
| A control or a lamp | The control or the lamp as below, with `in`: `"office"` or `"field"` | `{"at": "Corporal", "switch control": "829", "in": "office"}` |

At another place the kind is always written, even where it is the expected one. A string
is always at the same place. A reader accepts `{"mast": "830WAB"}` where `"830WAB"` would do,
and the writer writes the string.

The string is the whole ID, and it matches exactly.

| Field | Expected kind, written as a string |
| :--- | :--- |
| A connection: `common`, `normal`, `reverse`, `left`, `right`, `track` of a bumper or an edge | None. The kind is always written, and `end` with it. |
| A spot: `on`, `start`, an entry of `sections` | None. The kind is always written. |
| `masts` | `mast` |
| `signal` | `signal` |
| `follows` | `switch` |
| `beyond` | None. `line` is always written. |
| `house` of a maintainer call | `house` |
| `office` of a subdivision, `is` of an assignment in `office` | `office` |
| `interlockings` | A place. The string is its ID. |
| `runs` | None. The kind is always written. |
| `serves` | None. `at` and the kind are always written. `in` is left out where the processor gives it (3.22). |
| `main track` of a line | None. `at` and the kind are always written. |

A control or a lamp is identified by what it controls or shows. That is one thing, whether it is used in the office or in
the field, and `in` says which of the two is meant. `at` is the place of that thing. For a lamp it is the place whose
field unit gives the fact:

| Kind | Its ID is that of | Object |
| :--- | :--- | :--- |
| `switch control` | The switch | [`Object:SWITCH_CONTROL`](DataModelObjects.md#4-objectswitch_control) |
| `signal control` | The signal | [`Object:SIGNAL_CONTROL`](DataModelObjects.md#5-objectsignal_control) |
| `lock control` | The switch | [`Object:LOCK_CONTROL`](DataModelObjects.md#6-objectlock_control) |
| `maintainer call` | The maintainer call | [`Object:MAINTAINER_CALL`](DataModelObjects.md#7-objectmaintainer_call) |
| `train order control` | The train order signal, with `face` | [`Object:TRAIN_ORDER_SIGNAL`](DataModelObjects.md#24-objecttrain_order_signal) |
| `selector` | The ladder | [`Object:SELECTOR`](DataModelObjects.md#17-objectselector) |
| `track lamp` | The track circuit of the OS section. Or the stretch of `between`, with `line` in place of `at` | [`Object:OFFICE`](DataModelObjects.md#13-objectoffice) |
| `traffic lamp` | The stretch of `between`, with `line` in place of `at`, and `direction`: the side that the traffic runs toward | [`Object:OFFICE`](DataModelObjects.md#13-objectoffice) |
| `code` | The station, with no `at` | [`Object:CODE`](DataModelObjects.md#8-objectcode) |
| `lamp` | Itself: a lamp that the place states (3.6) | [`Cluster:LAMP`](clusters/README.Clusters.md#clusterlamp) |
| `lever` | Itself: a lever that the place states (3.6) | [`Cluster:LEVER`](clusters/README.Clusters.md#clusterlever) |

A reference inside a `field` or an `office` section of a place (3.6) takes its `in` from the section.

To resolve a reference `r` that is found at the place `here`:

```
if r is a string:   place = here,                     kind = the field's expected kind,  ID = r
if r is an object:  place = r.at, or here if absent,  kind = the key that names a kind,  ID = its value
```

In the reference to a crossing the key that names a kind is `crossing`, and `track` is a
number.

### 4.2 What may join what

A **connection** is a reference to the end that the rail from an end reaches. Trains move along connections.

| At | It may be |
| :--- | :--- |
| An end of a switch, a derail or a crossing | A side of an insulated joint, an end of another switch, derail or crossing, a bumper or an edge. |
| A side of an insulated joint | The same, or a side of another insulated joint. |
| `track` of a bumper or an edge | A side of an insulated joint, or an end of a switch, a derail or a crossing. |

Anything else is an error of form: a bumper at a bumper, a switch or a joint without its `end`, the `normal` end of a
derail.

**Two ends that meet name each other**, and the two are a piece of track. An end that names an end which names another
is a finding. The file does not state how much rail lies between two ends: a joint that stands at the end of a switch
and a joint a mile away are written alike, and the `length` of a segment says the rest (3.7).

A **spot** is a reference to something that stands on the track. It says where a statement about the track holds: the
`on` of an entry of `track`, a section of a block, the `start` of a ladder, the `main track` of a line.

| Written | The spot is |
| :--- | :--- |
| An end, as a connection writes it: `{"irj": "J3", "end": "right"}` | The piece of track from that end. |
| A switch, a derail or a crossing with no `end`: `{"switch": "829"}` | That thing, and the section that it lies in. |
| A block: `{"block": "832T"}` | Everything that the block covers. |

A spot has no position along its piece of track, and two spots on one piece say the same. A thing whose order among
its neighbors matters stands in the track, with ends of its own, and has a milepost (4.4).

### 4.3 Records that must agree

Each thing with ends states everything that it meets, so every connection is in both records: a switch and the joint
at its end, two joints with a piece of track between them, a bumper and the end that its rail reaches.

Switch 829 and joint `J3` show the pair, as in the drawing of section 1:

```json
"switch": {"829": {"common": {"irj": "J3", "end": "left"}}},
"irj":    {"J3":  {"left": {"switch": "829", "end": "common"}}}
```

In memory this is one connection. The two records disagree when one names the other and is
not named back, and when they name different ends. Either is a finding, and the two
ends are treated as open until the designer corrects it.

### 4.4 Locations

A **location** is a point on a line. It says where a band begins or ends, where an annotation is and
where a place or a house is. A location is named by what marks the spot. Use the first of these that applies:

| Written with | It is at | Used where |
| :--- | :--- | :--- |
| `station` | A station of the line | The usual case. The milepost stays with the station. |
| `at` and a kind: `switch`, `derail`, `crossing`, `irj` or `mast` | That thing | Something changes just there, as CTC does at the joint where its sign stands. `at` is always written. |
| `milepost` | That milepost on the line | The spot has only a number. |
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

The milepost of a thing is the one that its record states, and a mast has that of its joint. A location of a thing with
no milepost is a finding: its order along the line is unknown.

A `milepost` location names one point of the line. Beside an equation a number can fall on both sides of it or on neither,
and either is a finding. A station or a thing then names the spot.

## 5. Reading a File

Every program loads the stated part in the same way, and the part of it that does so is called the loader here. An
editor then derives (pass 4). A reader takes the derived part from the file (6.4).

### 5.1 The passes

A loader works in five passes. Each one needs what the pass before it made.

| Pass | It does | Problems it reports |
| :--- | :--- | :--- |
| 1. Parse | Reads the text as JSON, and keeps the line number of each value. | Errors of form |
| 2. Check the form | Reads the version (6.3). Checks each record against its table, and fills in the defaults. | Errors of form, warnings |
| 3. Resolve | Follows each reference to its record, and joins the two records of each connection into one. | Findings |
| 4. Derive | Works out what follows from the records (6.4), and resolves each reference to a track circuit against the IDs that it gave. | Findings |
| 5. Report | Gives the model, with every problem that was met. | |

**A loader does not stop at the first problem.** It finishes the pass and reports everything that
it met. Text that is not JSON ends pass 1 at the mistake. After an error of form, the loader stops at the end of pass 2 and
makes no model. After a finding, it goes on.

**Every problem says where it is**: the line in the file, and the path (`places`,
`Corporal`, `irj`, `J4`, `left`).

A loader detects a key that is written twice. Many JSON libraries keep the last one silently, so test the library for this.

### 5.2 Errors of form

An error of form is text that cannot be read: its syntax, or the grammar of its records and references, is broken (owner, 2026-12-21). The file is invalid, and the loader refuses it. A file that reads, and that states something of the railroad twice or in conflict, has a finding (5.3). A program that would
write the file, such as an editor that derives its derived part, writes nothing and reports each error with its path.

| Error | Example |
| :--- | :--- |
| The text is not JSON, or the whole is not an object. | A missing comma. |
| A key is written twice in one object. | Two records `J3` in one `irj`. |
| `version` is missing, or is not a version. | |
| A required field is missing. | A band with no `to`. |
| A value has the wrong type. | `"milepost": "83.0"` |
| A word is not in its closed list. | `"direction": "west"` |
| `beyond` of a switch names an end that a switch does not have, has a value that is neither a line nor `"other track"`, or names a line that the file does not have. | `"beyond": {"left": "other track"}` |
| A reference or a location has a form that the tables do not allow. | `{"switch": "829"}` as a connection, with no `end`. |
| A kind or a field is not known to the version that the file states. | `"swich"`, `"switch.authorisation"` |

**An unknown field is an error** in a file of a version that the loader knows. In a file of a newer version it is
kept (6.3).

### 5.3 Findings

A finding tells the designer what to do next. The text is clear, and the design that it states is incomplete or
contradicts itself. The file is valid, the model is made, and the simulation runs with what there is.

These findings are about the records. [Data Model](DataModel.md#43-what-changes-the-data-model-and-what-reads-it) 4.3 lists
those about the railroad.

| Finding | Example |
| :--- | :--- |
| An expected field is missing. | A joint with nothing on its left. |
| A reference names a thing that does not exist, of any kind. | A mast whose signal has no record. |
| The two records of a connection disagree. | 4.3 |
| Two ends do not name each other. | Joint `J6` names `J1` of Sargent, and `J1` names another. |
| A block states no spot, or a spot that is nothing of the file. | A block left over when its track was removed. |
| A mast is listed by no joint, or by two. | |
| Two records of one section state different `track circuits`. | 3.13 |
| Two assignments of one kind share a station, or one names a station that its line does not have. | 3.4 |
| Two bands of one list share a stretch on one main track. | 3.4 |
| Main track has no method of operation: no band of its line covers it, and the subdivision states none. | [Data Model](DataModel.md#43-what-changes-the-data-model-and-what-reads-it) 4.3 |
| Main track reaches a piece that is beyond an `"other track"` end. | A siding with the tag on the switch at one end only ([Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3). |
| A `CREW` switch has two or more of its ends on main track under CTC. | [Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3 |
| Main track reaches a switch, and `beyond` tags all three of its ends. | [Data Model](DataModel.md#43-what-changes-the-data-model-and-what-reads-it) 4.3 |
| `beyond` names the line that already reaches the switch. | [Data Model](DataModel.md#43-what-changes-the-data-model-and-what-reads-it) 4.3 |
| The `main track` of a line is all beyond tagged ends, so the line has no main track. | [Data Model](DataModel.md#43-what-changes-the-data-model-and-what-reads-it) 4.3 |
| A station of a line has a lesser milepost than the one before it, on the same side of every equation. | 3.3 |
| A band's `from` lies past its `to`, or its `tracks` list an ID that no entry of `track` on the line states as its `main`. | 3.4 |
| An entry of `track` states a station that the line of its place does not list, or a `platform` without a `station`. | 3.7 |
| A layout has several offices, and a station with an interlocking is assigned to none. | 3.4 |
| An interlocking is held by no field unit, or by two. | 3.19 |
| A train order signal stands at a station whose method of operation is other than `TT&TO`. | The board at Gilroy, under CTC. |
| A face of a train order signal is a letter that is no direction word of the layout, or is stated twice. | 3.26 |
| The start of a ladder is nothing of the file, or the track from it meets the points of no dispatcher's switch, or of two. | 3.27 |
| A switch is on two ladders. | [`Object:SELECTOR`](DataModelObjects.md#17-objectselector) |
| A switch on a ladder states no hand. | Its legs are taken normal first. |
| An office or a field unit runs on no processor, or on two. | 3.20 |
| The era is earlier than the first entry of the railroad, or than the rulebook. | A Southern Pacific layout of 1902. |
| A `mast family` is one that the railroad has not had by the era, or the railroad has had several and none is stated. | 3.1 |
| The rulebook of a mast has no entry for the mast's family and form. | A Southern Pacific layout of 1998, under a `GCOR` that has no table. |
| An encoding is on another kind of transport than its own. | `AAR` on `TIMECODE` |
| Elements on two processors serve one object, other than a lamp of a stretch that two offices show. | Switch 829 on two processors. |
| An element serves a control or a lamp with no `in`, on a processor that runs an office and a field unit. | Lock control 827 on a processor that runs both. |
| Two elements give one terminal to one object. | `OCC` of `829T1` from the device of switch 829 and from a sensor that stands alone. |
| The `MOTOR` of a device serves a switch and its `SENSOR` a track circuit that the block does not join. | Switch 829 and `827T1`. |
| The chips of a board differ from those of its type. | A `cpNode-IOX` with two chips. |
| An element serves a track circuit that the derivation does not give. | `832T` in a file edited by hand, after its block was cut. |
| The sections of one block are wired to two field units. | 3.22 |
| A channel is wired twice, other than by the motors of one gang, or a wiring names a terminal, a chip or a channel that does not exist. | 3.22 |
| A `MOTOR` states no channel. | 3.22 |
| A terminal is on a channel that cannot serve it. | An input on a `PCA9685`. |
| A pin of a chip's symbol states no number. | 3.20 |
| A servo output, an analog input or a pixel states `sense`. | 3.23 |

A finding is identified by its rule and its path, and its words are free. A disagreement between two records is one
finding.

### 5.4 Warnings

A warning is about the file: a newer version, or a word for a method that the loader does not know. The loader goes on.

## 6. Writing a File

A saved file states what the designer decided. Two saves of the same design are the same text.

**A file records a consistent model.** One edit can change several records: cutting block `832T` changes the ID of its track
circuit to `01832T` and `02832T`, and the element that serves `832T` takes one of the new IDs. The model in memory passes
through the steps between, and a program saves when the edit is complete.

### 6.1 The order of the file

The same model always gives the same text, byte for byte. Each record has a line of its own.

| What | Rule |
| :--- | :--- |
| Characters | UTF-8, with a newline after each line and after the last. A character outside ASCII is written as itself. |
| Indentation | One space for each level. |
| Spacing in a line | One space after each colon and each comma, and none inside brackets. |
| Parts | `version`, `layout`, `railroads`, `rulebooks`, `places`, `offices`, `field units`, `processors`, `derived`. |
| Kinds, places and IDs | Sorted by character code. |
| The fields of the layout, a subdivision, a line and a processor | In the order below, each on a line of its own. |
| The fields of a record | In the order below. A place writes its `location`, its `control point`, its `operator`, its `field` and its `office` before its kinds. The keys of a reference: `line`, then `at`, then the kind, then `track` of a crossing, then `end`, then `direction`, then `in`. |
| A record, a station, an equation, a band, an annotation, a route, a finding, an office, a field unit, a transport, a board, a device, an element that stands alone | On one line each, whatever its length. |
| The elements of a processor and of a device, and the devices | An element by `serves`, a device by the first of its `serves` or of its first element's: those of the plant first, then those of the office, then those of the field. Within each, the place, then the kind, then the ID, each by character code, then `head`. A CODE button has its station for its place. Elements of one object by `type`, then by their first terminal. The boards by their first chip. |
| An unordered list of IDs or references | The strings first, by character code. Then the objects, by their text. |
| An unordered list of bands, DTC blocks or annotations | By where each begins along the line: first the end with the lower mileposts, then the stations in their order, with a milepost after the last station that has a lesser or equal one, then a thing of the track that states no milepost, then the other end. Equal ones by their milepost, and then by their text. |
| An ordered list | As the model has it. |
| A whole number | With no decimal point: `40`. |
| A milepost | With the decimals that the designer stated, and one at the least: `83.0`, `46.34`. |
| A frog number | With as few decimals as it needs: `8`, `8.5`. |

The order of the fields:

| Of | Order |
| :--- | :--- |
| The layout | `name`, `railroad`, `region`, `era`, `rulebook`, `mast family`, `car length`, `directions`, `preferences`, `defaults`, `subdivision` |
| `preferences` | `mast names`, `switch names`, `signal names`, `main track numbers`, `trains keep to`, `new track`, `speed limits` |
| A subdivision | `railroad`, `region`, `era`, `rulebook`, `mast family`, `car length`, `directions`, `preferences`, `method`, `office`, `dispatcher`, `line` |
| A line | `mileposts rise to`, `stations`, `main track`, `track class`, `equations`, `mains`, `method`, `passenger speed`, `freight speed`, `office`, `dispatcher`, `annotations` |
| An equation | `after`, `left`, `right` |
| A station | `name`, `milepost`, `passenger` |
| A band of `mains` | `from`, `to`, `is` |
| A band of `method` | `from`, `to`, `is`, `DTC blocks` |
| A band of `passenger speed` or `freight speed` | `from`, `to`, `limit`, `tracks` |
| An assignment | `from`, `to`, `is` |
| A DTC block | `name`, `from`, `to` |
| An annotation | `kind`, `name`, `at`, `from`, `to` |
| An entry of `track` | `on`, `track class`, `name`, `length`, `station`, `platform`, `main`, `direction` |
| `switch` | `common`, `normal`, `reverse`, `follows`, `beyond`, `milepost`, `track circuits`, `switch.authorization`, `switch.operation`, `switch.retries`, `switch.hand`, `switch.frog`, `switch.speed.normal`, `switch.speed.reverse`, `switch.freight.normal`, `switch.freight.reverse`, `switch.ceiling.normal`, `switch.ceiling.reverse` |
| `derail` | `common`, `reverse`, `follows`, `milepost`, `track circuits`, `switch.authorization`, `switch.operation`, `switch.retries`, `switch.hand`, `switch.frog`, `switch.speed.normal`, `switch.speed.reverse`, `switch.freight.normal`, `switch.freight.reverse`, `switch.ceiling.normal`, `switch.ceiling.reverse` |
| `crossing` | `tracks`, `milepost` |
| `irj` | `left`, `right`, `milepost`, `masts`, `method`, `track circuits` |
| `bumper` | `track`, `milepost` |
| `edge` | `track`, `milepost`, `leads to` |
| `mast` | `kind`, `signal`, `direction`, `heads`, `mast family`, `form`, `grade plate` |
| An entry of a railroad | `from`, `rulebook`, `mast family` |
| A rulebook | `from`, `masts`. The families and the forms by character code, and the indications of a form as the rulebook lists them. |
| A processor | `board`, `runs`, `boards`, `chips`, `defaults`, `transports`, `devices`, `elements` |
| A board | `type`, `chips` |
| A chip | `type`, `defaults` |
| A head | `wiring`, then its settings |
| `defaults` | `sense`, then the settings by character code |
| A terminal | `bit`, `sense` |
| A transport | `kind`, `broker`, `port`, `baud`, `nodes`, `encodings` |
| A device | `type`, `serves`, `wiring`, `elements`, then its settings by character code, `note` |
| An element | `type`, `head`, `serves`, `wiring`, then its settings by character code, `note`. The terminals by character code. |
| A block of the derived part | `sections`, `detectors`. A section: `track circuit`, `covers` |
| An automatic signal of the derived part | `protects`, `approach`, `next` |
| A stretch of `between` | `ends`, `blocks` |
| A route of the derived part | `sections`, `approach` |
| A reference of `serves` | `at`, the kind, `in` |
| A `field` or an `office` section of a place | `lever`, `lamp` |
| A binding | `processor`, `transport`, `encoding` |

### 6.2 What is written and what is left out

The stated part holds each value that the designer stated, even where it equals the default. The model remembers which
values were stated. Defaults, derived values, operating state and a thing's own ID are left out.

### 6.3 Versions

The version says what a program can read in full and what it can overwrite. It is two whole numbers with a point between them, and each is compared as a number: `0.10` is newer than
`0.9`.

| The file's version is | The program |
| :--- | :--- |
| The same as its own | Reads and writes it. |
| Older | Reads it, with the same behavior as before, and writes it in its own version. |
| Newer | Reads it, keeps the kinds and fields that it does not know, simulates and works with it, and does not save over that file. It says only which version it knows, and that the file is newer. |

The form grows under three rules, from the first file outside this repository:

- A field is only added, and its default gives the behavior of a file without it.
- A meaning never changes.
- A field that is renamed keeps its old name as an alias.

Until then, the form is changed in place, together with every file.

### 6.4 The derived part

The derived part holds what was worked out from the stated part. It refers to things by ID, and their records are in
`places`. An editor derives it anew each time that it saves. A reader loads both parts.

**It holds what takes following the track to work out.** A reader gets everything else by going through the stated part
with the rules of this document. It holds:

| Derived | The rule is in |
| :--- | :--- |
| Which track is main track, the ID of each main track and its current of traffic | [Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3 |
| The segments, with their names and lengths, and how many cars each holds | [Data Model](DataModel.md#34-level-2-the-track-work) 3.4 |
| The class of each piece of track | [Data Model](DataModel.md#speed) 3.4 |
| The sections, the IDs of the track circuits, and whether a joint cuts a block or ends it | 3.13, and [`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit) |
| The automatic blocks | [`Object:AUTOMATIC_BLOCK`](DataModelObjects.md#16-objectautomatic_block) |
| The members of each gang | [`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking) |
| The limits of each interlocking | [`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking) |
| The routes of each mast | [`Object:ROUTE`](DataModelObjects.md#12-objectroute) |
| The positions of each ladder | [`Object:SELECTOR`](DataModelObjects.md#17-objectselector) |
| The binding of each field unit's end of a code line | [`Object:TRANSPORT`](DataModelObjects.md#23-objecttransport) |
| The findings | 5.3 |

**A reader checks it before use.** It compares the fingerprint in `of` with that of the stated part, as below. Where
they differ, the reader refuses the file and says that it has to be derived again.

**Each record is under the thing that the designer placed**: a block, a mast, a line. A track circuit or a detector
appears in the block that it is part of.

**The form so far** covers the routes, the automatic signals, the blocks, the ladders, the signaled track between
interlockings, the findings and the bindings:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"derived": {
 "of": "sha256:55d2e27954de11a4",
```

</td><td>

**`of`** · string<br>
The fingerprint of the stated part that it was made from.

</td></tr>
<tr valign="top"><td>

```js
 "lines": {
  "Coast": {
   "between": {
    "832T": {
     "ends": [
      {"at": "Corporal",
       "mast": "830WAB"},
      {"at": "Sargent",
       "mast": "836EA"}],
     "blocks": [
      {"at": "Corporal",
       "block": "832T"},
      {"at": "Corporal",
       "block": "834T"},
      {"at": "Sargent",
       "block": "836T"}]}
   }
  }
 },
```

</td><td>

**`lines`** · object: line to its `between`

**`between`** · object: ID to a stretch of signaled main track between two home signals<br>
The ID is that of its first block, in the order of the line. A stretch of two or more blocks is an automatic block.

**`ends`** · two references to masts<br>
The home signal at each end, which has an absolute mast.

**`blocks`** · list of references, ordered along the line<br>
Its blocks, each at the place whose field unit reads it. The track lamp of the stretch is lit while any of them
is occupied, and its two traffic lamps hold on the same term
([`Object:AUTOMATIC_BLOCK`](DataModelObjects.md#16-objectautomatic_block)).

</td></tr>
<tr valign="top"><td>

```js
 "places": {
  "Corporal": {
   "route": {
```

</td><td>

**`places`** · object: place to its `route`, its `automatic`, its `block`, its `ladder` and its `findings`

**`route`** · object: controlled mast to the list of its routes<br>
The routes of that place, each under the mast where it begins ([`Object:ROUTE`](DataModelObjects.md#12-objectroute)).
A route goes the way that its mast faces, and ends at the next joint that has a mast. A way that passes a `LOCKED`
switch from its common end to its reverse end is left out: it needs the lock in place and the switch reversed, and a
locked switch is locked only at normal ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)).

</td></tr>
<tr valign="top"><td>

```js
    "830WAB": [{
     "sections": [
      {"signal": "830",
       "switches": {"829": "NORMAL"},
       "blocks": ["829T1"]},
      {"signal": "828",
       "switches": {"827": "NORMAL"},
       "blocks": ["827T1"]}
     ],
```

</td><td>

**`sections`** · list, ordered<br>
For each signal on the way: `signal`, `switches` (each with the position that the route needs) and `blocks`. A gang is written as its leader.

</td></tr>
<tr valign="top"><td>

```js
     "approach": "832T"}]
   },
```

</td><td>

**`approach`** · ID<br>
The block in rear of its mast.

</td></tr>
<tr valign="top"><td>

```js
   "automatic": {
    "831WA": {
     "protects": ["832T"],
     "approach": "834T",
     "next": {"mast": "830WAB"}},
    "832EA": {
     "protects": ["834T"],
     "approach": "832T",
     "next": {"at": "Sargent",
      "mast": "834EA"}}
   },
```

</td><td>

**`automatic`** · object: permissive or absolute mast to what its automatic signal reads<br>
For each mast that no person works ([`Object:AUTOMATIC_BLOCK`](DataModelObjects.md#16-objectautomatic_block)). It is
to such a mast what `route` is to a controlled one.

**`protects`** · list of references to blocks, ordered<br>
The blocks ahead of the mast, up to the next signal.

**`approach`** · reference to a block<br>
The block in rear of the mast.

**`next`** · reference to a mast<br>
The next signal ahead, in the mast's direction. The mast takes H and D from it. From mast to mast, `next` ends at the
home signal of an interlocking.

</td></tr>
<tr valign="top"><td>

```js
   "block": {
    "827T1": {"sections": [
     {"track circuit": "827T1",
      "covers": [
       {"derail": "827D"},
       {"switch": "827"}]}]},
    "832T": {"sections": [
     {"track circuit": "832T",
      "covers": []}],
     "detectors": ["833T"]},
    "834T": {"sections": [
     {"track circuit": "834T",
      "covers": []}],
     "detectors": ["833T"]}
   },
```

</td><td>

**`block`** · object: block to what it is made up of<br>
Each block of that place. Block `832T` is made up of one section of plain track and the detector `833T`.

**`sections`** · list, in the order of the block's `sections` (3.13)<br>
For each section, its `track circuit`, under the ID that 3.13 gives it, and what it `covers`. A block that is cut
has several: `01832T`, `02832T`.

**`covers`** · list of references, unordered<br>
Each switch, derail and crossing in the section, from the spot that the block names out to the
nearest insulated joints or ends of track. A section of plain track covers none. The section that covers a switch is the switch's OS section, and a
switch that none covers has none. Derail `827D` lies in `827T1`, since no joint stands between it and switch 827.

**`detectors`** · list of IDs, unordered · Left out where there is none<br>
The track circuits at the joints on the edges of the block (3.11). A detector is listed in the block on each side of
its joint, and it covers no track.

The block is occupied while any track circuit of its sections or any of its detectors is. A reference to a track
circuit, as the `serves` of an element (3.22), resolves against the track circuits and the detectors of these blocks.

</td></tr>
<tr valign="top"><td>

```js
   "ladder": {
    "Departure": {"positions": {
     "1": {"block": "1ET",
      "switches": {"3": "NORMAL"}},
     "2": {"block": "2ET",
      "switches": {"3": "REVERSE",
       "5": "REVERSE"}}
    }}
   },
```

</td><td>

**`ladder`** · object: ladder to its `positions` · Left out where the place has none<br>
Each ladder of that place (3.27). The sample is of Watsonville.

**`positions`** · object: number to a position<br>
The positions of the ladder's selector, numbered from 1 by the rules of
[`Object:SELECTOR`](DataModelObjects.md#17-objectselector). A selector that stands at the number asks for that position.

**`block`** · ID of a block · Left out where the track is dark<br>
The block of the track that the position leads to.

**`switches`** · object: switch to `NORMAL` or `REVERSE`<br>
Every switch on the way from the start to that track, with the position that it needs.

</td></tr>
<tr valign="top"><td>

```js
   "findings": [
    "irj J1: nothing on its left",
    "irj J2: nothing on its left"
   ]
  }
 },
```

</td><td>

**`findings`** of a place · list of text<br>
What the derivation reported for that place.

**`findings`** beside `places` · list of text<br>
What it reported for the lines, the offices, the field units and the processors. Left out where there is nothing.

</td></tr>
<tr valign="top"><td>

```js
 "field units": {
  "Corporal": {"code lines": {
   "SouthCTC": {
    "processor": "SouthCTC",
    "transport": "MQTT",
    "encoding": "AAR"}}}
 },
```

</td><td>

**`field units`** · object: field unit to its `code lines`

**`code lines`** · object: office to binding<br>
For each office that works an interlocking of the field unit, the binding of the field unit's end of that office's code
line.

A **binding** is an encoding on a transport: `processor`, the `transport` of that processor, and the `encoding` on it.
Here the processor of Corporal connects to the broker that `SouthCTC` states.

</td></tr>
</table>

**The appliances are worked out by a reader.** The plant has one for each switch, derail, track circuit and mast. The
office and the field have the controls and the lamps of 3.18, 3.19 and 3.6. The id of each follows from its place,
where it is used and its reference ([MQTT Binding](bindings/MQTT.md) 1). The processor that builds one is the
processor with an element that serves it (3.22), and one that no element serves is found under its id
([`Object:TRANSPORT`](DataModelObjects.md#23-objecttransport)). The elements, their terminals, the sense of each bit
and the value of each setting are in the stated part alone. A reader finds the value that holds by the rule of 3.22
and the levels of 3.23.

**The expander prints them.** It is a tool that reads a layout file and writes every appliance in full, one to a line:
its place, where it is used, its reference, its id, its appliance and the processor that builds it. A reader that wants
the list takes it from the expander, `tools/expand_layout.py`.

The example holds Corporal and the part of Sargent that ends the track between them: one of Corporal's routes, from
`830WAB` to main track 1, the four automatic signals, the blocks, the stretch `832T` between the two home signals, and
the binding of Corporal's end of the code line. The expander gives thirty-two appliances for it. Nineteen are built on
the two processors, and thirteen are found under their ids: what Sargent has, the automatic masts, `833T` and `834T`,
and the three lamps of the stretch.

**The fingerprint** tells whether the derived part still belongs to the stated part:

1. Take the file's object without `derived`, with each unordered list sorted as 6.1 says.
2. Write it as JSON with the keys of every object sorted by character code, no spaces and
   no newlines, numbers as 6.1 writes them, and characters outside ASCII as themselves, in
   UTF-8.
3. Take the SHA-256 of those bytes.
4. Write `sha256:` and the first 16 hexadecimal digits, in lower case.
