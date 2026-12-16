[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ [Data Model](DataModel.md) · [Objects](DataModelObjects.md) · **▸ Layout File** · [Glossary](Glossary.md)
---

# The Layout File

This document defines the file that holds the design of a layout. It is for a developer
who writes a program that reads or writes the file, or a JSON schema that checks it.

The file writes down the objects of the [Data Model](DataModel.md). That document says
what a switch or a signal is and what it does. This one says how it is written.

<details>
<summary>Contents</summary>

- [1. Purpose and Shape](#1-purpose-and-shape)
- [2. Anatomy](#2-anatomy)
- [3. Reference by Kind](#3-reference-by-kind)
- [4. References and Connections](#4-references-and-connections)
- [5. Reading a File](#5-reading-a-file)
- [6. Writing a File](#6-writing-a-file)
- [7. CP Corporal, from Track to File](#7-cp-corporal-from-track-to-file)

</details>

## 1. Purpose and Shape

### 1.1 What the file is for

**The layout file is the source code of a layout.** The designer's statements are in it
and nowhere else. A track plan, a simulation, a wiring list and the firmware of a field
unit are all made from it, as a program is made from its source, and a change to any of
them starts as a change to the file.

The comparison holds for the programs too. A loader is the front end of a compiler: it
reads text, reports what is wrong with it and where, and builds a model in memory. The
simulation, the views and the generators work on that model and never on the text.

| Who | Reads | Writes | Needs from the form |
| :--- | :--- | :--- | :--- |
| A design tool | Yes | Yes | To save a design at any stage, however little of it exists. |
| An importer, from a drawing or from another program's layout | | Yes | To state what its source states, and leave the rest out. |
| A simulation, a view, a generator | Yes | | One model, with every reference resolved and every default filled in. |
| A person who compares two versions | Yes | | A difference that shows what changed and nothing more. |

The file states the **railroad**: the line with its stations, the track, the switches and
the signals. These are levels 1 and 2 of the [Data Model](DataModel.md) (3.2). The
offices, the code line, the field units and the wiring are levels 3 and 4, and the form
does not have them yet.

### 1.2 The shape

![The layout file, and what reads and writes it](datamodel/file.svg)

The file is one JSON object with four parts:

| Part | It holds |
| :--- | :--- |
| `codeline` | The version of the form. |
| `layout` | What runs through the whole layout: its lines. |
| `places` | What stands somewhere: the track, the switches, the signals, by place, then kind, then name. |
| `derived` | What was worked out from the other three when the file was saved. |

The first three are the **stated part**. A designer, or an importer on the designer's
behalf, put every value there. Here is a piece of CP Corporal, cut short:

```json
{
 "codeline": "0.1",
 "places": {
  "Corporal": {
   "irj": {
    "J3": {"left": {"switch": "829", "end": "common"}, "right": "832T", "masts": ["830WAB"]}
   },
   "mast": {
    "830WAB": {"signal": "830", "direction": "left", "heads": ["A", "B"]}
   }
  }
 }
}
```

It reads: at Corporal there is an insulated joint (`irj`) `J3`. On its left is the common
end of switch 829, and on its right is track `832T`. Signal mast `830WAB` stands at it.
That mast belongs to signal 830, governs movement to the left, and has two heads.

### 1.3 The ideas that the rest follows from

Six ideas decide nearly every rule in this document. Where a rule seems arbitrary, look
for its reason here.

**A fact is stated once.** Two copies of a fact can disagree, and then a program has to
guess. So a name is written once, as a key. A station has its milepost, and a speed limit
that ends at the station names the station and not the number. One fact is stated twice on
purpose: where a switch meets an insulated joint or another switch, each of the two
records names the other. Each record can then be read by itself, and a loader checks that
they agree.

**The thing that does not move states what is installed on it.** Rails stay where they
are, and signals are added, moved and taken away. So an insulated joint lists the masts
that stand at it, and the mast does not say where it stands. In the same way a switch
names the track at each of its ends, and the track names nothing. The track plan can be
read from the track records alone, and a mast can be moved without a change to its own
record.

**A name is a label.** Railroads name things in different ways, and `830WAB` means
something only to a person who knows the scheme. No program takes a name apart. What the
name suggests (the signal, the direction, the two heads) is stated in fields of its own,
and a reference is JSON structure and never a path to be split.

**What is absent has its default.** The file holds only what somebody stated, so a record
is as short as the thing is ordinary. Each kind has its defaults in one place, section 3.
No place, line or file sets a default for what is inside it, so a record means the same
wherever it stands.

**An unfinished design is a valid file.** A layout is designed over years, and it has to
be saved, opened and simulated on every day of them. A file can hold a timetable and
nothing else, or one switch that connects to nothing. A loader therefore keeps two kinds
of problem apart. An **error of form** means that the text cannot be read as a design. A
**finding** means that the design is incomplete or mistaken, and the file is still valid.

**What is derived is never read back.** Routes, and the findings themselves, follow from
the stated part. They are saved for the convenience of a reader that has no derivation of
its own, such as a person or a script. A loader ignores them and works them out again.

### 1.4 What this document assumes

The words of the railroad are defined in the [Data Model](DataModel.md) and the
[Glossary](Glossary.md). What each object does, and the meaning of each attribute such as
`switch.authorization`, is in [Objects](DataModelObjects.md).

**Not built yet.** No program reads or writes this form. The programs of this repository
read `tools/spcoast.layout.json`, which has another form
(`schema/layout-model/v0.0.1.json`).

A point that the form does not settle is marked **Open** where it occurs, with what a
program can rely on until it is settled.

## 2. Anatomy

### 2.1 The four parts

| Part | Type | If it is absent |
| :--- | :--- | :--- |
| `codeline` | string, the version of the form: `"0.1"` | An error of form: without it a reader cannot know how to read the rest. |
| `layout` | object | The design has no lines yet. |
| `places` | object | The design has no track yet. |
| `derived` | object | The file was never saved by a program that derives. Nothing is lost. |

`layout` has one kind, `line`. Whatever else belongs to no place would stand beside it.

**Open: the layout's own facts.** The Data Model gives a subdivision its railroad, era,
rulebook and direction words, and what holds on its track where nothing else is stated.
The layout has a pattern by which it makes names, and a default for the time element of
its signals. The file has no field for any of them. Until it has, a program asks the
person, or uses a setting of its own and says so.

### 2.2 Place, kind, name

Everything in `places` is nested three deep, and at the third level is a **record**: an
object with the fields of its kind.

```json
"places": {
 "Corporal": {
  "switch": {
   "829": {"common": {"irj": "J3"}, "normal": {"irj": "J5"}, "reverse": {"irj": "J2"}}
  }
 }
}
```

| Level | Key | What it says |
| :--- | :--- | :--- |
| 1 | A place: `Corporal` | Everything inside belongs to this place. |
| 2 | A kind: `switch` | What sort of thing it is. The kinds are the closed list of section 3. |
| 3 | A name: `829` | Which one it is. |

The three keys together identify the thing, and the record does not repeat them. Two
kinds at one place can use the same name: Corporal has a track `832T` and a block `832T`.

`layout` is nested in the same way without the place: `layout`, `line`, `Coast`.

A **name** is a string with at least one character. Any character is allowed. Names are
compared exactly, so `J1` and `j1` are two names. No program reads anything out of one.
A pattern such as `${signal}${direction}${heads}` is a design tool's help for suggesting
a name. The file holds the finished name and never the pattern, and a suggestion never
replaces a name that the designer gave.

A program that renames a thing changes its key and every reference to it in one step.

**Open: unique names.** In the file a name has to be unique only within its place and
kind. The [Data Model](DataModel.md) (4.2) asks that a name be unique on the whole
layout. Until this is settled, a reader accepts the same name at two places, and refers
to a thing by place, kind and name.

### 2.3 What a place is

A **place** is a name that things belong to. It has no fields. A place is not an
interlocking: one place can hold two, as Luchessa does, or none. A track between two
places belongs to one of them, as the designer chooses.

**Open: place, station and location.** A line lists the station `Corporal`, and `places`
has the place `Corporal`. Nothing in the file says that they are the same, and the Data
Model has a third word, location. Until this is settled, a program takes a station and a
place with the same name as one.

**Open: the interlocking.** No kind stands for an interlocking. Its limits are derived
(5.5). It also has a name, and a statement of whether a dispatcher or a tower operator
works it ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)), and the
file has no field for either. Luchessa needs two of each.

**Open: the limits on track signaled one way.** The limits are found by following the track
from each absolute mast to the next one (5.5). Where a track is signaled for one direction
only, no mast faces the other way, and the search runs on to the next interlocking.

### 2.4 How a field is named

A field with a dot in its name is an attribute of the catalog, under its catalog name:
`switch.authorization`, `signal.time`. Its meaning, type and default are the catalog's
([Objects](DataModelObjects.md)), and the tables below repeat them for convenience. Only
attributes of class `NV config` are in the file. Operating state, such as where the
points lie, never is.

A field without a dot belongs to this form. It is a relationship (`common`, `masts`,
`signal`) or a plain fact of the record (`direction`, `milepost`).

The words of a closed list are written as the tables show them: `left` and `right` in
lower case, the catalog's words in capitals.

## 3. Reference by Kind

### 3.0 How to read the tables

| Column | What it says |
| :--- | :--- |
| Field | The key, exactly as written. Case and spaces count. |
| Type | The JSON type, or one of the types below. |
| Need | **Required**: its absence is an error of form. **Expected**: its absence is a finding, because the design is not finished. **Optional**: its absence means the default. |
| Default | What an absent optional field means. "None" means that the fact is not stated, and a program does not invent one. |

A list says whether its order matters. An **ordered** list is kept as it is. An
**unordered** list is a set: a reader ignores its order, and the writer sorts it (6.1).

| Type | What it is | Example |
| :--- | :--- | :--- |
| name | A string that names a thing (2.2). | `"830"` |
| text | A string that people read and no program does. | `"Westbound Main"` |
| milepost | A number, in miles and tenths, along one line. A second decimal is an error of form. | `83.0` |
| side | `"left"`, toward decreasing mileposts, or `"right"`, toward increasing mileposts. | `"left"` |
| lane | A whole number, negative, zero or positive. A whole number has no decimal point: `2.0` is an error of form. | `-1` |
| limit | One point of a line (4.4). | `{"station": "Corporal"}` |
| reference to ... | Section 4.1. | `"832T"`, `{"irj": "J3"}` |
| connection | What an end of track meets (4.2). | `{"switch": "829", "end": "common"}` |

| Kind | What it states | Section |
| :--- | :--- | :--- |
| `line` | A line, its stations, its bands and its annotations. | 3.1 to 3.4 |
| `track` | One piece of track. | 3.5 |
| `switch` | A switch. | 3.6 |
| `derail` | A derail. | 3.7 |
| `crossing` | Two tracks that cross at grade. | 3.8 |
| `irj` | An insulated joint. | 3.9 |
| `bumper` | An end of track. | 3.10 |
| `block` | What the dispatcher sees occupied or vacant. | 3.11 |
| `signal` | What one signal lever works. | 3.12 |
| `mast` | A signal mast. | 3.13 |

`line` is in `layout`. The others are in a place.

### 3.1 `line`

A line of railroad: the spine on which its stations have their order and their mileposts.

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `station` | object: name to station (3.2) | Optional | No stations | The bare timetable of the line. |
| `mains` | list of bands (3.3), unordered | Optional | No main track stated | Which lanes are main track, and where. |
| `method` | list of bands, unordered | Optional | Nothing stated | The method of operation, and where. |
| `speed` | list of bands, unordered | Optional | Nothing stated | The speed limit, and where. |
| `annotations` | list of annotations (3.4), unordered | Optional | None | What a view draws along the line. |

```json
"line": {
 "Coast": {
  "station": {
   "Corporal": {"milepost": 83.0},
   "Watsonville": {"milepost": 99.1}
  },
  "mains": [
   {"from": {"station": "Corporal"}, "to": {"station": "Watsonville"}, "is": "MT", "lanes": [{"lane": 0, "name": "MT"}]}
  ]
 }
}
```

### 3.2 A station of a line

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `milepost` | milepost | Optional | None | Where the station is on this line. |

A station on two lines is listed under each, with its milepost on each.

A line's stations are in order of milepost. The order of the keys in the file means
nothing, and the writer sorts them by name as it sorts every key.

**Open: stations without mileposts.** A design may state no distances, and the order of
such stations cannot then be read from the file. Until this is settled, a station with no
milepost has no known position on its line, and the loader reports a finding.

### 3.3 A band

A value that holds from one point of a line to another, as a track chart draws it. It is
[`Object:BAND`](DataModelObjects.md#19-objectband).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `from` | limit | Required | | Where the band begins: the limit with the lesser milepost. |
| `to` | limit | Required | | Where it ends. |
| `is` | by the list, below | Expected | | The value. |
| `lanes` | list of `{"lane": lane, "name": text}`, unordered | Expected in `mains` | | The lanes that are main track there, and the railroad's name for each. In `mains` only. A lane with no name is a finding. |
| `office` | name | Expected in `method` | | The office that grants the authority. In `method` only. |

| In the list | `is` |
| :--- | :--- |
| `mains` | `"MT"`: one main track, used in both directions. `"2MT"`: two, each signaled in both directions. `"Double"`: two, each dedicated to one direction. `"Staging"`: none, so `lanes` is left out, and stating it is a finding. |
| `method` | The word for a method of operation: `"CTC"`. |
| `speed` | A whole number of miles per hour: `40`. |

`lanes` in another list than `mains`, or `office` in another than `method`, is an error of
form. So is an entry of `lanes` with no `lane`.

Both limits are required because a band with one limit has no extent, and nothing
sensible can be assumed for the other.

A band whose `from` lies after its `to` is a finding. Two bands of one list may meet at a
point. They may not share a stretch, and that is a finding too.

Four rules follow from what a band is:

- **A piece of track does not say that it is main track.** It is main track where a
  `mains` band names its lane, and it takes its name from that band. The same lane number
  outside the band means nothing.
- **A band is silent inside the station at its limit.** A band from Lick to Luchessa and
  another from Luchessa on say nothing about the track within Luchessa. Where the number
  of main tracks changes, the bands meet at a station whose switches make the change.
- **Bands of one kind do not cut bands of another.** A speed limit can change in the
  middle of a stretch of CTC.
- **On a line that is a loop**, one station at both limits means the whole loop.

```json
"mains": [
 {"from": {"station": "A"}, "to": {"station": "B"}, "is": "MT", "lanes": [{"lane": 0, "name": "MT"}]},
 {"from": {"station": "B"}, "to": {"station": "C"}, "is": "Double", "lanes": [{"lane": 0, "name": "Westbound Main"}, {"lane": 1, "name": "Eastbound Main"}]}
]
```

**Open: the words for a method.** `"CTC"` is the only one fixed. [Background](Background.md)
5.2 lists the methods. Until the words are fixed, a reader keeps an unknown word as it is
and reports it as a warning.

**Open: the office of an interlocking at a limit.** An interlocking that stands where two
`method` bands meet is worked by one of their two offices. A band is silent there, so the
file does not say which.

**Open: a band for one of several tracks.** Where two main tracks differ in speed or in
method, a band has to say which one it is for. It has no field for that. Until it has, a
band holds for every main track of its stretch.

**An office has no record yet**, since offices belong to level 3. A reader keeps the name
in `office` as written and does not look for the thing it names.

### 3.4 An annotation

A named thing along a line that a view draws and no logic reads: a tunnel, a river, a
highway. It is [`Object:ANNOTATION`](DataModelObjects.md#21-objectannotation).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `kind` | text | Expected | | An open word, such as `"tunnel"`. A view draws the kinds it knows, and a plain label for any other. |
| `name` | text | Expected | | What the view writes. |
| `at` | limit | Expected, or `from` and `to` | | Its position, where it is one point. |
| `from`, `to` | limit | Expected, or `at` | | Its position, where it has an extent. |

`at` together with `from` or `to` is an error of form, and so is one of `from` and `to`
without the other.

```json
"annotations": [
 {"kind": "river", "name": "Pajaro River", "at": {"milepost": 86.4}}
]
```

### 3.5 `track`

One piece of track with two ends and no branch. It runs from one switch, derail,
crossing, bumper or insulated joint to the next. A siding that insulated joints cut in
three is three records.

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `milepost` | milepost | Optional | None | The milepost of its end with the lesser one. |
| `track circuits` | list of names, unordered | Optional | One, named by the block (3.11) | The detectors of its section. `[]` is dark track: it has none. |
| `track.lane` | lane | Optional | Open | Where a diagram draws the piece, beside the others: negative above lane 0, positive below it. |

**A track does not say what it connects to.** The thing at each of its ends names it
(4.2). A track that fewer than two ends name is unfinished, and that is a finding.

```json
"track": {
 "832T": {},
 "Beet Loader": {"track circuits": [], "track.lane": -1}
}
```

**Open: the default lane.** CP Corporal is written as if an absent lane were 0: `832T`
states none, and it is the main track in lane 0. Until this is settled, a program reads an
absent lane as 0.

**Open: where a piece lies on its line.** A piece is main track by its lane and the band of
its stretch, so a program has to know the line and the stretch. A track names neither, and
its milepost is optional. Until this is settled, a program can tell only for a piece that
states a milepost on a layout with one line, and treats any other as unknown.

**Open: signaled or dark.** This table states dark track on each piece. The Data Model
also lets a subdivision say that its main track is signaled or dark, and leaves open
whether a `method` band says so. Until this is settled, the track's own statement is the
only one in the file.

**Open: speed off the line.** A speed limit is a band on a line. A siding, a spur or a
yard track is not on one, and has no field for its speed.

**Open: a track of several pieces.** Nothing says that three pieces are together one
siding with one name.

**Open: track that leaves the layout.** A track can end where the layout does and go on
only on the prototype. No kind states that. A `bumper` would say that the track stops.

### 3.6 `switch`

A railroad switch, out to the rail joints at its three ends. It is
[`Object:SWITCH`](DataModelObjects.md#2-objectswitch).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `common` | connection | Expected | | What meets the end that both paths share. |
| `normal` | connection | Expected | | What meets the end that a train takes at `NORMAL`. |
| `reverse` | connection | Expected | | What meets the end that a train takes at `REVERSE`. |
| `milepost` | milepost | Optional | None | One for the whole switch. |
| `track circuits` | list of names, unordered | Optional | One, named by the block | The detectors of its section. |
| `switch.authorization` | `DISPATCHER`, `DUAL`, `LOCKED` or `CREW` | Optional | `CREW` | Who may ask for the points to move. |
| `switch.operation` | `POWER`, `SPRING`, `AUTOMATIC`, `VARIABLE` or `MANUAL` | Optional | `MANUAL` | How the points move. Every word but `MANUAL` means that there is a motor. |
| `switch.retries` | whole number, 0 to 255 | Optional | 3 | How often a command is repeated to points that do not arrive. |
| `switch.hand` | `LH`, `RH`, `EQ`, `LHC` or `RHC` | Optional | None | The side to which the diverging track leaves. |
| `switch.frog` | number | Optional | None | The frog number. |
| `switch.speed.normal`, `switch.speed.reverse` | whole number, mph | Optional | None | The speed limit of each path. |
| `switch.ceiling.normal`, `switch.ceiling.reverse` | `CLEAR`, `MEDIUM_CLEAR`, `APPROACH`, `RESTRICTING` or `STOP` | Optional | None | The most that a signal may show for a route over that path. |

The two defaults together describe a switch that a person throws by hand. A switch that
the dispatcher works has to say both that the dispatcher may ask for it and that it has a
motor. `DISPATCHER` or `DUAL` with `MANUAL` is a finding.

The frog number and the speeds are related on the railroad. Neither is worked out from the
other: where one is absent, it is not known.

The catalog's `switch.name` and `switch.location` are not fields. They are the name and
the place in the path.

```json
"829": {"common": {"irj": "J3"}, "normal": {"irj": "J5"}, "reverse": {"irj": "J2"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER"}
```

**Open: gangs.** Switches that move together on one demand are a gang. Only a derail can
say so, with `follows` (3.7). The two ends of a crossover have no way to state it. Until
they have, a reader treats every switch as moving by itself, and never concludes from two
names that they move together.

**Open: the speed of the normal path.** The catalog has a speed for each path. The Data
Model (3.4) gives a switch only the speed of its diverging path, since the straight path
has the speed of its track.

**Open: hand and lane.** The hand of a switch and the lanes of the tracks at its ends can
each decide whether a diagram draws the diverging track above or below. Nothing says which
prevails where they disagree. It is a question for views only, and no logic depends on it.

### 3.7 `derail`

A device that puts a car off the rails before it can foul another track. At `NORMAL` it
derails, and at `REVERSE` a car passes between `common` and `reverse`. It is
[`Object:DERAIL`](DataModelObjects.md#3-objectderail).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `common` | connection | Expected | | What meets one end. |
| `reverse` | connection | Expected | | What meets the other. |
| `follows` | reference to a switch | Optional | It is independent | The switch whose demand it shares. |
| Every field of a `switch` from `milepost` on | | | | As for a switch. |

There is no `normal` field, and one is an error of form: at `NORMAL` the path leads off the
rails, and nothing can be joined there.

A derail that follows a switch has no demand of its own. It has its own motor and its own
feedback, so it states its own `switch.operation`.

```json
"827D": {"common": {"irj": "J4"}, "reverse": {"switch": "827", "end": "reverse"}, "follows": "827", "switch.operation": "POWER"}
```

**Open: the authorization of a follower.** It belongs to gangs (3.6). Derail `827D` states
none, and the default `CREW` would be wrong, since the demand is that of switch 827. Until
this is settled, a reader uses the authorization of the switch that is followed.

### 3.8 `crossing`

The place where one track crosses another on the level: a diamond on a drawing. The two
tracks do not connect. It is
[`Object:CROSSING`](DataModelObjects.md#20-objectcrossing).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `tracks` | list of two `{"left": connection, "right": connection}`, ordered | Expected | | The two tracks through it. The first is track 1 and the second is track 2. |
| `milepost` | milepost | Optional | None | Its milepost. |

`left` and `right` are by the mileposts of each track's own line. A reference to an end
gives the number of the track (4.2).

```json
"X1": {"tracks": [{"left": "MT1", "right": "MT2"}, {"left": "Branch 1", "right": "Branch 2"}]}
```

**Open: two routes over a crossing.** Two trains must not be on a crossing together. The
position of a switch keeps two routes apart, and a crossing has no position. Nothing in the
file states what does it instead. Until this is settled, a program that computes routes
reports a crossing as a finding and clears no signal over it. A block that names a crossing
covers both of its tracks.

### 3.9 `irj`

An insulated joint: where one track section ends and the next begins. It states what
stands at it.

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `left` | connection | Expected | | What meets its side toward decreasing mileposts. |
| `right` | connection | Expected | | What meets its side toward increasing mileposts. |
| `milepost` | milepost | Optional | None | Its milepost. |
| `masts` | list of references to masts, unordered | Optional | None stand there | The masts that stand at the joint. |
| `track circuits` | list of names, unordered | Optional | None | Optical detectors at the joint. Open, below. |

A joint never connects to another joint: there is always a track between two.

A joint does not say whether it divides a block or ends one. That follows from the block
records (3.11).

```json
"J3": {"left": {"switch": "829", "end": "common"}, "right": "832T", "masts": ["830WAB"]}
```

**Open: an optical detector.** One at a joint counts in the block on each side of it, and
holds the block behind a train until the last car has passed. That it is stated at the
joint is settled. How its name is written, and the time for which it holds (its
hysteresis), are not.

**Open: a block limit sign.** Where one is installed has no field.

### 3.10 `bumper`

An end of track: the track stops here.

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `track` | reference to a track | Expected | | The track that it ends. |
| `milepost` | milepost | Optional | None | Its milepost. |

```json
"B1": {"track": "Beet Loader"}
```

### 3.11 `block`

The track that the dispatcher sees occupied or vacant as one piece. It is
[`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit). Three words are kept
apart here:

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

A `track circuits` list on a track, a switch or a derail speaks for the whole section, and
it is the complete set: it adds nothing to the default. It is enough to state it on one
record of the section, and two records that state different lists are a finding. A section
with an empty list is dark, and no block claims it.

A section that no block claims still has its one track circuit, unless it is dark. It is
detected track that reports to nobody, and that is a finding.

```json
"block": {
 "827T1": {"sections": [{"switch": "827"}]},
 "832T": {}
}
```

**Open: the detection block.** The catalog also has
[`Object:DETECTION_BLOCK`](DataModelObjects.md#15-objectdetection_block), several blocks
that the logic reads as one. The file has no record for it, and it may not be needed now
that a block has several sections.

**Open: the word "section".** Here it is the track between insulated joints. A route also
has sections, each a signal with its switches and blocks (6.4). They are two things with
one name.

### 3.12 `signal`

What one signal lever works: left, stop or right, for the masts of one place. It is
[`Object:SIGNAL`](DataModelObjects.md#11-objectsignal).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `signal.time` | whole number, milliseconds | Optional | The layout's, which is open (2.1) | The length of its time element. |

A signal does not list its masts. Each mast names its signal, and there is no limit to
their number.

```json
"830": {"signal.time": 2000}
```

**Open: the switches that a signal governs.** A route needs each signal on its way together
with the switches of that signal (6.4), and no record joins the two. Until this is settled,
a program takes the switches in the first block beyond each of the signal's masts. At
Corporal that gives 829 to signal 830 and 827 to signal 828, which is right.

**Open: automatic block signals.** The catalog has a signal of the kind
`AUTOMATIC_BLOCK`, an object with a name. The file has only its mast (3.13) and no record
for the signal. `signal.kind` is therefore not a field: a signal in the file is an
absolute one.

### 3.13 `mast`

A signal mast. What it can show is its appliance's matter
([`Cluster:MAST`](clusters/README.Clusters.md#clustermast)).

| Field | Type | Need | Default | Meaning |
| :--- | :--- | :--- | :--- | :--- |
| `signal` | reference to a signal | Optional | It is not an absolute mast | The signal that works it. |
| `direction` | side | Expected | | The way that a train moves past it. The mast governs the track on that side of its joint. |
| `heads` | list of names, ordered from top to bottom | Expected | | Its heads. |

The insulated joint where the mast stands lists it (3.9). A mast that no joint lists is a
finding, and so is a mast that two joints list.

**What kind of mast it is follows from what it states and where it stands:**

| It states a signal | It stands | It is |
| :--- | :--- | :--- |
| Yes | Anywhere | Absolute. |
| No | In an automatic block | Permissive. |
| No | Anywhere else | A finding: an absolute mast without its signal, or a mast where none belongs. |

```json
"830WAB": {"signal": "830", "direction": "left", "heads": ["A", "B"]}
```

**Open: permissive masts are defined in a circle.** A mast is permissive because it stands
in an automatic block, and track is an automatic block because permissive masts stand on
it. Until this is settled, a reader takes a mast that states no signal as permissive where
its joint has a different block on each side and is outside the limits of every
interlocking (5.5).

## 4. References and Connections

### 4.1 The forms of a reference

A reference names another record. The field says which kind it expects, and the reference
says only what the field does not.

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
| `sections` | None. The kind is always written. |

To resolve a reference `r` that is found at the place `here`:

```
if r is a string:   place = here,                     kind = the field's expected kind,  name = r
if r is an object:  place = r.at, or here if absent,  kind = the key that names a kind,  name = its value
```

In the reference to a crossing the key that names a kind is `crossing`, and `track` is a
number.

### 4.2 What may join what

A **connection** is a reference to what meets an end of track.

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

Where two things meet directly, each with a record that states its own ends, both state the
connection:

| These meet | The connection is in |
| :--- | :--- |
| A switch, derail or crossing and an insulated joint | Both records. |
| Two ends of switches, derails or crossings | Both records. |
| Anything and a track | The record that is not the track. |

Switch 829 and joint `J3` show the pair:

```json
"switch": {"829": {"common": {"irj": "J3"}}},
"irj":    {"J3":  {"left": {"switch": "829", "end": "common"}}}
```

In memory this is one connection. The two records disagree when one names the other and is
not named back, and when they name different ends. Either is a finding, because it is a
mistake in the design and not in the text. A loader does not repair it: it cannot know
which of the two is right. Until the designer corrects it, the two ends are treated as not
connected.

### 4.4 Limits

A limit is one point of a line. It has exactly one of three keys:

| Key | Value | Used where |
| :--- | :--- | :--- |
| `station` | The name of a station of the same line | The usual case. The milepost stays with the station, so a correction of it moves the limit too. |
| `milepost` | A milepost on the same line | Nothing marks the spot. |
| `end` | A side | The line's track stops and no station stands there, as at the edge of the benchwork. |

```json
{"station": "Corporal"}
{"milepost": 78.3}
{"end": "left"}
```

**Open: where the mileposts step.** A railroad marks an equation where its count steps
from one figure to another. The file has no record for one. Until it has, a program takes
the count along a line as unbroken.

## 5. Reading a File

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

The file is not valid, and it is not loaded.

| Error | Example |
| :--- | :--- |
| The text is not JSON, or the whole is not an object. | A missing comma. |
| A key is written twice in one object. | Two records `J3` in one `irj`. |
| `codeline` is missing, or is not a version. | |
| A required field is missing. | A band with no `to`. |
| A value has the wrong type. | `"milepost": "83.0"` |
| A word is not in its closed list. | `"direction": "west"` |
| A reference or a limit has a form that the tables do not allow. | `{"switch": "829"}` as a connection, with no `end`. |
| A kind or a field is not known to the version that the file states. | `"swich"`, `"switch.authorisation"` |

**Open: an unknown field.** The last row is not settled for a file of a version that the
loader knows. The reason for an error is safety: a misspelled `switch.authorization` would
otherwise be dropped without a word, and the switch would take the default. In a file of a
newer version an unknown field is expected, and is kept (6.3). Until this is settled, a
loader reports the error.

### 5.3 Findings

The file is valid, the model is made, and the simulation runs with what there is.

| Finding | Example |
| :--- | :--- |
| An expected field is missing. | A joint with nothing on its left. |
| A reference names a thing that does not exist, of any kind. | A mast whose signal has no record. |
| The two records of a connection disagree. | 4.3 |
| A track is named by other than two ends. | `832T` at Corporal, until the next place is drawn. |
| A mast is listed by no joint, or by two. | |
| A mast states no signal and stands where no permissive mast can. | 3.13 |
| A section has a track circuit, and no block claims it. | A new track with no block. |
| Two blocks claim one section, or a block claims dark track. | |
| A lane of a `mains` band has no name. | |
| Two bands of one list share a stretch, or a band runs backward. | 3.3 |
| Facts contradict each other. | `DISPATCHER` with `MANUAL`. |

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

None of these is stated in the file, and a program that needs one derives it:

| Derived | From |
| :--- | :--- |
| The connections of a track | The two ends that name it (4.2). |
| A section | The thing that a block names, followed out to the insulated joints (3.11). |
| Whether a joint divides a block or ends it | The same block on both sides divides it. A block on each side ends one and begins the other. |
| The names of the track circuits | The block's name and the number of its sections. |
| Whether a piece is main track, and its name | Its lane and the `mains` band of its stretch. |
| Absolute or permissive | What the mast states and where it stands (3.13). |
| The limits of an interlocking | Its absolute masts, as below. One place can have more than one set of limits. |
| The routes of a mast | The connections, the switches, the blocks and the masts ([`Object:ROUTE`](DataModelObjects.md#12-objectroute)). |

**To find the limits of the interlockings**, start at each absolute mast and follow the
track from its joint in the mast's direction. Take every path that a train could take
through a switch, and stop at a joint where another absolute mast stands, whichever way it
faces, or where the track ends. The track that was covered is within an interlocking, and
two pieces of it are in the same one where they touch. At Corporal the search covers switches
827 and 829 and derail `827D`, and it stops at `J1`, `J2`, `J3` and `J4`.

## 6. Writing a File

### 6.1 The order of the file

The same model always gives the same text, byte for byte. A difference between two
versions in a version control system then shows what the designer changed.

| What | Rule |
| :--- | :--- |
| Characters | UTF-8, with a newline after each line and after the last. A character outside ASCII is written as itself and not as an escape. |
| Indentation | One space for each level. |
| Spacing in a line | One space after each colon and each comma, and none inside brackets. |
| Parts | `codeline`, `layout`, `places`, `derived`. |
| Kinds, places and names | Sorted by character code. |
| The fields of a line | In the order of the table in 3.1. |
| The fields of a record | In the order of its table. The keys of a reference: `at`, then the kind, then `track`, then `end`. |
| A record, a station, a band, an annotation, a route, a finding | On one line each, whatever its length. |
| An unordered list of names or references | The strings first, by character code. Then the objects, by their text. |
| An unordered list of bands or annotations | By where each begins along the line: `{"end": "left"}` first, then by milepost, then `{"end": "right"}`, then a station with no milepost. Equal ones by their text. |
| `lanes` | By lane number. |
| An ordered list | As the model has it. |
| A whole number | With no decimal point: `40`. |
| A milepost | With one decimal: `83.0`. |
| A frog number | With as few decimals as it needs: `8`, `8.5`. |

### 6.2 What is written and what is left out

A writer writes what the designer stated. A value that the designer stated is written even
where it equals the default, and a value that came from a default is not. The model
therefore has to remember which it is.

Not written to the stated part: a default, a derived value, operating state, and the name
of a thing inside its own record.

### 6.3 Versions

The version is two whole numbers with a point between them, and each is compared as a
number: `0.10` is newer than `0.9`.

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

A program that saves a design derives first, and writes what it found. The part is for
people and for scripts that have no derivation of their own.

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
| `sections` | list, ordered | For each signal on the way: `signal`, `switches` (each with the position that the route needs) and `blocks`. A gang is written as the switch that the others follow. |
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
Watsonville. This section builds its [file](examples/corporal.design.json) one step at a
time. The file is valid after every step. The mileposts and the speed in it are
illustrative.

![CP Corporal, with the names that the file uses](datamodel/corporal-file.svg)

### 7.1 The line

The designer begins with the timetable. Two stations on the Coast line are a complete
layout file:

```json
{
 "codeline": "0.1",
 "layout": {
  "line": {
   "Coast": {
    "station": {
     "Corporal": {"milepost": 83.0},
     "Watsonville": {"milepost": 99.1}
    }
   }
  }
 }
}
```

Three bands then say what holds from one station to the other: one main track called `MT`,
CTC worked from the office `Dispatcher`, and 40 miles per hour.

```json
"mains": [
 {"from": {"station": "Corporal"}, "to": {"station": "Watsonville"}, "is": "MT", "lanes": [{"lane": 0, "name": "MT"}]}
],
"method": [
 {"from": {"station": "Corporal"}, "to": {"station": "Watsonville"}, "is": "CTC", "office": "Dispatcher"}
],
"speed": [
 {"from": {"station": "Corporal"}, "to": {"station": "Watsonville"}, "is": 40}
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
 "829": {"common": {"irj": "J3"}, "normal": {"irj": "J5"}, "reverse": {"irj": "J2"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER"}
},
"irj": {
 "J5": {"left": {"switch": "827", "end": "normal"}, "right": {"switch": "829", "end": "normal"}}
}
```

Track `832T` begins at `J3`. The joint names it, and its own record is empty: `"832T": {}`.

### 7.3 The beet loader

A crew takes cars to the beet loader through switch 827. The dispatcher unlocks the switch
and the crew throws it with a lever. Derail `827D` stands in the way of a car that rolls
out, and it moves with the switch. The two are joined end to end with no joint between
them:

```json
"switch": {
 "827": {"common": {"irj": "J1"}, "normal": {"irj": "J5"}, "reverse": {"derail": "827D", "end": "reverse"}, "switch.authorization": "LOCKED", "switch.operation": "POWER"}
},
"derail": {
 "827D": {"common": {"irj": "J4"}, "reverse": {"switch": "827", "end": "reverse"}, "follows": "827", "switch.operation": "POWER"}
}
```

Beyond joint `J4` is the track itself. It ends at a bumper, it has no detector, and a
diagram draws it one lane above the main track:

```json
"track": {"Beet Loader": {"track circuits": [], "track.lane": -1}},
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
"mast": {"830WAB": {"signal": "830", "direction": "left", "heads": ["A", "B"]}},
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
