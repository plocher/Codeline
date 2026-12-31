[![Codeline](images/codeline-logo.svg)](../README.md)
**[Studio](Studio.md)** · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ SPCoast Example**
---
---
# Historical Context, Prototype Conventions, and Nomenclature

This companion reference provides the historical railroad background, era-specific signaling evolution, and prototype **US&S / AREMA** nomenclature behind [**Codeline**](Codeline.md) and the [**Walkthroughs**](Walkthrough.md).

---

## 1. The Reference Corridor: Southern Pacific Coast Line (1992–1996)

Our reference layout models Southern Pacific's Coast Line between **Gilroy** and **Watsonville** at the south end of the San Jose–Watsonville commute and freight corridor, using selective compression while staying faithful to Southern Pacific operating rules and signaling practice:

![SPCoast South Subdivision Corridor](images/spcoast-full-corridor.svg)

Seven representative locations anchor the subdivision: **Gilroy** (Caltrain commuter terminal and local industry), **Carnadero** (junction for the Hollister branch line), **Luchessa** and **Christopher** (directional double track with a power crossover), **CP Corporal** (end of double track and the beet loader siding), **CP Sargent** (passing siding), and **Watsonville** (staging yard and yard-limit territory).

Two prototype milestones define the **1992–1996** modeling window and its operating mix:

- **Mixed Control Regimes**: Prototype railroads installed Centralized Traffic Control (CTC) only where traffic justified the capital expense. On the Coast Line, **CP Corporal to CP Logan** was converted from ABS to CTC in **1959**; **San Jose (CP Lick) to Gilroy** was upgraded from DTC/ABS to full CTC in **July 1992** when the Peninsula Corridor Joint Powers Board extended Caltrain commuter service to Gilroy. Much of the remaining mainline and branch trackage operated as CTC islands linked by **Direct Traffic Control (DTC)**—and later **Track Warrant Control (TWC)**—overlaying Automatic Block Signals (ABS).
- **Rulebook & Era Boundaries**: Southern Pacific replaced its Standard Code–derived Book of Rules with the **General Code of Operating Rules (GCOR)** in **1985**. Caltrain's arrival in **July 1992** sets the earliest date, and the **Union Pacific merger in 1996** closes the Espee era.

---

## 2. Timetable Orientation and Plant Naming Conventions

Codeline follows Southern Pacific timetable and US&S interlocking conventions consistently across trackplans and code lines:

- **Westward (`W`) vs. Eastward (`E`) Parity**: On the Southern Pacific, movements *toward San Francisco* were designated **Westward (`W`)** and carried **odd** numbers, while movements *away from San Francisco* (toward San Jose, Gilroy, and Los Angeles) were designated **Eastward (`E`)** and carried **even** numbers—even where the Coast Line runs compass north and south. *(When Caltrain later adopted **Northward / Southward** compass directions on the Peninsula, it kept SP's odd/even parity: Northward toward San Francisco stayed odd and Southward stayed even, inverting the usual North American odd = South/West convention.)* Because our corridor models the Southern Pacific, we use SP's **`W` / `E`** convention throughout.
- **Interlocking Switches and Signals**: Inside a control point, switches take **odd** numbers and signal groups take **even** numbers keyed to the station's milepost from San Francisco. At **CP Corporal (MP 83.0)**, Switches `827` and `829` pair with Signal groups `828` and `830`.
- **Signal Mast Identifiers**: Controlled masts combine the signal group number, timetable direction (`W` or `E`), and head letters from top to bottom—so **`830WAB`** is Signal `830`, Westward, with upper head `A` and lower head `B`. Automatic block signals between control points carry odd numbers Westward (`831WA`, `833WA`) and even numbers Eastward (`832EA`, `834EA`).
- **Track Circuits**: Track detector sections end in **`T`**: mainline blocks (`832T`), sidings (`01T`), and over-switch (`OS`) sections protecting individual switches (`827T1`, `829T1`).

---

## 3. Rulebooks and Signaling Equipment by Era

Selecting an era in [**Studio**](Studio.md) governs both the operating rulebook and the physical aspects displayed by trackside signal masts:

### Operating Rulebooks
- **Early Fragmentation (1830s–1880s)**: Railroads published their own operating rules as pamphlets or on the reverse of employee timetables.
- **The Standard Code (1887–1889)**: Following Standard Time (1883), the General Time Convention established the Standard Code of Operating Rules as a shared template for terminology, rule numbering, and train-order operation.
- **Regional Codes & SP Rules (Mid-20th Century)**: While many railroads joined the Consolidated (`CCOR`) or Uniform (`UCOR`) codes, Southern Pacific published its own independent Books of Rules (notably the 1951 and 1969 editions) tailored to its timetable, train-order, Rule 251, and CTC operations.
- **GCOR (1985–present)**: Following Staggers Act deregulation and western mergers, Southern Pacific adopted the **General Code of Operating Rules (GCOR)** in 1985—the rulebook active during our 1992–1996 window.

### Wayside Signaling Equipment
- **Turn of the 20th Century (1898–1908)**: SP installed its first ABS signals in 1901 between San Francisco and San Bruno using Union Switch & Signal **Style B two-position lower-quadrant semaphores** (horizontal = `STOP`, dropped 60° = `CLEAR`; displaying `APPROACH` required a two-blade home-and-distant mast). Early night roundels used White = `CLEAR`, Green = `CAUTION`, and Red = `STOP`.
- **Early Steam Era (Post-1908)**: Three-position **upper-quadrant semaphores** added a 45° `APPROACH` position on one blade, enabling route signaling on a two-head mast. Night colors shifted to Green = `CLEAR`, Yellow = `APPROACH`, and Red (or an unexpected white light from a broken roundel) = `STOP`.
- **Mid-Century Searchlight Era (1930s–1960s)**: After US&S introduced the **H-2 searchlight** in 1928, SP deployed searchlights across the Central Valley and onto the Coast Division by 1940 while keeping semaphores on secondary lines into the 1980s. Combined with flasher relays, SP used **Flashing Red** through the 1950s and 1960s for `RESTRICTING`.
- **1970s to Mid-1990s**: Beginning in the late 1960s and accelerating through the 1980s–1990s, SP transitioned `RESTRICTING` and `APPROACH_RESTRICTING` from Flashing Red to **Lunar White**, and around 1990 began supplementing H-2 searchlights with modular multi-lamp color-light heads under GCOR.

---

## 4. US&S Code-Line and AREMA Vital Relay Guide

Prototype CTC code lines and relay bungalows use compact letter stacks read from **left to right**, where each modifier narrows a core function or relay role:

- **`N` / `R`** indicate **Normal** or **Reverse** position.
- **`W`** means **Switch** when following `N`/`R` (`NWS`, `NWK`) and in the functions of a switch lock (`WLS`, `WLK`), and **Westward** when prefixing a signal (`WGS`, `WGK`); **`E`** prefixes **Eastward** signals (`EGS`, `EGK`).
- **`G`** denotes a **Signal** function, **`H`** denotes **Home / Hold**, **`S`** marks a **Stick** relay or office-to-field control demand, **`K`** marks an **Indication** bit or correspondence relay, and **`R`** marks a physical vital **Relay**.

### Switch Control, Locking, and Correspondence
When the dispatcher lines a switch, the office transmits a positive-control demand—**`NWS`** (Normal Switch Stick) to request Normal or **`RWS`** (Reverse Switch Stick) to request Reverse. In the field bungalow, those demands cannot energize the switch operating relays (**`NWR`** / **`RWR`**) unless the master **Lock Relay (`LR`)** is picked—proving that the over-switch track circuit is vacant and no route, approach, or time lock holds the switch. Once the switch machine throws and mechanically locks its points, point contacts pick up the vital correspondence relay (**`NWKR`** / **`RWKR`** or repeater **`NWPR`** / **`RWPR`**), which sends **`NWK`** or **`RWK`** back over the code line to light the Normal or Reverse lamp on the CTC panel. While points are moving or out of correspondence, both `NWK` and `RWK` drop dark and no protecting signal can clear.

### Signal Clearing, Cancellation, and Time Locking
To clear a signal, the office transmits **`WGS`** (Westward Signal Stick) or **`EGS`** (Eastward Signal Stick). If locking checks pass, the vital **Home Relay (`HR`)** picks up to permit a basic proceed indication (`APPROACH`), and when the next signal ahead is proceed, the **Distant Relay (`DR`)** picks up to upgrade the mast to `CLEAR` and feed the distant circuit to the signal in rear. Once the mast displays a proceed aspect, its stop-proving correspondence relay (**`RGKR`**) drops and the field sends **`WGK`** or **`EGK`** back to the office.

If the dispatcher centers the signal lever to cancel a cleared route, the office sends **`HS`** (Hold Signal / Stop demand). Returning the signal to `STOP` while a train is on the approach drops the **Approach Stick Relay (`ASR` / `HSR`)**, which keeps `LR` down so switches cannot be thrown in front of an approaching train. Only after the mast physically confirms `STOP` (`RGKR` up) does the vital **Time Element Relay (`TER`)** begin its safety countdown—illuminating the office **Time-Locking Indication (`TEK`)** until the timer expires (or the train passes the `OS` section) and releases the lock.

### Track Circuits and Directional Memory
Every block and `OS` section is monitored by a gravity-drop **Track Relay (`TR`)**—specifically **`OSTR`** over a switch and **`ATR`** on an approach block—which de-energizes whenever a train shunts the rails (or power fails). To remember a train's direction of travel across single-track APB territory and interlockings, vital **Stick Relays (`SR`, `WSR`, `ESR`)** latch as consecutive `TR`s drop and pick up, holding opposing signals at `STOP` while releasing blocks behind a departing train so following moves can proceed.

## 5. The Prototype in Brief

A layout is operated as its prototype is, so the prototype's terms name the things on
a layout. This section gives the terms that the [Data Model](DataModel.md) uses.

### 5.1 Trackage, lines and locations

A railroad is a transportation system and an operating organization. It moves freight
and passengers in trains over a network of trackage: main lines and branch lines, with
yards, sidings, signaling and rolling stock.

The data model is about the layout's network of trackage and the control and signaling
systems on it. Rolling stock, passengers and freight, and the logistics of the trains
are out of scope.

The trackage has these kinds:

| Kind | What it is for |
| :--- | :--- |
| Main line | A primary route between major terminals, for through traffic. |
| Branch line | A secondary route that leaves a main line to serve towns, industries or a terminus. |
| Siding or passing track | A track beside the main track where trains meet and pass. |
| Yard track | A track where cars are sorted, switched and stored. |
| Spur or industrial lead | A track that serves one customer or loading facility. |

A **main track** is a track that extends through yards and between stations and that
a train must not occupy without authority or protection. The rulebooks word it
differently, and their definitions share two elements: where the track runs, and that
a train needs permission or a signal indication to be on it. A railroad designates its
main tracks in its timetable. Every other track is track other than main track.

A main line and a main track are different things. A main line is a route, and it has
one main track or several.

A **line** is a main line or a branch line. Along a line the railroad names
**locations**. A location is a place name (San Jose, Gilroy), often the name of a
building or of a railroad presence there. Positions along a line are measured by
mileposts.

The data model's documents use one example throughout: CP Corporal on the SPCoast,
where the two main tracks from Christopher join into the single track to Sargent.

![The running example: CP Corporal, with CP Sargent to the east](images/spcoast-corporal-sargent.svg)

### 5.2 Authority and methods of operation

A train occupies main track only with authority. The rulebook gives several ways to
grant authority. Each is a **method of operation**, which is the term of the Federal
Railroad Administration and of the rulebooks.

The [General Code of Operating Rules](https://en.wikipedia.org/wiki/General_Code_of_Operating_Rules)
(GCOR) is a widely used U.S. railroad operating rulebook. It sets safety and
operational standards for train movement, signaling, switching and dispatching. The
rule numbers below are GCOR's.

| Method of operation | GCOR rules | What it is |
| :--- | :--- | :--- |
| TT&TO, timetable and train order | "Rules for Movement by Train Orders", removed in the Second Edition (1989) | Procedural authority that combines the timetable's schedule with written orders from the dispatcher. |
| CTC, centralized traffic control | 10.0 | Signal-based authority. Signals and switches that the dispatcher works govern movement directly. |
| DTC, direct traffic control | 16.0 | Procedural authority. The track is divided into named blocks, and the dispatcher grants them by voice, block by block. |
| TWC, track warrant control | 14.0 | Procedural authority. A written or electronic warrant grants movement between any two locations that the dispatcher and the crew can both identify, such as stations, mileposts or switches. |
| Yard limits | 6.13 | A designated stretch of main track that trains and engines may occupy without authority from the dispatcher. They move at restricted speed, unless block signals govern them. |

TT&TO predates CTC and radio. DTC and TWC entered North American rulebooks from the late 1970s to the mid-1980s.
They depend on radio, and are alternatives to timetable and train order operation.

**A current of traffic is a form of automatic block signals, and gives no authority.** At this point it seems correct that automatic block signals say
whether something is on the track, and that a method of operation authorizes the movement (owner, 2026-12-25). The rules tell two kinds of signaled main track apart:

| The main track | Its rules | What it is |
| :--- | :--- | :--- |
| Current of traffic | Rule 251: GCOR 9.14, NORAC 251 | A track of double track. Trains move in one designated direction on it, under automatic block signals. The current is `left` or `right` in the data model. |
| Either direction | Rule 261: GCOR chapter 10 (CTC) and 9.15, NORAC 261 | Two or more main tracks, or single track, where the signal system governs movement in either direction on any track. |

So a main track with no current of traffic under CTC is one of Rule 261. A track with no current is not thereby signaled: a railroad under TT&TO is mostly dark, with
automatic block signals in places, and TT&TO does not require block signals.

Under timetable and train order, a station was staffed by an operator who took the
dispatcher's orders by telegraph and delivered them to trains. A train order signal at the
station told an approaching train whether to expect any: stop and sign for Form 31
orders, take Form 19 orders on the move, or pass with none. These were semaphores, and at
many stations a large mechanical lever moved the blade. CTC replaced the staffed station
with a remotely controlled one, the control point, and the written order with a signal
indication. Codeline keeps the name control point for the place that a field unit runs,
whatever method of operation the dispatcher uses there.

A method of operation governs main track. The railroad assigns one to a stretch of a
line between two locations, and a main track has the method of its stretch, whether
the stretch has one main track or several.

Track other than main track needs no authority. A train moves on it prepared to stop
(rule 6.28). A siding whose switches and signals the dispatcher works is stated to be
under the method of its stretch.

A **yard** is a system of tracks, other than main tracks and sidings, used to make up
trains, to store cars and to switch. A main track passes beside a yard or through its
footprint, and it is never part of the yard.

**Yard limits** is a rule for a stretch of main track, not for yard tracks. The
railroad sets yard limits, in its timetable and special instructions. They can be in an
industrial area that has no yard.

- Yard limits on the main track beside or through a yard let yard crews use the main
  track for switching room, and move between the ends of the yard, with no warrant or
  block authority from the dispatcher. A train on main track under yard limits moves at
  restricted speed, unless block signals govern it.
- A yard that has arrival and departure leads of its own leaves the main track alone.
  The main track keeps the method of operation of its stretch, and a through train
  passes at track speed on signal indication.

A method of operation is stated by intent. It is never read from the shape of the
track. A track that nobody has described grants no authority.

A spur serves an industry and is mostly a dead end. A track that joins a second main
line is an interchange between divisions or between railroads ([Data Model](DataModel.md) 3.3).

![Methods of operation along a line](datamodel/methods.svg)

In DTC or TWC territory there can be automatic block signals. They give safety, not
authority.

### 5.3 Control points and interlockings

- A **control point** is one point where absolute signals control traffic. An absolute
  signal at stop is one that a train is not allowed to pass, even after it has
  stopped. A permissive signal at stop allows a train to pass it after stopping, at
  restricted speed. A grade signal allows a train to pass it at restricted speed
  without stopping first.
- An **interlocking** is one or more related control points. One control point alone
  is an interlocking.
- Both take their names from locations, so that crews and the dispatcher can say
  exactly where an instruction takes force. The two ends of the single track east of
  Christopher are the control points "Corporal" and "Sargent".

The limits of an interlocking are set by its **home signals**: the absolute signals
that protect the routes into and through its trackwork. In the simplest case they are
the three signals around one switch.

![Interlocking limits set by home signals](datamodel/interlocking.svg)

Any switch on a main line under CTC has signals, and the dispatcher has a part in
working it. It is one of three kinds:

| Kind | Who works the switch |
| :--- | :--- |
| Powered | The dispatcher. |
| Locked | A crew, after the dispatcher releases its lock. |
| Dual | The dispatcher or a crew. |

A switch on a CTC main line that is unlocked and that the dispatcher does not work
breaks the rules of authority.

### 5.4 Command and control

Before there were remote dispatchers, a tower operator controlled an interlocking
directly, with levers that moved the semaphore blades and the switch points. The
mechanical bed that held the levers also held gears, sliding bars and stops. These
interlocked the levers and prevented an unsafe action, and they gave the interlocking
its name.

Relay logic let the levers and the interlocking logic be separated by distance. The
levers moved to a CTC machine, and a code line connected them to a bungalow beside the
track that held the safety logic. The prototype calls this safety logic vital logic.

Towers and CTC offices worked side by side for many years. The railroad divided
authority by geography: a dispatcher had long stretches of main line, and a tower
operator had a junction, a yard or an interlocking within reach of the levers. Where
the two met, the dispatcher lined a train up to the boundary signal and arranged with
the tower operator, by telephone, telegraph or radio, for the route beyond it. The
tower operator also reported each passing train to the dispatcher, with its number and
its time "on sheet", which is the origin of "OS". Many towers later became named control points on a CTC machine.

![Command and control](datamodel/command.svg)

- The **office** is where the dispatcher works. A CTC machine in the office has levers
  that send controls and lamps that show indications.
- The **code line** carries controls from the office and indications to it.
- A **field unit** holds the safety logic for one or more interlockings. It decides what is
  safe, commands its appliances and reads their state.
- The **appliances** are the things on the layout that act or sense: switch
  machines, signals, detectors.

A **crew** on the ground is a second source of demands on a field unit. A crew is able
to work a switch by hand or by its lever. It may do so only with authority, and a lock
can prevent it.

[Codeline](Codeline.md) describes command and control in full.
