[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ Data Model (proposal)**
---

# The Layout Data Model: a Proposal

**Status: a proposal for the owner to correct. Nothing here is built, and no code has moved.**
It answers the charter, [issue 33](https://github.com/plocher/Codeline/issues/33), section 4. The
charter's rulings are cited as "ruling N". A line marked *(mine)* is this writer's reading and is
not the owner's word. Section 13 lists what the owner is asked to rule on.

This document describes a model, not a file. The examples use an outline notation that is not a
file format. There is no schema, no migration plan and no code here.

---

## 1. The Model in One Page

- **A layout is a set of appliances.** An appliance is one railroad thing: a switch, a signal, a
  track circuit, a maintainer call. It is stated once (rulings 1, 2).
- **An appliance has four kinds of statement**, and no others: its **properties** (what it is),
  its **links** to other appliances (section 4), its **places** (section 5), and nothing about how
  it is built.
- **An appliance implies its devices** (ruling 4). A switch with a motor implies a turnout. A switch
  the dispatcher asks for implies a lever and two lamps in every office. Nobody states an implied
  device.
- **A binding says how one device is built in one location**: simulated, pins of a board, a proxied
  node, a glyph on a screen. The thing that carries the device states the binding: a field unit's
  hardware, or an office (ruling 5). A device with no binding is simulated, or on a screen is a
  glyph.
- **Everything else is computed**, by a library, when it is asked for (ruling 8): the functions,
  the stations and their charts, the extent of a track circuit, the regimes, the routes, the
  findings. None of it is stored in the model.
- **A chart, a track plan and a machine face are views** of the same appliances (ruling 3). An edit
  in any view writes an appliance's properties, links or places.

| Level | What it is | Example | Stated? |
| :--- | :--- | :--- | :--- |
| Appliance | A railroad thing | switch `1` | Stated, once |
| Device | A part that moves, senses, is worked or shows | its turnout; its crew lever | Implied by the appliance |
| Binding | How one device is built in one location | pins `M`, `N`, `R` on `Corporal/0x22` | Stated by its carrier, or absent |

**A conflict of words, to be ruled on (section 13, question 1).** The charter's "appliance" is the
railroad thing (a switch). The repository's "Smart Appliance" is the typed endpoint below the vital
logic (a `TURNOUT`). `AGENTS.md` says "one declared switch is two objects: the switch and its
turnout appliance". In this document *(mine)* "appliance" is the railroad thing, and a field device
is realized as a Smart Appliance of the catalog: the switch implies a turnout, and the turnout is a
`TURNOUT`.

---

## 2. Who Uses an Appliance

Ruling 2 names three cases. Which case an appliance is in is computed from its own properties. It is
never stated as a property of its own.

| Case | Meaning | What it implies | Examples |
| :--- | :--- | :--- | :--- |
| **Field only** | The field unit's logic uses it. The dispatcher neither works it nor sees it. | Field devices. No function, no office device. | A `crew` switch. A permissive signal. A track circuit the dispatcher does not see. A crew's selector. A crossing. |
| **Across the code line** | The dispatcher works it, sees it, or both. | Field devices, functions on the code line, and office devices in every office. | A `dispatcher`, `dual` or `locked` switch. A controlled signal. A track circuit the dispatcher sees. A maintainer call. |
| **Office only** | Only an office uses it. The field unit does not know it. | Office devices. No function of its own. | A CODE button. The dispatcher's yard selector. |

What decides the case, for each kind:

- **Switch**: its `Authorization` (section 7).
- **Signal**: its `Kind`. `CONTROLLED` is across the code line. `ABSOLUTE` and `PERMISSIVE` are
  field only.
- **Track circuit, contact, field lamp**: one stated property that says the dispatcher sees it.
  The present file cannot state this (charter section 6). *(mine)* The property is `Indicated`,
  and its values are `yes` and `no`. The word and the default are question 5.
- **Maintainer call**: always across the code line.
- **CODE button, the dispatcher's selector**: always office only.

---

## 3. The Kinds of Appliance

For each kind: what is **stated**, what is **implied** (devices), what is **computed**. Every
appliance also states its name and the interlocking it belongs to (section 6); the tables do not
repeat that.

### 3.1 Switch

A derail is a switch (the owner, issue 25: "a derail **isa** switch at heart").

| | |
| :--- | :--- |
| **Stated: properties** | `Authorization`, `Operation` (section 7). `Derail: yes` for a derail. The indication ceiling of each leg (`N`, `R`). The travel limit, where it is not the layout's. |
| **Stated: links** | *follows* its leader, for a gang follower. *OS*: its own detector circuit, where it has one. |
| **Stated: places** | On the track: its three legs `C`, `N`, `R` (a derail: two). On a drawing. On a machine face, for each office with columns. |
| **Implied: field** | With a motor (`Operation` not `manual`): a turnout. With no motor: its two point contacts, where they are bound. When the crew may ask and a motor exists (`crew`, `locked`, `dual`): the crew's lever and its two lamps. When `locked`: the electric lock (its lock contact, request button and release lamp). A follower implies only its turnout. |
| **Implied: office** | When the dispatcher may ask (`dispatcher`, `dual`): a switch lever and two lamps. When `locked`: a lock lever and two lamps. A follower implies nothing. |
| **Computed** | Its functions: `NORMAL`, `REVERSE` as controls and indications; or `RELEASE`, `RELEASED`, `REQUEST`. The circuit that covers it when it has no OS circuit of its own. Its gang. The routes over it and the signals that protect it. The glyph that draws it. |

*(mine)* The electric lock is a part of the switch, implied by `locked`, and it covers the switch's
gang. It is not an appliance of its own. That is how the present file and the code line treat it
(lock `827` is switch `827`). Question 8 asks whether one lock may cover switches that are not one
gang.

### 3.2 Signal and Mast

A **signal** is what the office and the logic call one protected place: `828`, or `F044` on a
screen office. A **mast** is a structure that stands at a joint and faces one way. A signal has one
or more masts. The present file has no record for a signal: it exists only as the word `828` on two
masts and on one lever.

*(mine)* Both are appliances. The signal is the one the dispatcher works. The mast is field only: no
office knows it (the code line carries no per-mast function).

| | Signal | Mast |
| :--- | :--- | :--- |
| **Stated: properties** | `Kind`: `CONTROLLED`, `ABSOLUTE`, `PERMISSIVE`. The time-locking duration, where it is not the layout's. | `Style` (single, double, triple, dwarf). Its heads, top down, each a letter and a head type (`TypeD`, `H2`). |
| **Stated: links** | None. | *mast of* its signal. |
| **Stated: places** | On a machine face, for each office with columns. | On the track: the joint it stands at, and the side of the joint it governs. The way it faces on the page (`LEFT`, `RIGHT`). On a drawing. |
| **Implied: field** | None. | A signal mast and its heads. |
| **Implied: office** | When `CONTROLLED`: a signal lever and its lamps. | A mast glyph on a model board that draws masts. |
| **Computed** | Its functions: `STOP`, and `LEFT` or `RIGHT` for each way a mast of it faces; `LEFT`, `RIGHT`, `TIME` as indications. | The indications it presents (from the rulebook and its heads). Its approach and governed circuits. Its routes. The next signal beyond each route. |

A signal's name is any name. Digits are a limit of a lever machine, and are checked only where the
signal has a column on one (issue 11).

### 3.3 Track Circuit

| | |
| :--- | :--- |
| **Stated: properties** | `Indicated` (section 2). `Kind`, where it is not plain: `boundary` (a detector at one point, between two circuits, as `833T`), `virtual` (the sum of other circuits, as Watsonville's `841T`). |
| **Stated: links** | *detects*: the track it stands on (one piece is enough; the extent is computed). For `virtual`: *sum of* its member circuits. |
| **Stated: places** | On the track, through *detects*. On a drawing. |
| **Implied: field** | A sensor. A fascia lamp where one is bound (`1T1` at Corporal has one). |
| **Implied: office** | When `Indicated`: a lamp on every model board. |
| **Computed** | Its extent: every piece of track from its own, up to the joints. Its function `OCCUPIED`, when `Indicated`. Which switches it covers. |

A switch's OS circuit is an ordinary track circuit, stated once. The switch links to it (*OS*). In
the present file `827T1` has no record of its own: it exists as the word `TC: 827T1` on the switch,
as an `OCC` pin on the switch's field device, and as the word `827T1K` on an office lamp.

### 3.4 The Other Kinds

| Kind | Case | Stated | Implied | Computed |
| :--- | :--- | :--- | :--- | :--- |
| **Maintainer call** | Across | *at* a control point. | Field: a lamp. Office: a two-position lever and a lamp. | `CALL`, control and indication. |
| **Field lamp** (a repeater, `EFL`) | Field, or across when `Indicated` | What it shows (*shows*). `Indicated`. | Field: a lamp. Office, when `Indicated`: a lamp. | `LIT`. |
| **Contact** (Sargent's `HBA`) | Field, or across when `Indicated` | `Indicated`. Its milepost. | Field: a sensor. Office, when `Indicated`: a lamp. | An indication. |
| **Selector** | Office only (the dispatcher's, Watsonville) or field only (a crew's, Staging) | Who works it. *works*: the ladder, by the switch at its throat. | A rotary control or a set of click targets, where it is worked. | Its choices: one per track of the ladder, each an alignment of the ladder's switches, from the track graph. |
| **CODE** | Office only | Nothing: one exists for each station. | A button, in every office. | Which station it sends, and so which columns it reads. |
| **Single stroke bell** | Office only, optional | That the office has one. | A bell. | It rings once when an OS circuit's lamp turns on (ruling 19). |
| **Code line activity lamp** | Office only, optional | That the office has one. | A lamp. | It blinks as frames go out or come in (ruling 19). |
| **Train order board** | Field only | *at* a railroad station. The way it faces. `Style`. | A train order mast, and the operator's lever. | |
| **Crossing** | Field only | *protects* a road crossing on the track. | A crossing appliance. | Its approach circuits. |

A model-board lamp is not an appliance. It is the office device that an indicated appliance
implies. An office may bind it and place it; it states nothing else (ruling 5). A lamp that shows
several appliances at once (the present schema allows an expression) is question 12.

---

## 4. The Kinds of Link

A link is a statement on one appliance that points at another thing by its identity. It is never
two records that happen to carry the same name. Renaming a thing therefore breaks no link.

| Link | From, to | Stated or computed | Meaning |
| :--- | :--- | :--- | :--- |
| **belongs to** | appliance → interlocking | Stated; or absent, when the layout has one interlocking (section 6) | Which vital logic owns it. Ownership is logical, not electrical (issue 5). |
| **at** | appliance → control point | Stated only where the interlocking has several | The named place it is at. |
| **follows** | switch → switch | Stated on the follower | A gang. The leader's name is the gang's name (ruling 18). |
| **OS** | switch → track circuit | Stated, or absent | The switch's own detector circuit. Absent means it has none, and the model does not say otherwise (issue 25). |
| **detects** | track circuit → track | Stated | The circuit reports this track. |
| **mast of** | mast → signal | Stated | The mast is one of that signal's. |
| **works** | selector → switches; any stated control → what it works | Stated only where it is not implied | The control makes a demand of the appliance. An implied lever needs no link: it is its appliance's. |
| **shows** | lamp → appliance | Stated only where it is not implied | The lamp repeats the appliance's state. An implied lamp needs no link. |
| **protects** | signal → the switches and track of its routes | Computed from the track | Section 13, question 9, asks whether it may also be stated. |
| **reads** | interlocking → an appliance of another interlocking | Computed from the track | The approach circuit beyond a signal, the next signal beyond a route (issue 5). A sensor may have many readers. A commanded appliance has one commander: its owner. |
| **sum of** | virtual track circuit → track circuits | Stated | Occupied when any member is. |

"Is on", the brief's fifth link, is a place and not a link between appliances. Section 5.

---

## 5. The Kinds of Place

An appliance that stands for a physical structure can have places. There are three kinds. They are
independent, and **each can be absent**. An appliance with no place of some kind is valid. The
library reports it as missing in that view ("not on the track plan", "unplaced on this machine");
it is not an error (charter section 3).

| Place | What it answers | What is stated | Who states it |
| :--- | :--- | :--- | :--- |
| **Track** (a graph) | What is this connected to? | For a switch, what each leg joins. For a mast, its joint and the governed side. For a circuit, a piece it detects. | The appliance |
| **Drawing** (geometry) | Where is it drawn? | A drawing, a position, a turn or mirror. A milepost is a place of this kind on the railroad itself. | The appliance, once for each drawing it is on |
| **Machine face** (a grid) | Where does the dispatcher find it? | A column of a machine face. | The office (ruling 5) |

*(mine)* These are ruling 2's "graph", "geographic" and "grid", in that order.

A column is always stated and never computed (ruling 5). A machine face does not need a machine:
the screen office's US&S view draws the same columns, and its Digicon view ignores them. *(mine)* So
a layout states one machine face, and a physical machine, where one is built, adds only bindings to
it. An appliance with no column is "unplaced" on that face and is still valid.

### The Track

The track is the place itself. *(mine)* Track is not an appliance: it does nothing, senses nothing
and shows nothing. It is made of:

- **Pieces of track.** A piece runs between two nodes. A piece may state a **name** of its own
  (`Sand-Spur`, `Milpitas Yard`), whether or not a circuit detects it (issue 8).
- **Nodes**: a switch (three legs), an insulated joint (two sides), an end of track (a bumper, an
  industry, the edge of what is modeled).
- **Rules on the track.** A regime (GCOR Rule 10 CTC, Rule 14, Rule 6.13 yard limits) is stated on
  **one side of a joint**: that side is under the regime (the owner, issue 16). A current of
  traffic (Rule 9.14) is stated on a piece, with its direction. How far each reaches is computed.

The track of a layout is one graph. A piece that runs from Corporal to Christopher is one piece; it
is not two nets joined by matching names on two sheets. That is what lets *reads* be computed.

The glyph that draws an appliance is computed from what the appliance is (`crew` and `power` draw
as today's `Switch_Local`). A drawing place states only where, and how turned *(mine)*.

---

## 6. Layout, Interlocking, Control Point, Field Unit, Code Line, Station, Office

| Word | What it is | Stated |
| :--- | :--- | :--- |
| **Layout** | One railroad, as modeled: every appliance, the track, the code lines, the offices. | Its name, railroad, era, rulebook. |
| **Interlocking** | The appliances that one vital logic works as a unit. Every appliance belongs to exactly one. | Its name. |
| **Control point** | A named place within an interlocking: what the railroad calls the location (`Gilroy North`, `Gilroy South`). It has a milepost, and a maintainer call is at it. | Its name, its milepost; only where an interlocking has more than one, or the name differs. |
| **Field unit** | The vital logic of one interlocking, and where it runs. *(mine)* | The processor or host it runs on, and that hardware's boards. Absent: it runs simulated on the host. |
| **Code line** | What joins the offices to the field units. It has an encoding (AAR tokens, US&S 506) and a transport (MQTT, a relay line). A field unit is on exactly one (ruling 14). | Its name, encoding, transport. |
| **Station** | The unit of address and of atomic frames on a code line: a group of functions. | Nothing on an AAR token line: a station is an interlocking. On a 506 line: its address and the step of each function, stated with the code line (ruling 14). |
| **Office** | Something that presents every function of a code line to a dispatcher. A screen office always exists; a machine is the optional part (ruling 6). | The column of each appliance on its machine face. For a machine: also its name, its style (`US&S`, `GRS`) and the bindings of its devices. For the screen office: no binding; US&S or Digicon is a preference, not model (ruling 5). |

How they relate:

- A layout has one or more interlockings, one or more code lines, and one or more offices.
- An interlocking has one or more control points, one field unit, and is on one code line through
  its field unit.
- A code line groups the functions of its interlockings into stations. On an AAR token line each
  interlocking is one station. On a 506 line an interlocking is several, because a station there
  is limited in size.
- An office serves one code line. One office at a time is active on a code line, by discipline
  (ruling 6, issue 21).
- A function belongs to its appliance (ruling 14). The functions of an interlocking are those of
  its appliances. A chart is one station's functions, ordered and spelled. Functions, stations'
  contents, charts and chart identities are all computed; none is stated.

**The office logic** is the same in every office, and is not model (ruling 19). On a CODE press
it reads the levers in that station's columns, encodes a control frame and sends it. On an
indication frame it decodes it and sets the lamps. It may ring the bell and blink the activity
lamp. A lever is only a lever and a lamp only a lamp: neither makes a frame. What the model gives
this logic is computed: for each station, which lever and lamp devices stand for which functions.

**What is not stated is the single one of its scope.** *(mine, from the owner's hierarchy in issue
26 and his ruling in issue 15)* A layout that states no interlocking has one, named for the layout.
An interlocking that states no control point is one, named for the interlocking. A layout that
states no code line has one, simulated. A layout that states no machine has the screen office. So a
new layout needs none of these before its first appliance, and an appliance in a layout of one
interlocking need not say which it belongs to.

The word "plant" is not used in the model (ruling 14). Where the repository says "a field unit's
plant", this model says "the appliances of an interlocking".

**Two meanings of "station", to be ruled on (question 10).** The present file's `layout.stations`
holds `Gilroy`, a railroad's timetable station, where the train order board stands. The code line's
station is another thing. The model needs two words.

---

## 7. The Switch Vocabulary

Two properties, the railroad's own. `Authorization` has new words (ruling 15); `Operation` keeps
its words.

| `Authorization` | Who may ask for the points | Was |
| :--- | :--- | :--- |
| `dispatcher` | The dispatcher, over the code line. | `controlled` |
| `dual` | The dispatcher and the crew. | `dual` |
| `locked` | The crew, after the dispatcher releases an electric lock. | `locked` |
| `crew` | The crew. The dispatcher has no part. | `uncontrolled` |

| `Operation` | How the points move |
| :--- | :--- |
| `power` | A motor. |
| `spring` | A motor; returns to normal by itself. |
| `automatic` | A motor; returns on a trigger. |
| `variable` | A motor; never returns. |
| `manual` | No motor. The crew's fingers are the motor. |

- The field unit drives every switch that has a motor, whoever asks (ruling 16).
- `manual` pairs only with `crew` (ruling 16). A `manual` switch is hand thrown; the field unit can
  still read its point contacts and its OS circuit, and use them.
- A `crew` switch with a motor is crew operated, with a lever on the fascia. It is not hand thrown.
- Never a bare "controlled" (ruling 17): say who asks, and say separately whether there is a motor.

**Where the charter and the repository disagree** (question 7):

- `docs/Codeline.md` refuses `manual` only with `controlled` and `dual`, so it allows `locked` with
  `manual`: a hand-thrown switch under an electric lock, which is common on the prototype. Ruling 16
  allows `manual` only with `crew`.
- `docs/Codeline.md` says of `dual`: "the crew takes over if the code line fails". Ruling 16 says
  "the dispatcher, the crew with fascia devices, or both", with no condition. The table above
  follows the ruling.
- The repository still has the old words everywhere (`engine/Types.h`, `tools/station_file.py`,
  the docs, `AGENTS.md`). The station file's words are below the generators and do not change in
  milestone 1 (charter section 5); the generator translates.

---

## 8. What Is Computed, and When

The model holds only what is stated. A library computes the rest from it, each time it is asked
(ruling 8). These are questions the library answers, not files and not a pipeline. Each needs only
the ones above it.

1. **The single ones**: the interlocking, control point, code line and office that are not stated
   (section 6).
2. **The devices** each appliance implies, and for each device its binding or its simulated
   stand-in.
3. **The functions** of each appliance, of each interlocking, and of the layout.
4. **The stations** of each code line and each station's **chart**: its functions in order, their
   spelling on that encoding, and its identity.
5. **The track**: the extent of each circuit, the circuit that covers each switch, the regime of
   each piece, each gang.
6. **The routes**: the signal-protected routes of each mast, and what each interlocking reads from
   its neighbours.
7. **The findings**: what contradicts (an **error**: `manual` with `dispatcher`) and what is not
   there yet (**missing**: a switch with no OS circuit, a leg that leads nowhere, an appliance with
   no place).
8. **The generators' outputs**: a station file, a panel file, later firmware and shop documents
   (ruling 9). They are outputs, not model.

Studio asks after every edit. A command-line tool asks once. Nothing is written back into the model.

The spelling of a function (`1NWS`) is computed from the appliance's name and the code line's
encoding. The present file states it on several records (`Indication: 1T1K`, `Control.NWS:
829NWS`); the new model states it nowhere.

---

## 9. Worked Example: Switch 1 at Corporal

Switch `1` lies west of Corporal, past the last signal, beyond `827` reverse and its derail. The
crew works it with a lever on the fascia; a motor moves it.

### What the present file says

Four records, joined by the name `1`, from two drawings:

| Record | Says |
| :--- | :--- |
| `interlockings.Corporal.appliances.1` | `Appliance: switch`, `Style: local`, `CP Name: Corporal`, `TC: 1T1`, `Indication: 1T1K`, `IndicationCeiling: RESTRICTING/RESTRICTING`; legs `C`, `N`, `R` as lists of net members. |
| `interlockings.Corporal.geometry.appliances.1` | At (95.25, 19.05), glyph `Switch_Local`. |
| `devices[]`, `Appliance: switch`, `Name: 1` | `Style: powered, lock, dual`; pins `M` `Corporal/0x22/B6`, `N` `B7`, `R` `B8`. |
| `devices[]`, `Appliance: lever`, `Name: 1`, `Style: switch` | Pins `NWS` `B4`, `RWS` `B3`, `NWK` `B1`, `RWK` `B2`. |

And beside them:

- `devices[]`, `Appliance: lamp`, `Name: 1T1`: pin `LAMP` `B5`. It is the only record of circuit
  `1T1` other than the word `TC: 1T1`. No pin is bound for its detector.
- `derived`: `osCircuit: Corporal:1T1`, `controlPoint: Corporal:Corporal`, and `serves: Corporal:1`
  on each device, which is the join by name written down.
- The two `Style` values disagree: `local`, and `powered, lock, dual`. `tools/station_file.py`
  reads the first, through its stopgap table, as `uncontrolled power`.
- The charter's table says a fifth record, an office lever, exists under `officeUnits`. For switch
  `1` there is none, correctly: the dispatcher does not ask for it. `829` has one.

### In the new model

Stated, once:

```text
switch 1                                  (belongs to Corporal: the only control point, so not stated)
    Authorization   crew
    Operation       power
    ceiling         N: RESTRICTING   R: RESTRICTING
    OS              -> track circuit 1T1
    on the track    C -> joint J1, side A        (side B is circuit 01T; Rule 14 is stated on side A)
                    N -> end "Beet Loader 2"
                    R -> end "Beet Loader 1"
    on a drawing    Corporal, at (95.25, 19.05)

track circuit 1T1
    Indicated       no
    detects         the piece from switch 1's leg C to joint J1
```

Stated by the field unit's hardware (the bindings; absent in a design that is not built):

```text
processor Corporal, board 0x22
    switch 1 / turnout       M B6    N B7    R B8
    switch 1 / crew lever    contacts: normal B4, reverse B3     lamps: normal B1, reverse B2
    track circuit 1T1 / fascia lamp    B5
```

Implied, not stated: a turnout; a crew's lever with two contacts and two lamps; a sensor for `1T1`
(simulated: nothing binds it); a fascia lamp for `1T1`.

Computed: no function (the dispatcher has no part), so nothing in Corporal's chart; no office
device; the glyph; the circuit that locks it (`1T1`); that no signal protects a route over it.

What changed in meaning:

- One switch, where there were four records and two `Style` words.
- `1T1` is a thing. That its detector is not bound is now visible; today nothing shows it.
- No pin states a level (`sense: low` is gone). A level is how a board is built, below the driver
  (the owner, 2026-12-04).
- The pin names `NWS`, `RWK` are code line spellings used as pin names on a fascia lever. The
  binding names the device's parts in the device's words.

---

## 10. Worked Example: Signal 828 and Its Masts

Signal `828` at Corporal has two masts: `828EA` on the main from Christopher, facing right, and the
dwarf `828WA` behind derail `827D`, facing left.

### What the present file says

Eleven records, and none for the signal itself:

| Record | Count | Says |
| :--- | :--- | :--- |
| `appliances.828EA`, `appliances.828WA` | 2 | `Appliance: mast`, `Kind: CONTROLLED`, `signal: 828`, `heads: A`, `Style: single` or `dwarf`, `facing: RIGHT` or `LEFT`. |
| `geometry.appliances.828EA`, `.828WA` | 2 | Position, glyph, rotation. |
| `track.joints[]`, `Kind: IRJ_SIGNAL` | 2 | `mast: Corporal:828EA`, its `approach` and `governed` nets. |
| `devices[]`, `Appliance: mast` | 2 | A name only. |
| `devices[]`, `Appliance: head`, `Style: TypeD` | 2 | `appliance: Corporal:828EA`, `part: A`. |
| `encoders[]`, `Kind: 3MUX2A` | 2 | Pins `S0`, `S1` on `Corporal/0x20`. |
| `officeUnits.SouthCTC.devices[]`, `Appliance: lever`, `Name: 828`, `Style: signal` | 1 | `Control.HS: 828HS`, `Control.NGS`, `Control.SGS`, `Indication.NGK`, `Indication.SGK`, `Indication.STOP: 828TEK`; six pins on `SouthCTC/0x1A`; `column: SouthCTC:11`. |

`828` is stated three times as a word (two masts, one lever) and joined by matching.

### In the new model

Stated, once:

```text
signal 828
    Kind            CONTROLLED

mast 828EA
    mast of         -> signal 828
    Style           single
    heads           A: TypeD
    on the track    at joint J2; governs the side of switch 827's leg C; faces RIGHT
    on a drawing    Corporal, at (17.78, 39.37), turned 180

mast 828WA
    mast of         -> signal 828
    Style           dwarf
    heads           A: TypeD
    on the track    at joint J3; governs the side of derail 827D's leg C; faces LEFT
    on a drawing    Corporal, at (74.93, 15.24)
```

Stated by the field unit's hardware:

```text
processor Corporal, board 0x20
    mast 828EA / head A      3MUX2A: S0 A1, S1 A2
    mast 828WA / head A      3MUX2A: S0 A3, S1 A4
```

Stated by the office: the column on the machine face, and the bindings of the machine `SouthCTC`
(a US&S machine):

```text
machine face
    signal 828      column 11
machine SouthCTC
    signal 828      lever contacts: NGS B2, SGS B4, HS B3      (board 0x1A)
                    lamps: NGK B6, SGK B7, stop B8
```

The contact and lamp names here are the present file's. Which of `NGS` and `SGS` is the lever's
left was not checked for this example.

Implied: a signal mast with one head, twice; in every office a three-position signal lever and its
three lamps. On the screen office these are glyphs and need no statement.

Computed: the controls `STOP`, `LEFT`, `RIGHT` and the indications `LEFT`, `RIGHT`, `TIME` (one
`LEFT` because one mast faces left, one `RIGHT` because one faces right); their spelling; the
indications each mast presents; each mast's approach circuit (`828EA`'s is Christopher's `819T`,
which Corporal *reads*); the routes; the lever's red lamp, which is display only.

What changed in meaning:

- The signal is a thing with a name. On a screen office it is `F044` and needs no number.
- The joint no longer names the mast and the mast its signal by words; the mast states where it
  stands.
- A mast's name (`828EA`) repeats its signal, its direction and its heads. Whether the name is
  stated or composed is question 3.

---

## 11. The Charter's Two Scenarios

Given Studio, a new layout, everything simulated, and nothing yet.

### When the first dispatcher's switch with a motor is drawn

Studio writes one record:

```text
switch 1
    Authorization   dispatcher
    Operation       power
    on the track    C, N, R -> nothing yet
    on a drawing    the layout's, at (x, y)
```

Then, with nothing else stated, the library answers:

| The charter says | Where it comes from |
| :--- | :--- |
| Defaults exist: one interlocking, one code line, one station. | Section 6: the single one of each scope. The station is the interlocking, on the simulated AAR token line. |
| `NORMAL` and `REVERSE` exist as controls and indications. | Section 3.1: `dispatcher` gives the switch those four functions. |
| The chart has its rows and an identity. | Section 8, step 4: one station, four functions, spelled `1NWS`, `1RWS`, `1NWK`, `1RWK`; the digest of that. |
| A simulated turnout exists. | `power` implies a turnout; no binding, so simulated. |
| A lever glyph exists. | `dispatcher` implies a lever in every office; the screen office draws it. |
| Missing: an OS circuit. | No *OS* link. |
| Missing: a protecting signal. | No route of any mast crosses it. |
| Missing: legs that lead nowhere. | Three legs join nothing. |

### When the first chart rows `1NWS`, `1RWS` are typed

The chart is a view (ruling 3). Studio reads each row through the code line's encoding: `1NWS` is
the control (switch, `1`, `NORMAL`). No switch `1` exists, so Studio writes one:

```text
switch 1
    Authorization   dispatcher        (narrowed to dispatcher or dual; see below)
    Operation       power             (narrowed to anything but manual)
```

It is the same record as above, without its two places. Everything the library answered above
follows again: the indications, the turnout, the lever glyph. The same three things are missing,
and one more: the switch has no place on the track plan. That is a finding, not an error.

**"Narrowed" needs a ruling (question 6).** A control row says only that the dispatcher asks, so
`Authorization` is `dispatcher` or `dual`, and `Operation` is not `manual`. *(mine)* Studio writes
the first of each (`dispatcher`, `power`) and reports both as assumed, with the other values on
offer. The other reading is that a property may be left unstated, with only its allowed values
known; the model would then need a way to state "the dispatcher asks" apart from `Authorization`.

---

## 12. The Charter's Checks

### The issues of the charter's section 6

| Issue | The model | Why |
| :--- | :--- | :--- |
| [5](https://github.com/plocher/Codeline/issues/5) A field unit reads only its own interlocking | **States** | Ownership is stated (*belongs to*). The track is one graph, so what an interlocking *reads* beyond itself is computed. The host subscribing to it is work below the model. |
| [8](https://github.com/plocher/Codeline/issues/8) Track has no name of its own | **States**, partly **open** | A piece of track states a name, with or without a circuit. Whether a block of authority is the same thing as a named track is question 2. |
| [11](https://github.com/plocher/Codeline/issues/11) A signal is digits only | **Dissolves** | A signal is an appliance with a name. Digits are checked only where it has a column on a lever machine. |
| [14](https://github.com/plocher/Codeline/issues/14) Functions come from the field, not from levers | **Dissolves** | A function belongs to its appliance. No lever is stated at all; an office adds only a column and bindings. |
| [15](https://github.com/plocher/Codeline/issues/15) An interlocking with no house | **Dissolves** | What is not stated is the single one of its scope. |
| [16](https://github.com/plocher/Codeline/issues/16) Regime signs | **States**, partly **open** | A regime is stated on one side of a joint; nothing is counted. Whether a regime with no boundary floods the layout is not answered here. |
| [18](https://github.com/plocher/Codeline/issues/18) Staging's ladder, motors and rotary | **States** | The motors are `Operation`. The rotary is a selector the crew works, field only, with *works* to the ladder. Tracing the Logix is the importer's work. |
| [20](https://github.com/plocher/Codeline/issues/20) Office devices | **States** | Appliance, implied device, binding; an office states placement and bindings. The office logic between devices and frames is ruling 19 and is not model. |
| [25](https://github.com/plocher/Codeline/issues/25) A switch given an OS circuit it does not state | **Dissolves** | *OS* is a stated link or it is absent. The covering circuit is computed and is called that. |
| [26](https://github.com/plocher/Codeline/issues/26) `control_point.unreached` per appliance | **Dissolves** | With issue 15. |
| [32](https://github.com/plocher/Codeline/issues/32) The chart computed twice, stored nowhere | **Dissolves** | One library computes it; it is stored nowhere, by ruling 8. This reverses the direction issue 32 proposes (store it in `derived`). |
| [3](https://github.com/plocher/Codeline/issues/3) The yard selector | **States**, **open** above it | The dispatcher's selector is an office-only appliance with *works* to the ladder; its choices are computed. Ruling 19's logic reads levers in columns; how a selector's choice, or entrance-exit working, is built on top of it is open (charter section 8). |

Also: [13](https://github.com/plocher/Codeline/issues/13) is **stated** (*follows*; no name is
read). A track circuit can say the dispatcher sees it (`Indicated`), and a model-board lamp is
implied only then (charter section 6).

### The second corpus: UP-Oakland-Sub

Read from `tools/cats_import.py` and `kicad/up-oakland-sub/`. Nothing in it needs a KiCad idea.

| CATS states | In the model |
| :--- | :--- |
| One screen office, no levers, no columns | The screen office, which states nothing. No machine. |
| 45 signals named `F044.AB`, `M010.D` | Signals `F044`, `M010`; masts with heads. No number is needed. |
| Eight named blocks with no detector | Named pieces of track, no circuit. |
| 14 of 31 switches with no OS circuit | No *OS* link. |
| Switches with a motor and a crew's request | `dual`, `power`. |
| No control point, no field processor | The single control point of each interlocking. No field unit stated: simulated, or later a proxy binding to the C/MRI nodes. |
| A grid of tiles | A drawing place. |
| A local rotary at Staging | A crew's selector. |

Not held as CATS states it: CATS's own logic (Logix) and its panel layout. Neither is model.

---

## 13. Questions for the Owner

One topic each. Each says what this document assumed.

1. **The words appliance, device, binding.** Is the model's "appliance" the railroad thing (a
   switch), with "Smart Appliance" kept for the typed endpoint that realizes a field device (a
   `TURNOUT`)? Assumed: yes.
2. **Track.** Is track a place and not an appliance? And is a named track (one piece, or a run of
   pieces) the same thing as a block of authority, or are they two things? Assumed: a place; names
   on pieces; blocks not designed.
3. **Signal and mast.** Is a signal an appliance of its own, with masts as separate, field-only
   appliances linked to it? And is a mast's name stated, or composed from its signal, direction and
   heads by the layout's convention? Assumed: two kinds of appliance; the name question left open.
4. **Where a binding is stated.** With its carrier (the field unit's hardware, the office), naming
   the appliance and device by link, so that an appliance states nothing about how it is built?
   Assumed: yes. The other way is on the appliance, beside its properties.
5. **"The dispatcher sees it."** What is the property called, which kinds have it, and what is its
   default? Assumed: `Indicated`, on track circuits, contacts and field lamps, default `no`. A
   candidate default: `yes` for an OS circuit of a switch the dispatcher asks for.
6. **A chart row typed first.** Does Studio write `dispatcher` and `power` and report them as
   assumed, or may a property stay unstated with only its allowed values known? Assumed: the first.
7. **`Authorization` at its edges.** Is `locked` with `manual` refused (ruling 16) or allowed
   (`docs/Codeline.md`, and the prototype)? Does `dual` mean the crew may ask at any time, or only
   when the code line has failed?
8. **The electric lock.** A part of its switch, implied by `locked`, covering that gang? Or an
   appliance of its own that may lock switches of several gangs? Assumed: a part.
9. **Protects.** Only computed from the track, so a signal and a switch with no place cannot be
   said to protect one another? Or may it also be stated, for a layout begun from the chart?
   Assumed: only computed.
10. **Station, twice.** What is the timetable station (Gilroy, where the train order board stands)
    called, so that "station" is the code line's alone? And on a 506 line, is a station's content
    stated function by function, or by control point with the steps computed?
11. **Field unit, interlocking, processor.** Is a field unit exactly one interlocking's vital logic,
    with the processor or host it runs on as a separate, stated fact? May one host run several? And
    does a layout state one machine face, which the screen's US&S view and a physical machine both
    use, or one face for each machine?
12. **A lamp over several appliances.** Does a model-board lamp that lights for any of several
    indications exist in the new model? If so it is not implied by one appliance, and would be an
    office-only appliance with several *shows* links.
13. **What is not stated is the single one of its scope.** Is that the rule for a new layout, or
    does Studio write a default interlocking and code line as records the user then renames? And
    is the default code line AAR tokens over a simulated transport?
