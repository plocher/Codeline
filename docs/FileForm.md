[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ [Data Model](DataModel.md) · [Objects](DataModelObjects.md) · **▸ Layout File** · [Glossary](Glossary.md)
---

# The Layout File

The [Data Model](DataModel.md) defines the Layout Data Model. This document defines its JSON representation: the parts of
the file, the fields of each record, how one record refers to another, and how a program reads and writes the file.

> **Not built yet.** Three figures of this document show an earlier form. The viewer `web/viewer.html` does not check the fingerprint of the
> derived part (6.4). The deriver
> `tools/derive_model.py` does not write all of the derived part, nor the text of 6.1 ([Roadmap](Roadmap.md) 6, item 26).

The model rests on these documents:

| For | Read |
| :--- | :--- |
| The objects and their relationships: lines, bands, main track, sections, blocks, places | [Data Model](DataModel.md) 3 |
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
| What a section, a switch, a derail, a crossing, an edge or a joint connects to | That thing, at each of its ends. |
| Two of these that meet | Both of them (4.3). |
| Which line a thing of track is of | That thing, by a tag (3.0). |
| Where the track of a line stops, and what is beyond | The edge there (3.12). |
| Which masts stand at a joint | The joint. |
| Which detector stands at a joint, a switch or a derail | That thing (3.13). |
| Which signal works a mast | The mast. |
| Which track circuits make a block | The block. |
| Which sections a platform serves | The platform. |
| Which switch leads a gang | Each follower. |

The file covers the four levels of the [Data Model](DataModel.md#32-the-graph-has-four-levels) (3.2): the line, the
track work, the offices and field units that work it, and the processors that run those, with their transports and the
wiring of their appliances.

**Status: design.** The programs of the as-built chain use another form, `schema/layout-model/v0.0.1.json`, in
`tools/spcoast.layout.json`.

## 2. The File

### 2.1 The parts

The file is one JSON object. It has what the designer decided, and beside it what follows from that:

| Part | What it holds | If it is absent |
| :--- | :--- | :--- |
| `version` | The edition of this form that the file follows: `"0.1"` (6.3). | An error of form. |
| `layout` | Which railroad this is, its subdivisions and their lines (3.1 to 3.5), and its tags, layers and recipes (3.28). *Proposed, and not yet ruled:* its groups. | The design has no lines yet. |
| `railroads` | What each prototype railroad chose, year by year (3.24). | No railroad gives the layout a rulebook or a family of mast. |
| `rulebooks` | Each rulebook, with its table from indication to aspect (3.25). | No mast has a table. |
| `places` | The track, the track circuits, the blocks and the signals, one place at a time (3.6 to 3.17, 3.26, 3.27, 3.29). | The design has no track yet. |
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

### 2.2 Place, kind, ID

A thing is found by where it is, what it is and which one: at Corporal, the switch, 829. The file is arranged by the same
three, and they are the thing's whole identity:

```json
"places": {"Corporal": {"switch": {"829": { }}}}
```

What they lead to is the thing's **record**. The key of a record is the ID of the thing. Where order matters the records are a
list, and each states its ID in `id`: the locations of a line (3.3). The main tracks of a band (3.4) have the same form, in no order.

**A thing that is at no place** is found by its kind and its ID: a subdivision, a line, a band, a main track of a band, an annotation, a platform, a
group, an office, a field unit, a processor. Its ID is unique for its kind on the layout. A location is found by its line and
its ID, and a station has the ID of its location.

A person reads and writes the place before the ID: `Carnadero:797`, and with the subdivision `Coast:Carnadero:797`. In the file
the parts are separate keys (4.1).

### 2.3 An example: Corporal, the Beet Loader and Sargent

This is three places of SPCoast: CP Corporal, CP Sargent and the Beet Loader between them. Section 3 shows records of
SPCoast beside their definitions, those of Corporal among them. [`Object:ROUTE`](DataModelObjects.md#12-objectroute) and the [Walkthrough](Walkthrough.md) say how Corporal works.

![CP Corporal, with the IDs that the file uses](datamodel/corporal-file.svg)

The picture is of Corporal alone. The thick track is detected, and the hollow track is dark.

| Place | What it holds |
| :--- | :--- |
| Corporal | The end of a siding: switch `829` is the dispatcher's, and `827` is `LOCKED`, with its derail `827D`. Dwarf `828WA` protects the reverse leg of `827`. |
| Beet Loader | A passing siding of dark track between the reverse legs of `827` and of `835`. Its switches `1` and `3` are the crew's. |
| Sargent | Switch `835` is the dispatcher's. Dwarf `836EB` protects its reverse leg. |
| Logan | Switch `895`, where the single track becomes two main tracks (band `M5`), each with its current of traffic. Signal `896`. |
| Aromas | Two crossovers between the two main tracks, each on one lever: `905` with its follower `905A`, and `951` with `951A`. The place is a control point and no station. An insulated joint in each crossover leg parts the two main tracks, so each end has its own track circuit. Signals `906` and `952`, four masts each. |
| Watsonville Yard | The switches `953` and `971` to the yard, which is beyond two edges. The reverse legs and the edges are yard track: their tags are `Coast` and `yard`, and they are dark. Signals `954` and `972`, each with a dwarf on the yard leg. |
| Watsonville Junction | A wye to the Santa Cruz Branch on Main 1: switches `973` and `975` on the main track, whose reverse legs meet at `977`, and beyond it the edge "Santa Cruz". The east leg turns around: both its ends are the left side of a joint. Then switch `979`, where the two main tracks become one (band `M5` ends, `M6` begins). Signals `974`, `976`, `978` and `980`. |
| Castroville | A siding between switches `1067` and `1081`, then switch `1083`, the junction with the Monterey Branch. The main track goes on to the edge "Salinas" and the branch to the edge "Monterey". Signals `1068`, `1082` and `1084`. |

Each of the seven places with an interlocking has a field unit. Corporal and Sargent state level 4: a processor each, with its boards and devices. The five places east of Sargent state none, and the file is complete without it: their appliances are simulated ([Data Model](DataModel.md) 3.6).

The main track between Corporal and Sargent is three automatic blocks, `832T`, `834T` and `836T`, with a permissive mast
for each direction at each of the two joints between them. Each joint has an optical track circuit. West of switch `829` the line has two main tracks (band `M2`): `T2`, through the normal end of the switch, with the current of traffic westward, and `T3`, through its reverse end, eastward. The switch is a spring switch: eastward trains trail through its points. East of it the line has one, `T4` (band `M3`), for both directions. The track beyond
Corporal and beyond Sargent ends at edges named "end of layout". The dispatcher's switches are named by their distances: Corporal is at 83.0, and its switches `SW1` and `SW2` state 82.7 and 82.9, which names them 827 and 829; Sargent is at 83.6, and its switch states 83.5. Their IDs say nothing, and neither do those of the derail, the signals and the controlled masts: the derived part has their names, `827D`, `828`, `830WAB`. The two switches of the Beet Loader are a crew's, state no distance, and are named by their IDs, `1` and `3`. Passenger trains have 60 mph west of switch `829` and 50 east of it, and freight trains 40 throughout. Switch `829`, where two main tracks become one, states the size `MEDIUM`, and the two switches of the Beet Loader `SMALL`; `827` and `835` state none. No switch states a speed. The file has no finding. The parts `railroads` and
`rulebooks` are those of 3.24 and 3.25.

<details>
<summary><b>The layout and the places</b></summary>

```json
{
 "version": "0.1",
 "layout": {
  "name": "SPCoast",
  "railroad": "SP",
  "region": "Coast Line",
  "era": "1992",
  "directions": {"left": "West", "right": "East"},
  "tag table": {
   "beet trains": {"meaning": "The track and the switches that the beet trains use."}
  },
  "subdivision": {
   "Coast": {
    "method": {"is": "CTC"},
    "line": {
     "Coast": {
      "locations": [
       {"id": "Corporal", "distance": 83.0},
       {"id": "Beet Loader", "distance": 83.3},
       {"id": "Sargent", "distance": 83.6},
       {"id": "Logan", "distance": 89.7},
       {"id": "MP 90.64", "distance": 90.64},
       {"id": "Aromas", "distance": 91.5},
       {"id": "Watsonville Yard", "distance": 95.3},
       {"id": "Watsonville Junction", "distance": 97.3},
       {"id": "Castroville", "distance": 107.5}
      ],
      "stations": {
       "Corporal": {},
       "Sargent": {},
       "Logan": {},
       "Aromas": {},
       "Watsonville Junction": {},
       "Castroville": {}
      },
      "mains": {
       "M2": {"from": {"at": "Corporal", "edge": "E1"}, "to": {"at": "Corporal", "switch": "SW2"}, "main tracks": [{"id": "T2", "current of traffic": "left"}, {"id": "T3", "current of traffic": "right"}]},
       "M3": {"from": {"at": "Corporal", "switch": "SW2"}, "to": {"at": "Logan", "switch": "SW1"}, "main tracks": [{"id": "T4"}]},
       "M5": {"from": {"at": "Logan", "switch": "SW1"}, "to": {"at": "Watsonville Junction", "switch": "SW1"}, "main tracks": [{"id": "T7", "name": "Main 2", "current of traffic": "left"}, {"id": "T8", "name": "Main 1", "current of traffic": "right"}]},
       "M6": {"from": {"at": "Watsonville Junction", "switch": "SW1"}, "to": {"at": "Castroville", "edge": "E1"}, "main tracks": [{"id": "T9"}]}
      },
      "passenger speed": {
       "V1": {"from": {"at": "Corporal", "edge": "E1"}, "to": {"at": "Corporal", "switch": "SW2"}, "limit": 60},
       "V2": {"from": {"at": "Corporal", "switch": "SW2"}, "to": {"at": "Castroville", "edge": "E1"}, "limit": 50}
      },
      "freight speed": {
       "V3": {"from": {"at": "Corporal", "edge": "E1"}, "to": {"at": "Castroville", "edge": "E1"}, "limit": 40}
      }
     }
    }
   }
  },
  "preferences": {"switch names": "milepost"}
 },
 "places": {
  "Corporal": {
   "control point": true,
   "block": {
    "827T1": {"track circuits": ["827T1"]},
    "829T1": {"track circuits": ["829T1"]},
    "832T": {"track circuits": ["832T", "833T"]},
    "834T": {"track circuits": ["833T", "834T", {"at": "Sargent", "track circuit": "835T"}]},
    "826T": {"track circuits": ["826T"]},
    "824T": {"track circuits": ["824T"]},
    "825T": {"track circuits": ["825T"]}
   },
   "derail": {
    "D1": {"common": {"irj": "J4", "end": "left"}, "reverse": {"section": "S2", "end": "a"}, "follows": "SW1", "switch.operation": "POWER", "tags": ["Coast", "beet trains"], "switch.letter": "D"}
   },
   "irj": {
    "J1": {"right": {"switch": "SW1", "end": "common"}, "masts": ["M1"], "left": {"section": "S5", "end": "b"}},
    "J2": {"right": {"switch": "SW2", "end": "reverse"}, "masts": ["M3"], "left": {"section": "S6", "end": "b"}},
    "J3": {"left": {"switch": "SW2", "end": "common"}, "right": {"section": "S1", "end": "a"}, "masts": ["M4"]},
    "J4": {"left": {"derail": "D1", "end": "common"}, "right": {"section": "S3", "end": "a"}, "masts": ["M2"]},
    "J5": {"left": {"switch": "SW1", "end": "normal"}, "right": {"switch": "SW2", "end": "normal"}},
    "J6": {"left": {"section": "S1", "end": "b"}, "right": {"section": "S4", "end": "a"}, "masts": ["831WA", "832EA"], "track circuits": ["833T"]},
    "J7": {"left": {"section": "S3", "end": "b"}, "right": {"at": "Beet Loader", "section": "S3", "end": "a"}}
   },
   "mast": {
    "M1": {"kind": "CONTROLLED", "signal": "SG1", "direction": "right", "heads": 1},
    "M2": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 1, "form": "dwarf"},
    "M3": {"kind": "CONTROLLED", "signal": "SG2", "direction": "right", "heads": 2},
    "M4": {"kind": "CONTROLLED", "signal": "SG2", "direction": "left", "heads": 2},
    "831WA": {"kind": "PERMISSIVE", "direction": "left", "heads": 1},
    "832EA": {"kind": "PERMISSIVE", "direction": "right", "heads": 1}
   },
   "section": {
    "S1": {"a": {"irj": "J3", "end": "right"}, "b": {"irj": "J6", "end": "left"}, "tags": ["Coast", "main track", "T4"]},
    "S2": {"a": {"derail": "D1", "end": "reverse"}, "b": {"switch": "SW1", "end": "reverse"}, "tags": ["Coast", "beet trains"]},
    "S3": {"a": {"irj": "J4", "end": "right"}, "b": {"irj": "J7", "end": "left"}, "tags": ["Coast", "beet trains"]},
    "S4": {"a": {"irj": "J6", "end": "right"}, "b": {"at": "Sargent", "irj": "J1", "end": "left"}, "tags": ["Coast", "main track", "T4"]},
    "S5": {"a": {"edge": "E1"}, "b": {"irj": "J1", "end": "left"}, "tags": ["Coast", "main track", "T2"]},
    "S6": {"a": {"edge": "E2"}, "b": {"irj": "J2", "end": "left"}, "tags": ["Coast", "main track", "T3"]}
   },
   "signal": {
    "SG1": {"signal.time": 2000},
    "SG2": {"signal.time": 2000}
   },
   "switch": {
    "SW1": {"common": {"irj": "J1", "end": "right"}, "normal": {"irj": "J5", "end": "left"}, "reverse": {"section": "S2", "end": "b"}, "track circuits": ["827T1"], "switch.authorization": "LOCKED", "switch.operation": "POWER", "switch.hand": "LH", "tags": ["Coast", "beet trains", "main track"], "switch.distance": 82.7},
    "SW2": {"common": {"irj": "J3", "end": "left"}, "normal": {"irj": "J5", "end": "right"}, "reverse": {"irj": "J2", "end": "right"}, "track circuits": ["829T1"], "switch.authorization": "DISPATCHER", "switch.operation": "SPRING", "switch.hand": "LH", "tags": ["Coast", "main track"], "switch.size": "MEDIUM", "switch.distance": 82.9}
   },
   "track circuit": {
    "827T1": {"detector": "current-sensing"},
    "829T1": {"detector": "current-sensing"},
    "832T": {"on": {"section": "S1"}, "detector": "current-sensing"},
    "833T": {"detector": "optical"},
    "834T": {"on": {"section": "S4"}, "detector": "current-sensing"},
    "826T": {"on": {"section": "S5"}, "detector": "current-sensing"},
    "824T": {"on": {"section": "S6"}, "detector": "current-sensing"},
    "825T": {"on": {"section": "S3"}, "detector": "current-sensing"}
   },
   "edge": {
    "E1": {"name": "end of layout", "track": {"section": "S5", "end": "a"}, "tags": ["Coast", "main track"]},
    "E2": {"name": "end of layout", "track": {"section": "S6", "end": "a"}, "tags": ["Coast", "main track"]}
   },
   "office": {
    "lamp": {
     "825TK": {"shows": {"track circuit": "825T"}}
    }
   },
   "house": {
    "Loader": {}
   },
   "maintainer call": {
    "1MC": {"house": "Loader"}
   }
  },
  "Beet Loader": {
   "location": {"line": "Coast", "location": "Beet Loader"},
   "section": {
    "S1": {"a": {"switch": "1", "end": "normal"}, "b": {"switch": "3", "end": "normal"}, "tags": ["Coast", "beet trains"]},
    "S2": {"name": "Beet Loader", "a": {"switch": "1", "end": "reverse"}, "b": {"switch": "3", "end": "reverse"}, "tags": ["Coast", "beet trains"]},
    "S3": {"a": {"at": "Corporal", "irj": "J7", "end": "right"}, "b": {"switch": "1", "end": "common"}, "tags": ["Coast", "beet trains"]},
    "S4": {"a": {"switch": "3", "end": "common"}, "b": {"at": "Sargent", "irj": "J5", "end": "left"}, "tags": ["Coast", "beet trains"]}
   },
   "switch": {
    "1": {"common": {"section": "S3", "end": "b"}, "normal": {"section": "S1", "end": "a"}, "reverse": {"section": "S2", "end": "a"}, "switch.authorization": "CREW", "switch.operation": "POWER", "switch.hand": "LH", "tags": ["Coast", "beet trains"], "switch.size": "SMALL"},
    "3": {"common": {"section": "S4", "end": "a"}, "normal": {"section": "S1", "end": "b"}, "reverse": {"section": "S2", "end": "b"}, "switch.authorization": "CREW", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "beet trains"], "switch.size": "SMALL"}
   }
  },
  "Sargent": {
   "control point": true,
   "block": {
    "836T": {"track circuits": ["835T", "836T"]},
    "838T": {"track circuits": ["838T"]},
    "837T": {"track circuits": ["837T"]},
    "835T1": {"track circuits": ["835T1"]}
   },
   "irj": {
    "J1": {"left": {"at": "Corporal", "section": "S4", "end": "b"}, "right": {"section": "S1", "end": "a"}, "masts": ["833WA", "834EA"], "track circuits": ["835T"]},
    "J2": {"left": {"section": "S1", "end": "b"}, "masts": ["M1"], "right": {"switch": "SW1", "end": "normal"}},
    "J3": {"left": {"switch": "SW1", "end": "common"}, "right": {"section": "S2", "end": "a"}, "masts": ["M2"]},
    "J4": {"left": {"section": "S3", "end": "b"}, "right": {"switch": "SW1", "end": "reverse"}, "masts": ["M3"]},
    "J5": {"left": {"at": "Beet Loader", "section": "S4", "end": "b"}, "right": {"section": "S3", "end": "a"}}
   },
   "mast": {
    "833WA": {"kind": "PERMISSIVE", "direction": "left", "heads": 1},
    "834EA": {"kind": "PERMISSIVE", "direction": "right", "heads": 1},
    "M1": {"kind": "CONTROLLED", "signal": "SG1", "direction": "right", "heads": 1},
    "M2": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 1},
    "M3": {"kind": "CONTROLLED", "signal": "SG1", "direction": "right", "heads": 1, "form": "dwarf"}
   },
   "section": {
    "S1": {"a": {"irj": "J1", "end": "right"}, "b": {"irj": "J2", "end": "left"}, "tags": ["Coast", "main track", "T4"]},
    "S2": {"a": {"irj": "J3", "end": "right"}, "b": {"at": "Logan", "irj": "J1", "end": "left"}, "tags": ["Coast", "main track", "T4"]},
    "S3": {"a": {"irj": "J5", "end": "right"}, "b": {"irj": "J4", "end": "left"}, "tags": ["Coast", "beet trains"]}
   },
   "signal": {
    "SG1": {"signal.time": 2000}
   },
   "track circuit": {
    "836T": {"on": {"section": "S1"}, "detector": "current-sensing"},
    "838T": {"on": {"section": "S2"}, "detector": "current-sensing"},
    "837T": {"on": {"section": "S3"}, "detector": "current-sensing"},
    "835T": {"detector": "optical"},
    "835T1": {"detector": "current-sensing"}
   },
   "switch": {
    "SW1": {"common": {"irj": "J3", "end": "left"}, "normal": {"irj": "J2", "end": "right"}, "reverse": {"irj": "J4", "end": "right"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "beet trains", "main track"], "track circuits": ["835T1"], "switch.distance": 83.5}
   },
   "office": {
    "lamp": {
     "837TK": {"shows": {"track circuit": "837T"}}
    }
   }
  },
  "Logan": {
   "control point": true,
   "section": {
    "S1": {"a": {"irj": "J2", "end": "right"}, "b": {"at": "Aromas", "irj": "J1", "end": "left"}, "tags": ["Coast", "main track", "T7"]},
    "S2": {"a": {"irj": "J3", "end": "right"}, "b": {"at": "Aromas", "irj": "J3", "end": "left"}, "tags": ["Coast", "main track", "T8"]}
   },
   "switch": {
    "SW1": {"common": {"irj": "J1", "end": "right"}, "normal": {"irj": "J2", "end": "left"}, "reverse": {"irj": "J3", "end": "left"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"], "switch.size": "MEDIUM", "switch.distance": 89.5, "track circuits": ["895T1"]}
   },
   "irj": {
    "J1": {"left": {"at": "Sargent", "section": "S2", "end": "b"}, "right": {"switch": "SW1", "end": "common"}, "masts": ["M1"]},
    "J2": {"left": {"switch": "SW1", "end": "normal"}, "right": {"section": "S1", "end": "a"}, "masts": ["M2"]},
    "J3": {"left": {"switch": "SW1", "end": "reverse"}, "right": {"section": "S2", "end": "a"}, "masts": ["M3"]}
   },
   "mast": {
    "M1": {"kind": "CONTROLLED", "signal": "SG1", "direction": "right", "heads": 2},
    "M2": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 1},
    "M3": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 1}
   },
   "signal": {
    "SG1": {"signal.time": 2000}
   },
   "track circuit": {
    "895T1": {"detector": "current-sensing"},
    "896T": {"on": {"section": "S1"}, "detector": "current-sensing"},
    "897T": {"on": {"section": "S2"}, "detector": "current-sensing"}
   },
   "block": {
    "895T1": {"track circuits": ["895T1"]},
    "896T": {"track circuits": ["896T"]},
    "897T": {"track circuits": ["897T"]}
   }
  },
  "Aromas": {
   "location": {"line": "Coast", "location": "MP 90.64"},
   "control point": true,
   "section": {
    "S1": {"a": {"irj": "J2", "end": "right"}, "b": {"irj": "J5", "end": "left"}, "tags": ["Coast", "main track", "T7"]},
    "S3": {"a": {"irj": "J4", "end": "right"}, "b": {"irj": "J7", "end": "left"}, "tags": ["Coast", "main track", "T8"]},
    "S5": {"a": {"irj": "J6", "end": "right"}, "b": {"at": "Watsonville Junction", "irj": "J2", "end": "left"}, "tags": ["Coast", "main track", "T7"]},
    "S6": {"a": {"irj": "J8", "end": "right"}, "b": {"at": "Watsonville Yard", "irj": "J1", "end": "left"}, "tags": ["Coast", "main track", "T8"]}
   },
   "switch": {
    "SW1": {"common": {"irj": "J1", "end": "right"}, "normal": {"irj": "J2", "end": "left"}, "reverse": {"irj": "J9", "end": "left"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"], "switch.distance": 90.5, "switch.size": "MEDIUM", "track circuits": ["905T1"]},
    "SW2": {"common": {"irj": "J4", "end": "left"}, "normal": {"irj": "J3", "end": "right"}, "reverse": {"irj": "J9", "end": "right"}, "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"], "switch.size": "MEDIUM", "follows": "SW1", "switch.letter": "A", "track circuits": ["905T2"]},
    "SW3": {"common": {"irj": "J5", "end": "right"}, "normal": {"irj": "J6", "end": "left"}, "reverse": {"irj": "J10", "end": "left"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"], "switch.distance": 95.1, "switch.size": "MEDIUM", "track circuits": ["951T1"]},
    "SW4": {"common": {"irj": "J8", "end": "left"}, "normal": {"irj": "J7", "end": "right"}, "reverse": {"irj": "J10", "end": "right"}, "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"], "switch.size": "MEDIUM", "follows": "SW3", "switch.letter": "A", "track circuits": ["951T2"]}
   },
   "irj": {
    "J1": {"left": {"at": "Logan", "section": "S1", "end": "b"}, "right": {"switch": "SW1", "end": "common"}, "masts": ["M1"]},
    "J2": {"left": {"switch": "SW1", "end": "normal"}, "right": {"section": "S1", "end": "a"}, "masts": ["M2"]},
    "J3": {"left": {"at": "Logan", "section": "S2", "end": "b"}, "right": {"switch": "SW2", "end": "normal"}, "masts": ["M3"]},
    "J4": {"left": {"switch": "SW2", "end": "common"}, "right": {"section": "S3", "end": "a"}, "masts": ["M4"]},
    "J5": {"left": {"section": "S1", "end": "b"}, "right": {"switch": "SW3", "end": "common"}, "masts": ["M5"]},
    "J6": {"left": {"switch": "SW3", "end": "normal"}, "right": {"section": "S5", "end": "a"}, "masts": ["M6"]},
    "J7": {"left": {"section": "S3", "end": "b"}, "right": {"switch": "SW4", "end": "normal"}, "masts": ["M7"]},
    "J8": {"left": {"switch": "SW4", "end": "common"}, "right": {"section": "S6", "end": "a"}, "masts": ["M8"]},
    "J9": {"left": {"switch": "SW1", "end": "reverse"}, "right": {"switch": "SW2", "end": "reverse"}},
    "J10": {"left": {"switch": "SW3", "end": "reverse"}, "right": {"switch": "SW4", "end": "reverse"}}
   },
   "mast": {
    "M1": {"kind": "CONTROLLED", "signal": "SG1", "direction": "right", "heads": 2},
    "M2": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 1},
    "M3": {"kind": "CONTROLLED", "signal": "SG1", "direction": "right", "heads": 1},
    "M4": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 2},
    "M5": {"kind": "CONTROLLED", "signal": "SG2", "direction": "right", "heads": 2},
    "M6": {"kind": "CONTROLLED", "signal": "SG2", "direction": "left", "heads": 1},
    "M7": {"kind": "CONTROLLED", "signal": "SG2", "direction": "right", "heads": 1},
    "M8": {"kind": "CONTROLLED", "signal": "SG2", "direction": "left", "heads": 2}
   },
   "signal": {
    "SG1": {"signal.time": 2000},
    "SG2": {"signal.time": 2000}
   },
   "track circuit": {
    "905T1": {"detector": "current-sensing"},
    "905T2": {"detector": "current-sensing"},
    "951T1": {"detector": "current-sensing"},
    "951T2": {"detector": "current-sensing"},
    "906T": {"on": {"section": "S1"}, "detector": "current-sensing"},
    "907T": {"on": {"section": "S3"}, "detector": "current-sensing"},
    "952T": {"on": {"section": "S5"}, "detector": "current-sensing"},
    "950T": {"on": {"section": "S6"}, "detector": "current-sensing"}
   },
   "block": {
    "905T1": {"track circuits": ["905T1"]},
    "905T2": {"track circuits": ["905T2"]},
    "951T1": {"track circuits": ["951T1"]},
    "951T2": {"track circuits": ["951T2"]},
    "906T": {"track circuits": ["906T"]},
    "907T": {"track circuits": ["907T"]},
    "952T": {"track circuits": ["952T"]},
    "950T": {"track circuits": ["950T"]}
   }
  },
  "Watsonville Yard": {
   "location": {"line": "Coast", "location": "Watsonville Yard"},
   "control point": true,
   "edge": {
    "E1": {"name": "Watsonville Yard", "track": {"section": "S1", "end": "a"}, "tags": ["Coast", "yard"]},
    "E2": {"name": "Watsonville Yard", "track": {"section": "S2", "end": "a"}, "tags": ["Coast", "yard"]}
   },
   "section": {
    "S1": {"a": {"edge": "E1"}, "b": {"irj": "J3", "end": "right"}, "tags": ["Coast", "yard"]},
    "S2": {"a": {"edge": "E2"}, "b": {"irj": "J6", "end": "left"}, "tags": ["Coast", "yard"]},
    "S3": {"a": {"irj": "J2", "end": "right"}, "b": {"irj": "J4", "end": "left"}, "tags": ["Coast", "main track", "T8"]},
    "S4": {"a": {"irj": "J5", "end": "right"}, "b": {"at": "Watsonville Junction", "irj": "J4", "end": "left"}, "tags": ["Coast", "main track", "T8"]}
   },
   "switch": {
    "SW1": {"common": {"irj": "J1", "end": "right"}, "normal": {"irj": "J2", "end": "left"}, "reverse": {"irj": "J3", "end": "left"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"], "switch.distance": 95.3, "switch.size": "MEDIUM", "track circuits": ["953T1"]},
    "SW2": {"common": {"irj": "J5", "end": "left"}, "normal": {"irj": "J4", "end": "right"}, "reverse": {"irj": "J6", "end": "right"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "LH", "tags": ["Coast", "main track"], "switch.distance": 97.1, "switch.size": "MEDIUM", "track circuits": ["971T1"]}
   },
   "irj": {
    "J1": {"left": {"at": "Aromas", "section": "S6", "end": "b"}, "right": {"switch": "SW1", "end": "common"}, "masts": ["M1"]},
    "J2": {"left": {"switch": "SW1", "end": "normal"}, "right": {"section": "S3", "end": "a"}, "masts": ["M2"]},
    "J3": {"left": {"switch": "SW1", "end": "reverse"}, "right": {"section": "S1", "end": "b"}, "masts": ["M3"]},
    "J4": {"left": {"section": "S3", "end": "b"}, "right": {"switch": "SW2", "end": "normal"}, "masts": ["M4"]},
    "J5": {"left": {"switch": "SW2", "end": "common"}, "right": {"section": "S4", "end": "a"}, "masts": ["M5"]},
    "J6": {"left": {"section": "S2", "end": "b"}, "right": {"switch": "SW2", "end": "reverse"}, "masts": ["M6"]}
   },
   "mast": {
    "M1": {"kind": "CONTROLLED", "signal": "SG1", "direction": "right", "heads": 2},
    "M2": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 1},
    "M3": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 1, "form": "dwarf"},
    "M4": {"kind": "CONTROLLED", "signal": "SG2", "direction": "right", "heads": 1},
    "M5": {"kind": "CONTROLLED", "signal": "SG2", "direction": "left", "heads": 2},
    "M6": {"kind": "CONTROLLED", "signal": "SG2", "direction": "right", "heads": 1, "form": "dwarf"}
   },
   "signal": {
    "SG1": {"signal.time": 2000},
    "SG2": {"signal.time": 2000}
   },
   "track circuit": {
    "953T1": {"detector": "current-sensing"},
    "971T1": {"detector": "current-sensing"},
    "954T": {"on": {"section": "S3"}, "detector": "current-sensing"},
    "972T": {"on": {"section": "S4"}, "detector": "current-sensing"}
   },
   "block": {
    "953T1": {"track circuits": ["953T1"]},
    "971T1": {"track circuits": ["971T1"]},
    "954T": {"track circuits": ["954T"]},
    "972T": {"track circuits": ["972T"]}
   }
  },
  "Watsonville Junction": {
   "control point": true,
   "section": {
    "S1": {"a": {"at": "Castroville", "irj": "J1", "end": "left"}, "b": {"irj": "J1", "end": "right"}, "tags": ["Coast", "main track", "T9"]},
    "S2": {"tags": ["Coast", "main track", "T8"], "a": {"irj": "J5", "end": "right"}, "b": {"irj": "J7", "end": "left"}},
    "S3": {"tags": ["Coast", "main track", "T8"], "a": {"irj": "J8", "end": "right"}, "b": {"irj": "J3", "end": "left"}},
    "S4": {"tags": ["Coast", "Santa Cruz Branch"], "a": {"irj": "J6", "end": "right"}, "b": {"irj": "J10", "end": "left"}},
    "S5": {"tags": ["Coast", "Santa Cruz Branch"], "a": {"irj": "J9", "end": "left"}, "b": {"irj": "J11", "end": "left"}},
    "S6": {"tags": ["Coast", "Santa Cruz Branch"], "b": {"irj": "J12", "end": "right"}, "a": {"edge": "E1"}}
   },
   "switch": {
    "SW1": {"common": {"irj": "J1", "end": "left"}, "normal": {"irj": "J2", "end": "right"}, "reverse": {"irj": "J3", "end": "right"}, "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "LH", "tags": ["Coast", "main track"], "switch.distance": 97.9, "switch.size": "MEDIUM", "track circuits": ["979T1"]},
    "SW2": {"switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"], "switch.distance": 97.3, "switch.size": "MEDIUM", "common": {"irj": "J4", "end": "right"}, "normal": {"irj": "J5", "end": "left"}, "reverse": {"irj": "J6", "end": "left"}, "track circuits": ["973T1"]},
    "SW3": {"switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "LH", "tags": ["Coast", "main track"], "switch.distance": 97.5, "switch.size": "MEDIUM", "normal": {"irj": "J7", "end": "right"}, "common": {"irj": "J8", "end": "left"}, "reverse": {"irj": "J9", "end": "right"}, "track circuits": ["975T1"]},
    "SW4": {"switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "Santa Cruz Branch"], "switch.distance": 97.7, "switch.size": "MEDIUM", "normal": {"irj": "J10", "end": "right"}, "reverse": {"irj": "J11", "end": "right"}, "common": {"irj": "J12", "end": "left"}, "track circuits": ["977T1"]}
   },
   "irj": {
    "J1": {"left": {"switch": "SW1", "end": "common"}, "right": {"section": "S1", "end": "b"}, "masts": ["M1"]},
    "J2": {"left": {"at": "Aromas", "section": "S5", "end": "b"}, "right": {"switch": "SW1", "end": "normal"}, "masts": ["M2"]},
    "J3": {"left": {"section": "S3", "end": "b"}, "right": {"switch": "SW1", "end": "reverse"}, "masts": ["M3"]},
    "J4": {"left": {"at": "Watsonville Yard", "section": "S4", "end": "b"}, "right": {"switch": "SW2", "end": "common"}, "masts": ["M4"]},
    "J5": {"left": {"switch": "SW2", "end": "normal"}, "right": {"section": "S2", "end": "a"}, "masts": ["M5"]},
    "J6": {"left": {"switch": "SW2", "end": "reverse"}, "right": {"section": "S4", "end": "a"}, "masts": ["M6"]},
    "J7": {"left": {"section": "S2", "end": "b"}, "right": {"switch": "SW3", "end": "normal"}, "masts": ["M7"]},
    "J8": {"left": {"switch": "SW3", "end": "common"}, "right": {"section": "S3", "end": "a"}, "masts": ["M8"]},
    "J9": {"left": {"section": "S5", "end": "a"}, "right": {"switch": "SW3", "end": "reverse"}, "masts": ["M9"]},
    "J10": {"left": {"section": "S4", "end": "b"}, "right": {"switch": "SW4", "end": "normal"}, "masts": ["M10"]},
    "J11": {"left": {"section": "S5", "end": "b"}, "right": {"switch": "SW4", "end": "reverse"}, "masts": ["M11"]},
    "J12": {"left": {"switch": "SW4", "end": "common"}, "right": {"section": "S6", "end": "b"}, "masts": ["M12"]}
   },
   "mast": {
    "M1": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 2},
    "M2": {"kind": "CONTROLLED", "signal": "SG1", "direction": "right", "heads": 1},
    "M3": {"kind": "CONTROLLED", "signal": "SG1", "direction": "right", "heads": 1},
    "M4": {"kind": "CONTROLLED", "signal": "SG2", "direction": "right", "heads": 2},
    "M5": {"kind": "CONTROLLED", "signal": "SG2", "direction": "left", "heads": 1},
    "M6": {"kind": "CONTROLLED", "signal": "SG2", "direction": "left", "heads": 1, "form": "dwarf"},
    "M7": {"kind": "CONTROLLED", "signal": "SG3", "direction": "right", "heads": 1},
    "M8": {"kind": "CONTROLLED", "signal": "SG3", "direction": "left", "heads": 2},
    "M9": {"kind": "CONTROLLED", "signal": "SG3", "direction": "right", "heads": 1, "form": "dwarf"},
    "M10": {"kind": "CONTROLLED", "signal": "SG4", "direction": "right", "heads": 1},
    "M11": {"kind": "CONTROLLED", "signal": "SG4", "direction": "right", "heads": 1},
    "M12": {"kind": "CONTROLLED", "signal": "SG4", "direction": "left", "heads": 2}
   },
   "signal": {
    "SG1": {"signal.time": 2000},
    "SG2": {"signal.time": 2000},
    "SG3": {"signal.time": 2000},
    "SG4": {"signal.time": 2000}
   },
   "track circuit": {
    "979T1": {"detector": "current-sensing"},
    "980T": {"on": {"section": "S1"}, "detector": "current-sensing"},
    "973T1": {"detector": "current-sensing"},
    "975T1": {"detector": "current-sensing"},
    "977T1": {"detector": "current-sensing"},
    "974T": {"on": {"section": "S2"}, "detector": "current-sensing"},
    "976T": {"on": {"section": "S3"}, "detector": "current-sensing"},
    "973T": {"on": {"section": "S4"}, "detector": "current-sensing"},
    "975T": {"on": {"section": "S5"}, "detector": "current-sensing"},
    "978T": {"on": {"section": "S6"}, "detector": "current-sensing"}
   },
   "block": {
    "979T1": {"track circuits": ["979T1"]},
    "980T": {"track circuits": ["980T"]},
    "973T1": {"track circuits": ["973T1"]},
    "975T1": {"track circuits": ["975T1"]},
    "977T1": {"track circuits": ["977T1"]},
    "974T": {"track circuits": ["974T"]},
    "976T": {"track circuits": ["976T"]},
    "973T": {"track circuits": ["973T"]},
    "975T": {"track circuits": ["975T"]},
    "978T": {"track circuits": ["978T"]}
   },
   "edge": {
    "E1": {"name": "Santa Cruz", "track": {"section": "S6", "end": "a"}, "tags": ["Coast", "Santa Cruz Branch"]}
   }
  },
  "Castroville": {
   "switch": {
    "SW1": {"switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"], "switch.distance": 106.7, "switch.size": "MEDIUM", "common": {"irj": "J1", "end": "right"}, "normal": {"irj": "J2", "end": "left"}, "reverse": {"irj": "J3", "end": "left"}, "track circuits": ["1067T1"]},
    "SW2": {"switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "LH", "tags": ["Coast", "main track"], "switch.distance": 108.1, "switch.size": "MEDIUM", "normal": {"irj": "J4", "end": "right"}, "reverse": {"irj": "J5", "end": "right"}, "common": {"irj": "J6", "end": "left"}, "track circuits": ["1081T1"]},
    "SW3": {"switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"], "switch.distance": 108.3, "switch.size": "MEDIUM", "common": {"irj": "J7", "end": "right"}, "normal": {"irj": "J8", "end": "left"}, "reverse": {"irj": "J9", "end": "left"}, "track circuits": ["1083T1"]}
   },
   "section": {
    "S1": {"tags": ["Coast", "main track", "T9"], "a": {"irj": "J2", "end": "right"}, "b": {"irj": "J4", "end": "left"}},
    "S2": {"tags": ["Coast", "siding"], "name": "Siding", "a": {"irj": "J3", "end": "right"}, "b": {"irj": "J5", "end": "left"}},
    "S3": {"tags": ["Coast", "main track", "T9"], "a": {"irj": "J6", "end": "right"}, "b": {"irj": "J7", "end": "left"}},
    "S4": {"tags": ["Coast", "main track", "T9"], "b": {"irj": "J8", "end": "right"}, "a": {"edge": "E1"}},
    "S5": {"tags": ["Coast", "Monterey Branch"], "b": {"irj": "J9", "end": "right"}, "a": {"edge": "E2"}}
   },
   "irj": {
    "J1": {"left": {"at": "Watsonville Junction", "section": "S1", "end": "a"}, "right": {"switch": "SW1", "end": "common"}, "masts": ["M1"]},
    "J2": {"left": {"switch": "SW1", "end": "normal"}, "right": {"section": "S1", "end": "a"}, "masts": ["M2"]},
    "J3": {"left": {"switch": "SW1", "end": "reverse"}, "right": {"section": "S2", "end": "a"}, "masts": ["M3"]},
    "J4": {"left": {"section": "S1", "end": "b"}, "right": {"switch": "SW2", "end": "normal"}, "masts": ["M4"]},
    "J5": {"left": {"section": "S2", "end": "b"}, "right": {"switch": "SW2", "end": "reverse"}, "masts": ["M5"]},
    "J6": {"left": {"switch": "SW2", "end": "common"}, "right": {"section": "S3", "end": "a"}, "masts": ["M6"]},
    "J7": {"left": {"section": "S3", "end": "b"}, "right": {"switch": "SW3", "end": "common"}, "masts": ["M7"]},
    "J8": {"left": {"switch": "SW3", "end": "normal"}, "right": {"section": "S4", "end": "b"}, "masts": ["M8"]},
    "J9": {"left": {"switch": "SW3", "end": "reverse"}, "right": {"section": "S5", "end": "b"}, "masts": ["M9"]}
   },
   "mast": {
    "M1": {"kind": "CONTROLLED", "signal": "SG1", "direction": "right", "heads": 2},
    "M2": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 1},
    "M3": {"kind": "CONTROLLED", "signal": "SG1", "direction": "left", "heads": 1, "form": "dwarf"},
    "M4": {"kind": "CONTROLLED", "signal": "SG2", "direction": "right", "heads": 1},
    "M5": {"kind": "CONTROLLED", "signal": "SG2", "direction": "right", "heads": 1, "form": "dwarf"},
    "M6": {"kind": "CONTROLLED", "signal": "SG2", "direction": "left", "heads": 2},
    "M7": {"kind": "CONTROLLED", "signal": "SG3", "direction": "right", "heads": 2},
    "M8": {"kind": "CONTROLLED", "signal": "SG3", "direction": "left", "heads": 1},
    "M9": {"kind": "CONTROLLED", "signal": "SG3", "direction": "left", "heads": 1}
   },
   "signal": {
    "SG1": {"signal.time": 2000},
    "SG2": {"signal.time": 2000},
    "SG3": {"signal.time": 2000}
   },
   "edge": {
    "E1": {"name": "Salinas", "track": {"section": "S4", "end": "a"}, "tags": ["Coast", "main track"]},
    "E2": {"name": "Monterey", "track": {"section": "S5", "end": "a"}, "tags": ["Coast", "Monterey Branch"]}
   },
   "track circuit": {
    "1067T1": {"detector": "current-sensing"},
    "1081T1": {"detector": "current-sensing"},
    "1083T1": {"detector": "current-sensing"},
    "1068T": {"on": {"section": "S1"}, "detector": "current-sensing"},
    "1069T": {"on": {"section": "S2"}, "detector": "current-sensing"},
    "1082T": {"on": {"section": "S3"}, "detector": "current-sensing"},
    "1084T": {"on": {"section": "S4"}, "detector": "current-sensing"},
    "1085T": {"on": {"section": "S5"}, "detector": "current-sensing"}
   },
   "block": {
    "1067T1": {"track circuits": ["1067T1"]},
    "1081T1": {"track circuits": ["1081T1"]},
    "1083T1": {"track circuits": ["1083T1"]},
    "1068T": {"track circuits": ["1068T"]},
    "1069T": {"track circuits": ["1069T"]},
    "1082T": {"track circuits": ["1082T"]},
    "1084T": {"track circuits": ["1084T"]},
    "1085T": {"track circuits": ["1085T"]}
   }
  }
 }
}
```

</details>

[The example file](examples/corporal.design.json) holds the same layout and places, with the railroads, the rulebooks, the office, the field units, the processors and the derived part. `prototypes/fileform2/corporal.py` prints it here.

## 3. The Fields

| Kind | What a record states | Section |
| :--- | :--- | :--- |
| `subdivision` | What differs from the layout, its method of operation, and its lines | 3.1 |
| `line` | Its locations and its stations, and what holds along it | 3.2 to 3.5 |
| `section` | What its two ends meet, its length and its class | 3.7 |
| `switch` | What its three ends meet, and who may move the points | 3.8 |
| `derail` | What its two ends meet, and the switch that it follows | 3.9 |
| `crossing` | What the four ends of its two tracks meet | 3.10 |
| `irj` | An insulated joint: what is on each side, and the masts there | 3.11 |
| `joint` | A joint that is not insulated: what is on each side | 3.11 |
| `edge` | Where the layout's track stops, and what is beyond | 3.12 |
| `track circuit` | One detector, and where it stands | 3.13 |
| `block` | The track circuits that the signals read and the dispatcher sees as one | 3.13 |
| `signal` | The time of one signal | 3.14 |
| `mast` | Its kind, its signal, its direction and its heads | 3.15 |
| `maintainer call` | The house where a call lamp stands | 3.16 |
| `train order` | The faces of a train order signal | 3.26 |
| `ladder` | Where a ladder starts | 3.27 |
| `house` | Where a bungalow stands | 3.17 |
| `sign` | What a sign is for, the direction that it faces, and where it stands | 3.29 |
| A tag, a layer, a group, a recipe | What the designer sorts and shows the design by | 3.28 |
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
| name | A string that names a thing for people, or an entry of a catalog or of [Parts](Parts.md). | `"SPCoast"` |
| ID | A string that identifies a thing (2.2). | `"830"`, `"T1"` |
| text | A string for people to read. | `"Westbound Main"` |
| distance | How far a point is from the origin of its line, a number with the decimals that the designer states. A view shows tenths. An ID made from a distance takes its whole part and its tenths (3.1). | `83.0`, `46.34` |
| side | `"left"` or `"right"`. Along a line, left is toward decreasing distances, unless the line says otherwise (3.2). At a joint or a crossing it is one of the two sides of that thing, below. | `"left"` |
| point | A location of a line, or a thing that is at one (4.4). | `{"station": "Corporal"}` |
| reference to ... | Section 4.1. | `"830"`, `{"irj": "J3", "end": "right"}` |
| connection | What an end meets (4.2). | `{"switch": "829", "end": "common"}` |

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
([Data Model](DataModel.md#42-an-object-owns-its-facts-and-its-logic) 4.2). A program that gives a thing another ID changes the ID and every reference to it in one step.

**An ID is what a reference names, and a name is what people call the thing.** Most things are called by their ID. A switch that
states a distance, its followers, its signal and the controlled masts of that signal have a name that the deriver gives
(`derived`, 2.4; [Data Model](DataModel.md#where-a-thing-is-installed) 3.4), and an ID that says nothing: `SW1`, `SG1`, `M1`.

**Every record with an ID can state these fields**, and the tables below do not repeat them. A station takes its name from its
location. An equation, an assignment, a DTC block, a track of a speed band, an ignored finding, an entry of a railroad, an element,
a device and a board have no ID, and state none of these fields. The `name` of a DTC block is a field of its own (3.4):

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"829": {
 "name": "West switch",
 "tags": ["Coast", "main track"],
 "layer": "notes"
}
```

</td><td>

**`name`** · text · Optional · Default: none<br>
A label: what people call the thing. Nothing refers to it. A view shows the ID where a record states no name.

**`tags`** · list of text, each the word of a tag of the layout, or the ID of a line or of a main track (3.28), unordered · Optional · Default: none<br>
What the thing is, or belongs to ([`Cluster:TAGS`](DataModelObjects.md#clustertags)). `"main track"` is the factory tag, and `"Coast"` is the tag of a line. `"T1"` is the tag of a main track (3.4).

**`layer`** · ID of a layer of the layout (3.28) · Optional · Default: none<br>
What a view draws the thing on ([`Object:LAYER`](DataModelObjects.md#38-objectlayer)). *Proposed, and not yet ruled:* an object states one layer at most.

</td></tr>
</table>

**Main track carries the tag `main track`.** A section, a switch, a derail, a crossing and an edge can carry it
([`Object:TAG`](DataModelObjects.md#35-objecttag)).

**A thing of track states its line by a tag**: a section, a switch, a derail, a crossing and an edge each carry the
tag of their line, whose word is the ID of the line ([`Object:LINE`](DataModelObjects.md#27-objectline)). `main track` beside it says whose main track the
thing is. A crossing where two lines cross carries the tags of both. A thing of track that carries no line's tag is a finding, and so is
a section or a switch that carries the tags of two lines.

**A section states its main track by a tag** as well, whose word is the ID of a main track of a band (3.4). A section that carries the IDs of two is a finding.

### 3.1 `layout` and `subdivision`

The layout's head and its locations and stations (3.2, 3.3) are level 0, the givens and druthers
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
"railroad": "SP",
"region": "Coast Line",
"era": "1992",
```

</td><td>

**`railroad`** · ID of a railroad (3.24) · Optional · Default: not known<br>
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

**`mast family`** · `COLOR_LIGHT` or `POSITION_LIGHT` · Optional · Default: the family that the railroad's entries give up to the era (3.24), where they give one<br>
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
The settings that hold for every processor of the layout. It is written after `preferences`.

</td></tr>
<tr valign="top"><td>

```js
"disabled checks":
 ["dark crossover under CTC"],
"ignored findings": [
 {"check":
   "crew switch on CTC main track",
  "item": {"at": "Corporal",
   "switch": "829"},
  "reason": "A stand-in for now"}
]
```

</td><td>

**`disabled checks`** · list of IDs of validation checks, unordered · Optional · Default: none, so every check is enabled *(proposed)*<br>
The checks that are not run ([`Object:VALIDATION_CHECK`](DataModelObjects.md#36-objectvalidation_check)).

**`ignored findings`** · list of ignored findings, unordered · Optional · Default: none<br>
The findings that the designer has accepted as exceptions ([`Object:FINDING`](DataModelObjects.md#37-objectfinding)).

**`check`** · ID of a validation check · Required<br>
The check that gives the finding.

**`item`** · reference (4.1), with `at` where the object is at a place · Required<br>
The object that the finding is about.

**`reason`** · text · Optional · Default: none<br>
Why the designer accepts it.

The IDs of the checks here are illustrative. *Proposed, and not yet ruled:* the layout has the two lists, and a subdivision has
none of its own.

</td></tr>
<tr valign="top"><td>

```js
"tag table": { },
"layer table": { },
"groups": { },
"recipes": { }
```

</td><td>

The tags, the layers and the recipes of the layout (3.28). *Proposed, and not yet ruled:* its groups.

</td></tr>
</table>

A fact says what the railroad is. A preference says how this designer likes things to be filled in. Studio and the
importers write what follows from a preference on the things themselves, and every other program reads the things:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"preferences": {
 "switch names": "milepost"
}
```

</td><td>

**`switch names`** · `"milepost"` or `"milepost, even"` · Optional · Default: none<br>
Whether the number that the distance of a switch gives (3.8) is odd, `"milepost"`, or even, `"milepost, even"`, as on
a railroad that numbers its signals odd. A switch whose number is of the other kind is a finding. A design tool gives a
crew's switch the least odd number that the place has not used: `1`, `3`, `5`.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"main track numbers": "top down",
"trains keep to": "right",
"new track": "dark",
"speed limits": "stated"
```

</td><td>

**`main track numbers`** · `"top down"` or `"bottom up"` · Optional · Default: `"top down"`<br>
How the names are numbered that Studio gives to the main tracks of a band (3.4).

**`trains keep to`** · side · Optional · Default: `"right"`<br>
The side that gives each track of double track its current of traffic (3.4).

**`new track`** · `"detected"` or `"dark"` · Optional · Default: `"detected"`<br>
Whether Studio gives a track circuit to track that the designer places (3.13).

**`speed limits`** · `"stated"`, `"track class"` or `"none"` · Optional · Default: `"stated"`<br>
Which speed limits the generated logic and the simulation use. `"stated"`: the `passenger speed` and
`freight speed` bands of a line (3.4) and the speeds of a switch (3.8), and the track class where none of them states one. `"track class"`: the class alone; the stated
speeds stay in the file as facts of the prototype, and a view shows them. `"none"`: no limit by speed.

</td></tr>
</table>

The key of the preference for the unit of distance is open ([Roadmap](Roadmap.md) 6, item 26).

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

**`method`** · object: `is`, as in a band (3.4) · Optional · Default: none<br>
The method of operation where no band of a line states one. Main track that neither it nor a band covers is a finding.

</td></tr>
<tr valign="top"><td>

```js
 "office": "SouthCTC",
```

</td><td>

**`office`** · ID of an office (3.18) · Optional · Default: the only office of the layout<br>
The office that has every station of this subdivision, where no assignment of a line says otherwise (3.4).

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
"kind": "branch",
"region": "Division B",
"directions":
 {"left": "South", "right": "North"},
```

</td><td>

**`kind`** · text · Optional · Default: none<br>
*Proposed, and not yet ruled.* A label that says what the railroad calls this subdivision, such as `"branch"`, `"industrial lead"` or `"yard"`. No logic reads it.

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

Here the second subdivision has its own region, its own preference and its own method:

```json
"layout": {
 "name": "Two Divisions",
 "rulebook": "GCOR",
 "preferences": {"switch names": "milepost"},
 "subdivision": {
  "Division A": {
   "method": {"is": "CTC"}, "office": "Machine A",
   "line": {"A": {"locations": [{"id": "X", "distance": 4.1}, {"id": "Y", "distance": 9.7}], "stations": {"X": {}, "Y": {}}}}
  },
  "Division B": {
   "region": "Division B",
   "preferences": {"new track": "dark"},
   "method": {"is": "TWC"},
   "line": {"B": {"locations": [{"id": "Y", "distance": 112.0}, {"id": "Z", "distance": 118.3}], "stations": {"Y": {}, "Z": {}}}}
  }
 }
}
```

### 3.2 `line`

[Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3 says what a line is, and [`Object:LINE`](DataModelObjects.md#27-objectline) says what it contains.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"locations": [
 {"id": "Corporal",
  "distance": 83.0},
 {"id": "Watsonville Junction",
  "distance": 97.3}
],
"stations": {
 "Corporal": {},
 "Watsonville Junction": {}
},
```

</td><td>

**`locations`** · list of locations (3.3), ordered as the distances rise · Optional · Default: none<br>
The named points of the line.

**`stations`** · object: ID to station (3.3) · Optional · Default: none<br>
The bare timetable of the line.

</td></tr>
<tr valign="top"><td>

```js
"mains": {
 "M3":
  {"from": {"at": "Corporal",
    "switch": "829"},
   "to": {"at": "Logan",
    "switch": "895"},
   "main tracks": [{"id": "T3"}]}
}
```

</td><td>

**`mains`** · object: ID to band (3.4) · Optional · Default: nothing stated<br>
The main tracks, how they are used, and where.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"distances rise to": "left",
```

</td><td>

**`distances rise to`** · side · Optional · Default: `"right"`<br>
The side toward which the distances of this line increase.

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
"method": { },
"passenger speed": { },
"freight speed": { },
"office": [ ],
"annotations": { }
```

</td><td>

**`equations`** · list of equations, ordered along the line · Optional · Default: none<br>
Where the count of distance steps.

**`method`** · object: ID to band (3.4) · Optional · Default: the subdivision's method (3.1)<br>
The method of operation, and where.

**`passenger speed`** · object: ID to speed band (3.4) · Optional · Default: the limit of the track class<br>
The timetable's speed limits for passenger trains, and where.

**`freight speed`** · object: ID to speed band (3.4) · Optional · Default: the limit of the track class<br>
The timetable's speed limits for freight trains, and where.

**`office`** · list of assignments (3.4), unordered · Optional · Default: the subdivision's (3.1)<br>
Which stations each office has.

**`annotations`** · object: ID to annotation (3.5) · Optional · Default: none<br>
What a view draws along the line.

</td></tr>
</table>

The line does not list its track. Its track is every thing of track that carries its tag, the ID of the line (3.0), and it runs to its
edges (3.12). Its main track is what carries the tag `main track` beside it. A line with no such track has no main track.

**An equation** joins two counts of distance on one line ([Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3).
The line continues through it, with its stations and its bands. This is the Coast's, between Lick and Capitol:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"locations": [
 {"id": "Lick", "distance": 50.9},
 {"id": "Capitol", "distance": 52.4}
],
```

</td><td>

The locations on each side, each with its own distance.

</td></tr>
<tr valign="top"><td>

```js
"equations": [
 {"after": "Lick",
  "left": 50.94,
  "right": 51.64}
]
```

</td><td>

**`after`** · ID of a station of the line · Required<br>
The last station before it, in the order of the line.

**`left`** · distance · Required<br>
The distance of the point by the count on its left.

**`right`** · distance · Required<br>
The distance of the same point by the count on its right.

</td></tr>
</table>

Lick and Capitol are 0.8 miles apart: 0.04 to the equation, and 0.76 beyond it.

Two lines can count in opposite directions. The one whose distances rise to the left states
`"distances rise to": "left"`, and left is the same way on both.

### 3.3 A location, a station and a platform

**A location** is a named point of a line ([`Object:LOCATION`](DataModelObjects.md#28-objectlocation)). Whatever needs a point refers to one (4.4).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"locations": [
 {"id": "San Jose",
  "name": "San Jose Diridon",
  "distance": 46.9},
 {"id": "Tamien",
  "distance": 48.5}
]
```

</td><td>

**`id`** · ID · Required<br>
What identifies the location on its line. The file always holds it: Studio writes it where the designer states none.

**`distance`** · distance · Optional · Default: none<br>
How far it is from the origin of the line.

</td></tr>
</table>

**The order of the list is the order of the locations along the line**, and so it is the order of the stations. The first
location is at the end where the distances are least, and the distances rise along the list, except across an equation. A
location whose distance is less than that of the one before it, on the same side of every equation, is a finding. Two with one distance are
one point.

**A station** is an item of the timetable, at a location ([`Object:STATION`](DataModelObjects.md#29-objectstation)). Its key is the ID of its location, which
gives it its name and its distance:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"stations": {
 "Corporal": {},
 "Tamien": {
  "service": "passenger",
  "platforms": { }
 }
}
```

</td><td>

**`service`** · `"passenger"`, `"freight"` or `"both"` · Optional · Default: none<br>
What the station serves: passenger trains stop here, freight is received here, or both. A station that states none is a
name of the timetable with no agency.

**`platforms`** · object: ID to platform, below · Optional · Default: none<br>
Its platforms.

</td></tr>
</table>

A station states no `name` of its own. A key that is the ID of no location of the line is a finding. The station of a junction is listed under each of its lines,
at a location of each, and it is one station. Which of the lines states its other fields is open
([Roadmap](Roadmap.md) 6, item 26).

**A platform** stands beside one section or between two ([`Object:PLATFORM`](DataModelObjects.md#30-objectplatform)):

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"platforms": {
 "P1": {
  "sections": [
   {"at": "Mack", "section": "S1"},
   {"at": "Mack", "section": "S2"}],
  "length": 989}
}
```

</td><td>

**`sections`** · list of one or two references to sections, each with `at`, unordered · Expected<br>
The sections that it serves.

**`length`** · whole number, scale feet · Optional · Default: not known<br>
How long it is as built. The section is longer: the engine stands beyond the platform.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"P2": {
 "sections": [
  {"at": "Gilroy", "section": "S4"}],
 "length": 600,
 "side": "left",
 "location": "Gilroy depot"}
```

</td><td>

**`side`** · side · Expected where it serves one section<br>
The side of the section where it stands, looking toward rising distance.

**`location`** · reference to a location (4.4) · Optional · Default: that of its station<br>
Its centerline. Half its length lies on each side.

</td></tr>
</table>

### 3.4 A band

A band is what holds from one point of a line to another ([`Object:BAND`](DataModelObjects.md#18-objectband)). Each
function has a list of its own (owner, 2026-12-21), and in the file each list is an object with its bands by ID:

| In the list | A band states |
| :--- | :--- |
| `mains` | The stretch and its main tracks, each with its current of traffic where it has one. |
| `method` | The stretch, the method (`is`), and its `DTC blocks` where it is DTC. |
| `passenger speed` | The stretch, and the limit for passenger trains (`limit`). *A reading of the chart, and not yet ruled:* or a limit for each track (`tracks`). |
| `freight speed` | The stretch, and the limit for freight trains (`limit`). *A reading of the chart, and not yet ruled:* or a limit for each track (`tracks`). |

A design states `mains` and `method` from level 1 on, and the two speeds from level 2 on ([Data Model](DataModel.md#32-the-graph-has-four-levels) 3.2).

**The stretch is what every band states**: two limits on the line. The band covers every track of the line
between the two. At this point it seems correct that naming one of several edges at one location chooses no track (owner, 2026-12-24).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"mains": {
 "M3":
  {"from": {"at": "Corporal",
    "switch": "829"},
   "to": {"at": "Logan",
    "switch": "895"},
```

</td><td>

**`from`** · limit, below · Required<br>
Where the band begins: the end with the lesser distance.

**`to`** · limit, below · Required<br>
Where it ends.

</td></tr>
</table>

The list that the band is in says what a limit can be. Each is written as 4.4 shows:

| The band | It begins and ends at |
| :--- | :--- |
| `mains` | A switch, where one track becomes two, an edge (3.12), or a location (3.3). |
| `passenger speed`, `freight speed` | A switch, an edge, a mast or a sign (3.29). *Open:* a location where none of them stands ([Roadmap](Roadmap.md) 6, item 26). The deriver takes one. |
| `method` *(proposed, and not yet ruled)* | A location, or a thing that is at one: a station, a switch, a derail, a crossing, an insulated joint, a mast or an edge. |

At this point it seems correct that the designer states a location where no thing of track stands at the beginning or the end of the line, or
several do, and that the band names it: `{"location": "Shark"}` (owner, 2026-12-24). A band stays as it is stated, and the designer adjusts it as the layout
grows. A limit that names a location or a thing of another line is a finding.

Whether a limit at another kind of thing is a finding or an error of form is open ([Roadmap](Roadmap.md) 6, item 26).

**A band states the fields of its list and no others.** A field of another list, such as `DTC blocks` in a band of `mains`, is an error of form (5.2).

**A band of `mains` lists main tracks, and a band of `method` states a word.** Each holds for every main track of its stretch:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"mains": {
 "M2":
  {"from": {"at": "Luchessa",
    "switch": "783"},
   "to": {"at": "Corporal",
    "switch": "829"},
   "main tracks": [
    {"id": "T1", "name": "Main 1",
     "current of traffic": "right"},
    {"id": "T2", "name": "Main 2",
     "current of traffic": "left"}]}
},
```

</td><td>

**`main tracks`** · list of main tracks, unordered · Optional · Default: the band states none of them<br>
The main tracks of the band. At this point it seems correct that the list says how many there are, that an empty list says that there is none, and that the
band has no kind (owner, 2026-12-25). Which of them is on top is where the sections that carry its ID are drawn.

**`id`** of a main track · ID · Required<br>
What a reference to the main track holds, and the tag that its sections carry. At this point it seems correct that it names one track, and that the same ID in two bands of the line is the same track, which runs in both (owner, 2026-12-25). Another main track has another ID, and can have the same name.

**`name`** of a main track · text · Optional · Default: none<br>
Its label.

The keys `main tracks`, `id` and `name` are *proposed, and not yet ruled*.

**`current of traffic`** of a main track · side · Optional · Default: none, and trains run on it in both directions<br>
The way that trains run on it ([`Object:BAND`](DataModelObjects.md#18-objectband)). At this point it seems correct that each entry states its own, that automatic signals protect only that direction, and that a
move against it needs the dispatcher's authority (owner, 2026-12-25). At this point it seems correct that two bands that list one main track state the same
current for it, or none (owner, 2026-12-26). At this point it seems correct that the side is `left` or `right`, and that the directions of the timetable (3.1) give the words that a view prints (owner, 2026-12-25).

</td></tr>
<tr valign="top"><td>

```js
"method": {"is": "CTC"}
```

</td><td>

**`is`** · one of the words below · Expected<br>
The method of operation. This is the subdivision's (3.1). A band of `method` states a stretch that differs, with `from`, `to` and an `is` of its own.

</td></tr>
</table>

**Each section of a main track carries its ID in `tags`** ([`Object:BAND`](DataModelObjects.md#18-objectband)). These are two sections of the band `M2` above, at Luchessa:

```json
"S1": {"a": {"switch": "783", "end": "normal"}, "b": {"at": "Carnadero", "switch": "797", "end": "common"}, "tags": ["Coast", "main track", "T2"]},
"S2": {"a": {"switch": "783", "end": "reverse"}, "b": {"at": "Corporal", "switch": "829", "end": "reverse"}, "tags": ["Coast", "main track", "T1"]}
```

Exchanging the two values of `name` in the band exchanges the names of the two tracks. A section has the current of traffic of the main track whose ID it carries,
and one that carries none has no current of traffic. The band's entry defines the ID, and
a main track whose ID no section carries is valid.

No check compares the number of entries in `main tracks` with the track.

**The words for a method** are `"TT&TO"`, `"DTC"`, `"TWC"`, `"CTC"` and `"Yard Limits"`.
[Background](Background.md#52-authority-and-methods-of-operation) 5.2 says what each is.

A reader keeps a method that it does not know, and reports a warning.

**A speed band states the timetable's limit.** With `limit` it holds for every main track of its stretch:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"passenger speed": {
 "V1":
  {"from": {"at": "Morgan Hill South",
    "switch": "701"},
   "to": {"at": "Gilroy",
    "switch": "769"},
   "limit": 79}
},
```

</td><td>

**`limit`** · whole number, mph · Optional · Default: what the preference `speed limits` gives (3.1): the limit of the track class, or none<br>
The limit for a passenger train in `passenger speed`, and for a freight train in `freight speed`.

</td></tr>
<tr valign="top"><td>

```js
"freight speed": {
 "V2":
  {"from": {"at": "Mack",
    "switch": "481"},
   "to": {"at": "Michael",
    "switch": "485"},
   "tracks": [
    {"track": "T6", "limit": 35},
    {"track": "T7", "limit": 35},
    {"track": {"at": "Mack",
      "section": "S1"},
     "limit": 20}]}
}
```

</td><td>

**`tracks`** · list of tracks with their limits, unordered · Optional · Default: every main track of the stretch<br>
The tracks that the band holds for. *A reading of the chart, and not yet ruled:* a speed band states a limit for each track that
it lists, and the track can also be one that is not main track, such as a siding. `track` and its `limit` are part of that reading.

**`track`** · reference to a main track of a `mains` band of the line, or to a section, with `at` · Required<br>
The track. `T6` and `T7` here are main tracks of the band of `mains` there. *A reading of the chart, and not yet ruled.*

**`limit`** of a track · whole number, mph · Required<br>
The limit on that track. The limit `0` says that no train of that kind runs there. *A reading of the chart, and not yet ruled.*

</td></tr>
</table>

The limits of these bands and the points where they begin and end are illustrative. A stretch where the limits for both kinds
of train are 35 is written twice, once in each list. Where no band states a limit,
the track class gives it ([Data Model](DataModel.md#speed) 3.4).

**Two bands of one list that share a stretch on one track are a finding on each.** The designer ends one band where the
next begins: bands that meet at a point share no stretch. A band whose `from` lies past its `to` is a finding.

**An assignment gives stations to an office.** It is stated beside the bands, in the list `office` of a line
([Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3):

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"office": [
 {"from": "Lick", "to": "Luchessa",
  "is": "NorthCTC"},
 {"from": "Carnadero",
  "to": "Watsonville Junction",
  "is": "SouthCTC"}
]
```

</td><td>

**`from`**, **`to`** · ID of a station of the line · Required<br>
The first station and the last, both included, in the order of the line.

**`is`** · ID of an office (3.18) · Required<br>
The office.

</td></tr>
</table>

A station is in one assignment at most, and one with nothing that the dispatcher controls is in none. The split between two offices lies in the signaled track between the
last station of the one and the first of the other. A layout with one office states no assignment, and that office has
every station with something that the dispatcher controls. At this point it seems correct that nothing in the file says how many dispatchers there are (owner, 2026-12-26).

**A stretch of DTC is one band, and lists its blocks:**

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"method": {
 "A2":
  {"from": {"location":
    "Carnadero"},
   "to": {"at": "Hollister",
    "edge": "E1"},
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
     "from": {"location": "Limit 1"}},
    {"name": "Hollister",
     "from": {"location": "Limit 2"}}
   ]}
}
```

</td><td>

**`name`** · text · Expected<br>
The name by which the dispatcher grants it.

**`from`** · a location, or a thing other than a station that is at one (4.4) · Required<br>
Where it begins: the end with the lesser distance.

**`to`** · as `from` · Optional · Default: where the next block begins, or else where the band ends<br>
Where it ends.

</td></tr>
</table>

A block without `to` ends where the next one begins. Whether an equation, an assignment and a DTC block have an ID is open
([Roadmap](Roadmap.md) 6, item 26).

**Two subdivisions.** [Data Model](DataModel.md#33-level-1-the-main-line-schematic) 3.3
draws these two lines as a diagram and as a timetable, with illustrative distances. The distances of the Coast here are those
of the prototype. The Coast Line is CTC, and one band states where it is not. The branch is DTC, and its band lists the
blocks. Its track goes from edge `E1` of Carnadero, past the `reverse` end of switch 797, to edge `E1` of Hollister, whose `leads to` is
`null` (3.12). The edge at Carnadero is the Coast's, so the bands of the branch begin at the location Carnadero of its own line:

<details>
<summary><b>The Coast Line and the Hollister Branch</b></summary>

```json
"subdivision": {
 "Coast": {
  "method": {"is": "CTC"},
  "line": {
   "Coast": {
    "locations": [
     {"id": "Lick", "distance": 50.9},
     {"id": "Gilroy", "distance": 77.0},
     {"id": "Luchessa", "distance": 78.4},
     {"id": "Carnadero", "distance": 79.7},
     {"id": "Corporal", "distance": 83.0},
     {"id": "Sargent", "distance": 83.6},
     {"id": "Logan", "distance": 89.7},
     {"id": "Watsonville Junction", "distance": 97.3}
    ],
    "stations": {
     "Carnadero": {},
     "Corporal": {},
     "Gilroy": {},
     "Lick": {},
     "Logan": {},
     "Luchessa": {},
     "Sargent": {},
     "Watsonville Junction": {}
    },
    "equations": [
     {"after": "Lick", "left": 50.94, "right": 51.64}
    ],
    "mains": {
     "M1": {"from": {"location": "Lick"}, "to": {"at": "Luchessa", "switch": "783"}, "main tracks": [{"id": "T4"}]},
     "M2": {"from": {"at": "Luchessa", "switch": "783"}, "to": {"at": "Corporal", "switch": "829"}, "main tracks": [{"id": "T1", "name": "Main 1", "current of traffic": "right"}, {"id": "T2", "name": "Main 2", "current of traffic": "left"}]},
     "M3": {"from": {"at": "Corporal", "switch": "829"}, "to": {"at": "Logan", "switch": "895"}, "main tracks": [{"id": "T3"}]}
    }
   }
  }
 },
 "Hollister": {
  "method": {"is": "DTC"},
  "line": {
   "Hollister": {
    "locations": [
     {"id": "Carnadero", "distance": 0.0},
     {"id": "Limit 1", "distance": 0.4},
     {"id": "Limit 2", "distance": 7.0},
     {"id": "Hollister", "distance": 10.0}
    ],
    "stations": {
     "Carnadero": {},
     "Hollister": {}
    },
    "track class": 2,
    "mains": {
     "M4": {"from": {"location": "Carnadero"}, "to": {"at": "Hollister", "edge": "E1"}, "main tracks": [{"id": "T5"}]}
    },
    "method": {
     "A2": {"from": {"location": "Carnadero"}, "to": {"at": "Hollister", "edge": "E1"}, "is": "DTC", "DTC blocks": [{"name": "Carnadero", "from": {"location": "Limit 1"}}, {"name": "Hollister", "from": {"location": "Limit 2"}}]}
    }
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
"annotations": {
 "N1":
  {"kind": "highway",
   "name": "Highway 101",
   "at": {"location": "Corporal"}},
```

</td><td>

**`kind`** · text · Expected<br>
An open word, such as `"tunnel"`. A view draws the kinds it knows, and a plain label for any other.

**`name`** · text · Expected<br>
What the view writes.

**`at`** · point (4.4) · Expected, or `from` and `to`<br>
Its position, where it is one point.

</td></tr>
<tr valign="top"><td>

```js
 "N2":
  {"kind": "tunnel",
   "name": "Tunnel 1",
   "from": {"location": "Tunnel west"},
   "to": {"location": "Tunnel east"}}
}
```

</td><td>

**`from`**, **`to`** · point (4.4) · Expected, or `at`<br>
Its position, where it has an extent.

</td></tr>
</table>

`at` together with `from` or `to` is an error of form, and so is one of `from` and `to` without the other.

### 3.6 A place

A place is a named collection of things ([`Object:PLACE`](DataModelObjects.md#31-objectplace)). It holds one object for each kind, and beside them these fields:

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"Beet Loader": {
 "location":
  {"line": "Coast",
   "location": "Beet Loader"},
```

</td><td>

**`location`** · reference to a location, with `line` (4.4) · Optional · Default: the location of the station whose ID is that of the place, where exactly one line has one<br>
Where the place is, and where each thing in it is that refers to no location of its own. The subdivision of its line gives the rulebook, the direction words and the preferences that hold there.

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
Who works the interlocking of this place ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). `TOWER`: from a tower ([`Object:OFFICE`](DataModelObjects.md#13-objectoffice)). Such a place is assigned to no office (3.4), and its levers and lamps are in the field (3.19).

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
the block that has their track circuits (3.13). A track lamp in the field repeats, for a crew that cannot see the
train, the fact that the office's lamp shows.

</td></tr>
<tr valign="top"><td>

```js
 "section": {
  "S1": {"name": "Loader 1",
   "tags": ["Coast"]},
  "S2": {"name": "Loader 2",
   "tags": ["Coast"]}
 }
}
```

</td><td>

Each kind, with its things by ID (3.7 to 3.17, 3.26, 3.27, 3.29).

</td></tr>
</table>

A place with a controlled mast has an interlocking, with the ID of the place.

Carnadero is a station of two lines, so its place states `"location": {"line": "Coast", "location": "Carnadero"}`.

### 3.7 `section`

A stretch of rails, the edge of the track graph ([`Object:SECTION`](DataModelObjects.md#33-objectsection);
[Data Model](DataModel.md#34-level-2-the-track-work) 3.4). Each of its two ends is at a joint, a switch, a derail, a crossing or an edge, or meets another section. A siding, a house track and an industry track is one section.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"S1": {
 "a": {"irj": "J3", "end": "right"},
 "b": {"irj": "J6", "end": "left"},
 "tags": ["Coast", "main track"]
}
```

</td><td>

**`a`** · connection · Expected<br>
What meets one end.

**`b`** · connection · Expected<br>
What meets the other.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"S1": {
 "name": "Morgan Hill Controlled Siding",
 "a": {"switch": "681",
  "end": "reverse"},
 "b": {"at": "Morgan Hill South",
  "switch": "701", "end": "reverse"},
 "length": 10529,
 "track class": 2,
 "tags": ["Coast", "main track"]
},
"S2": {"tags": ["Hollister", "main track"]}
```

</td><td>

**`length`** · whole number, scale feet · Optional · Default: not known<br>
How long it is as built. It says how many cars fit, and no distance gives it.

Section `S2` here is the first of the Hollister Branch, at Carnadero. It carries the tag of that line.

**`track class`** · whole number, 1 to 9 · Optional · Default: on main track the line's (3.2), and on any other `1`<br>
How well it is built and kept ([Data Model](DataModel.md#speed) 3.4).

</td></tr>
</table>

A section states no location. It lies between the locations of what stands at its two ends. A section that no track circuit
covers is dark, and whether one that only optical detectors cover is dark is open ([Roadmap](Roadmap.md) 6, item 25).

A joint that is put into a section makes two sections of it. Which of them keeps the ID, the `name` and the `length` is a
question of level 2 ([Roadmap](Roadmap.md) 6, item 26).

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

**`switch.authorization`** · `DISPATCHER`, `DUAL`, `LOCKED` or `CREW` · Expected, unless it follows a switch, whose authorization it then has<br>
Who may ask for the points to move ([Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4).

</td></tr>
<tr valign="top"><td>

```js
 "switch.operation": "SPRING",
```

</td><td>

**`switch.operation`** · `POWER`, `SPRING`, `AUTOMATIC`, `VARIABLE` or `MANUAL` · Expected<br>
How the points move ([Codeline](Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4). Every word but `MANUAL` means that there is a motor.

</td></tr>
<tr valign="top"><td>

```js
 "switch.hand": "LH",
 "tags": ["Coast", "main track"]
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
"location": "West switch",
"track circuits": ["829T1"],
```

</td><td>

**`location`** · reference to a location (4.4) · Optional · Default: that of its place<br>
One for the whole switch.

**`track circuits`** · list of references to track circuits, unordered · Optional · Default: by the authorization, below<br>
The track circuits whose detectors stand at the switch (3.13). An empty list: it has none.

</td></tr>
<tr valign="top"><td>

```js
"switch.retries": 3,
"switch.size": "MEDIUM",
"switch.distance": 82.9,
```

</td><td>

**`switch.retries`** · whole number, 0 to 255 · Optional · Default: 3<br>
How often a command is repeated to points that do not arrive.

**`switch.size`** · `"TINY"`, `"SMALL"`, `"DEFAULT"`, `"MEDIUM"` or `"LARGE"` · Optional · Default: `"DEFAULT"`<br>
How large the switch is. The rulebook gives the speed of its diverging path (3.25; [Data Model](DataModel.md#speed) 3.4).

**`switch.distance`** · number, miles on the line of the place · Optional · Default: none<br>
What the switch is named by ([Data Model](DataModel.md#where-a-thing-is-installed) 3.4). Its name is the distance in
tenths of a mile: 82.9 gives `829`. A switch that states none is named by its ID, as a crew's switch off the main
track is. A follower states none: it has the distance of its leader, and one that states a distance is a finding.

**`switch.letter`** · text · Optional · Default: none<br>
What the name of a follower adds to the number of its leader: `D` names the derail of switch 827 `827D`. A follower
that states none is called by its ID.

</td></tr>
<tr valign="top"><td>

```js
"switch.speed.normal": 60,
"switch.speed.reverse": 25,
```

</td><td>

**`switch.speed.normal`**, **`switch.speed.reverse`** · whole number, mph · Optional · Default: none for `normal`, the speed that the rulebook gives for `switch.size` for `reverse` (3.25)<br>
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

`switch.id` of the catalog is the key of the record, and `switch.name`, `switch.tags` and `switch.location` are its `name`, its
`tags` and its `location`.

**A switch states its authorization and its operation.** At this point it seems correct that a switch or a derail that lacks its operation, or that follows no other
and lacks its authorization, is an object with an expected field missing, and that nothing is presumed about it (owner, 2026-12-26). It is the finding `expected field` (5.3), which names
each that is missing. One that states no authorization has no default OS section, and no route goes over it. [Studio](Studio.md) 7 places a switch with both stated.

**A switch that the dispatcher works or releases has an OS section by default.** At this point it seems correct that the default of
`track circuits` follows from the authorization, which in a gang is the leader's (owner, 2026-12-26; [`Object:SWITCH`](DataModelObjects.md#2-objectswitch)):

| `track circuits` | The authorization | The switch has |
| :--- | :--- | :--- |
| Left out | `DISPATCHER`, `DUAL` or `LOCKED` | An OS section of its own, the default. |
| Left out | `CREW` | No track circuit of its own. |
| `["829T1"]` | Any | The track circuit that the file states: its own, or one that it shares with other switches, each of which lists it (3.13). |
| `[]` | Any | None. On a switch that the dispatcher works or releases it is a finding (5.3). |

The default OS section is a current-sensing track circuit. The stated part has no record of it, and neither has the derived part (6.4).
At this point it seems correct that (owner, 2026-12-26):

- it covers the switch from end to end. It ends at the ends of the switch, and a track circuit on the track beside the switch ends there too, as at an insulated joint.
- its ID is that of the switch with `T1`, as `829T1`. Where a track circuit or a block of the place has that ID, the number is the next one that is free: `829T2` (owner, 2026-12-26).
- it is a block of its own ([`Object:BLOCK`](DataModelObjects.md#34-objectblock)), with the same ID. A designer who wants it in a block with other track circuits states it.
- a derail has none of its own, whatever it follows. It lies in the track circuit that covers it, which is normally its leader's, as `827D` lies in `827T1`.

**A switch on main track carries the tag `main track`.** Where its `reverse` end leads to track that is not main track, as
that of switch 827 does, the section there carries no such tag.

**A switch or a derail that follows another states its own machine**, in `switch.operation`. At this point it seems correct that it has a motor, whatever the
kind of its leader and whoever asks (owner, 2026-12-26), so one that states `MANUAL` is a finding
([Data Model](DataModel.md#43-what-changes-the-data-model-and-what-reads-it) 4.3). The `switch.authorization` of the gang is
stated by its leader. Here is a crossover with one lever:

```json
"switch": {
 "3": {"common": {"irj": "J1", "end": "right"}, "normal": {"irj": "J2", "end": "left"}, "reverse": {"section": "S5", "end": "a"},
  "switch.authorization": "DISPATCHER", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"]},
 "3A": {"common": {"irj": "J3", "end": "left"}, "normal": {"irj": "J4", "end": "right"}, "reverse": {"section": "S5", "end": "b"},
  "follows": "3", "switch.operation": "POWER", "switch.hand": "RH", "tags": ["Coast", "main track"]}
},
"section": {
 "S5": {"a": {"switch": "3", "end": "reverse"}, "b": {"switch": "3A", "end": "reverse"}, "tags": ["Coast", "main track"]}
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
  {"section": "S2", "end": "a"},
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
 "switch.operation": "POWER",
 "tags": ["Coast", "beet trains"]
}
```

</td><td>

Every field of a `switch` from `location` on<br>As for a switch (3.8). The default of `track circuits` is none.

</td></tr>
</table>

A derail has two ends, `common` and `reverse`. `normal` is an error of form. A derail carries the tag
`main track` where it stands in main track ([`Object:TAG`](DataModelObjects.md#35-objecttag)).

### 3.10 `crossing`

Two tracks that cross and do not connect ([`Object:CROSSING`](DataModelObjects.md#19-objectcrossing)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"X1": {
 "tracks": [
  {"left": {"irj": "J1", "end": "right"},
   "right": {"irj": "J2", "end": "left"}},
  {"left": {"irj": "J3", "end": "right"},
   "right": {"irj": "J4", "end": "left"}}
 ],
```

</td><td>

**`tracks`** · list of two `{"left": connection, "right": connection}`, ordered · Expected<br>
The two tracks through it. The first is track 1 and the second is track 2.

</td></tr>
<tr valign="top"><td>

```js
 "location": "Crossing",
 "tags": ["A", "B"]
}
```

</td><td>

**`location`** · reference to a location (4.4) · Optional · Default: that of its place<br>
Where it stands.

</td></tr>
</table>

### 3.11 `irj` and `joint`

A joint is a rail joint, and it is insulated or not. `irj` is an insulated joint ([Data Model](DataModel.md#34-level-2-the-track-work) 3.4).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"J3": {
 "left":
  {"switch": "829", "end": "common"},
 "right":
  {"section": "S1", "end": "a"},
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
"J20": {"left": {"section": "S6", "end": "b"},
 "right": {"switch": "21", "end": "common"},
 "method": {"left": "CTC"}},
"J21": {"left": {"section": "S7", "end": "b"},
 "right": {"section": "S8", "end": "a"},
 "method": {"left": "CTC", "right": "DTC"}},
```

</td><td>

**`method`** · object: `left`, `right` or both, each the word for a method of operation (3.4) · Optional · Default: the method does not change here<br>
The method on each side of the joint. A side that is left out has none: no authority is needed there.

</td></tr>
<tr valign="top"><td>

```js
"J6": {"left": {"section": "S1", "end": "b"},
 "right": {"section": "S4", "end": "a"},
 "location": "Block signals",
 "masts": ["831WA", "832EA"],
 "track circuits": ["833T"]}
```

</td><td>

**`location`** · reference to a location (4.4) · Optional · Default: that of its place<br>
Where it stands.

**`track circuits`** · list of references to track circuits, unordered · Optional · Default: none<br>
The track circuits whose detectors stand at the joint (3.13).

</td></tr>
</table>

Whether a joint is inside a block or ends one follows from the blocks (3.13).

**Only a joint where the method of operation changes states `method`.**

**A joint that is not insulated** is a `joint`. It states `left`, `right` and `location` as an insulated joint does, and
the fields of every record (3.0). It has no `masts`, no `method` and no `track circuits`:

```json
"joint": {"K1": {"left": {"section": "S9", "end": "b"}, "right": {"section": "S10", "end": "a"}}}
```

Two ends can also name each other with no record between them (4.2). They meet at a joint that the designer has not placed. A joint, insulated or not, carries no tag
`main track` ([`Object:TAG`](DataModelObjects.md#35-objecttag)).

### 3.12 `edge`

Where the layout's track stops ([`Object:EDGE`](DataModelObjects.md#42-objectedge)). An edge stands at the end of a section.
The first record here is a bumper, which the example file does not have.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"B1": {"track":
  {"section": "S3", "end": "b"},
 "leads to": null,
 "tags": ["Coast"]},
```

</td><td>

**`track`** · connection · Expected<br>
The section end that the edge stands on.

**`leads to`** · ID of a subdivision, or `null` · Optional · Default: not stated<br>
What is beyond the edge. `null`: nothing, and the track ends there. An ID: the subdivision that the track goes on to, and the edge is
the junction with it. One that the layout does not define is a finding on the edge. Not stated: the track goes on, and the
designer has not said where. Any other value is an error of form. Whether it can be an object is open ([Roadmap](Roadmap.md) 6, item 26).

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"E1": {"track":
  {"section": "S1", "end": "b"},
 "location": "Carnadero",
 "leads to": "Hollister",
 "tags": ["Coast", "main track"]},
```

</td><td>

**`location`** · reference to a location (4.4) · Optional · Default: that of its place<br>
Where it stands.

</td></tr>
<tr valign="top"><td>

```js
"E2": {"name": "Santa Clara",
 "track":
  {"section": "S2", "end": "a"},
 "tags": ["Coast", "main track"]}
```

</td><td>

**`name`** · as for every record (3.0)<br>
What a view writes at an edge that states no `leads to`.

</td></tr>
</table>

**One edge joins two subdivisions.** Edge `E1` stands at Carnadero, past the `reverse` end of the Coast's switch 797, and carries the tag of the Coast. It leads
to the subdivision `Hollister`, whose bands name a location of their own line there (3.4). The section between the switch and the edge is the Coast's. How a path
goes on through the edge is open ([Roadmap](Roadmap.md) 6, item 26), and so the file has no field on the edge for the first section of the branch.

### 3.13 `track circuit` and `block`

**A track circuit** is one detector, and the track that it covers ([`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit)). The designer places it.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"track circuit": {
 "829T1":
  {"detector": "current-sensing"},
 "832T": {"on": {"section": "S1"},
  "detector": "current-sensing"},
 "833T": {"detector": "optical"}
}
```

</td><td>

**`detector`** · `"current-sensing"` or `"optical"` · Expected<br>
What the detector is, which says what it covers.

**`on`** · spot (4.2): a section · Expected, unless a switch, a derail or an insulated joint lists the track circuit<br>
The section where the detector stands.

</td></tr>
</table>

**The thing where a detector stands lists its track circuit**: switch 829 lists `829T1`, and joint `J6` lists `833T`. A detector
on a section is stated the other way, in `on`. A track circuit is placed once. One that is placed nowhere, or twice, is a finding.
Switches with no insulated joint between them can share one track circuit, and each of them lists it. A derail that it covers can list it too.

| The detector | It covers |
| :--- | :--- |
| `current-sensing` | Everything between its insulated joints. From where it stands it runs out, in every direction, to the nearest insulated joints or edges, or to the ends of a switch with the default OS section (3.8). |
| `optical` | The spot where it stands. |

**An OS section is the stretch of detection that covers a switch**, at least to its fouling points. It is a block, or a cut section of one. It can cover more, as `827T1` at Corporal covers
derail `827D` and the track between ([`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit)).

Two current-sensing detectors between the same insulated joints are a finding on each. An optical detector can stand there
beside a current-sensing one, and the two are track circuits of one block.

**A block** is one track circuit or more, which the dispatcher sees as one ([`Object:BLOCK`](DataModelObjects.md#34-objectblock)):

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"block": {
 "829T1": {"track circuits": ["829T1"]},
 "832T": {"track circuits":
  ["832T", "833T"]},
 "834T": {"track circuits":
  ["833T", "834T",
   {"at": "Sargent",
    "track circuit": "835T"}]}
}
```

</td><td>

**`track circuits`** · list of references to track circuits, ordered along the track · Expected<br>
The track circuits that are reported as one. Each stands for its cut section, and only the block is reported ([`Object:BLOCK`](DataModelObjects.md#34-objectblock)).

</td></tr>
</table>

**A block of one track circuit usually shares its ID**, as block `829T1` does. The two are found by their kinds (2.2).

**An optical detector at an insulated joint between two blocks is in both.** `833T` stands at joint `J6`, and blocks `832T` and
`834T` both list it. `835T` stands at joint `J1` of Sargent, between block `834T` of Corporal and block `836T` of Sargent:
Corporal's block names it with its place (4.1). A track circuit in two blocks is a finding, unless it is an optical detector at the joint between
them, and so is a track circuit in no block.

**Track that no track circuit covers is dark.** The dispatcher does not see it. Whether track that only optical detectors cover is
dark is open ([Roadmap](Roadmap.md) 6, item 25).

### 3.14 `signal`

The masts that are asked for together ([`Object:SIGNAL`](DataModelObjects.md#11-objectsignal)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"SG1": {"signal.time": 2000},
"SG2": {"signal.time": 2000}
```

</td><td>

**`signal.time`** · whole number, milliseconds · Expected<br>
The length of its time element. Studio suggests one.

</td></tr>
</table>

**The name of a signal is the number of its switch and one more.** Its switch is the one whose points a mast of the
signal faces: the mast that governs the track into the `common` end. Switch 829 gives signal `830`, and that holds
whether the switches of the layout are odd or even. A follower stands for its leader. Where the masts of a
signal face the points of several switches, its switch is the one that a train passes to reach the others: the first
switch of a yard ladder names the signal of the ladder. **The switch
at each end of a siding has a signal of its own**: a train reaches each through the other, so one signal for the two is
a finding. A signal whose switch states no distance keeps its ID.

Each mast names its signal. **A signal that a person works has a record.** The automatic signal of an `ABSOLUTE` or a
`PERMISSIVE` mast is made by the loader, one for each such mast and with its ID.

### 3.15 `mast`

A post beside the track that carries heads and governs movement in one direction
([`Object:MAST`](DataModelObjects.md#40-objectmast)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"M4": {
 "kind": "CONTROLLED",
```

</td><td>

**`kind`** · `CONTROLLED`, `ABSOLUTE` or `PERMISSIVE` · Expected<br>
[`Object:SIGNAL`](DataModelObjects.md#11-objectsignal) says what each is.

</td></tr>
<tr valign="top"><td>

```js
 "signal": "SG2",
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
 "heads": 2
}
```

</td><td>

**`heads`** · whole number, 1 or more · Expected<br>
How many heads it has. A head is known by its order from the top: `A`, `B`, `C` and on.

**The name of a controlled mast** is the name of its signal, the first letter of the direction that it governs, as the
layout words it (`E`, `W`), and a letter for each of its heads: `830WAB` has two. The masts of one signal for one
direction share the letters. **The letters start on the normal route and go on across the tracks from there**: the mast
at the `normal` end of the switch takes the first, then the mast at the `reverse` end, so `836EA` stands on the main
track and `836EB` on the track that diverges. Behind a ladder of switches the masts follow in the order of their tracks
beside the normal route, and the hand of each switch says which of its legs lies on which side (3.8). Where tracks
lie on both sides of the normal route, the letters go outward on the side away from the reverse leg of the signal's
switch, then outward on the side of that leg. The mast at the
points has a head for each route, so `828EAB` is one mast. A mast whose signal has no name of
that kind is called by its ID, as a permissive mast is.

</td></tr>
<tr><th colspan="2" align="left">Other fields, with example values</th></tr>
<tr valign="top"><td>

```js
"8301": {"kind": "PERMISSIVE",
 "direction": "left", "heads": 1,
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

**`form`** · `1 head`, `2 heads`, `2 heads with lunar`, or another form of the mast's family in the table of the rulebook (3.25) · Optional · Default: what the family and the number of `heads` give<br>
What kind of mast its heads make. A mast states it where its heads do not say it: a marker lamp beside them, a dwarf.

**`mast family`** · `COLOR_LIGHT` or `POSITION_LIGHT` · Optional · Default: the subdivision's, and then the layout's (3.1)<br>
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

One record stands for the whole call: the lamp at the house, which is in the field (3.19), and the lever and lamp on the panel of the office (3.18). Corporal has call `1MC` at its house `Loader`.

### 3.17 `house`

The bungalow at a control point ([`Object:HOUSE`](DataModelObjects.md#22-objecthouse)).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"house": {
 "North": {"location":
  "Christopher north"},
 "South": {"location":
  "Christopher south"}
}
```

</td><td>

**`location`** · reference to a location (4.4) · Optional · Default: the location of its place (3.6)<br>
Where it stands.

</td></tr>
</table>

### 3.18 `office`

A CTC machine ([`Object:OFFICE`](DataModelObjects.md#13-objectoffice)). `offices` holds each office under its
ID, and that ID is the one that an assignment states (3.4).

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"offices": {
 "SouthCTC": {}
}
```

</td><td>

Nothing of an office has to be stated. Its stations are those that are assigned to it (3.4), which is every station with something that the dispatcher
controls where the layout has one office. Its code line follows from them ([`Object:CODE_LINE`](DataModelObjects.md#14-objectcode_line)).

</td></tr>
</table>

**The controls and the lamps of an office follow from the interlockings that it works**, and the file states none of them:

| Control or lamp | One for each |
| :--- | :--- |
| A switch control | Switch or derail that follows no other and is on no ladder, with the authorization `DISPATCHER` or `DUAL` |
| A selector | Ladder (3.27) |
| A signal control | Signal |
| A lock control | Switch with the authorization `LOCKED` or `DUAL` |
| A maintainer call | `maintainer call` (3.16) |
| A CODE button | Station |
| A track lamp | OS section (3.13), and stretch of signaled track between two interlockings (`between`, 6.4) |
| A traffic lamp | Direction of each such stretch |

The rules are those of [`Object:OFFICE`](DataModelObjects.md#13-objectoffice) and of the control objects. An element of a machine
that is built (3.22) names the control or the lamp that it serves by what that controls or shows (4.1). A place states a lamp or a lever that these rules do not give, in its `office` section (3.6).

Each of them is at the place of the thing that it controls or shows, and the office is the one that works that place:
the office that the station of that place is assigned to (3.4).
The track lamp and the two traffic lamps of a stretch between two interlockings are one set, at the line and at
neither end (4.1). Where two offices meet in the stretch, both machines show that set. That is how two dispatchers see the traffic that arrives and departs between them.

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

Each interlocking is held by one field unit. One that no field unit holds, or that two hold, is a finding, in a design that states a field unit: the check runs because its thing is in the data ([Data Model](DataModel.md#32-the-graph-has-four-levels) 3.2).

**The controls of a field unit follow from the places that it works**, as those of an office do (3.18): its
interlockings, and each place with a switch that a device of its processor serves (3.22), such as the Beet Loader
beside Corporal. They are for a crew, on the fascia or on a local panel:

| Control | One for each |
| :--- | :--- |
| A switch control | Switch or derail that follows no other and that a crew works: the authorization `LOCKED` or `DUAL`, or `CREW` with a motor |
| A lock control | Switch with the authorization `LOCKED` or `DUAL` whose crew has a lock lever, which is optional ([Codeline](Codeline.md#7-one-object-seen-from-the-office-the-code-line-and-the-field-unit) 7). The file says that it has one by an element that serves the lock control `in` the `"field"` (3.22). |
| A train order control | Face of a train order signal (3.26) |
| The lamp of a maintainer call | `maintainer call` (3.16), at its house |

How a crew asks for the release of a switch, with a lock control or without one, is in [Codeline](Codeline.md#7-one-object-seen-from-the-office-the-code-line-and-the-field-unit) 7. Switch 827 of Corporal has a lock
control in the office and, in the field, a lock control and a switch control. A place states the levers and the lamps
that these rules do not give, in its `field` section (3.6).

> **Not written.** The panel of a place whose `operator` is `TOWER` ([`Object:OFFICE`](DataModelObjects.md#13-objectoffice)).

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
processors run is a finding. One that no processor runs is complete as it is: a run hosts it, and its appliances are simulated.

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

**`serves`** of an element · reference to a switch, a derail, a track circuit, a mast, a face of a train order signal, or a control or a lamp of an office or a field unit (4.1) · Required on an element that stands alone · Default: its device's<br>
The one object that the element serves. The kind is always written, and `at` with it. A CODE button has no `at`, and a lamp of a
stretch of `between` has `line` in its place (4.1).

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
The head that the element is, by its letter from the top: one of the `heads` of the mast that it serves (3.15).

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

**`serves`**, of a control or a lamp · the control or the lamp, in its form of 4.1, with `in`<br>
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
"wiring": {
 "R": {"bit": "0x21/14",
  "sense": "HIGH"},
 "CHAIN": "D2/2"},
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

**The track circuit covers its switch.** A device whose `MOTOR` serves a switch and whose `SENSOR` serves a
track circuit holds an OS section. Where that track circuit does not cover the switch (3.13), the device is a finding.

**Each channel is wired once.** A channel that two terminals name is a finding, except the `MOTOR` elements of the switches of
one gang, which take the same demand. So is a terminal that the element or the device lacks, a channel that the
chip lacks, and a head that the mast lacks.

**A motor is wired.** A `MOTOR` that states no channel is a finding: nothing drives it.

**A channel serves its terminal.** A terminal on a channel that cannot be what the terminal needs is a finding: an input
on a `PCA9685`, a servo on a chip that is set up for lamps.

**One field unit reads every track circuit of a block.** A block whose track circuits are served by elements of two field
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
 "SP": {
  "name": "Southern Pacific",
  "entries": [
   {"from": 1990,
    "rulebook": "SP-1990",
    "mast family": "COLOR_LIGHT"}
  ]}
}
```

</td><td>

**`entries`** · list of entries, ordered by `from` · Expected<br>
Each is what the railroad chose from that year on.

**`from`** · whole number, a year · Required<br>
The year from which the entry holds.

**`rulebook`** · ID of a rulebook (3.25) · Expected<br>
The rulebook that the railroad ran under.

**`mast family`** · `COLOR_LIGHT` or `POSITION_LIGHT` · Expected<br>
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
<tr valign="top"><td>

```js
  "switches": {
   "TINY": 10,
   "SMALL": 25,
   "DEFAULT": 35,
   "MEDIUM": 60,
   "LARGE": 80}
```

</td><td>

**`switches`** · object: a size of switch (3.8), to a whole number, mph · Optional · Default: none<br>
The speed of the diverging path of a switch of each size. A switch that states a speed for that path has its own. A size
with no entry gives none.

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
lever with its lamps (3.19). A reference to a face or to its lever states the letter in `face` (4.1).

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
leads to the points of two dispatcher's switches, or of none, is a finding. A spot at the switch holds whatever
block covers it.

</td></tr>
</table>

A ladder states where it starts and nothing else. Its switches, its positions and their numbers follow from the track
(6.4), and its selector at the office follows by rule (3.18).

### 3.28 Tags, layers, groups and recipes

The file holds these in four tables, in `layout`. The form of each is *proposed, and not yet ruled*.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"tag table": {
 "beet trains": {
  "meaning": "The track and the switches that the beet trains use."}
},
```

</td><td>

**`tag table`** · object: text, the word of the tag, to tag · Optional · Default: the factory tags<br>
The tags that a thing of the layout can carry ([`Object:TAG`](DataModelObjects.md#35-objecttag)). A factory tag is in the table of every layout, and the
file can leave it out.

**Each line gives one tag**, whose word is the ID of the line, and so a reader knows which words are lines. **Each main track of a band gives one**, whose word is the
ID of the main track (3.4). These and the factory tags are the tags that logic reads. *Proposed, and not yet
ruled:* the two follow from the line and the band, and have no row in the table. What a word says that is the ID of a line or of a main track and also a word of the table, or `main track`, is open
([Roadmap](Roadmap.md) 6, item 26).

**`factory tag`** · `true` or `false` · Optional · Default: `false`<br>
Whether the tag comes with Codeline.

**`object types`** · list of kinds, unordered · Optional · Default: every kind<br>
Of a factory tag: the kinds that carry it.

**`meaning`** · text · Optional · Default: none<br>
What the tag says of a thing, for people.

</td></tr>
<tr valign="top"><td>

```js
"layer table": {
 "notes": {
  "description": "Notes for the builder"}
},
```

</td><td>

**`layer table`** · object: ID to layer · Optional · Default: none<br>
The layers that a thing of the layout can state ([`Object:LAYER`](DataModelObjects.md#38-objectlayer)).

**`description`** · text · Optional · Default: none<br>
What is drawn on it, for people.

</td></tr>
<tr valign="top"><td>

```js
"groups": {
 "G1": {
  "name": "Beet loader",
  "members": [
   {"at": "Corporal",
    "derail": "827D"},
   {"at": "Corporal",
    "switch": "827"},
   {"group": "G2"}]},
 "G2": {
  "name": "Beet loader signals",
  "members": [
   {"at": "Corporal",
    "mast": "828EA"},
   {"at": "Corporal",
    "mast": "828WA"}]}
},
```

</td><td>

**`groups`** · object: ID to group · Optional · Default: none<br>
The sets of things that a designer handles as one ([`Object:GROUP`](DataModelObjects.md#32-objectgroup)). *Proposed, and not yet ruled:* the layout
contains the groups ([Roadmap](Roadmap.md) 6, item 26).

**`members`** · list of references (4.1), with `at` where the thing is at a place, unordered · Optional · Default: none<br>
What sits directly in it: things of any kind, and groups. *Proposed, and not yet ruled:* an object sits directly in one group at
most.

</td></tr>
<tr valign="top"><td>

```js
"recipes": {
 "R1": {
  "name": "Corporal and Sargent",
  "hides": {"tags": ["beet trains"]},
  "expands": [
   {"place": "Corporal"},
   {"place": "Sargent"},
   {"subdivision": "Coast"}]}
}
```

</td><td>

**`recipes`** · object: ID to recipe · Optional · Default: none<br>
What Studio saved to show again ([`Object:RECIPE`](DataModelObjects.md#39-objectrecipe)).

**`shows`**, **`hides`** · selection · Optional · Default: none<br>
What the view shows, and what it hides. A selection is an object with any of `types`, `tags`, `layers`, `groups` and `places`,
each a list, unordered: of kinds, of words, and of IDs.

**`expands`** · list of references to subdivisions and places, unordered · Optional · Default: none<br>
The subdivisions that are opened, and the places that are expanded.

</td></tr>
</table>

No equation and no route reads a group or a recipe. What a word is that no row of the tag table defines, and that is the ID of no line, is open
([Roadmap](Roadmap.md) 6, item 26).

### 3.29 `sign`

A sign beside the track ([`Object:SIGN`](DataModelObjects.md#41-objectsign)). A speed band can begin or end at one (3.4). The record and
its fields are *proposed, and not yet ruled*.

<table width="100%">
<tr><th width="45%">JSON</th><th>Definition</th></tr>
<tr valign="top"><td>

```js
"sign": {
 "L1": {"kind": "SPEED_LIMIT",
  "direction": "right",
  "location": "MP 85.2"}
}
```

</td><td>

**`kind`** · `SPEED_LIMIT` · Expected<br>
What the sign is for. `SPEED_LIMIT`: a speed limit changes here. The bands state the limit, and the sign states none.

**`direction`** · side · Expected<br>
The way that a train moves that reads it.

**`location`** · reference to a location (4.4) · Optional · Default: that of its place<br>
Where it stands.

</td></tr>
</table>

A speed band that ends at the sign writes it as a point: `"to": {"at": "Aromas", "sign": "L1"}`.

## 4. References and Connections

Records name each other: a joint names the section beside it, a mast its signal, a block its track circuits. Every reference
holds an ID. Together the references make the railroad's graph.

### 4.1 The forms of a reference

A field expects one kind of thing, at the same place. A reference to that is a bare ID, and any other reference states
what differs:

| The thing is | Written | Example |
| :--- | :--- | :--- |
| Of the expected kind, at the same place | A string: its ID | `"830"` |
| Of another kind, at the same place | An object with one key, the kind | `{"irj": "J3"}` |
| A section, at one of its ends | With `end`: `"a"` or `"b"` | `{"section": "S1", "end": "a"}` |
| A switch or a derail, at one of its ends | With `end`: `"common"`, `"normal"` or `"reverse"` | `{"switch": "829", "end": "common"}` |
| A joint, insulated or not, at one of its sides | With `end`: `"left"` or `"right"` | `{"irj": "J3", "end": "right"}` |
| An edge | With no `end`: it has one end | `{"edge": "E1"}` |
| A crossing, at one of its ends | With `track`, 1 or 2, and `end`, `"left"` or `"right"` | `{"crossing": "X1", "track": 2, "end": "left"}` |
| At another place | Any of the object forms, with `at` | `{"at": "Sargent", "irj": "J1", "end": "left"}` |
| At a place that is named with its subdivision | The same, with `subdivision` before `at` | `{"subdivision": "Coast", "at": "Carnadero", "switch": "797"}` |
| At no place | An object with one key, the kind | `{"field unit": "Corporal"}`, `{"band": "M3"}` |
| A location or a station | With `line`, where the line is not given by what states the reference (4.4) | `{"line": "Coast", "station": "Corporal"}` |
| A main track of a band | A string in a field of a band of the same line. Any other reference has `line`. | `"T1"`, `{"line": "Coast", "main track": "T1"}`. |
| A face of a train order signal | The signal, with `face`: the letter of the face (3.26) | `{"at": "Gilroy", "train order": "Gilroy", "face": "E"}` |
| The lever of a face | The control, with `face` and `in` | `{"at": "Gilroy", "train order control": "Gilroy", "face": "E", "in": "field"}` |
| A control or a lamp | The control or the lamp as below, with `in`: `"office"` or `"field"` | `{"at": "Corporal", "switch control": "829", "in": "office"}` |

At another place the kind is always written, even where it is the expected one. A string
is always at the same place. A reader accepts `{"mast": "830WAB"}` where `"830WAB"` would do,
and the writer writes the string. The ID of a place is unique on the layout, so `at` alone finds it. A reader accepts
`subdivision` beside it, and the writer leaves it out.

The string is the whole ID, and it matches exactly.

| Field | Expected kind, written as a string |
| :--- | :--- |
| A connection: `a`, `b`, `common`, `normal`, `reverse`, `left`, `right`, `track` of an edge | None. The kind is always written, and `end` with it, except at an edge. |
| A spot: `on`, `start` | None. The kind is always written. |
| A limit of a band, `item`, an entry of `members` or `expands` | None. The kind is always written, and `at` where the thing is at a place. |
| `location` of a thing | A location of the line of its place (4.4) |
| `sections` of a platform | None. `at` and `section` are always written. |
| `track circuits` | `track circuit` |
| `track` of a speed band | *A reading of the chart, and not yet ruled:* a main track of a `mains` band of the line, or a section, written with `at`. |
| `after`, and `from` and `to` of an assignment | A station of the line |
| `leads to` | `subdivision`. It is always the string, or `null` (3.12). |
| `masts` | `mast` |
| `signal` | `signal` |
| `follows` | `switch` |
| `house` of a maintainer call | `house` |
| `office` of a subdivision, `is` of an assignment | `office` |
| `railroad` | `railroad` |
| `rulebook` | `rulebook` |
| `shows` of a lamp | None. The kind is always written. |
| `interlockings` | A place. The string is its ID. |
| `runs` | None. The kind is always written. |
| `serves` | None. The kind is always written, and `at` with it. `code` has no `at`, and a lamp of a stretch of `between` has `line` in its place. `in` is left out where the processor gives it (3.22). |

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
| An end of a section | A side of a joint, an end of a switch, a derail, a crossing or another section, or an edge. |
| An end of a switch, a derail or a crossing | A side of a joint, or an end of a section. |
| A side of a joint | An end of a section, a switch, a derail or a crossing. |
| `track` of an edge | An end of a section. |

Anything else is an error of form: an edge at an edge, a switch or a joint without its `end`, the `normal` end of a
derail.

**Two ends that meet name each other.** An end that names an end which names another is a finding on each of the two. Track
between two switches is a section, and so is track between two joints. An insulated joint can stand between two switches with no
section on either side, as `J5` of Corporal does.

A **spot** is a reference to something that stands on the track. It says where a statement about the track holds: the
`on` of a track circuit, the `start` of a ladder.

| Written | The spot is |
| :--- | :--- |
| An end, as a connection writes it: `{"irj": "J3", "end": "right"}` | The track from that end. |
| A section: `{"section": "S1"}` | That section. |
| A switch, a derail or a crossing with no `end`: `{"switch": "829"}` | That thing. |
| A block: `{"block": "832T"}` | Everything that the block covers. |

A spot has no position along its section, and two spots on one section say the same. A thing whose order among
its neighbors matters stands in the track, with ends of its own, and has a location (4.4).

### 4.3 Records that must agree

Each thing with ends states everything that it meets, so every connection is in both records: a switch and the joint
at its end, a section and the joint at its end, an edge and the section that ends there.

Switch 829 and joint `J3` show the pair, as in the drawing of section 1:

```json
"switch": {"829": {"common": {"irj": "J3", "end": "left"}}},
"irj":    {"J3":  {"left": {"switch": "829", "end": "common"}}}
```

In memory this is one connection. The two records disagree when one names the other and is
not named back, and when they name different ends. That is a finding on each of the two things, and the two
ends are treated as open until the designer corrects it.

### 4.4 Locations and points

A **location** is a named point of a line, with a record in the line (3.3). Things at one point refer to one location.

**A reference to a location** is the ID of a location on the line of the place, or an object with `line`:

```json
"location": "West switch"
"location": {"line": "Coast", "location": "Beet Loader"}
```

A place states the second form, and so does a thing whose place states no location. **A thing in a place is at the location
of its place unless it states one of its own.** A thing with neither is a finding. A mast has the location of its joint, and a
section has none.

**A point** says where a band begins or ends, and where an annotation is. It is a location, or a thing that is at one:

| Written with | It is at |
| :--- | :--- |
| `station` | A station of the line. |
| `location` | A location of the line. |
| `at` and a kind: `switch`, `derail`, `crossing`, `irj`, `mast`, `sign` or `edge` | That thing. `at` is always written. |

```json
{"station": "Corporal"}
{"location": "Limit 1"}
{"at": "Corporal", "switch": "829"}
{"at": "Hollister", "edge": "E1"}
```

![A line with its ends, a station, a switch and a milepost](datamodel/locations.svg)

A point moves with the thing that it names. In a line, a point is a location or a thing of that line, and one of another line is a finding. The list that a band is in says which of these
it may begin and end at (3.4).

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
| 4. Derive | Works out what follows from the records (6.4), and runs the enabled checks. | Findings |
| 5. Report | Gives the model, with every problem that was met. | |

**A loader does not stop at the first problem.** It finishes the pass and reports everything that
it met, each error of form with its place. Text that is not JSON ends pass 1 at the mistake. After an error of form, the loader stops at the end of pass 2 and
makes no model. After a finding, it goes on.

> **Not built yet.** The deriver does not report every error of form ([Codeline 73](https://github.com/plocher/Codeline/issues/73)).

**Every error of form says where it is**: the line in the file, and the path (`places`,
`Corporal`, `irj`, `J4`, `left`). A finding says which object it is about (5.3).

A loader detects a key that is written twice. Many JSON libraries keep the last one silently, so test the library for this.

### 5.2 Errors of form

An error of form is text that cannot be read: its syntax, or the grammar of its records and references, is broken (owner, 2026-12-21). The file is invalid, and the loader refuses it. A file that reads, and that states something of the railroad twice or in conflict, has a finding (5.3). A program that would
write the file, such as an editor that derives its derived part, writes nothing and reports each error with its path. No check disables an error of form or ignores it.

| Error | Example |
| :--- | :--- |
| The text is not JSON, or the whole is not an object. | A missing comma. |
| A key is written twice in one object. | Two records `J3` in one `irj`. |
| `version` is missing, or is not a version. | |
| A required field is missing. | A band with no `to`. |
| A value has the wrong type. | `"distance": "83.0"`, `"leads to": 2` |
| A word is not in its closed list. | `"direction": "west"`, `"mast family": "LIGHT"` |
| A reference or a point has a form that the tables do not allow. | `{"switch": "829"}` as a connection, with no `end`. |
| A kind or a field is not known to the version that the file states. | `"swich"`, `"switch.authorisation"` |

**The words of `form` are those of the rulebook's table**, and one that the table does not have is a finding (5.3).

**An unknown field is an error** in a file of a version that the loader knows. In a file of a newer version it is
kept (6.3).

### 5.3 Findings

A finding tells the designer what to do next. The text is clear, and the design that it states is incomplete or
contradicts itself. The file is valid, the model is made, and the simulation runs with what there is.

**A finding is the result of a validation check, and it has one item**, the object that it is about. Its check and its item
identify it ([`Object:FINDING`](DataModelObjects.md#37-objectfinding)), and its words are free. A rule that two objects break together gives two findings, one on each.

**A designer fixes a finding, dismisses it or ignores it** ([Data Model](DataModel.md#43-what-changes-the-data-model-and-what-reads-it) 4.3). The layout lists the checks that are disabled and the
findings that are ignored (3.1). The file holds nothing of a dismissed finding.

**An ignore whose finding does not arise is deleted silently.** That is when its check runs and does not give the finding.
*Proposed, and not yet ruled:* Studio is what deletes the ignore, and a tool that only reads the design leaves the list as it is.

**Which checks run on a design** follows from the things that it states ([Data Model](DataModel.md#32-the-graph-has-four-levels) 3.2).

These findings are about the records. [Data Model](DataModel.md#43-what-changes-the-data-model-and-what-reads-it) 4.3 lists
those about the railroad.

| Finding | Example |
| :--- | :--- |
| An expected field is missing. | A joint with nothing on its left. A switch that states no `switch.operation`. A switch that follows no other and states no `switch.authorization` (3.8). |
| A reference names a thing that does not exist, of any kind. The item is the thing that states it. | A mast whose signal has no record. |
| A band, a DTC block or an annotation names a location or a thing of another line. | The first band of a branch, at the edge of the line that the branch leaves. |
| The two records of a connection disagree. The item is each of the two things. | Joint `J6` names section `S4`, and `S4` names another joint. |
| A block lists no track circuit. | A block left over when its track was removed. |
| A track circuit is placed nowhere, or twice. | 3.13 |
| A track circuit is in no block, or in two and is no optical detector at the joint between them. | 3.13 |
| A switch that the dispatcher works or releases states an empty list of `track circuits`, or no track circuit covers it, or none covers a derail that the dispatcher works or releases. The item is the switch or the derail. Its authorization is `DISPATCHER`, `DUAL` or `LOCKED`, and in a gang that is the leader's. | Switch 829 with `"track circuits": []` ([`Object:SWITCH`](DataModelObjects.md#2-objectswitch)). |
| Two current-sensing detectors stand between the same insulated joints. The item is each of the two track circuits. | 3.13 |
| Two bands of one list share a stretch on one track. The item is each of the two bands. | 3.4 |
| The `from` of a band lies past its `to`. | 3.4 |
| A section carries the IDs of two main tracks. | `"tags": ["Coast", "main track", "T1", "T2"]` |
| A band lists two main tracks with one ID, or main tracks of two lines have one. | 3.4 |
| Two bands list one main track and state different currents of traffic for it, or one states a current and the other none. The item is each of the two bands. | 3.4 |
| Main track has no method of operation, from a band or from the subdivision. | 3.1 |
| A thing has no location, and neither has its place. | 4.4 |
| A thing of track carries no line's tag. | A section with `"tags": ["main track"]` alone. |
| A section or a switch carries the tags of two lines. | 3.0 |
| An edge names a subdivision that the layout does not define. | 3.12 |
| A mast is listed by no joint, or by two. | |
| A way from a controlled mast runs over track that is in no block, or reaches a switch or a derail that the dispatcher works or releases, that no track circuit covers and that has no finding of its own. The item is the mast. | 6.4 |
| A way from a controlled mast ends before it meets a mast or the end of signaled track: at a joint with nothing on its far side, or on detected track at an edge that states no `leads to`. The item is the mast. | 6.4 |
| A location of a line has a lesser distance than the one before it, on the same side of every equation. | 3.3 |
| A station has the ID of no location of its line. | 3.3 |
| A platform serves no section, or more than two. | 3.3 |
| An interlocking is held by no field unit, or by two. | 3.19 |
| A train order signal stands at a station whose method of operation is other than `TT&TO`. | The board at Gilroy, under CTC. |
| A face of a train order signal is a letter that is no direction word of the layout, or is stated twice. | 3.26 |
| The track from the start of a ladder meets the points of no dispatcher's switch, or of two. | 3.27 |
| A switch is on two ladders. | [`Object:SELECTOR`](DataModelObjects.md#17-objectselector) |
| A switch on a ladder states no hand. | Its legs are taken normal first. |
| An office or a field unit runs on two processors. | 3.20 |
| The era is earlier than the first entry of the railroad, or than the rulebook. | A Southern Pacific layout of 1902. |
| A `mast family` is one that the railroad has not had by the era, or the railroad has had several and none is stated, in a design that has a mast. | 3.1 |
| The rulebook of a mast has no entry for the mast's family and form. | A Southern Pacific layout of 1998, under a `GCOR` that has no table. |
| An encoding is on another kind of transport than its own. | `AAR` on `TIMECODE` |
| Elements on two processors serve one object, other than a lamp of a stretch that two offices show. The item is the object. | Switch 829 on two processors. |
| An element serves a control or a lamp with no `in`, on a processor that runs an office and a field unit. | Lock control 827 on a processor that runs both. |
| Two elements give one terminal to one object. | `OCC` of `829T1` from the device of switch 829 and from a sensor that stands alone. |
| The `MOTOR` of a device serves a switch and its `SENSOR` a track circuit that does not cover the switch. | Switch 829 and `827T1`. |
| The chips of a board differ from those of its type. | A `cpNode-IOX` with two chips. |
| The track circuits of one block are wired to two field units. | 3.22 |
| A channel is wired twice, other than by the motors of one gang, or a wiring names a terminal, a chip or a channel that does not exist. | 3.22 |
| A `MOTOR` states no channel. | 3.22 |
| A terminal is on a channel that cannot serve it. | An input on a `PCA9685`. |
| A pin of a chip's symbol states no number. | 3.20 |
| A servo output, an analog input or a pixel states `sense`. | 3.23 |

An element and a device have no ID, and what the item is of a finding on one is open ([Roadmap](Roadmap.md) 6, item 26). So are the IDs
of the checks.

### 5.4 Warnings

A warning is about the file: a newer version, or a word for a method that the loader does not know. The loader goes on.

## 6. Writing a File

A saved file states what the designer decided. Two saves of the same design are the same text.

**A file records a consistent model.** One edit can change several records: giving mast `830WAB` another ID changes
its record, the list of joint `J3` and the device that serves the mast. The model in memory passes
through the steps between, and a program saves when the edit is complete.

### 6.1 The order of the file

The same model always gives the same text, byte for byte. Each record has a line of its own.

| What | Rule |
| :--- | :--- |
| Characters | UTF-8, with a newline after each line and after the last. A character outside ASCII is written as itself. |
| Indentation | One space for each level. |
| Spacing in a line | One space after each colon and each comma, and none inside brackets. |
| Parts | `version`, `layout`, `railroads`, `rulebooks`, `places`, `offices`, `field units`, `processors`, `derived`. |
| Kinds, places and IDs | Sorted by character code. The bands, the annotations, the stations, the platforms and the four tables of the layout are so. |
| The fields of the layout, a subdivision, a line and a processor | In the order below, each on a line of its own. |
| The fields of a record | In the order below. A place writes its `location`, its `control point`, its `operator`, its `field` and its `office` before its kinds. The keys of a reference: `line` or `subdivision`, then `at`, then the kind, then `track` of a crossing, then `face`, then `end`, then `direction`, then `in`. |
| A record, a location, a station, an equation, a band, an ignored finding, a tag, a layer, a group, a recipe, an annotation, a route, a finding, an office, a field unit, a transport, a board, a device, an element that stands alone | On one line each, whatever its length. |
| The elements of a processor and of a device, and the devices | An element by `serves`, a device by the first of its `serves` or of its first element's: those of the plant first, then those of the office, then those of the field. Within each, the place, then the kind, then the ID, each by character code, then `head`. A CODE button has its station for its place. Elements of one object by `type`, then by their first terminal. The boards by their first chip. |
| An unordered list of IDs or references | The strings first, by character code. Then the objects, by their text. |
| An unordered list of DTC blocks | By where each begins along the line, and equal ones by their text. |
| An unordered list of assignments | By the first station of each, in the order of the line. |
| Any other unordered list of objects | By their text. |
| An ordered list | As the model has it. |
| A whole number | With no decimal point: `40`. |
| A distance | With the decimals that the designer stated, and one at the least: `83.0`, `46.34`. |

The order of the fields:

| Of | Order |
| :--- | :--- |
| Every record | `name` first, unless its row below places it, and `tags` and `layer` last. An entry with an `id` has it before its `name`. |
| The layout | `name`, `railroad`, `region`, `era`, `rulebook`, `mast family`, `car length`, `directions`, `preferences`, `defaults`, `tag table`, `layer table`, `groups`, `recipes`, `disabled checks`, `ignored findings`, `subdivision` |
| `preferences` | `switch names`, `main track numbers`, `trains keep to`, `new track`, `speed limits` |
| A subdivision | `kind`, `railroad`, `region`, `era`, `rulebook`, `mast family`, `car length`, `directions`, `preferences`, `method`, `office`, `line` |
| A line | `distances rise to`, `locations`, `stations`, `track class`, `equations`, `mains`, `method`, `passenger speed`, `freight speed`, `office`, `annotations` |
| An equation | `after`, `left`, `right` |
| A location | `distance` |
| A station | `service`, `platforms` |
| A platform | `sections`, `length`, `side`, `location` |
| A band of `mains` | `from`, `to`, `main tracks`. An entry of `main tracks`: `id`, `name`, `current of traffic` |
| A band of `method` | `from`, `to`, `is`, `DTC blocks` |
| A band of `passenger speed` or `freight speed` | `from`, `to`, `limit`, `tracks`. An entry of `tracks`: `track`, `limit` |
| An assignment | `from`, `to`, `is` |
| A DTC block | `name`, `from`, `to` |
| An annotation | `kind`, `name`, `at`, `from`, `to` |
| A tag | `factory tag`, `object types`, `meaning` |
| A layer | `description` |
| A group | `members` |
| A recipe | `shows`, `hides`, `expands`. A selection: `types`, `tags`, `layers`, `groups`, `places` |
| An ignored finding | `check`, `item`, `reason` |
| `section` | `a`, `b`, `length`, `track class` |
| `switch` | `common`, `normal`, `reverse`, `follows`, `location`, `track circuits`, `switch.authorization`, `switch.operation`, `switch.retries`, `switch.hand`, `switch.size`, `switch.distance`, `switch.letter`, `switch.speed.normal`, `switch.speed.reverse`, `switch.freight.normal`, `switch.freight.reverse`, `switch.ceiling.normal`, `switch.ceiling.reverse` |
| `derail` | `common`, `reverse`, `follows`, `location`, `track circuits`, `switch.authorization`, `switch.operation`, `switch.retries`, `switch.hand`, `switch.size`, `switch.distance`, `switch.letter`, `switch.speed.normal`, `switch.speed.reverse`, `switch.freight.normal`, `switch.freight.reverse`, `switch.ceiling.normal`, `switch.ceiling.reverse` |
| `crossing` | `tracks`, `location` |
| `irj` | `left`, `right`, `location`, `masts`, `method`, `track circuits` |
| `joint` | `left`, `right`, `location` |
| `edge` | `track`, `location`, `leads to` |
| `sign` | `kind`, `direction`, `location` |
| `track circuit` | `on`, `detector` |
| `mast` | `kind`, `signal`, `direction`, `heads`, `mast family`, `form`, `grade plate` |
| A railroad | `entries` |
| An entry of a railroad | `from`, `rulebook`, `mast family` |
| A rulebook | `from`, `masts`. The families and the forms by character code, and the indications of a form as the rulebook lists them. |
| A processor | `board`, `runs`, `boards`, `chips`, `defaults`, `transports`, `devices`, `elements` |
| A board | `type`, `chips` |
| A chip | `type`, `defaults` |
| `defaults` | `sense`, then the settings by character code |
| A terminal | `bit`, `sense` |
| A transport | `kind`, `broker`, `port`, `baud`, `nodes`, `encodings` |
| A device | `type`, `serves`, `wiring`, `elements`, then its settings by character code, `note` |
| An element | `type`, `head`, `serves`, `wiring`, then its settings by character code, `note`. The terminals by character code. |
| A finding of the derived part | `check`, `item`, `text` |
| An automatic signal of the derived part | `protects`, `approach`, `next` |
| A track circuit of the derived part | `covers` |
| A ladder of the derived part | `positions`. A position: `block`, `switches` |
| A stretch of `between` | `ends`, `blocks` |
| A route of the derived part | `sections`, `approach`. An entry of `sections`: `signal`, `switches`, `blocks` |
| A reference of `serves` | `line` or `at`, the kind, `face`, `direction`, `in` |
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
| What each track circuit covers | 3.13, and [`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit) |
| The automatic blocks | [`Object:AUTOMATIC_BLOCK`](DataModelObjects.md#16-objectautomatic_block) |
| The members of each gang | [`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking) |
| The limits of each interlocking | [`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking) |
| The routes of each mast | [`Object:ROUTE`](DataModelObjects.md#12-objectroute) |
| The positions of each ladder | [`Object:SELECTOR`](DataModelObjects.md#17-objectselector) |
| The binding of each field unit's end of a code line | [`Object:TRANSPORT`](DataModelObjects.md#23-objecttransport) |
| The findings | 5.3 |

**A reader checks it before use.** It compares the fingerprint in `of` with that of the stated part, as below. Where
they differ, the reader refuses the file and says that it has to be derived again.

**Each record is under the thing that the designer placed**: a track circuit, a mast, a line. What is stated is
not repeated there: the track circuits of a block, the tags and the names are in the stated part alone.

**The form so far** covers the routes, the automatic signals, the track circuits, the ladders, the signaled track between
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
The mast of the home signal at each end.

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

**`places`** · object: place to its `route`, its `automatic`, its `track circuit`, its `names`, its `ladder` and its `findings`

**`route`** · object: controlled mast to the list of its routes<br>
The routes of that place, each under the mast where it begins ([`Object:ROUTE`](DataModelObjects.md#12-objectroute)).
A route goes the way that its mast faces, and ends at the next joint that has a mast, or at the end of signaled track: where dark track begins (3.13), or at an edge
whose `leads to` is `null` or a subdivision (3.12). At this point it seems
correct that a route onto dark track ends at the beginning of that track (owner, 2026-12-25): it lists no switch and no block of the dark track, and it is one
route however that track branches. A way that reaches dark track with a switch or a derail that the dispatcher works or releases is left out, and is a finding (5.3). At this point it seems correct that
a route is written over every switch of its way, whatever the authorization and the operation of the switch (owner, 2026-12-26; [`Object:ROUTE`](DataModelObjects.md#12-objectroute)).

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
    "8WA": [{
     "sections": [
      {"signal": "8",
       "switches": {"7": "REVERSE"},
       "blocks": ["7T1"]}],
     "tail": "end of signaled track"}]
```

</td><td>

**`tail`** · `"end of signaled track"` · Where the route ends there<br>
Dark track begins where the route ends, or the route ends at an edge whose `leads to` is `null` or a subdivision
([`Object:ROUTE`](DataModelObjects.md#12-objectroute)).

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
   "track circuit": {
    "827T1": {"covers": [
     {"derail": "827D"},
     {"section": "S2"},
     {"switch": "827"}]},
    "829T1": {"covers": [
     {"switch": "829"}]},
    "832T": {"covers": [
     {"section": "S1"}]},
    "834T": {"covers": [
     {"section": "S4"}]}
   },
```

</td><td>

**`track circuit`** · object: current-sensing track circuit to what it covers<br>
Each current-sensing track circuit that the file states at that place. An optical one covers the spot where it stands, and a default OS section
covers its switch (3.8). Both are left out.

**`covers`** · list of references, unordered<br>
Each section, switch, derail and crossing from where the detector stands out to the nearest insulated joints or edges.
A track circuit that covers a switch is an OS section (3.13), as `829T1` and `827T1` are. Derail `827D` lies in `827T1`, since no
insulated joint stands between it and switch 827.

A block is occupied while any of its track circuits is (3.13).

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
   "names": {
    "switch": {"SW2": "829"},
    "derail": {"D1": "827D"},
    "signal": {"SG2": "830"},
    "mast": {"M4": "830WAB"}
   },
```

</td><td>

**`names`** · object: kind to its things, each with its name · Left out where the place has none<br>
What people call a switch that states a distance, its followers, its signal and the controlled masts of that signal
(3.8, 3.14, 3.15). A thing with no entry is called by its ID. Two things of one kind at a place with one name are a
finding.

</td></tr>
<tr valign="top"><td>

```js
   "findings": [
    {"check": "expected field",
     "item": {"irj": "J1"},
     "text": "nothing on its left"},
    {"check": "expected field",
     "item": {"irj": "J2"},
     "text": "nothing on its left"}
   ]
  }
 },
```

</td><td>

**`findings`** of a place · list of findings, unordered<br>
What the checks found on the things of that place.

**`check`** · ID of a validation check<br>
The check that gives it. The ID here is illustrative.

**`item`** · reference<br>
The one object that it is about.

**`text`** · text<br>
What the check says of the item, for people. *Proposed, and not yet ruled:* a finding has this field. Whether the finding is ignored, and why, is in the layout's list alone (3.1).

**`findings`** beside `places` · list of findings, unordered<br>
What they found on the lines, the offices, the field units and the processors. Left out where there is nothing.

</td></tr>
<tr valign="top"><td>

```js
 "field units": {
  "Corporal": {"code lines": {
   "SouthCTC": {
    "processor": "SouthCTC",
    "transport": "MQTT",
    "encoding": "AAR"}}}
 }
}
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

The fragments above are of Corporal and the part of Sargent that ends the track between them: one of Corporal's routes, from
`830WAB` through switches 829 and 827 to joint `J1`, the automatic signals of Corporal, what its track circuits cover, the stretch `832T` between the two home signals, and
the binding of Corporal's end of the code line. The ladder is of Watsonville.

**The fingerprint** tells whether the derived part still belongs to the stated part:

1. Take the file's object without `derived`, with each unordered list sorted as 6.1 says.
2. Write it as JSON with the keys of every object sorted by character code, no spaces and
   no newlines, numbers as 6.1 writes them, and characters outside ASCII as themselves, in
   UTF-8.
3. Take the SHA-256 of those bytes.
4. Write `sha256:` and the first 16 hexadecimal digits, in lower case.
