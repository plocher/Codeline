[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ Glossary**
---

# Glossary

The terms of the project. A term that another document defines is listed with the
place. The others are defined here.

## 1. Words for a request and for its answer

The project uses three words for a request and three for an answer. Each belongs to
one place in command and control ([Background](Background.md) 5.4).

| Word | Meaning |
| :--- | :--- |
| Demand | What a dispatcher or a crew asks for: these points reverse, this signal cleared. |
| Control | A dispatcher's demand as the code line carries it from the office to a field unit. |
| Command | What changes an object's attributes ([Data Model](DataModel.md) 4.1). A field unit sends commands to its appliances. |
| State | The attributes of an object as they are now. An appliance reports its state. |
| Indication | State as the code line carries it from a field unit to the office. |
| Event | The notice of something that happened once: a fault, a button ([Data Model](DataModel.md) 4.1). |

## 2. Terms of the prototype

| Term | Meaning |
| :--- | :--- |
| Absolute signal | See [Background](Background.md) 5.3. |
| Aspect | What a signal shows to a train: the colors or positions of its heads. |
| Automatic block | Two or more blocks of signaled main track between two ends, as one named unit. A single block between two interlockings is not one ([`Object:AUTOMATIC_BLOCK`](DataModelObjects.md#16-objectautomatic_block)). |
| Automatic block signal (ABS) | A signal that the track circuits ahead of it work, with no person. It protects a block and gives no authority ([Background](Background.md) 5.2). |
| Block | One track circuit or more, read by the signals and reported to the dispatcher as one. It is occupied while any of them is, and it alone is reported ([`Object:BLOCK`](DataModelObjects.md#34-objectblock)). An **authority block** is another thing, the unit of a grant of authority: the track between block signals, a named DTC block, the limits of a track warrant. |
| Branch | A secondary line that leaves a main route. In the data model it is a subdivision of its own ([`Object:SUBDIVISION`](DataModelObjects.md#26-objectsubdivision)). |
| Control point, home signal | See [Background](Background.md) 5.3. Each signal of an interlocking is one control point ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). |
| Crossover | Two switches and a short track that join two tracks side by side. A crossover between two main tracks is main track, and no siding ([Data Model](DataModel.md) 3.3). |
| Cut section | One of the shorter stretches that a long block is built from, each between insulated joints or the end of the track, with its own track circuit and that track circuit's ID ([`Object:BLOCK`](DataModelObjects.md#34-objectblock)). |
| Dark track | Track that no track circuit covers. A design that states no detection is dark ([Data Model](DataModel.md) 3.4). |
| Direction of traffic, directional stick | Two things are called direction. The direction authorized is the absolute signal that the dispatcher cleared, until it is released. The direction of traffic of automatic block signaling is what a train was seen to do: the directional stick `SR` of an automatic block signal, held while the train that passed it is in its block ([`Object:SIGNAL`](DataModelObjects.md#11-objectsignal)). |
| Distance | How far a location is from the origin of its line, as a number. A preference of the layout says whether it is in miles, in kilometers, or in miles and chains ([Data Model](DataModel.md) 3.3). |
| Division | A railroad's territory of operation and management. In the data model it is a subdivision; see there. |
| Double track, two main tracks | See [Data Model](DataModel.md) 3.3. |
| Edge | Where the layout's track stops. It states what is beyond: nothing, a subdivision of the layout, or no statement, where the designer has not said ([`Object:EDGE`](DataModelObjects.md#42-objectedge)). |
| Fascia | The front face of a layout's benchwork. Levers and lamps for a crew are mounted on it, beside the track they work. |
| Gang | Switches that move together on one demand. Each has its own turnout appliance, and the gang is proven at a position only when every member is ([Data Model](DataModel.md) 4.2). |
| Grade signal | A permissive automatic block signal that carries a "G" plate, the grade marker. A train may pass it at stop without first stopping, at restricted speed. It spares a heavy train a stop on a grade, where it could stall or break in two on starting. |
| Head | One lamp unit of a signal mast. A mast has one head or several. |
| Interchange | A track where two railroads, or two divisions, hand cars to each other. |
| Interlocking | One of two things. In general, one or more coordinated control points, interlocked by logic, by relays or by mechanical means ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking), [Background](Background.md) 5.3). In a tower, the mechanical bed under the levers that physically prevents an unsafe movement of a lever ([Background](Background.md) 5.4). |
| Insulated joint (IRJ) | A joint that is insulated, so that a track circuit ends there ([Data Model](DataModel.md) 3.4). |
| Joint | Where an end of a section meets an end of a switch, a crossing or another section. It is insulated or not ([Data Model](DataModel.md) 3.4). |
| Location | A named point of a line, at a distance from its origin. Whatever needs a point refers to one ([`Object:LOCATION`](DataModelObjects.md#28-objectlocation)). |
| Milepost | The sign: a post beside the track with a number on it. It stands at a location. |
| Line, main line, main track | See [Background](Background.md) 5.1. Which track of a design is main track is stated with the tag `main track`, and which line it is of with the tag of that line. A band names the main tracks of its stretch, and each section carries the ID of its main track ([Data Model](DataModel.md) 3.3). |
| Ladder | The fan of switches that leads from one track to the several tracks of a yard. A selector lines it ([`Object:SELECTOR`](DataModelObjects.md#17-objectselector)). |
| Lock | A device that holds the points of a switch against a crew until the dispatcher releases it. A switch that has one is a locked switch ([Background](Background.md) 5.3). A crew puts it back only with the switch normal. The prototype's point lock, which holds the points against the stock rail, is another thing and has no part on a layout. |
| House | The bungalow at a control point, with a telephone and the prototype's relays. An interlocking can have one at each end ([`Object:HOUSE`](DataModelObjects.md#22-objecthouse)). |
| Maintainer call | A lamp at a house that the dispatcher lights to call the signal maintainer. |
| Train order signal | A signal at a station with which its operator tells an approaching train whether there are train orders for it. It has a face for each direction. `STOP`: Form 31 orders, which the engineer signs for. `APPROACH`: Form 19 orders, taken on the move. `CLEAR`: none ([`Object:TRAIN_ORDER_SIGNAL`](DataModelObjects.md#24-objecttrain_order_signal)). |
| Method of operation | See [Background](Background.md) 5.2. |
| OS section | The stretch of detection that covers a switch, at least to its fouling points. It is a block, or a cut section of one. It can cover more, such as a derail beside the switch and the track between ([Data Model](DataModel.md) 3.4). The office sees when a train is on it. The letters come from "on sheet": a station recorded a passing train's number and time on its sheet and reported them to the dispatcher by telegraph. Under CTC there is no sheet, and a train "on the switch" at a control point gives the office the same knowledge. |
| Platform | Where passengers board. It belongs to a station and serves one section or two ([`Object:PLATFORM`](DataModelObjects.md#30-objectplatform)). |
| Permissive signal | A signal that a train may pass at stop, after stopping, at restricted speed. |
| Reachable route | A path over the track from one endpoint to another, over detected and dark track alike. The routes between two endpoints are a set ([Data Model](DataModel.md) 3.4). |
| Restricted speed | A speed at which a train can stop short of another train, a broken rail, an open switch or an obstruction. |
| Powered, locked and dual switch | See [Background](Background.md) 5.3. |
| Restrictive, permissive | Of two states, the restrictive one allows less. A signal at stop is restrictive. A signal at clear is permissive. |
| Run | The track of one line from a switch to the next switch, or to an edge, through any joints on the way. The validation checks read a siding and a crossover on it ([Data Model](DataModel.md) 3.3). |
| Section | The rails between two joints: the edge of the track graph. A siding, a house track or an industry track is one section, and further joints can cut it into several, which make one run ([`Object:SECTION`](DataModelObjects.md#33-objectsection)). Alone, the word is any length of track; a stretch of detection is always a cut section or an OS section. |
| Selector | One control that asks for a set of switches at once, as the positions of a ladder ([`Object:SELECTOR`](DataModelObjects.md#17-objectselector)). |
| Siding | Track beside a main track where trains meet and pass. The validation checks read it from the bands: a run with the tag `main track` that begins further inside a band of main tracks and returns to main track of its line, except the run of a crossover ([Data Model](DataModel.md) 3.3). |
| Sign | A post beside the track with something for a train to read. A speed sign stands where a speed limit changes ([`Object:SIGN`](DataModelObjects.md#41-objectsign)). |
| Signal mast | A post beside the track that carries heads and governs movement in one direction. A signal works one or more signal masts ([`Object:MAST`](DataModelObjects.md#40-objectmast)). |
| Station | One of two things. On the railroad, an item of the timetable and of the dispatcher, at a location ([`Object:STATION`](DataModelObjects.md#29-objectstation)). On a code line, the unit that one packet addresses and one CODE button sends: one column of a US&S machine, and an interlocking on the AAR encoding, where one CODE button can serve many columns ([`Object:CODE_LINE`](DataModelObjects.md#14-objectcode_line)). |
| Subdivision | A route of a railroad with a timetable of its own, used for dispatching. In the data model it holds the railroad, the era, the rulebook, the direction words and what holds on its track where nothing else is stated ([Data Model](DataModel.md) 3.3). A branch, a division, a yard and an industrial lead are each one ([`Object:SUBDIVISION`](DataModelObjects.md#26-objectsubdivision)). |
| Timetable | The railroad's publication that names its stations, designates its main tracks and states the method of operation of each stretch. |
| Track | The rails that trains run on. In the data model it is made of sections, switches, derails, crossings and edges ([Data Model](DataModel.md) 3.4). |
| Track circuit | One detector, and the track that it covers (`1T`, `2T`). A current-sensing one covers everything between its insulated joints, and an optical one the spot where it stands. It reports that track occupied or vacant ([`Object:TRACK_CIRCUIT`](DataModelObjects.md#10-objecttrack_circuit)). |
| Track structure | A thing of the track that has a location: an edge, a switch, a derail, a crossing, a joint or a mast. |
| Track class | How well a track is built and kept, as a number from 1 to 9. A table gives the fastest that freight and passenger trains may go on each ([Data Model](DataModel.md#speed) 3.4). |
| Vital logic | The prototype's name for the safety logic in the field ([Background](Background.md) 5.4). |
| Yard, yard limits | See [Background](Background.md) 5.2. |
| Yard ladder | A track from which the tracks of a yard leave in turn, one switch after another. |

## 3. Terms of this project

| Term | Meaning |
| :--- | :--- |
| Appliance, Smart Appliance | See [Background](Background.md) 5.4 and [Codeline](Codeline.md) 6 and 7. |
| Announcement, census | An announcement is the status of one end of a code line (`ONLINE`, `OFFLINE`, `DOWN`), said to everyone on the line and in no packet. A census is the question that every end answers with its own ([`Object:CODE_LINE`](DataModelObjects.md#14-objectcode_line)). |
| Animation | Scenery on a layout that moves or lights, such as crossing gates. |
| Control and Indication Chart | The table that assigns each control and each indication of one field unit to its place on the code line. The prototype also calls it a code assignment chart, a step assignment chart or a function assignment table, by the kind of code line. |
| C/MRI, JMRI, I2C | Three ways to reach hardware, named in [Codeline](Codeline.md) 6 as examples. C/MRI is an interface system for model railroads, JMRI is a program that operates one, and I2C is a wiring bus between chips. |
| Cluster, attribute, command, event, contract | See [Data Model](DataModel.md) 4.1. |
| Conflict, gap, stand-in | See [Studio](Studio.md) 6. A stand-in is a thing that the design tool supplies in place of one the design lacks, such as an on-screen lever for a switch that has none. |
| Dismissed, ignored | Two outcomes of a finding. A dismissed finding returns when the checks run again. An ignored one is an exception that the layout lists, with a reason or without one ([Data Model](DataModel.md) 4.3). |
| Encoder | What stands between an appliance and the pins: its kind names the driver and states the terminals that a binding puts on pins ([Building Appliances](BuildingAppliances.md) 2). |
| Error of form | A mistake that keeps a file from being read as a design. It is an error and no finding ([Data Model](DataModel.md) 4.3, [Layout File](FileForm.md#52-errors-of-form) 5.2). |
| Factory tag | A tag that comes with Codeline, and whose meaning the logic and the views read. `main track` is the one there is ([`Object:TAG`](DataModelObjects.md#35-objecttag)). |
| Field unit, office, code line | See [Background](Background.md) 5.4. |
| Finding | What a validation check says of one object. It is information, and is derived ([`Object:FINDING`](DataModelObjects.md#37-objectfinding)). |
| Group | A named set of objects that a designer handles as one. Groups nest, and no logic reads them ([`Object:GROUP`](DataModelObjects.md#32-objectgroup)). |
| Name | What the user calls a thing. It is a label: nothing is read out of it, and two things can have the same one. JMRI has the user name for it. Nothing refers to a name: every relationship holds an ID. |
| Packet | One station's complete control content, or its complete indication content, as one message on the code line. The control packet of a station and its control chart are the same thing. |
| Host | A computer that runs the design tool or a simulation, or that runs offices and field units as their processor. |
| Pattern | A group kept in Studio's library, such as a complete passing siding. Placing it copies its objects ([Studio](Studio.md) 7). |
| Processor | The computer that offices and field units run on: a microcontroller board, or a host ([`Object:PROCESSOR`](DataModelObjects.md#21-objectprocessor)). |
| ID, key | An ID is what the data model calls an object, and what references hold: `829` is the ID of a switch at its place. Every object has one, and it is unique ([Data Model](DataModel.md) 4.2). The designer states it, or Studio assigns it. JMRI has the system name for it ([Data Model Objects](DataModelObjects.md#1-the-form-of-an-entry) 1). A name is another thing. A key is JSON's word for the name of a member of an object. |
| Layer | What an object is drawn on, for drawing and filtering ([`Object:LAYER`](DataModelObjects.md#38-objectlayer)). |
| Linear structure, position | See [Data Model](DataModel.md) 3.3. |
| Term | One relay of the AREMA and AAR circuits as an object holds it, asserted or unasserted, and one control or indication of a packet ([Data Model Objects](DataModelObjects.md#1-the-form-of-an-entry)). |
| Territory | See [Data Model](DataModel.md) 3.5. |
| Tower | The levers and lamps of one interlocking, at the interlocking: a local control panel on its field unit. It has no code line and is no office ([`Object:OFFICE`](DataModelObjects.md#13-objectoffice)). |
| Model board | The panel of a CTC machine that carries the track diagrams and their lamps ([Data Model](DataModel.md) 3.5). |
| Office unit | The equipment of an office: a CTC machine, or its equivalent on a screen. |
| Recipe | A saved show and hide of Studio, by object type, tag, layer, group or place ([`Object:RECIPE`](DataModelObjects.md#39-objectrecipe)). |
| Reference layout | The layout that measures the data model ([Data Model](DataModel.md) 5): SPCoast, a model of the Southern Pacific's Coast Line from Gilroy to Watsonville. |
| Released to the crews | Of an interlocking: no office works it, the crews work its switches, and its signals give no authority ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)). |
| Scenario | A test that operates a layout, or part of one, in simulation and checks what happens. |
| Simulated world | See [Codeline](Codeline.md) 7. |
| Root view | What Studio shows first: the layout with its subdivisions. A subdivision has mainlines, industries, offices and places, and it opens to its lines and places ([Studio](Studio.md) 7). |
| Stretch | Two ends on a line, `from` and `to`. Every band states one ([Data Model](DataModel.md) 3.3). |
| Studio | The design tool. |
| Tag | A word that an object carries: one of the layout's table of tags, or the ID of a line, which says that a thing of track is of that line ([`Object:TAG`](DataModelObjects.md#35-objecttag)). |
| Validation check | A rule that a design is checked by. It can be enabled or disabled ([`Object:VALIDATION_CHECK`](DataModelObjects.md#36-objectvalidation_check)). |
| View, controller | See [Data Model](DataModel.md) 4.3. |
