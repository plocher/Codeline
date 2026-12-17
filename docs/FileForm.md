[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ [Data Model](DataModel.md) · [Objects](DataModelObjects.md) · **▸ Layout File** · [Glossary](Glossary.md)
---

# The Layout File

One JSON file holds the design of a layout. This document defines that file: its parts, the fields of each record, how
one record refers to another, and how a program reads and writes it. It is for a developer who writes such a program, or
a JSON schema.

It does not explain the railroad. What a switch is, how main track is found and what a route needs are in the documents
that the sections below link to:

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

The Layout Data Model is a functional schematic of the railroad, and not a track plan to scale that fits the space. It
captures the appliances and their relationships, their names and the behavior that is wanted from them. These are the
same whether the empire is simulated on a computer or built in plywood, plaster and paint.

Each fact is recorded in one place, and used everywhere else by reference. This is the place where the single track
begins at Corporal, and below it the records of the same six things. An arrow goes from the record that states a fact to
the thing that it names:

![Switch 829 and joint J3 name each other, and every other fact is stated on one side](datamodel/relations.svg)

| Relationship | Stated by |
| :--- | :--- |
| What a switch, a derail, a crossing, a bumper or a joint connects to | That thing, at each of its ends. A track does not say what it meets. |
| A switch, derail or crossing that meets a joint, or another of the three | Both of them (4.3). |
| Which masts stand at a joint | The joint. |
| Which signal works a mast | The mast. |
| Which track a block covers | The block. |
| Which switch leads a gang | Each follower. |

The file covers levels 1 and 2 of the [Data Model](DataModel.md#32-the-graph-has-four-levels) (3.2): the line and the
track work, up to the appliances. The office, the code line, the field units and the wiring will be added to it, and have
no form yet ([Roadmap](Roadmap.md) 6, item 16).

**Not built yet.** No program reads or writes this form. The programs of this repository read
`tools/spcoast.layout.json`, which has another form (`schema/layout-model/v0.0.1.json`).

## 2. The File

### 2.1 The four parts

The file is one JSON object. It has what the designer decided, and beside it what follows from that:

| Part | What it holds | If it is absent |
| :--- | :--- | :--- |
| `version` | The edition of this form that the file follows: `"0.1"` (6.3). It is not the version of the design. | An error of form. |
| `layout` | Which railroad this is, and its lines (3.1 to 3.5). | The design has no lines yet. |
| `places` | The track, the blocks and the signals, one place at a time (3.6 to 3.16). | The design has no track yet. |
| `derived` | What was worked out from the other parts, and nothing that they already say (6.4). | Nothing has been derived yet. An editor can open the file, and a reader has no routes to work with. |

The first three are the **stated part**, and they are the model. A designer, or an importer on the designer's
behalf, put every value there. Two sorts of program use the file:

| | An editor | A reader |
| :--- | :--- | :--- |
| For example | Studio, an importer | A view, the simulation, a generator, the safety logic |
| Loads | The stated part | Both parts |
| Then | Changes the model | Uses what it loaded, and changes nothing |
| Saves | The stated part, and a derived part that is worked out anew | Nothing |

![The layout file: an editor loads and saves the model, and a reader loads the model and what was derived](datamodel/file.svg)

### 2.2 Place, kind, name

A thing is found by where it is, what it is and which one: at Corporal, the switch, 829. The file is arranged by the same
three, and they are the thing's whole identity:

```json
"places": {"Corporal": {"switch": {"829": { }}}}
```

What they lead to is the thing's **record**. In `layout` there is no place, and a line is found by its kind and its
name.

### 2.3 An example: CP Corporal

This is the whole of [the example file](examples/corporal.design.json), in its order. The file has each record on one
line (6.1), and here they are broken to fit beside the text. [`Object:ROUTE`](DataModelObjects.md#12-objectroute) and the
[Walkthrough](Walkthrough.md) say how the place works.

![CP Corporal, with the names that the file uses](datamodel/corporal-file.svg)

The thick track is detected, and the hollow track is dark. The thin track at the left is not in the file yet.

<table>
<tr><th>In the file</th><th>What it says</th></tr>
<tr><td>

```json
{
 "version": "0.1",
```

</td><td>

The version of this form (6.3).

</td></tr>
<tr><td>

```json
 "layout": {
  "name": "SPCoast",
  "railroad": "Southern Pacific",
  "region": "Coast Line",
  "era": "1992",
  "rulebook": "GCOR",
  "directions":
   {"left": "West", "right": "East"},
```

</td><td>

**Which railroad this is** (3.1). Left is West in its timetable.

</td></tr>
<tr><td>

```json
  "preferences": {"mast names":
   "${signal}${direction}${heads}"},
```

</td><td>

How Studio suggests a name for a new mast. The file holds the finished names.

</td></tr>
<tr><td>

```json
  "line": {
   "Coast": {
    "stations": [
     {"name": "Corporal",
      "milepost": 83.0},
     {"name": "Watsonville",
      "milepost": 99.1}
    ],
```

</td><td>

**The line** (3.2) and its stations, in order. With no more than this, the file is already a valid design. The mileposts are illustrative.

</td></tr>
<tr><td>

```json
    "main track":
     {"at": "Corporal", "track": "832T"},
```

</td><td>

One piece of its main track. The rest follows from the switches.

</td></tr>
<tr><td>

```json
    "mains": [
     {"from": {"station": "Corporal"},
      "to": {"station": "Watsonville"},
      "is": "MT"}
    ],
    "method": [
     {"from": {"station": "Corporal"},
      "to": {"station": "Watsonville"},
      "is": "CTC",
      "office": "Dispatcher"}
    ]
   }
  }
 },
```

</td><td>

**Two bands** (3.4), each from one station to the other: one main track, and CTC worked from the office `Dispatcher`. No `track class` is stated, so the main track is class 3.

</td></tr>
<tr><td>

```json
 "places": {
  "Corporal": {
```

</td><td>

**A place** (3.6). Everything below is at Corporal, by kind and then by name.

</td></tr>
<tr><td>

```json
   "block": {
    "827T1":
     {"sections": [{"switch": "827"}]},
    "829T1":
     {"sections": [{"switch": "829"}]},
    "832T": {}
   },
```

</td><td>

**Three blocks** (3.13). Each names one thing, and its section runs out from there to the insulated joints. `832T` is written with no fields, because it covers the track of its own name.

</td></tr>
<tr><td>

```json
   "bumper": {
    "B1": {"track": "Beet Loader"}
   },
```

</td><td>

The end of the beet loader's track (3.12).

</td></tr>
<tr><td>

```json
   "derail": {
    "827D":
     {"common": {"irj": "J4"},
      "reverse":
       {"switch": "827", "end": "reverse"},
      "follows": "827",
      "switch.operation": "POWER"}
   },
```

</td><td>

**A derail** (3.9) that moves with switch 827. The two meet end to end, so each names the other.

</td></tr>
<tr><td>

```json
   "irj": {
    "J1":
     {"right":
       {"switch": "827", "end": "common"},
      "masts": ["828EA"]},
    "J2":
     {"right":
       {"switch": "829", "end": "reverse"},
      "masts": ["830EAB"]},
```

</td><td>

**Insulated joints** (3.11), with what is on each side and the masts that stand there. The two main tracks toward Christopher are not drawn yet, so `J1` and `J2` have no `left`. Each gives a finding, and the file is valid.

</td></tr>
<tr><td>

```json
    "J3":
     {"left":
       {"switch": "829", "end": "common"},
      "right": "832T",
      "masts": ["830WAB"]},
```

</td><td>

`J3` is where the single track begins. A string alone names a track.

</td></tr>
<tr><td>

```json
    "J4":
     {"left":
       {"derail": "827D", "end": "common"},
      "right": "Beet Loader",
      "masts": ["828WA"]},
    "J5":
     {"left":
       {"switch": "827", "end": "normal"},
      "right":
       {"switch": "829", "end": "normal"}}
   },
```

</td><td>

`J5` lies between the two switches, so a train on one does not hold the other. No mast stands there.

</td></tr>
<tr><td>

```json
   "mast": {
    "828EA":
     {"kind": "CONTROLLED",
      "signal": "828",
      "direction": "right",
      "heads": ["A"]},
    "828WA":
     {"kind": "CONTROLLED",
      "signal": "828",
      "direction": "left",
      "heads": ["A"]},
    "830EAB":
     {"kind": "CONTROLLED",
      "signal": "830",
      "direction": "right",
      "heads": ["A", "B"]},
    "830WAB":
     {"kind": "CONTROLLED",
      "signal": "830",
      "direction": "left",
      "heads": ["A", "B"]}
   },
```

</td><td>

**Four masts** (3.15). A railroader reads signal 830, westward, heads A and B in the name `830WAB`. A program reads the same three facts in the fields.

</td></tr>
<tr><td>

```json
   "signal": {
    "828": {"signal.time": 2000},
    "830": {"signal.time": 2000}
   },
```

</td><td>

**Two signals** (3.14). Each mast says which one works it.

</td></tr>
<tr><td>

```json
   "switch": {
    "827":
     {"common": {"irj": "J1"},
      "normal": {"irj": "J5"},
      "reverse":
       {"derail": "827D", "end": "reverse"},
      "switch.authorization": "LOCKED",
      "switch.operation": "POWER",
      "switch.hand": "LH"},
```

</td><td>

**Switch 827** (3.8). A crew works it once the dispatcher releases the lock, and it has a motor.

</td></tr>
<tr><td>

```json
    "829":
     {"common": {"irj": "J3"},
      "normal": {"irj": "J5"},
      "reverse": {"irj": "J2"},
      "switch.authorization": "DISPATCHER",
      "switch.operation": "SPRING",
      "switch.hand": "LH"}
   },
```

</td><td>

**Switch 829**, where the two main tracks join. The dispatcher asks for it, and it springs back to normal.

</td></tr>
<tr><td>

```json
   "track": {
    "832T": {},
    "Beet Loader": {"track circuits": []}
   }
  }
 },
```

</td><td>

**Two pieces of track** (3.7). The joints and the bumper say what they connect to. The beet loader has no detector, so it is dark.

</td></tr>
<tr><td>

```json
 "derived": {
  "of": "sha256:ca251d74cd8f0f95",
  "places": {
   "Corporal": {
    "route": {
     "830W":
      {"mast": "830WAB",
       "direction": "left",
       "sections": [
        {"signal": "830",
         "switches": {"829": "NORMAL"},
         "blocks": ["829T1"]},
        {"signal": "828",
         "switches": {"827": "NORMAL"},
         "blocks": ["827T1"]}
       ],
       "approach": "832T"}
    },
```

</td><td>

**What was worked out** (6.4). This is the route from `830WAB` to main track 1. It was written by hand, because no program derives from this form yet, and the other routes are not shown.

</td></tr>
<tr><td>

```json
    "findings": [
     "irj J1: nothing on its left",
     "irj J2: nothing on its left",
     "track 832T: named by 1 ends, wants 2"
    ]
   }
  }
 }
}
```

</td><td>

What is not finished. These go when Christopher and the track toward Watsonville are drawn.

</td></tr>
</table>

## 3. The Fields

| Kind | What a record states | Section |
| :--- | :--- | :--- |
| `line` | The stations in order, and what holds between them | 3.2 to 3.5 |
| `track` | One piece of track | 3.7 |
| `switch` | What its three ends meet, and who may move the points | 3.8 |
| `derail` | What its two ends meet, and the switch that it follows | 3.9 |
| `crossing` | What the four ends of its two tracks meet | 3.10 |
| `irj` | An insulated joint: what is on each side, and the masts there | 3.11 |
| `bumper` | An end of track | 3.12 |
| `block` | What the dispatcher sees occupied or vacant | 3.13 |
| `signal` | The time of one signal | 3.14 |
| `mast` | Its kind, its signal, its direction and its heads | 3.15 |
| `maintainer call` | The house where a call lamp stands | 3.16 |
| `house` | Where a bungalow stands | 3.17 |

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
| side | `"left"` or `"right"`. Along a line, left is toward decreasing mileposts, unless the line says otherwise (3.2). At a joint or a crossing it is one of the two sides of that thing, below. | `"left"` |
| location | One point of a line (4.4). | `{"station": "Corporal"}` |
| reference to ... | Section 4.1. | `"832T"`, `{"irj": "J3"}` |
| connection | What an end of track meets (4.2). | `{"switch": "829", "end": "common"}` |

**Lists.** An **ordered** list is kept as it is. An **unordered** list is a set: a reader
ignores its order, and the writer sorts it (6.1).

**Fields with a dot** are attributes of the catalog, under their catalog names. Their meaning, type and default are the
catalog's ([Objects](DataModelObjects.md)), and the tables repeat them for convenience. Only attributes of class
`NV config` are in the file, so operating state, such as where the points lie, never is. A field without a dot belongs to
this form.

**Closed lists of words** are written as the tables show them: `left` and `right` in lower case, the catalog's words in
capitals.

**Left and right** at a joint or a crossing name the sides of that thing alone. Where its track belongs to a line, they are
the line's. No program compares the left of one joint with the left of another ([Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3).

**Names.** A name is a string with at least one character, and any character is allowed. Names are compared exactly, so
`J1` and `j1` are two names. A name is unique within its place and kind, and no program takes one apart
([Data Model](DataModel.md#42-an-object-owns-its-facts-and-its-logic) 4.2). A program that renames a thing changes its key
and every reference to it in one step.

### 3.1 `layout`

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
| `line` | object: name to line (3.2) | Optional | No lines yet | The lines of the layout. |

A fact says what the railroad is. A preference says how this designer likes things to be filled in. Studio and the
importers write what follows from a preference on the things themselves, so every other program reads the things and not
the preference:

| In `preferences` | Type | Default | What it guides |
| :--- | :--- | :--- | :--- |
| `mast names` | text | None | The name of a new mast. |
| `main track numbers` | `"top down"` or `"bottom up"` | `"top down"` | The names of the main tracks. |
| `trains keep to` | side | `"right"` | The direction of each track of `Double`. |
| `new track` | `"detected"` or `"dark"` | `"detected"` | Whether track that the designer places has track circuits (3.7). |

**A line can state any of these for itself**, except `name` and `line`. What it does not state is the layout's. Here the
second line has its own region and its own names for masts:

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

### 3.2 `line`

[Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3 says what a line is, and how its main track is found.

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `railroad`, `region`, `era`, `rulebook`, `car length`, `directions` | as in the layout (3.1) | Optional | The layout's | What differs on this line. |
| `preferences` | object, as in the layout (3.1) | Optional | The layout's, one by one | The preferences that differ on this line. |
| `mileposts rise to` | side | Optional | `"right"` | The side toward which the mileposts of this line increase. |
| `stations` | list of stations (3.3), ordered as the mileposts rise | Optional | No stations | The bare timetable of the line. |
| `main track` | reference to a track | Expected, once the line has track | | One piece of its main track. The rest follows from the switches ([Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3). A line is at no place, so the reference always states `at`. |
| `track class` | whole number, 1 to 9 | Optional | `3` | The class of its main track ([Data Model](DataModel.md#speed) 3.4). |
| `mains` | list of bands (3.4), unordered | Optional | Nothing stated | How many main tracks there are, how they are used, and where. |
| `method` | list of bands, unordered | Optional | Nothing stated | The method of operation, and where. |
| `annotations` | list of annotations (3.5), unordered | Optional | None | What a view draws along the line. |

A line has one unbroken count of mileposts. Where a railroad's count jumps to another figure, one line ends and another
begins, and the two meet at a station that each lists with its own milepost. Where the count runs the other way on the
next line, that line states `"mileposts rise to": "left"`, and left is the same way on both.

### 3.3 A station

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `name` | name | Required | | What the timetable calls it. |
| `milepost` | milepost | Optional | None | Where the station is on this line. |

**The order of the list is the order of the stations.** The first one is at the end where the mileposts are least, and a
milepost that does not rise along the list is a finding. A station on two lines is listed under each, with its milepost on
each.

### 3.4 A band

A band is what holds from one point of a line to another ([`Object:BAND`](DataModelObjects.md#18-objectband)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `from` | location | Required | | Where the band begins: the end with the lesser milepost. |
| `to` | location | Required | | Where it ends. |
| `is` | by the list, below | Expected | | The value. |
| `office` | name | Expected in `method`, except for `"Yard Limits"` | | The office that grants the authority. In `method` only. |
| `DTC blocks` | list of DTC blocks, below, unordered | Expected where the method is `"DTC"` | | The blocks that the dispatcher grants. In `method` only. |
| `main` | name | Optional | Every main track of the stretch | The one main track that the band is for, by its name. In `method` only. |

| In the list | `is` |
| :--- | :--- |
| `mains` | `"MT"`: one main track, used in both directions. `"2MT"`: two, each signaled in both directions. `"Double"`: two, each with automatic signals for its current of traffic only. `"Staging"`: none. |
| `method` | `"TT&TO"`, `"DTC"`, `"TWC"`, `"CTC"`, `"Current of Traffic"` or `"Yard Limits"` ([Background](Background.md) 5.2). |

`office`, `DTC blocks` or `main` in another list than `method` is an error of form. A reader keeps a method that it does not
know, and reports a warning. An office has no record yet, so a reader does not look for the thing that `office` names.

**A stretch of DTC is one band, and lists its blocks:**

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

A station is not a limit of a DTC block. A block mostly states where it begins and no more, so each limit is written once.

**The lines of a larger railroad.** These are the two lines that [Data Model](DataModel.md#33-level-1-the-main-line-schematic)
3.3 draws as a diagram and as a timetable. Nothing in them needs any track to exist:

<details>
<summary><b>The Coast Line and the Hollister Branch</b></summary>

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

</details>

### 3.5 An annotation

A thing along the line that a view draws and no logic reads ([`Object:ANNOTATION`](DataModelObjects.md#20-objectannotation)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `kind` | text | Expected | | An open word, such as `"tunnel"`. A view draws the kinds it knows, and a plain label for any other. |
| `name` | text | Expected | | What the view writes. |
| `at` | location | Expected, or `from` and `to` | | Its position, where it is one point. |
| `from`, `to` | location | Expected, or `at` | | Its position, where it has an extent. |

`at` together with `from` or `to` is an error of form, and so is one of `from` and `to` without the other.

```json
"annotations": [
 {"kind": "river", "name": "Pajaro River", "at": {"milepost": 86.4}}
]
```

### 3.6 A place

A place is a name that things belong to ([Data Model](DataModel.md#34-level-2-the-track-work) 3.4). It holds one object for each kind, and beside them these fields:

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `location` | location, with `line` | Optional | The station with the same name, where exactly one line has one | Where the place is. Its line gives the rulebook, the direction words and the preferences that hold there. |
| `operator` | `DISPATCHER` or `TOWER` | Optional | `DISPATCHER` where the method is CTC, `TOWER` elsewhere | Who works the interlocking of this place ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). |

```json
"Beet Loader": {
 "location": {"line": "Coast", "milepost": 83.2},
 "track": {"Loader 1": {}, "Loader 2": {}}
}
```

An interlocking has no record. A place with a controlled mast has one, with the name of the place.

### 3.7 `track`

One piece of track, from one switch, derail, crossing, bumper or insulated joint to the next ([Data Model](DataModel.md#34-level-2-the-track-work) 3.4). A siding that
insulated joints cut in three is three records.

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `milepost` | milepost | Optional | None | The milepost of its end with the lesser one. |
| `track circuits` | list of names, unordered | Optional | One, named by the block (3.13) | The detectors of its section. `[]` is dark track: it has none. |
| `track class` | whole number, 1 to 9 | Optional | On main track the line's (3.2), and on any other `1` | The class of this piece, where it differs. |
| `name` | text | Optional | None | What people call the segment that the piece is in. |
| `length` | whole number, scale feet | Optional | Not known | The length of the segment that the piece is in. |
| `main` | name | Optional | None | The name of the main track that the piece is part of. One piece states it for the whole stretch. |
| `direction` | `left` or `right` | Expected beside `main` on `Double` | No current of traffic | The current of traffic of the main track. |

**A track does not say what it connects to.** The thing at each of its ends names it (4.2).

**`name` and `length` are those of the whole segment**, and any one of its pieces states them. `main` and `direction` are
those of the main track, and one piece states them for the whole stretch:

```json
"814T": {"name": "Aromas Siding", "length": 1200},
"819T": {"main": "MT1", "direction": "left"}
```

### 3.8 `switch`

A railroad track switch ([`Object:SWITCH`](DataModelObjects.md#2-objectswitch)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `common` | connection | Expected | | What meets the end that both paths share. |
| `normal` | connection | Expected | | What meets the end that a train takes at `NORMAL`. |
| `reverse` | connection | Expected | | What meets the end that a train takes at `REVERSE`. |
| `follows` | reference to a switch | Optional | It moves on a demand of its own | The leader of its gang: the switch whose demand it shares. It is never another follower. |
| `milepost` | milepost | Optional | None | One for the whole switch. |
| `track circuits` | list of names, unordered | Optional | One, named by the block | The detectors of its section. |
| `switch.authorization` | `DISPATCHER`, `DUAL`, `LOCKED` or `CREW` | Optional | `CREW`, or the leader's where it follows a switch | Who may ask for the points to move. |
| `switch.operation` | `POWER`, `SPRING`, `AUTOMATIC`, `VARIABLE` or `MANUAL` | Optional | `MANUAL` | How the points move. Every word but `MANUAL` means that there is a motor. |
| `switch.retries` | whole number, 0 to 255 | Optional | 3 | How often a command is repeated to points that do not arrive. |
| `switch.hand` | `LH`, `RH`, `EQ`, `LHC` or `RHC` | Optional | None | The side to which the diverging track leaves, as seen from the points. |
| `switch.frog` | number | Optional | None | The frog number. |
| `switch.speed.normal`, `switch.speed.reverse` | whole number, mph | Optional | None | The speed limit of each path. |
| `switch.ceiling.normal`, `switch.ceiling.reverse` | `CLEAR`, `MEDIUM_CLEAR`, `APPROACH`, `RESTRICTING` or `STOP` | Optional | None | The most that a signal may show for a route over that path. |

`switch.name` and `switch.location` of the catalog are not fields. They are the name and the place in the path.

**A switch that follows another states its own machine**, in `switch.operation`, and never `switch.authorization`, which is
the leader's. The leader does not list its followers. Here is a crossover with one lever:

```json
"switch": {
 "3": {"common": "MT1 west", "normal": "MT1 east", "reverse": {"switch": "3A", "end": "reverse"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH"},
 "3A": {"common": "MT2 east", "normal": "MT2 west", "reverse": {"switch": "3", "end": "reverse"}, "follows": "3", "switch.operation": "POWER", "switch.hand": "RH"}
}
```

### 3.9 `derail`

A derail ([`Object:DERAIL`](DataModelObjects.md#3-objectderail)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `common` | connection | Expected | | What meets one end. |
| `reverse` | connection | Expected | | What meets the other. |
| `follows` | reference to a switch | Optional | It is independent | The leader of its gang (3.8). |
| Every field of a `switch` from `milepost` on | | | | As for a switch. |

There is no `normal` field, and one is an error of form. Nothing is ever joined there.

### 3.10 `crossing`

Two tracks that cross and do not connect ([`Object:CROSSING`](DataModelObjects.md#19-objectcrossing)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `tracks` | list of two `{"left": connection, "right": connection}`, ordered | Expected | | The two tracks through it. The first is track 1 and the second is track 2. |
| `milepost` | milepost | Optional | None | Its milepost. |

```json
"X1": {"tracks": [{"left": "MT1", "right": "MT2"}, {"left": "Branch 1", "right": "Branch 2"}]}
```

### 3.11 `irj`

An insulated joint ([Data Model](DataModel.md#34-level-2-the-track-work) 3.4).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `left` | connection | Expected | | What meets its left side (3.0). |
| `right` | connection | Expected | | What meets its right side. |
| `milepost` | milepost | Optional | None | Its milepost. |
| `masts` | list of references to masts, unordered | Optional | None stand there | The masts that stand at the joint. |
| `method` | object: `left`, `right` or both, each the word for a method of operation (3.4) | Optional | The method does not change here | The method on each side of the joint. A side that is left out has none: no authority is needed there. |
| `track circuits` | list of names, unordered | Optional | None | The track circuits at the joint itself. They count in the block on each side. |

A joint never connects to another joint: there is always a track between two. It does not say whether it cuts a block or
ends one, because that follows from the block records.

**Only a joint where the method of operation changes states `method`.** With one side, main track ends there. With both,
it goes on under the other method:

```json
"J20": {"left": {"switch": "3", "end": "normal"}, "right": "Staging 1", "method": {"left": "CTC"}},
"J21": {"left": "Branch 1", "right": "Branch 2", "method": {"left": "CTC", "right": "DTC"}}
```

### 3.12 `bumper`

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `track` | reference to a track | Expected | | The track that it ends. |
| `milepost` | milepost | Optional | None | Its milepost. |
| `leads to` | text | Optional | None: the track stops on the prototype too | Where the track goes on the prototype, if the layout ends first. |

```json
"B1": {"track": "Beet Loader"},
"B2": {"track": "771T", "leads to": "Lick"}
```

`leads to` is text for people. It names nothing in the file.

### 3.13 `block`

What the dispatcher sees occupied or vacant ([`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `sections` | list of `{"track": name}`, `{"switch": name}`, `{"derail": name}` or `{"crossing": name}`, ordered along the track | Optional | `[{"track": <the block's own name>}]` | One thing in each section. |

**One thing is enough to find a section.** The section runs out from it, in every direction, to the nearest insulated
joints or ends of track.

**Each section has one track circuit**, unless a record in it says otherwise. A block of one section gives it the block's
name. A block that is cut gives its track circuits two digits and its name, in the order of `sections`: `01832T` and
`02832T`.

**A `track circuits` list on a track, a switch or a derail speaks for the whole section**, and it is the complete set. One
record of the section states it, and two that state different lists are a finding. An OS section with two detectors states
both, `"track circuits": ["01829T", "02829T"]` on switch 829. A section with an empty list is dark, and no block claims it.

### 3.14 `signal`

The masts that are asked for together ([`Object:SIGNAL`](DataModelObjects.md#11-objectsignal)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `signal.time` | whole number, milliseconds | Expected | | The length of its time element. Studio suggests one. An absent time is never taken as zero. |

A signal does not list its masts, and each mast names its signal.

**Only a signal that a person works has a record.** `signal.kind` is not a field: the automatic signal of an `ABSOLUTE` or a
`PERMISSIVE` mast is made by the loader, one for each such mast and with its name.

### 3.15 `mast`

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `kind` | `CONTROLLED`, `ABSOLUTE` or `PERMISSIVE` | Expected | | [`Object:SIGNAL`](DataModelObjects.md#11-objectsignal) says what each is. |
| `signal` | reference to a signal | Expected where `CONTROLLED` | | The signal that works it. |
| `direction` | side | Expected | | The way that a train moves past it. The mast governs the track on that side of its joint. |
| `heads` | list of names, ordered from top to bottom | Expected | | Its heads. |
| `grade plate` | `true` or `false` | Optional, where `PERMISSIVE` | `false` | Whether it carries the "G" plate. |

The joint where the mast stands lists it (3.11). A mast that no joint lists is a finding, and so is one that two joints
list.

```json
"8301": {"kind": "PERMISSIVE", "direction": "left", "heads": ["A"], "grade plate": true}
```

### 3.16 `maintainer call`

A call lamp at a house ([`Object:MAINTAINER_CALL`](DataModelObjects.md#7-objectmaintainer_call)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `house` | reference to a house | Expected | | Where the lamp stands. |

One record stands for the whole call: the lamp at the house, and the lever and lamp on the panel of the office.

### 3.17 `house`

The bungalow at a control point ([`Object:HOUSE`](DataModelObjects.md#22-objecthouse)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `location` | location, with `line` (4.4) | Optional | The location of its place (3.6) | Where it stands. |

Christopher has two houses, with a call at each:

```json
"Christopher": {
 "house": {
  "North": {"location": {"line": "Coast", "milepost": 81.3}},
  "South": {"location": {"line": "Coast", "milepost": 81.6}}
 },
 "maintainer call": {
  "1": {"house": "North"},
  "2": {"house": "South"}
 }
}
```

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
| `house` of a maintainer call | `house` |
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

Switch 829 and joint `J3` show the pair, as in the drawing of section 1:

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
where a place or a house is. A location is named by what marks the spot, the most lasting thing first, so that a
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

## 5. Reading a File

Every program loads the stated part in the same way, and the part of it that does so is called the loader here. An
editor then derives (pass 4). A reader does not, and takes the derived part from the file instead (6.4).

### 5.1 The passes

A loader works in five passes. Each one needs what the pass before it made.

| Pass | It does | Problems it reports |
| :--- | :--- | :--- |
| 1. Parse | Reads the text as JSON, and keeps the line number of each value. | Errors of form |
| 2. Check the form | Reads the version (6.3). Checks each record against its table, and fills in the defaults. | Errors of form, warnings |
| 3. Resolve | Follows each reference to its record, and joins the two records of each connection into one. | Findings |
| 4. Derive | Works out what follows from the records (6.4). | Findings |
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

A finding tells the designer what to do next. The text is clear, and the design that it states is incomplete or
contradicts itself. The file is valid, the model is made, and the simulation runs with what there is.

These findings are about the records. [Data Model](DataModel.md#43-what-changes-the-data-model-and-what-reads-it) 4.3 lists
those about the railroad.

| Finding | Example |
| :--- | :--- |
| An expected field is missing. | A joint with nothing on its left. |
| A reference names a thing that does not exist, of any kind. | A mast whose signal has no record. |
| The two records of a connection disagree. | 4.3 |
| A track is named by other than two ends. | `832T` at Corporal, until the next place is drawn. |
| A mast is listed by no joint, or by two. | |
| Two records of one section state different `track circuits`. | 3.13 |

The words of a finding are not fixed. A test that compares two loaders compares the rule and the path of each finding. A
disagreement between two records is one finding and not two.

### 5.4 Warnings

A warning is about the file and not about the design: a newer version, a word for a method that the loader does not know.
The loader goes on.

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
| The fields of the layout and of a line | In the order of the tables in 3.1 and 3.2, each on a line of its own. |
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

The derived part holds what was worked out, and nothing that the stated part already says. It names a switch or a mast,
and the record of that thing is in `places`. An editor does not load it, and derives anew each time that it saves. A reader
loads both parts, so it works out none of this for itself:

| Derived | The rule is in |
| :--- | :--- |
| Which track is main track, the name of each main track and its current of traffic | [Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3 |
| The segments, with their names and lengths, and how many cars each holds | [Data Model](DataModel.md#34-level-2-the-track-work) 3.4 |
| The class of each piece of track | [Data Model](DataModel.md#speed) 3.4 |
| The sections, the names of the track circuits, and whether a joint cuts a block or ends it | 3.13, and [`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit) |
| The automatic blocks | [`Object:AUTOMATIC_BLOCK`](DataModelObjects.md#16-objectautomatic_block) |
| The members of each gang | [`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking) |
| The limits of each interlocking | [`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking) |
| The routes of each mast | [`Object:ROUTE`](DataModelObjects.md#12-objectroute) |
| The findings | 5.3 |

**A reader checks it before use.** It compares the fingerprint in `of` with that of the stated part, as below. Where
they differ, someone changed the file by other means. The reader refuses the file and says that it has to be
derived again.

**Not fixed yet.** Only the routes and the findings have a form so far, and how a route gets its name is open:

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

**The fingerprint** tells whether the derived part still belongs to the stated part:

1. Take the file's object without `derived`, with each unordered list sorted as 6.1 says.
2. Write it as JSON with the keys of every object sorted by character code, no spaces and
   no newlines, numbers as 6.1 writes them, and characters outside ASCII as themselves, in
   UTF-8.
3. Take the SHA-256 of those bytes.
4. Write `sha256:` and the first 16 hexadecimal digits, in lower case.
