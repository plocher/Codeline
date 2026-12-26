# Audit: newer data-model docs against the older owning docs

Commit read: `b640987` (branch `claude/appliance-model-33ad9c`), with uncommitted edits by another agent in DataModel.md, DataModelObjects.md, FileForm.md, Glossary.md, Roadmap.md and Studio.md, as they stood on 2026-12-26 at about 11:40. Line numbers are of the working files at that time.

Those edits already changed the two known cases. `DataModelObjects.md:417` now links to Codeline for the four switch kinds, and the role of `Object:OFFICE` (`DataModelObjects.md:3652-3658`) is rewritten. What is left of each is listed below (conflict 16, and the RESTATED rows on switch kinds).

Abbreviations: CL = docs/Codeline.md, CLI = docs/codeline/README.CodeLine.md, CR = docs/clusters/README.Clusters.md, AC = docs/appliances/README.Appliances.md, BG = docs/Background.md, GL = docs/Glossary.md, DM = docs/DataModel.md, DMO = docs/DataModelObjects.md, FF = docs/FileForm.md.

## Counts

Each unit is counted once, by its worst class (CONFLICT, then RESTATED, LINKED, NO OWNER). DMO sections 2 to 42 are 41 object entries, not 42 (section 1 is the form of an entry). A GL row that only points back to an entry does not count as an older definition.

| Units | Total | CONFLICT | RESTATED | LINKED | NO OWNER |
| :--- | ---: | ---: | ---: | ---: | ---: |
| DMO object entries | 41 | 7 | 13 | 5 | 16 |
| DMO cluster entries | 12 | 2 | 2 | 5 | 3 |
| DM sections 3.1-3.6, 4.1-4.4 | 10 | 3 | 3 | 0 | 4 |
| FF sections 3.0-3.29 | 30 | 6 | 3 | 3 | 18 |
| All | 93 | 18 | 21 | 13 | 41 |

Membership:

- Objects, CONFLICT: SWITCH, DERAIL, INTERLOCKING, TRACK_CIRCUIT, SIGNAL, ROUTE, MAST.
- Objects, RESTATED: SWITCH_CONTROL, MAINTAINER_CALL, CODE, OFFICE, CODE_LINE, FIELD_UNIT, AUTOMATIC_BLOCK, SELECTOR, BAND, HOUSE, TRAIN_ORDER_SIGNAL, SUBDIVISION, LINE.
- Objects, LINKED: SIGNAL_CONTROL, LOCK_CONTROL, PROCESSOR, TRANSPORT, GROUP.
- Objects, NO OWNER: CROSSING, ANNOTATION, LAYOUT, LOCATION, STATION, PLATFORM, PLACE, SECTION, BLOCK, TAG, VALIDATION_CHECK, FINDING, LAYER, RECIPE, SIGN, EDGE.
- Clusters: CONFLICT SIGNAL, SWITCH. RESTATED OFFICE, TRACK_CIRCUIT. LINKED SWITCH_CONTROL, SIGNAL_CONTROL, LOCK_CONTROL, MAINTAINER_CALL, CODE_LINE. NO OWNER TAGS, CODE, INTERLOCKING.
- DM: CONFLICT 3.3, 3.5, 4.2. RESTATED 3.4, 3.6, 4.1. NO OWNER 3.1, 3.2, 4.3, 4.4.
- FF: CONFLICT 3.8, 3.14, 3.15, 3.18, 3.24, 3.25. RESTATED 3.4, 3.19, 3.26. LINKED 3.6, 3.22, 3.23. NO OWNER the other 18.

The list below has 20 conflicts. Some units hold several, and some conflicts touch several units.

## CONFLICTS (most consequential first)

### 1. State of a switch at restart
- CL:108: "A restart throws nothing: points found at an end are taken as the demand, and followers found at another end than their leader stay there, unproven"
- CR:576: "at restart it reads each switch before it commands anything, adopts the position the appliance reports, and sends nothing."
- DMO:1163-1165: "Not stated: what a `DISPATCHER` switch is asked for before its first control. ... the switch has no demand and is proven at neither end."
- DMO:1719: "At start every term is dropped."

The older docs adopt the reported position as the demand. The catalog says the case is not stated, and the switch has no demand and is not proven. CL:30 also has adoption on re-admission of an appliance.

### 2. What runs when the office is lost
- CL:31: "Codeline's field units can fall back to local trackside operation—unlocking electric locks and dual-control switches and running signals in standalone APB mode."
- CLI:259: "drop back to standalone permissive automatic block operation"
- DMO:1780: "The route's terms alone, without the lock term ... No lever is read, no opposing mast is checked, and D is not waited for."
- DMO:1834: "This does not keep two trains from entering at both ends at once."

CL:18 defines APB as tumbling opposing signals head-block to head-block. The catalog's mode checks no opposing mast and allows two trains in at once. DM:1066-1072 restates the catalog's mode.

### 3. Released switch while the crew's lock is still in place
- CL:179-180: "`DUAL` | `false` | The crew's lever." and "`LOCKED` | `false` | The crew's lever."
- DMO:1159: "`DUAL` or `LOCKED` | `false` | In place | Nobody's. The switch is released and the crew does not hold it."

CL (also CL:106) gives the lever effect as soon as `switch.locked` is false. The catalog also requires the crew's lock to be open (`WL`).

### 4. Gang membership read from names
- CL:107: "Where a switch states none, its name is still read: switches named `XXX` and `XXX[A-Z]` in one interlocking are a gang led by `XXX`."
- DMO:699: "The logic does not read it out of the names: `827D` follows 827 because it says so."

DM:1408-1413 sides with the catalog (names are a heuristic for a design tool or importer only). CL says the reading stays until every importer states the relation.

### 5. Vocabulary of signal indications
- CR:621: "The 9 values below form the normative Smart Appliance `SignalIndication` vocabulary (engines with richer internal indications map them to a value no more permissive)."
- DMO:7530: "`Indication` (`CLEAR` \| `MEDIUM_CLEAR` \| `APPROACH` \| `RESTRICTING` \| `STOP`) | A word of the rulebook for what a signal shows, ranked by the `permissiveness` reference table."

`MEDIUM_CLEAR` (and `SLOW_APPROACH`, DMO:3294) are not among CR's 9. The two name different rankings (CR:620-631, a schema reference table). FF:1652 repeats the catalog's five words.

### 6. A route whose mast cannot show its ceiling
- CL:73: "A candidate route whose aspect ceiling its mast cannot present under its rulebook is not a route and is excluded during route derivation"
- DMO:3234: "A route is written over every switch of its way."
- DMO:2931-2932: "A mast that no form satisfies is a finding."

CL drops the route. The catalog keeps every route and reports the mast.

### 7. When `TEK` is indicated
- CL:80: "`TEK` illuminates on the route's governing lever while `TER` is counting down—and while awaiting proof of `STOP` once the mast is no longer displaying proceed"
- CLI:168: "is running its time-locking countdown (`TER`), or is awaiting proof of `STOP`"
- DMO:2729: "signal.timing    := TE.IN AND NOT TE;"

`TE.IN` (DMO:2714-2715) requires `LGP AND RGP` (proven at stop) and `TP`, so the catalog indicates nothing while proof of stop is awaited.

### 8. What `LGK`/`RGK` reports
- CL:76: "reports `GK` only when a healthy mast of a route requiring that lever is confirmed displaying a proceed aspect"
- CLI:166: "is confirmed displaying a proceed indication (its stop-proving relay is down)"
- DMO:2728: "signal.direction := LEFT if H of a route to the left,  RIGHT if H of a route to the right,  otherwise STOP;"

The older docs need the mast's report. The equation reads `H`, which is the logic's own consent. DMO:1182 (requirement 6) states the older form, and CLI:125 maps `LGK` to `signal.direction`.

### 9. Default of the time element
- CL:79: "`TER` duration defaults to `15 000 ms` at layout scope and is overridable per signal/route"
- DMO:7481: "*(none)* ... It is stated for each signal, and Studio suggests it. A signal that states none is a finding, and the time is never taken as zero."

FF:2052 has "Expected" with no default. CL also allows it per route; the catalog has it per signal.

### 10. Whether a switch lock has physical parts
- CLI:169: "the release is granted, the lock's housing is open, or its appliance is unproven or unhealthy" and "Proven locked: the lock's contact is closed"
- CL:29: "the field withholds its release output so the physical lock stays locked"
- DMO:391-392: "A layout has no door or magnet on its switch lock, so `WLK` is asserted by the release, by the crew's open lock, and also while a maintainer has the turnout out of service."

DMO:1860 repeats it. AC:209 also lists a "Lock/hand status contact" for the electric switch lock.

### 11. `H`/`HOME` of an automatic block signal
- CL:75: "Each signal publishes `HOME` (block in rear vacant and directional stick/traffic clear) and `DISTANT`"
- DMO:2597: "H while its own block is vacant and the signal in front gives H or the direction of a train is remembered"

"Block in rear" against "its own block". CR:650 words it a third way (`apb.approach_tc` clear).

### 12. Delay added by the vital logic
- CL:74: "Track-circuit contact debouncing and inter-car gap bridging live strictly below the seam in `Cluster:HOLDOFF`; vital logic adds no separate drop-away delay."
- DMO:2537-2538: "The track circuit adds the report delay when the train has left, and the safety logic adds no delay of its own."

The catalog adds `interlocking.report_delay` before vacant (DMO:7430, `TR`; DMO:7397). "Drop-away" in CL may name a different edge; the two sentences do not say the same about vacancy delay.

### 13. Control point
- BG:198: "A control point is one point where absolute signals control traffic." BG:207 names them "Corporal" and "Sargent".
- DMO:1100-1101: "each signal of an interlocking is one control point, with the switches that it governs"
- DM:111: "Each absolute signal is one, with the switches that it governs."

In BG it is a named place with signals (plural). In DM/DMO it is one signal. FF:1375-1376 (`control point` of a place) follows the BG sense.

### 14. What belongs to an interlocking
- CL:112: "Everything that a field unit drives or reads belongs to one of its interlockings, whether it lies inside or outside the home signals."
- DM:1093-1094: "A field unit also works what lies outside those limits. A switch beyond the last signal that a crew works with a lever is the field unit's"

DMO:1104-1108 limits an interlocking to the track covered from its masts.

### 15. A station on a US&S 506 code line
- CLI:35: "on the AAR encoding it is an interlocking (`Corporal`); on a US&S 506 encoding it is one house."
- DMO:1096-1097: "A US&S CTC machine knows only stations: a station is one column of the machine"

GL:73 has the catalog's wording ("one column of a US&S machine").

### 16. What an office is
- CLI:33: "Whatever sends controls and shows indications: a CTC machine, an on-screen panel, a model board, a scripted test."
- DM:115: "A CTC machine or a tower, with its territory."

The same short form is at DM:1212-1213 and FF:2205. It leaves out the screen that CLI:20 says every office presents "always".

### 17. How switch 829 moves
- CL:100: "`829` (`DISPATCHER`, `POWER`) | The dispatcher, with a switch control of the code line."
- DMO:641: "| `switch.operation` | `SPRING` | `POWER` |" (first value is 829)

FF:1558 shows `"switch.operation": "SPRING"` in the 829 example. DM:1181 calls 829 "a power switch".

### 18. Rulebook of the Southern Pacific in 1992
- BG:23: "Southern Pacific replaced its Standard Code–derived Book of Rules with the General Code of Operating Rules (GCOR) in 1985"
- FF:2867-2868: "a Southern Pacific layout of 1992 runs under `SP-1990`, and one of 1998 under `GCOR`."

BG:46 calls GCOR "the rulebook active during our 1992–1996 window".

### 19. What the rulebook table is keyed by
- CR:616: "Named rulebook table (e.g., `SPTCO-1960`, ... `GCOR-1995`) mapping `(SignalIndication, mast.heads)` → per-head aspects."
- FF:2921: "`masts` · object: family, then form, then indication, to an aspect"

Head count against mast family and form. DMO:2907-2924 follows FF.

### 20. Number of heads on a mast
- AC:75: "`signalmast` — 1-, 2-, or 3-head wayside signal mast"
- DMO:6791: "this is a count with no upper limit in the model"

CR:617 already says no upper limit and notes the schema limit of 3 as not built. FF:2114 says "1 or more".

## RESTATED (repeats an older owner, no conflict found)

| Newer | Older owner | Note |
| :--- | :--- | :--- |
| DMO:7526-7527 (`Cluster:SWITCH` TYPES) | CL:89-90 | Authorization and operation words and meanings. |
| DM:556-563 | CL:89, CL:272-277, BG:215-222 | Four-kind table; links CL, then adds panel and layout columns. |
| FF:1551-1564 | CL:89-90 | Field values of both attributes. |
| DMO `Object:DERAIL` (from 655) | AC:41 | Normal is derailing, reverse is not. |
| DMO `Object:SWITCH_CONTROL` (from 721) | CL:106, CL:273-276 | The crew's lever: two positions, two lamps, same object as the dispatcher's. |
| DMO:1154-1161 (arbiter) | CL:175-181 | Same table apart from conflict 3. |
| DMO:1172-1194 (vital lockings) | CL:68, CL:76-81, BG section 4 | Detector, route, approach and time locking, release, unlock refusal, start. |
| DMO `Object:INTERLOCKING`, release and relock | CL:109, CL:202-216, CLI:170, CLI:203 | Handover at normal, standing release, `WLQK`. |
| DMO:1236 area (control judged alone) | CLI:223 | CLI:228 links back to the entry. |
| DMO:1442-1456 (gang as one switch) | CL:107 | Leader proven only with every member. |
| DMO:3740-3780 (lamps) | CLI:247, CLI:251 | Blink for a disagreeing lever, derived STOP lamp. |
| DMO:3971-3976 (`Object:CODE_LINE` packet) | CLI:22, CLI section 8 | Packet content; CLI marks identity "to be removed". |
| DMO `Object:MAINTAINER_CALL` (from 1008) | GL:57, CLI:171 | Lamp at a house lit by the dispatcher. |
| DMO `Object:CODE` (from 1045) | CLI:57-70 | CODE sends the levers of one station. |
| DMO `Object:FIELD_UNIT` (from 4155) | CL:112, CL section 5 | Holds interlockings; where it runs. No link. |
| DMO:4251-4263 (`Object:AUTOMATIC_BLOCK`) | CL:18 | APB behavior. No link. |
| DMO `Object:SELECTOR` (from 4373) | CLI:286, AC:210 | Terms a selector contributes; rotary selector and lamps. |
| DMO `Object:BAND` (from 4569) | BG:141-150, BG section 5.2 | Current of traffic and methods; links BG. |
| DMO `Object:HOUSE` (from 5249) | GL:56 | Bungalow at a control point. |
| DMO:5515-5545 (`TRAIN_ORDER_SIGNAL`) | AC:110-129, GL:58 | Faces and the Form 31 / Form 19 / clear indications. |
| DMO `Object:SUBDIVISION` (from 5673) | GL:74 | Definition; see the GL difference on division. |
| DMO `Object:LINE` (from 5740) | BG:100-113 | Main line, branch line, line. No link. |
| `Cluster:OFFICE` (`NotCurrent`, `station.current`) | CLI:243, CLI:260 | When a station is not current. |
| `Cluster:TRACK_CIRCUIT` | CL:26 | Occupied when nothing is known. |
| DM:477-481 | BG:130-150 | The methods of operation. |
| DM:831-835 | BG section 5.2, GL:32 | Block signals give no authority. |
| DM:796-806 | CL:18 | ABS/APB at a siding. |
| DM:1278-1284 (three kinds of appliance) | CL:142, SmartAppliances.md:98-101 | Own device, remote bus proxy, local I/O. |
| DM:1342-1356 (parts of a cluster, attribute classes) | CR introduction | Links CR, then repeats the table. |
| DM:1368-1372 | CL:26-29 | Fail safe. |
| FF 3.4 (`current of traffic`, method words) | BG:146, BG:130-140 | Values and meaning. |
| FF 3.19 (crew controls) and FF:2229-2234 (office controls) | CL:272-277, CLI:281-286 | Which lever each kind of switch gets; links DMO, not CL or CLI. |
| FF 3.26 (train order faces) | AC:114 | One face for each direction. |

LINKED (counted only): 13 units, listed under Counts.

## Glossary differences

| Term | Glossary | Catalog or Data Model | Difference |
| :--- | :--- | :--- | :--- |
| Division | GL:40: "In the data model it is a subdivision; see there." GL:74: "A branch, a division, a yard and an industrial lead are each one" | DM:272-273: "A division is the railroad's territory of management above them, and the data model does not hold it" | Direct conflict. |
| Lock | GL:55: "A device that holds the points of a switch against a crew ... A switch that has one is a locked switch" | DMO:1144-1145: "The lock of a switch is the dispatcher's authorization." DMO:1139: "three meanings" | A device against an authorization. By GL, a `DUAL` switch with a lock is a "locked switch". |
| Control point | GL:35: "Each signal of an interlocking is one control point" | DM:111: "Each absolute signal is one" | Every signal against absolute signals. Both differ from BG (conflict 13). |
| Interlocking | GL:48: "one or more coordinated control points, interlocked by logic, by relays or by mechanical means" | DMO:1092: "one or more related control points, and the safety logic that works them" | "Coordinated" against "related"; GL includes a mechanical bed. |
| Joint | GL:50: "Where an end of a section meets an end of a switch, a crossing or another section." | DM:628: "a switch, a derail, a crossing or another section" | GL leaves out the derail. |
| Tag | GL:122: "one of the layout's table of tags, or the ID of a line" | DMO:6361: tag of a main track, "Its word is the ID of the main track." | GL leaves out the main-track tag. |

## Entries and points not judged

- DMO:445 says a `CREW` switch with a motor in signaled track is no conflict. BG:224-225 says an unlocked switch that the dispatcher does not work breaks authority on a CTC main line. "Signaled track" is wider than "CTC main line", and DM:1507 makes the two-ends-on-main case a finding.
- FF:2233 and FF:2279 give a lock control to a "Locked switch" only. CL:274 gives `DUAL` an unlock lever too. GL:55 would read "locked switch" as any switch with a lock, so whether FF leaves out `DUAL` depends on the reading.
- BG:34 gives siding track circuits as `01T`. DMO:2279 uses `01XXXT` for one of several circuits of a block. DMO says spelling is free.
- CL:232 lets the dispatcher state "Normal or unlocked" for `LOCKED`, and DMO:1158 says the demand is then "Nobody's" and the interlocking asks for `NORMAL`. It may be wording only.
- CR:650 (`Cluster:APB`) and DMO `Object:SIGNAL` describe the same logic in different terms; only the block wording was compared (conflict 11).
- Appliance cluster commands take arguments (AC:79, `setIndication`); DM and DMO say object commands take none while DMO:103 says it uses the Cluster Reference's interaction model. Not judged whether these are one thing.
- Not audited: Studio.md, TrackPlanMethod.md, FF sections 1, 2, 4, 5 and 6, and bindings and Parts.md as owners.

Seen in passing, outside the question (older against older, or newer against newer):

- CL:69 sets switch travel supervision at 2 000 ms; CR:473 has `turnout.watchdog_ms` 30000.
- DM:320 says a line "states where it begins and where it ends"; DMO:5748-5749 says a line states neither.
