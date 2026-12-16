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

*To be written: the four parts in full, the nesting of place, kind and name, the fields
that every record shares, and what makes a name valid.*

## 3. Reference by Kind

*To be written: one table for each kind (line, station, band, annotation, track, switch,
derail, crossing, insulated joint, bumper, block, signal, mast), with field, type, required
or optional, default, ordered or not, and meaning, and a short example of each.*

## 4. References and Connections

*To be written: the exact forms of a reference, what may join what, and which records must
agree.*

## 5. Reading a File

*To be written: the passes in order (parse, check the form, resolve references, derive,
report findings), and which problems are errors of form and which are findings.*

## 6. Writing a File

*To be written: the order of the file, what is left out, the fingerprint of the stated
part, and what to do with a file of a newer version.*

## 7. CP Corporal, from Track to File

*To be written: the track at CP Corporal, one step at a time, from the drawing to the
complete file.*
