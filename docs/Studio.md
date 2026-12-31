[![Codeline](images/codeline-logo.svg)](../README.md)
**▸ Studio** · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ [SPCoast Example](Background.md)
---
---
# Studio: Designing, Simulating, and Wiring Your Layout

**NOTE: This document describes an aspirational future tool** that today is represented by a KiCad environment with railroad symbols and schematic pages.

A first trial of it is built: section 8.

**Studio** is the interactive design, simulation, and commissioning workshop for [**Codeline**](Codeline.md) and [**Smart Appliances**](SmartAppliances.md). Instead of manually programming table rows and panel conditionals, you describe the railroad you want to operate, test it live in simulation, and generate the hardware bindings, firmware, and shop wiring documentation directly from one model.

---

## 1. Bridging the Gap Between Trackplan and Wiring

Traditional model railroad control software asks you to build the railroad twice—once as physical benchwork and once as low-level software plumbing:

- In **JMRI PanelPro**, you connect an I/O bus (`C/MRI`, `LocoNet`, or `LCC`), populate rows of Turnout, Sensor, Signal Head, and Signal Mast tables, draw panel icons one by one, and write Logix conditionals for every block boundary, switch correspondence sensor, route lock, and panel lamp.
- **CATS** (*Computer / Crandic Automated Traffic System*) raises the abstraction to magnet-board diagrams that evolve into control panels with built-in interlocking and APB logic, though it remains layered on JMRI and requires a central computer online.
- Custom BASIC, C, or Python control scripts following Bruce Chubb's **C/MRI handbooks** give full control but require a commitment to BASIC programming all the details as the layout evolves.

**Studio** starts from prototype railroad intent. You lay out the high level design, choose an era and rulebook, drop functional appliances onto a trackplan, and let Studio synthesize the vital logic, control surfaces, and physical wiring artifacts automatically.

---

## 2. Authoring and Live Simulation

Inside Studio, layout design behaves like an interactive model board that understands railroad engineering:

1. **Sketch the Subdivision & Assign Operating Regimes**: Draw your corridor (check out a [1990s Southern Pacific Coast Line design](Background.md)), choose your own Railroad, and Era, and assign operating regimes—CTC for dense junctions, Yard Limits and DTC/TWC on branches. Give each track of double track its current of traffic, and signal single track in both directions with APB.
2. **Place Smart Appliances with Prototype Defaults**: Drop switches and derails (`TURNOUT`), track circuits (`SENSOR`), signal masts (`SIGNALMAST`), train-order boards (`TRAINORDER`), grade crossings (`CROSSING`), control surfaces (`CONTROL`), and auxiliary outputs (`LAMP`) onto the plan. Studio infers sensible defaults from context:
   - A mainline crossover between `MT1` and `MT2` defaults to a power-operated switch pair with point feedback, `OS` track circuits, and dispatcher levers.
   - A mainline siding switch defaults to an electrically locked switch with local fascia controls; an industrial lead switch defaults to a locally controlled motorized switch with no track circuit or dispatcher lever.
   - A 2-head controlled mast under `SP` / `1995` automatically receives the Southern Pacific route-signaling indication table and US&S H-2 searchlight head defaults—without hand-writing aspect equations.
3. **Simulate Before Wiring a Single Board**: Studio embeds [Codeline's **Vital Field Logic**](Codeline.md) and the simulated [Appliance Core](bindings/Cpp.md#3-reference-appliance-core--pluggable-driver-port) inside the editor. Routes, control tables, and signaling `HOME`/`DISTANT` links synthesize on the fly. Drag a virtual train onto the track, line routes on a virtual US&S CTC console, inspect **Code Line** and **Smart Appliance** traffic, and watch a live **animated AREMA relay diagram** as lock, stick, and timer relays pick up and drop.
4. **Test Eras & Operational Scenarios**: Switch eras from 1960s flashing-red restricting aspects to 1990s lunar-white aspects and watch signal heads update across the subdivision, or test a meet between CP Corporal and CP Sargent before cutting a single piece of plywood.

---

## 3. Dynamic Hardware Discovery & Commissioning

As physical electronics come online under the benchwork, Studio discovers and commissions appliances over the [**Smart Appliance MQTT Binding**](bindings/MQTT.md) (including co-located bungalow nodes exposing an optional [**MQTT Mirror**](bindings/Cpp.md#4-composable-glue-stack-local-mirror--remote-mqtt)) without relying on stale retained broker state (see [**Walkthrough: Dynamic Studio Discovery**](Walkthrough.md#3-dynamic-studio-discovery) and [**Offline Servo Calibration**](Walkthrough.md#2-offline-servo-calibration)):

- **Zero-Zombie Inventory**: Studio subscribes to `{channel}/+/+/event` and broadcasts `EXPORT CONFIG` on `{channel}/all`. Every live appliance replies after `0–250 ms` random jitter with its unretained `/event CONFIG <data>`, letting Studio build an exact live inventory of composed clusters, sub-components, non-volatile settings, and `Cluster:GROUPS` memberships.
- **Hot-Plug Arrival**: Newly powered boards announce themselves automatically via boot-time `/event CONFIG`.
- **Bench Calibration & Identification**: Studio sends `IDENTIFY` pulses to locate boards under the benchwork, places individual appliances `OFFLINE` to unlock `VITAL` attributes (`position.current` nudging, `position.presets`, `holdoff.dropout_ms`, `mast.rulebook`, `groups.members`), runs `CYCLE` break-in sweeps, and returns appliances `ONLINE` via a clean logical restart.
- **Schema-Driven Tooling**: Because the [**Capability Cluster Reference**](clusters/README.Clusters.md) and [**Appliance Catalog**](appliances/README.Appliances.md) form a transport-agnostic 1:1 data model, a single machine-readable YAML/JSON schema can drive Studio's provisioning forms, runtime validators, language binding headers/stubs (e.g., C++ or MicroPython), MQTT codecs, and reference docs.

---

## 4. Generating Hardware Bindings & Benchwork Documentation

From one verified layout model, Studio connects logical trackplan appliances to physical hardware incrementally—so simulated endpoints, native microcontrollers, and legacy bus proxies can run side by side on the same layout:

- **Appliance Builder & Legacy Import**: Assign logical appliances to direct microcontroller pin bundles (or manual per-wire pin maps) and import existing JMRI, CATS, or C/MRI configurations to instantiate Proxy Appliances without re-entering hardware addresses.
- **Firmware & Shop Documentation Output**: Generate ready-to-deploy microcontroller firmware/scripts (C++ or future MicroPython targets), C/MRI configurations, 1:1 under-board cardstock mounting templates, workbench cable loom diagrams, and NMRA/AREMA bungalow inspection packets.

See [**Building & Wiring Smart Appliances**](BuildingAppliances.md) for the Reference Core + Driver Port architecture, Direct and Proxy hardware realizations, pin-bundle and Active-Low conventions, and benchwork wiring artifacts.

## 5. Views of the Data Model

A view reads the data model and holds no fact of its own ([Data Model](DataModel.md) 4.3).
Each view is defined by a rule that the data model can evaluate. Four views are
defined here:

| View | Shows |
| :--- | :--- |
| Overview | The track in one office's territory that its dispatcher or operator controls or monitors, drawn small to orient a person. |
| Model board | The same track, expanded, with lamps, names and distances. |
| Field unit | The track that one field unit manages through its appliances. |
| Everything | All of the data model. It is the basis for the layout's documentation. |

**The panel of an office lays itself out.** The interlockings that the office works stand from left to right in
the order of their locations on the line, and the columns of one interlocking in the order of its switches. At
Corporal that gives 827 with signal 828, then 829 with signal 830. Nothing states a column, so a new
interlocking takes its place between its neighbors and the others move over. A main line and its branch are never
on one machine: each has an office of its own, with a panel of its own. A screen is free to show several panels
together, and to arrange them as suits the person who works them.

The set of views is open. Appliance views, wiring views and maintainer views are added
in the same way, each by its rule.

## 6. A Design Grows in Stages

*Serves R3 of the [Data Model](DataModel.md).*

![The data model grows from the main line schematic](datamodel/layers.svg)

| Stage | What the designer states |
| :--- | :--- |
| A | The main line schematic: lines, locations, main tracks, and the method of operation on each stretch. |
| B | The track work: sections, switches, sidings and spurs, signals, insulated joints, track circuits, blocks. |
| C | The office and the field: levers and lamps, the code line, field units. |
| D | The implementation model, and from it the wiring and the firmware. |

The stages are the four levels of the data model ([Data Model](DataModel.md) 3.2), and
a design can stop after any of them.

Stages A to C together are the Functional Data Model, and the design simulates as it
stands after each of them. Stage D adds nothing to it.

**A new design is a railroad that runs with no dispatcher.** The designer starts with
a subdivision and its choices: the railroad, the era and the rulebook, and with them its
method of operation (timetable and train order, for example), whether new track
is detected or dark, and the class of its main track. Studio offers class 3, or class 2 for a branch
([Data Model](DataModel.md#speed) 3.4). A layout of two railroads, or with a branch, has a subdivision
for each. The table is for a subdivision whose new track is detected:

| The designer | What it means |
| :--- | :--- |
| Draws track and switches. | Studio proposes the tag `main track` on the path that uses the fewest diverging switches (section 7). It places a track circuit on each stretch, as one block, with a signal where a train enters it. |
| Puts an insulated joint in a block. | Studio asks which it is. By itself it makes two track circuits of the same block. With signal masts it makes two blocks, which are an automatic block, and Studio suggests names for it, its track circuits and its permissive masts. |
| Marks a part of the track, or one track, and names it. | It is a method of operation, and Studio asks two things about it. The designer can mark it with a box, a boundary, two distances or a mark on the track: they state the same thing. |
| Answers "dark, or detected?" | Studio places the track circuits of that track, or places none. For a whole line the answer is also kept as a preference, and track that is placed later gets the same. Dark track has no track circuits and no block signals. |
| Answers "what is this track?" with yard or industry. | The track does not carry the tag `main track`. |
| Answers it with a method: timetable and train order, DTC, track warrants, CTC. | The track carries the tag `main track`, under that method, in place of the subdivision's. Under CTC, Studio asks which office works it. That is how a designer says "a dispatcher works from here to there": the office's levers and lamps follow from the interlockings in that track. |

The designer can add the tag `main track` to a track object, or take it away, at any level.

The two answers are separate facts in the data model ([Data Model](DataModel.md) 3.3
and 3.4). Studio asks them together because the designer has to decide both.

An existing layout is imported in the reverse order. The importer finds the main line
schematic in its source. Where it cannot, it asks a person.

**A tool can propose what an object needs.** When a designer places a switch that a
dispatcher works, Studio can ask for the location of the control point and propose
the rest of it: the switch, its OS track circuit, the three masts that protect it, the
insulated joints and the connecting track, with names that follow the railroad's
practice. The OS track circuit is the default of the switch ([`Object:SWITCH`](DataModelObjects.md#2-objectswitch)). A second switch joined to the first lets more be derived. How much Studio
proposes is Studio's design, and it is not stated here. What the data model requires
is that each of those steps can also be taken alone, and that the design is valid
after each ([Data Model](DataModel.md) 4.3).

**The track plan and the office panel show one design.** A designer can start from either. What the
dispatcher works has one record in the design, and both views draw it, so adding it in one adds it in the
other and the two cannot disagree:

| The record | On the track plan | On the panel of the office |
| :--- | :--- | :--- |
| A switch that the dispatcher works (`DISPATCHER`, `DUAL`) | The switch | A switch lever and its lamps |
| A switch with a lock (`LOCKED`, `DUAL`) | The same switch, with its lock | A lock lever and its lamps |
| A signal | Its masts | A signal lever and its lamps |
| A maintainer call | The call lamp at its house | A call lever and its lamp |

- **What is added on the panel is in the design at once, and unfinished on the track plan.** A new switch lever
  gives a switch that is joined to nothing, a signal lever gives a signal with no masts, and findings say so.
  A call lever gives a whole maintainer call, at a house of the place that has none. Where there is no such
  house it gives one too, at the location of the place until the designer moves it.
- **A new switch lands close to where it belongs.** The interlocking that the lever is added to gives the place,
  and so the line. The number gives the distance, by the railroad's practice: switch `829` is at 82.9. Studio
  proposes a location there where it is near the place, and the switch refers to it once the designer accepts it.
  Yard switch `3` at Watsonville gives nothing near 99.1, so it starts at the location of the place. The view then
  draws the switch at that point along the line, beside the main track that is there. It is still joined to
  nothing: being near a track is not being in it, and the designer drops it in.
- **Taking it away in one view takes it away in the other.** For a switch, what Studio does
  is Studio's design and is not decided here. One thing it cannot do: a powered switch on the main track does not
  become an unlocked, hand-thrown one because its lever was removed.

**Track is edited by what it joins.** A track plan is drawn from the connections
([Data Model](DataModel.md#the-lane-of-a-track) 3.4), so an edit changes connections, and the view
lays the plan out again. At this point these rules seem correct:

- **Only the designer joins two things.** A track that touches or crosses another on the screen is
  not joined to it. A switch lands with its leg open, and the view gives the open leg a lane, so
  the track beyond it moves out of the way. The leg can be drawn on as a spur, or its end can be put
  on another track, which makes a second switch there. Dropping a crossover joins both
  tracks at once, because that is what a crossover is.
- **The plan stays still during a gesture**, and is laid out again when the designer lets go.
- **Cut, move, copy and paste work on any selection.** Where the selection was joined to the rest,
  both sides are left open, and the designer joins it again, there or somewhere else. Track that is
  joined to nothing is a valid design, with findings that list its open ends. A pasted collection
  becomes a group, which the designer can take apart. Whether it also makes a place is undecided
  (section 7).
- **A copy is independent.** It is made of new records, and a later change to the original does not
  reach it.

| Operation | What changes in the data model |
| :--- | :--- |
| Move a complex along the line, past another switch | The order in which the switches are joined. |
| Move it to the other side of the main track | The hand of the switch that leads to it. |
| Move it to another station | Its place. |
| Copy it | New records. |

Each fact is recorded in one place and everything else refers to it, so one edit is enough:

| The designer | Changes in the design | What follows with no further edit |
| :--- | :--- | :--- |
| Corrects the distance of a location. | One number. | The station that is there, and every band that begins or ends at it. |
| Moves a mast to another joint. | The lists of the two joints. | The limits of the interlocking, and the routes. |
| Puts an insulated joint inside a block. | The section becomes two with the joint between them, each with a track circuit, and the block has both. | A second detector. The dispatcher still sees one block. |
| Ends a block at that joint instead. | Each track circuit gets a block of its own. | Two blocks to see, and a point where automatic signals can stand. |
| Draws the next place. | The new place, and what lies beyond the joint at its edge. | The routes run on into it, and the findings about the open joint go. |
| Lets the dispatcher work a switch that has a motor. | One fact of the switch. | Its levers and lamps at the office. |

**Studio cleans up after such an edit before it writes the file.** A copied or moved thing can carry
a location that is wrong for it, an ID that its new place already has, or a reference to
something that stayed behind. Studio can work out the right value, remove it or ask the designer.
Studio writes an open end as it is: unfinished work. Where an edit takes away the section
that states the name of a siding, what becomes of the name is open ([Roadmap](Roadmap.md) 6, item 26).

A move that changes nothing in the table changes only the picture. The data model does not hold it.
Whether Studio lets a designer do it, and keeps it in a file of its own, is not decided.

**A design means what it says.** The data model takes the stated objects and
relationships as they are and simulates them. Three masts in a row are a stretch of
automatic block signals, whether or not the designer meant to put a switch among them.
The simulation then shows a wrong answer, and that is how the designer finds the
omission.

Failing safe ([Data Model](DataModel.md) 4.1) answers a fault in operation. An omission in the design is a
different thing, and findings answer it. An appliance that stops reporting makes the
objects that depend on it restrictive. Signaled main track with no track
circuit is reported by a validation check
([plocher/Codeline#43](https://github.com/plocher/Codeline/issues/43)), and it is
never read as vacant ([Data Model](DataModel.md) 3.4).

**Validation produces findings. It never stops a simulation.** What a designer can do with a finding is in the
[Data Model](DataModel.md) 4.3.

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
| To operate from an office | The rules of [Codeline](Codeline.md) 7 are met. |
| To build | Every appliance has its place in the implementation model. |

The count of gaps differs for each goal, and a designer sees all three. Each count
says how far the design is from its goal.

## 7. Design Notes

These are notes for the design of Studio.

### Dark, ABS and CTC

At this point it seems correct that Studio gives the designer the context of
the work, so that where the designer places joints, track circuits and blocks gives a correct data model (owner,
2026-12-22). The terms are those of the [Data Model](DataModel.md#34-level-2-the-track-work) 3.4.

**The same track grows through three stages**, and the designer adds to it at each:

| Stage | What the designer adds | What the design then is |
| :--- | :--- | :--- |
| Dark | Switches, and the sections that connect them. | A main line with no track circuits and no blocks. |
| ABS | Insulated joints and track circuits, grouped into blocks. A detector can stand at a joint between two blocks. | Each switch is part of the single-track block beside it. |
| CTC | OS sections at the switches. | Blocks are used in routes and in the expressions of routes. |

**The insulated joints of a siding stand in other places under CTC than under ABS.** The Data Model has the table. What
Studio offers from the method of operation of the track that the designer works on is undecided, below.

**What Studio writes for the designer** (proposed, and not yet ruled):

| When | Studio |
| :--- | :--- |
| Track is drawn on a line | Puts the tag of that line on each thing of track that is drawn ([`Object:TAG`](DataModelObjects.md#35-objecttag)). |
| A switch or a derail is placed | It is placed as one of its kinds, `DISPATCHER`, `DUAL`, `LOCKED` or `CREW`, with its authorization and its operation already stated, below. |
| Track is placed, and the preference `new track` says `detected` | Places a track circuit on it. |
| Masts and signs are placed on a line that has speed bands | Can move the limits of those bands to the masts and the signs that stand there, and delete each location that nothing refers to any more ([`Object:BAND`](DataModelObjects.md#18-objectband)). |
| A platform is placed | Takes its side from the side of the track where it is drawn. Its centerline is at the station until the designer moves it. |

**Studio suggests the distance of a switch.** At this point it seems correct that the designer works on the symbols,
and that the name of a dispatcher's switch is a number that Studio proposes and the designer keeps or changes (owner,
2026-12-28; [Data Model](DataModel.md#where-a-thing-is-installed) 3.4):

| When | Studio |
| :--- | :--- |
| A dispatcher's switch is placed | Gives it an ID that says nothing, `SW1`, and a distance at the milepost of its place or after it, the first that no switch of the place has, odd or even as `switch names` says. Its followers, its signal and the masts of the signal are named from it by the deriver ([Data Model](DataModel.md#where-a-thing-is-installed) 3.4). |
| A crew's switch is placed off the main track | Gives it a free ID of its place, and no distance. |
| The designer types a name for a switch | Sets the distance that gives that name. |
| The designer nudges the distance of a switch | Changes it by two tenths of a mile where the layout states `switch names`, so that an odd number stays odd and an even one even, and by one tenth where it states none. |
| The designer changes the milepost of a row of the timetable | Writes that one number. A station is a point of reference, and the switches around it keep their distances. |
| The designer moves a place on the track plan, or moves or copies a group to another place | Moves the location of the place, and changes the distance of each switch by the change of the number that the milepost gives: the tenths of the milepost, and where the layout states `switch names` the odd or the even number at or below them. Two moves of a place move its switches as one move over the whole way does. A place that passes another takes its new position in the order of the line. |
| Any other thing is placed, moved or copied | Gives it a free ID of its kind. Nothing reads meaning from it. |

**Not built:** a distance that follows the order of the neighbours of a switch, a name typed for a switch that
exists, which is its field `switch.distance` (section 8), a place that is dragged on the track plan, which is the
button **Move it, with its switches** in its panel, and a group that is moved or copied.

**A place that passes another is taken out of the line and put back** ([Data Model](DataModel.md#where-a-thing-is-installed) 3.4): Studio opens the
joins of its main track, joins its two neighbours to each other, moves the place with its switches, opens the join where
it lands and joins the place in. **Not built:** the page moves the location and the distances, and the designer opens
and makes the joins.

**The panel calls a thing by its name**, and shows its ID beside it where the two differ: `switch 829 (SW2)`. A signal
and a mast that the page places are asked for an ID, which is their name until the signal has a switch that states a distance.

**A switch comes with its authorization and its operation stated.** At this point it seems correct that Studio places a switch as an object of one kind, whose authorization and
operation are filled in, and that a check finds a switch that lacks either (owner, 2026-12-26; [File Form](FileForm.md#38-switch) 3.8 and 5.3). A follower has the
authorization of its leader and states only its operation, which is one with a motor.

**Undecided:**

- The symbols: which differ between dark, ABS and CTC, and how.
- What Studio's sensitivity to ABS is: what it offers, warns of or places by itself on such track.
- What Studio proposes when the designer draws a band.
- How the designer groups track circuits into blocks on the screen.
- What Studio does with the insulated joints of a siding when a line with ABS is made CTC.

### The patterns of a signalled place

The example file states each of these at levels 2 and 3, and `tools/coast.design.json` repeats them from Delmas to
Castroville. A pattern is what the designer states: the deriver writes the routes, the names and the appliances from it. The
fields are those of the [Layout File](FileForm.md) 3.8 to 3.15 and 3.19.

**A dispatcher's switch.** One switch states `DISPATCHER` and its distance, and has:

| The thing | What is stated |
| :--- | :--- |
| Insulated joints | One at each of its three ends. |
| A track circuit | One of its own, the OS section, with its block. Its ID is the switch's number and `T1`, such as `895T1`. |
| A signal | One, with its time. Its name is the switch's number plus one, such as `896`. |
| A mast at the points | Two heads, for trains toward the switch. |
| A mast on each leg | One head, for trains toward the switch. A dwarf on a reverse leg that is no main track. |
| A track circuit on each stretch | One on each section that ends at one of its joints, with its block. |

**A crossover.** Two switches on two tracks whose reverse legs meet. One leads and states the distance. The other states
`follows` and the letter `A`, and is named by its leader: `905A`. One insulated joint is the leg, and each switch has a track
circuit of its own: `905T1` and `905T2`. One signal has the four masts: two heads at each common end and one head at each
normal end.

**A siding.** Two switches whose normal legs and whose reverse legs meet. Each switch is a control point with a signal of its
own: `777` with `778`, and `781` with `782`.

**The end of double track.** A dispatcher's switch whose two legs are the two main tracks. The `mains` band of the double
track ends at it, and the band of the single track begins there.

**A wye.** Three dispatcher's switches, each with the pattern of one switch. The track of one leg turns around: both of its
ends are on the same side of their joints, `left` at both or `right` at both.

**A junction with a branch.** A dispatcher's switch whose reverse leg ends at an edge. The edge states the name of where the
branch leads. Its mast is a tall one.

**An interlocking.** A place with a controlled mast is one, and one field unit holds it. A place with these patterns is
complete at level 3 ([Data Model](DataModel.md) 3.6).

### Main track, groups, patterns, recipes and checks

At this point these seem correct, except where a note is marked as proposed (owner, 2026-12-22).

**Studio shows what is stated and not used.** A main track ID that a section carries and no band lists is a label to the data model, and no finding. At this point it seems correct that showing such items is a capability of Studio and not of the data model (owner, 2026-12-26).

**What Studio has to save is in the data model.** A schematic leaves out geometry: coordinates, lengths on the screen and
colors are the view's. A grouping is a fact that the designer states, and the data model has it
([`Object:GROUP`](DataModelObjects.md#32-objectgroup)).

**Studio proposes main track by the least use of diverging switches.** The path from the left of the plan to the right, and
back again, that takes the fewest switches by their diverging leg is the main line. As the designer draws, Studio works
that path out and proposes the tag `main track` ([`Object:TAG`](DataModelObjects.md#35-objecttag)) on it. The file holds
the tags. The rule is Studio's, and a tag that the designer states to break a tie is separable from it. How the two are
kept apart is undecided.

**Studio assigns an ID** to whatever the designer places without stating one
([Data Model Objects](DataModelObjects.md#1-the-form-of-an-entry) 1). At this point it seems correct that an ID makes sense to
the person who reads it, and that Studio uses no UUID (owner, 2026-12-23). Studio can propose IDs in the way that railroads
number their things. These are examples of railroad practice:

| The things | How railroads number them |
| :--- | :--- |
| Switches | Odd numbers, such as `829`. |
| Signals | Even numbers. The controlled signal of a switch usually has the number of the switch plus 1, such as `830`. |
| Masts of automatic block signals, track circuits | Patterns of the particular railroad. The masts of automatic block signals may be split into even and odd by direction. |
| Blocks that the dispatcher sees | Usually an ID based on mileage. |
| Local track circuits, such as those of cut sections | An ID that starts with a leading zero. |

The numbers are related to the distance from a reference point, usually milepost 0.00 of the line. The designer can change any
ID that Studio proposes. An ID is read with its place before it ([Data Model](DataModel.md) 4.2).

**Studio shows names and stores IDs.** The designer reads and types names, and Studio maps each to its ID and back. Every reference in
the file holds an ID. A name may be filled from a template over the attributes of the object, such as
`${signal}${direction}${heads}` for a mast, or typed as it is, such as `F.91EAB`. Whether every kind of object has a template
is open.

**The root view is the layout with its subdivisions.** At this point it seems correct that the layout is the root of the data
model, and so of the view (owner, 2026-12-23). A subdivision has mainlines, industries, offices and
places. It opens to its lines and places, with each place collapsed to its box. A place expands to its track work, and collapses again. A designer can open the Coast, expand Corporal, Sargent and the
beet loader, hide them, and expand San Jose, and can open Hollister beside it. The layout is one data model and one file, and
what Studio needs to show its views again is in both. An off-sheet arrow at a junction leads from the one subdivision to the
other.

*Proposed, and not yet ruled:* no object stands for a sheet. The root and what it opens into are the layout, its subdivisions
and what they have. What is expanded and shown is saved as a recipe.

**A group is moved, named, shown and hidden as one.** Groups nest, and ungrouping is easy. A place is an object of its own
and is not the group.

**A pattern is a group in Studio's library.** The complete passing siding under CTC is one, and the one under ABS is
another. Each is a small file in the form of the layout file. Placing one is a stamp: its objects are copied with IDs of
their own, and are ordinary objects from then on. They stay grouped after they are placed.

**A recipe is a saved show and hide** ([`Object:RECIPE`](DataModelObjects.md#39-objectrecipe)). It selects by object type, tag,
layer, group or place. A view "by use" can be a recipe.

**Proposed, and not yet ruled:** an object sits directly in one group at most.

**Studio runs the checks and shows the findings.** The designer enables and disables a check, and fixes,
dismisses or ignores a finding ([Data Model](DataModel.md) 4.3). Which checks run on a design follows from the things that it states
([Data Model](DataModel.md#32-the-graph-has-four-levels) 3.2), where validation profiles are described.

**A file with an error of form can be repaired.** At this point it seems correct that there is a way to check such a file
before it is used, and to recover and fix it (owner, 2026-12-22). Proposed, and not yet ruled:

- Studio validates before it saves, and writes no file with an error of form.
- A reader reports every error of form, each with its place in the file.
- Studio opens such a file for repair. What reads is loaded, and what does not is shown as it stands. The original stays
  untouched until the designer saves.

**A layout has layers and tags.** A layer serves drawing and filtering, and a tag carries meaning
([`Object:LAYER`](DataModelObjects.md#38-objectlayer), [`Object:TAG`](DataModelObjects.md#35-objecttag)).

**Undecided:**

- How the file keeps apart a tag that Studio proposed and a tag that the designer stated to break a tie.
- What the view of one open subdivision shows of the line of another.
- What a subdivision opens to beside its lines and places, such as its industries and its offices.
- Where the template that a designer chose for names is kept.
- What Studio does where two paths use the same number of diverging switches.
- The form of a pattern's file, and where the library is kept.
- Whether a pasted collection, which becomes a group, also makes a place (section 6).

## 8. The Trial: Inspect, Edit and Build

A first version of Studio is built over the layout file viewer, `web/viewer.html`. It is a trial: the owner uses it
to decide between a Studio and a KiCad front end. It does three things with a design file of the
[File Form](FileForm.md): it shows the record of a thing, it changes a field, and it builds track: a new place, new
things in it, and the joins between them.

**Start it** from the repository root, and open the address that it prints:

```bash
uv run python tools/studio.py
```

The address is `http://127.0.0.1:8090/web/viewer.html?file=docs/examples/corporal.design.json`. `?file=` names any design
file of the repository, from its root. The server listens on 127.0.0.1 only. `--port N` takes another port.

**Inspect.** A click on a thing selects it and opens its record in a panel on the right. A thing is a switch, a
derail, a joint, an edge, a mast or a length of track on the track plan or the machine, a lever of the machine, a house, the
name or the milepost of a place over the track, a station's name, a row of the timetable, or a finding of the list. The panel shows:

| Part | What it shows |
| :--- | :--- |
| Heading | The kind and the ID, the place, and the section of the File Form that defines the kind. |
| Its fields | Each field that the record states, with its value. A reference is a link that selects the thing it names. |
| What it holds | For a place: every thing at it, by kind. |
| What refers to it | Every record of the stated part that names the thing, with the field that does. |
| Derived | For a mast, its routes and its record as an automatic signal. For a switch, a derail, a signal and a block, the routes over it. For a track circuit, what it covers. |
| Findings | The findings that name the thing. For a place, every finding at it. |

A thing that a finding names has an orange ring on the plan, a section an orange rail, and a mast an orange name. The
outline of a place carries the count of the findings at it, among them those of things that the plan does not draw.

Inspecting works through any HTTP server at the repository root.

**Edit.** Through `tools/studio.py` a field has a control in the panel: a list of the words that the File Form allows,
or a box for a number or a text. `(not stated)` takes the field out of the record. The fields are:

| Kind | Fields |
| :--- | :--- |
| Every kind but a station | `name`, `tags` (the words, with commas between them) |
| Station | `service` |
| Place | `control point`, `operator` |
| Section | `length`, `track class` |
| Switch, derail | `follows` (a switch of the place), `switch.authorization`, `switch.operation`, `switch.hand`, `switch.retries`, `switch.size`, `switch.distance`, `switch.speed.*`, `switch.freight.*`, `switch.ceiling.*` |
| Track circuit | `detector` |
| Signal | `signal.time` |
| Mast | `kind`, `direction`, `heads`, `mast family`, `form`, `grade plate` |
| Sign | `kind`, `direction` |

Changes collect until **Save and derive**, and a changed field is marked. Saving applies them to the stated part and
runs `tools/derive_model.py` on the result. The page then shows the design again, and the box at its top says how the
findings changed: how many before and after, which are new and which are gone.

**Build.** Through `tools/studio.py` the page has a palette. Each step is saved and derived at once, together with
the changes of fields that wait, and the plan is laid out again from the file.

| Where | The step | What it writes |
| :--- | :--- | :--- |
| The box at the top | **New place** | A place, after its name and its distance on the first line. A place with the name of a station is at that station. Any other gets a location of its own on the line, in the order of the distances. |
| The box at the top | **Go to a place** | Nothing: it selects the place, which is how a place with no track yet is reached. |
| The panel of a place | **DISPATCHER**, **DUAL**, **LOCKED switch** | A switch with that authorization and `POWER`, under the next free ID `SW` and a number. The page asks for its number and proposes the first free one from the distance of the place, in tenths, odd or even as `switch names` says. The number is its `switch.distance`, in tenths. |
| | **CREW switch** | A switch with `CREW` and `MANUAL`, and no distance. The ID proposed is the least odd number that the place has not used. |
| | **Move it, with its switches** | The distance of the location of the place, in its new position among the locations of the line, and the `switch.distance` of each switch of the places at that location, changed by the change of the number that the milepost gives (section 7). |
| The panel of a station or of a place | **Milepost** | The distance of its location, and nothing else. |
| | **Derail**, **Insulated joint**, **Section** | The thing, with the next free ID `D`, `J` or `S` and a number. |
| | **Bumper**, **End of the layout** | An edge: one whose `leads to` is `null`, or one that states none and has the name that the plan writes beyond it. |
| The panel of an insulated joint | **Controlled** or **Permissive** mast, for trains each way | The mast with one head, in the joint's list. A controlled mast names its signal, which is made where the place has none of that ID. |
| The panel of a section | **Add a track circuit on it, with its block** | A current-sensing track circuit on the section, and a block of the same ID that lists it. |
| An open end of a thing | The list, or **or click it** and a click on the thing that it meets | Both records of the join ([File Form](FileForm.md) 4.3). The list has every open end that the end may meet (4.2), those of its own place first, and **a new section**. A click joins where the thing has one such end. |
| A joined end | **open it** | Both ends are open again. |
| A section that carries a main track | **Current of traffic** | The `current of traffic` of that main track in its band of `mains` ([File Form](FileForm.md#34-a-band) 3.4): `left`, `right`, or not stated. A click on the arrowhead of the track plan selects the section. |
| The foot of the panel | **Give it another ID** | The record under the new ID, and every reference to the thing in the places, the bands, the stations, the offices, the field units and the processors, in one step ([File Form](FileForm.md) 3.0). An ignored finding of the layout that names the thing keeps the earlier ID. |
| The foot of the panel | **Delete** | The record goes, and so does every mention of it in the things of the places: an end that met it is open, and a list that named it is shorter. A thing that a processor, a band or a platform refers to is not deleted, and the page says who refers to it. A place is deleted when it holds nothing. |

A new thing of track carries the tag of the line of its place, and no other. It lands with its ends open, and the
findings say so until it is joined.

**A file with an error of form is not saved.** Where the deriver refuses the result, the panel shows what the deriver
said, and the changes stay in the panel to be corrected.

**Edits go to a working copy.** The working copy of `PATH` is `build/studio/PATH`, and a save leaves the file that
was opened as it was. Once a working copy exists, the page shows it, and says so at its top, with two buttons:

| Button | What it does |
| :--- | :--- |
| Write it to *file* | Writes the working copy over the file that was opened, after a question, and deletes the working copy. |
| Discard the working copy | Deletes the working copy, and the page shows the file again. |

`build/` is generated and is not committed, so a trial leaves the checked-in design files as they were until the
designer writes one. The gate pins the findings of `tools/coast.design.json` and `tools/spcoast.design.json`
(`scenarios/model_givens_checked.py`): a change to one of them that changes its findings changes that list in the same commit.

**Not built:** moving a thing to another place, another name for a place, a crossing, a plain joint, a sign, a house, the
controls of an office, anything of a processor, changing a list of references other than through the steps above,
undo of a save, and simulation. A mast is added to an insulated joint and to no other thing. A working copy, and a file written from one, is indented JSON, as the deriver writes it,
and not the line form of [File Form](FileForm.md) 6.1. A finding that names a platform, a band or a location selects
nothing. `scenarios/studio_edit_goes_to_a_working_copy.py` states the behaviour of the server.
