# D4 — What CATS's logic does: a first inventory

Checkpoint, 2026-12-04. A survey of the operating logic inside CATS, to show what Codeline
would have to match or decide against. Source: the CATS Java source at
`~/Dropbox/workspace/cats` (commit `e18ac27`, newer than the 3.0 that wrote Seth's file),
under `cats/src/cats/`.

How far this goes: I read the lock enumerations and their sets, the code-line codes, the
discipline definitions, the dispatcher's menus, and the method by which a control point
picks a forced indication. I did **not** trace the propagation code in the vital logic
classes (about 9 000 lines), route creation, or the train and crew features. Section 7 is
from file names only. Each claim below names its file.

## 1. CATS has an office, a code line and vital logic, in one program

This refines `docs/research/cats-ctc-research.md`, which says the panel does the safety
check.

| Part | Package | What it holds |
|---|---|---|
| Office (CATS: GUI) | `layout/items`, `layout/ctc`, `gui` | the panel, routes, the dispatcher's menus, `GuiLocks` |
| Code line | `layout/codeLine` | requests down, indications up, each with its own delay |
| Vital logic | `layout/vitalLogic` | one logic object per track end; `LogicLocks`, described as "relays in the vital logic (field equipment)" |

- The code line is simulated: "two simplex lines, one in each direction, each with its
  distinct timer" (`CodeLine.java`). A packet carries the object it is for, not an address.
- A message has a purpose: `REQUEST`, `INDICATION` or `DENY` (`CodePurpose.java`). So the
  field can refuse the office.
- Both sides keep locks. `Codes.java` maps each code to a `GuiLocks` value on the office
  side and a `LogicLocks` value on the field side.
- All of it runs in one desktop process, and the field side has no node of its own.
  (Owner: Seth's C/MRI nodes are not autonomous.)

## 2. What crosses the code line

From `Codes.java`. Eleven codes.

| Code | Letter | Direction | Meaning |
|---|---|---|---|
| Route (`SIGNALINDICATIONLOCK`) | E | request and indication | a route is reserved, entering at this end |
| Switch Position | P | request and indication | move the points to a track (0 to 3); they are at a track (-1 to 3) |
| Maintenance | M | request | track authority or out of service on a block the signal protects |
| Call-on | B | request and indication | let a train pass Stop into occupied track |
| Fleeting | F | request | unused in the field; the office re-requests the route |
| Detection | D | indication | the track circuit is occupied |
| Switch Unlock | U | indication | a switch was unlocked in the field |
| Running Time | I | indication | a signal is running time |
| Signal Aspect | S | indication | the indication a mast is showing |
| External Hold | H | indication | not implemented |
| External | Z | indication | an outside sensor forces Stop |

Codeline's code line carries switch and signal controls and indications and the lock
release. It has no Maintenance, Call-on or Fleeting.

## 3. The locks in the field (CATS: `LogicLocks`)

From `LogicLocks.java`. Each lock has a reach: within one block (CATS), to the nearest
signal both ways, or along a route to the next signal in approach.

| Lock (CATS) | Set when | Codeline today (my reading) |
|---|---|---|
| `DETECTIONLOCK` | the track circuit is occupied | detector locking |
| `CONFLICTINGSIGNALLOCK` | a conflicting signal is cleared, or a switch fouls | route evaluation |
| `HOLDLOCK` | CTC or DTC, and no route is lined | signal lever at stop |
| `SWITCHUNLOCK` | an electric lock is unlocked in the field | `ElectricLock` |
| `APPROACHLOCK` | the approach track circuit is occupied | approach locking |
| `TIMELOCK` | a signal is running time | time locking |
| `TRAFFICLOCK` | a route is reserved; held at the entry end | route locking |
| `ROUTELOCK` | the same route, from the exit end to the next control point | traffic between control points: **to be checked** |
| `PROTECTIONLOCK` | `ROUTELOCK` carried through that control point to the next facing one | **I know no equivalent** |
| `MAINTENANCELOCK` | track authority or out of service | **none** |
| `CALLONLOCK` | the dispatcher asks for call-on | **none** |
| `EXTERNALLOCK` | an outside sensor forces Stop | **none** |
| `FLEETLOCK`, `TRAFFICSTICK` | marked "not used" | |

The right-hand column is my reading of `docs/Codeline.md`, not a check of `src/codeline/engine`.

Sets that use them:

| Question | Locks that answer it |
|---|---|
| Signal at Stop in CTC or DTC | detection, conflicting signal, hold, switch unlock, time, route, protection, external |
| Signal at Stop in ABS, APB, undefined | the same, with traffic in place of hold |
| Dispatcher may not move points | route, switch unlock, call-on, maintenance |
| Crew may not move points | route, call-on |
| Call-on refused | conflicting signal, switch unlock, time, maintenance, external |

Two things stand out.
- **Detection does not lock points in the field.** A comment says including it "would lock
  a turnout when an adjacent block is occupied". The office refuses instead: its
  `EdgeSwitchBlocks` has detection, for the dispatcher only. This is the relaxation the
  owner described for the crew: a track circuit cannot tell a train in the siding from a
  train on the switch.
- **ABS and CTC differ by one lock.** A CTC signal is held until a route is lined. An ABS
  signal is not. Everything else is shared. That fits the owner's note that CTC is a layer
  over ABS and APB.

## 4. How a control point picks a forced indication

`CPVitalLogic.determineAspect`, in this order:

1. Maintenance lock anywhere up to the next signal: **Stop and Proceed** (`STOP_AND_GO`).
2. Call-on lock here: **Restricting**.
3. Any Stop lock from the table above: **Stop**.
4. Otherwise the indication the route and the track ahead allow.

So track authority outranks Stop: a signal into a block under authority shows Stop and
Proceed even when the block is occupied. How a mast shows it is the signal template's
business (`AspectMap.java`). Whether Seth's templates define a Stop and Proceed appearance
is not yet checked.

## 5. What the dispatcher can do

On a control point's signal (`CPEdge.java`):

| Function | Cancel |
|---|---|
| Set N/X Route (entrance and exit) | Cancel N/X Route |
| Stack Route (queue a route for later) | Cancel Stack Route; View/Change Stacked Routes |
| Turn on Fleeting | Cancel Fleeting |
| Grant Track Authority | Remove Track Authority |
| Take Out Of Service | Remove Out Of Service |
| Set Call-on | Cancel Call-on |
| Reset Route | |

On a block (`Block.java`): Occupy Block and Unoccupy Block by hand, Grant and Remove Track
Authority, Grant and Remove Out of Service, Position Train.

- **Track Authority and Out of Service are the same thing to the logic.** Both set the one
  local-control state on the block. They differ in the track colour on the screen and in
  the name. A block has one of them or neither.
- Occupy and Unoccupy by hand exist because a block (CATS) may have no detector: CATS can
  run as a magnet board.

Codeline's office has switch levers, signal levers, code buttons and lock releases. It has
none of the functions in this section beyond lining a route one control point at a time.

## 6. Discipline (CATS) and DTC

From `Discipline.java`: `UNDEFINED` (no detection expected), `ABS`, `APB` (three accepted
names, one behaviour), `CTC`, `DTC`.

- DTC is described as "similar to CTC, but intended for non-signalled layouts". The track
  behind a train stays coloured until the dispatcher clears it, "simulating a simple form
  of track warrants".
- A `WARRANTLOCK` exists on the office side only. It never crosses the code line.

My reading: in CATS, DTC is a display rule in the office laid over the CTC machinery. It is
not a separate authority system with named blocks and issued warrants.

## 7. Other functions, from file names only

Not read. Listed so that we know they exist.

- Trains, crews, jobs and a call board (`trains`, `crew`, `jobs`).
- A network server for train status and an operations client (`network`).
- Track circuit types: relay, reporter, overlap (`trackCircuit`).
- Recording and replay of a session, and automated tests (`layout/replay`,
  `automatedTests`).
- A turnout test and "normalize turnouts" (`TurnoutTestScheduler`, `rr_events`).
- A fast clock (`FastClock`, `MasterClock`).

## 8. What this means for Codeline, for discussion

In the order I would raise them.

1. **Maintenance (track authority, out of service)**: a new office function, a new code,
   a new lock in the field, a forced indication, and a change of who may move points. The
   owner places it with TWC and DTC support.
2. **Stop and Proceed** as a forced indication. See the owner's note in D3 §5.1 on the
   Southern Pacific.
3. **Call-on**: an office function and a forced Restricting.
4. **`PROTECTIONLOCK`**: protection carried one control point further than the route. To be
   understood before deciding whether Codeline needs it.
5. **`DENY`**: the field refusing a request in words, where Codeline's field unit simply
   does not act and the indication shows it.
6. **Office conveniences** that need nothing from the field: entrance and exit routes,
   stacked routes, fleeting.

## 9. Owner's responses, 2026-12-04

- **Fleeting and call-on are in scope for Codeline**, though the SPCoast machine has no
  levers for them.
- **Maintenance is already a key part of Smart Appliances.** The gap nobody considered:
  taking an appliance out of service also takes its control point out of service. Taking
  a block out of service is the same idea at another granularity.
- **Codeline needs a way to relax occupancy locking of a switch.** The owner's brainstorm:
  it is the layout owner's deliberate choice not to put a detector on a switch, so the
  track plan could carry a "non-OS" switch symbol, meaning no detector lockout of those
  points.
- **Authority is a list in the rulebooks**: timetable and train order, CTC, TWC, DTC, PTC
  and others. Like CTC, DTC is an authority overlay, laid over dark track or ABS.
  - CTC conveys authority by signal indication. No words or paper for routine moves.
  - DTC divides the railroad into fixed, named blocks, marked by signs and listed in the
    timetable. Authority goes by radio onto a DTC form.
  - TWC grew out of DTC. The dispatcher sets limits at any identifiable point (milepost,
    station sign, switch), and the crew copies a numbered track warrant and repeats it.

My reading of the non-OS idea (to be confirmed by the owner):
- Two cases hide in it. (a) The switch stands in no detected track at all. (b) The switch
  stands in a track circuit that also covers the siding, which is the owner's example and
  Seth's railroad. In (b) the track circuit is still there and the signals still need it;
  what is missing is a circuit short enough to mean "a train is on the points".
- So the statement would be "this switch has no OS circuit of its own", separate from
  which track circuit its track belongs to. Whether the model can say that today depends
  on whether the OS circuit is stated or derived from the covering circuit. Not checked.
- CATS relaxes by who asks, not by switch: occupancy stops the dispatcher and never the
  crew. A demand from someone who cannot see the points is still locked by the coarse
  circuit; a demand from the crew's lever is not. Route and call-on locks hold the crew
  in both systems.
- Suggested rule: on a non-OS switch in case (b), the field unit applies the covering
  circuit as detector locking to office demands only. In case (a), a switch that the
  office may ask for (`controlled`, `dual`) is refused, as `controlled` with `manual` is.

*Owner's reply, 2026-12-04: agreed.* There is a switch symbol with an OS and one without,
and insulated joint symbols make such track plans easy to draw. The owner sees the use
case as a crew-served `locked` switch with radio in place of the key request Codeline
already has: all the dispatcher can do is unlock, that is, grant crew control.

**On the name `PROTECTIONLOCK`.** The owner offered a description of "Protection Lock" as
a dispatcher-applied lock on a block or turnout (out of service, track protection). In the
source at `e18ac27` that function is `MAINTENANCELOCK`. `PROTECTIONLOCK` is something
else: a block converts a `ROUTELOCK` arriving from a route into a `PROTECTIONLOCK` and
passes it on in approach, to hold the next facing control point's signal at Stop
(`LogicLocks.java`, `BlkVitalLogic.java` near line 597). The dispatcher never applies it.
The word "protection" does not occur in the two manuals I have as text. Other CATS
versions or documents may use the name differently.

### 9.1 The switch without an OS circuit: where the discussion stands

Agreed with the owner, 2026-12-04, unless marked as mine.

- "Switch lock protection" in the owner's words is **detector locking**: a train is on the
  points. That is the one kind of locking an OS circuit provides.
- Without an OS, approach and time locking and the electric lock are unchanged.
- **Route locking** drops the signal to Stop when the route is occupied and releases when
  the occupancy goes. On a switch that shares a circuit with other track it still works,
  and releases with that circuit. On undetected track nothing sees the train, so nothing
  remembers that one arrived, by signal or otherwise.
- Where a train stands in the circuit that covers the switch, **only the local crew can
  manage the points**. The dispatcher can only give the crew the authority to do so:
  track and time, with the switch under local control. That is the way out.
- This is the same shape as a crew-served `locked` switch, with radio in place of the key
  request.
- Whether such a switch is dispatcher-controlled or crew-served is a separate question,
  answered by `Authorization`, not by the symbol.

*Owner, 2026-12-04:* a dispatcher lining a switch that shares a circuit, while the circuit
is clear, is possible in theory. In practice it depends on era, railroad and rulebook:

| | What happens | In Codeline's terms |
|---|---|---|
| A | The train stops and calls. The dispatcher unlocks the switch. The brakeman lines the points, the train enters the siding, the brakeman restores the switch to normal, the dispatcher relocks. | powered, `locked`; the office has a lock lever |
| B | The dispatcher lines the switch and codes the control point. When the crew reports clear of the main track, the dispatcher cleans up. | powered, `controlled`; the office has a switch lever |

The owner thinks CATS provides something else, like both and exactly neither.

My reading of what CATS provides (to be confirmed):
- Normally the switch is B: the dispatcher lines it.
- When the dispatcher grants track authority on the block (CATS), it becomes like A, with
  three differences. The grant covers the block and every switch in it, not one switch.
  There is no lock lever per switch. And the protecting signals show Stop and Proceed
  where A holds them at Stop.
- The nearest Codeline value is `dual`: "the dispatcher; the crew takes over if the code
  line fails" (`docs/Codeline.md`). CATS has the same two parties and the same exclusive
  hand-over. Only the trigger differs: the dispatcher's grant, where Codeline has a code
  line failure. This matches the owner's earlier remark that out of service is close to
  the field unit reverting to local control.
- So one mechanism, crew control of a stretch of track with the dispatcher shut out, may
  have three triggers: a code line failure, an out of service, and a grant of track and
  time. The crew's part of `dual` is not built yet in Codeline.

*Owner, 2026-12-04:* do not special-case this. Make it part of the definition of **block
control**: where a lever machine has a `LOCK` lever per switch, a block regime has a
block-wide authority that unlocks all the locks in that block.

What follows from that (mine, to be confirmed):
- One mechanism, two scopes. A lock lever is a release for one switch. A block authority
  is a release for every switch in a named block. The switch end is the same: released,
  the crew's lever asks and the points follow when nothing else locks them.
- The track plan must name blocks and say which track each covers, as part of regime.
- A block may reach beyond one control point, so the office may have to send the release
  to more than one field unit. The release itself must be held in the field, as the lock
  release is today.
- What the signals into the block show under authority (Stop, or Stop and Proceed) is a
  rulebook matter.
- Open: which switches a block authority releases. In CATS it is every switch with a
  fascia input, including the ones the dispatcher normally lines.

*Owner, 2026-12-04:* "lock" may have led us down the wrong path. Better: Seth's layout
uses **dual control** switches that are locked out of local control until authority is
granted.

My reading (to be confirmed):
- This is the better description, and it is closer to the prototype than Codeline's
  present wording. A prototype dual-control switch is a power switch with a hand-throw
  lever, and the crew works it by hand on the dispatcher's permission. (I recall this as
  GCOR 9.13 and 9.13.1; not checked.) Permission, by radio, is the ordinary trigger.
- `docs/Codeline.md` defines `dual` more narrowly: "the crew takes over if the code line
  fails". On this reading that is one trigger among several, and the definition could
  widen to: the dispatcher; the crew, when given authority or when the code line fails.
- The answer to the open question above is then simple. A block authority enables local
  control of the `dual` switches in the block. A `controlled` switch has no crew lever
  and is not affected.
- Seth's 18 dispatcher-lined motor switch points with a fascia input are `dual`. His 7
  `SPUR` motor switch points cannot be lined by the dispatcher at all, and are crew
  operated under the same authority: that is `locked`, with the block authority as the
  release. (Corrected: an earlier version said 14 and 11. All 11 `SPUR` switch points
  were counted as motor switches; 4 of them have no motor.)
- One difference from the prototype stays. There, the selector lever disengages the motor
  and the crew truly moves the points by hand. A model cannot do that, so a fascia switch
  wired to the field unit (or C/MRI node) stands in: the lever asks and the field unit
  drives. (Owner, 2026-12-04.)

*Owner's vocabulary, 2026-12-04.* "Hand thrown" is being used too much.
- **Crew operated**: a powered mechanism worked from the crew's lever. Use this whenever
  a motor moves the points.
- **Hand thrown**: no motor (`Operation` = `manual`).
- The correct name for the non-`SPUR` kind is **dual-control power switch**: a powered
  machine at a control point or siding that can be put into local operation.
- An **electric switch lock** is the other thing: a lock on a hand-thrown switch that
  keeps the crew from throwing it until conditions are safe. On a model the same switch
  may have a motor and be crew operated; that is Seth's `SPUR` kind.

*Owner, 2026-12-04: block authority depends on the kind of office.*
- **A CTC machine only.** There is little for Codeline to do about blocks. The dispatcher
  puts the signals to Stop, blocks the signal lever with a mechanical device, gives
  verbal authority by radio (including authority to pass the signal at Stop), and the
  crew takes control of the switch. This could use the same two-lever lock arrangement,
  or be managed wholly in the field unit: the local control lever is recognised only
  when the signals are all at Stop. It needs more thought.
- **A Studio or web office panel, like CATS.** Such a panel can show blocks and the
  dispatcher granting authority over them. Only here does Codeline's logic come directly
  into play.

My thoughts on the field-unit-only form (to be confirmed):
- "All signals at Stop" is the resting state of a control point, so the test is really
  "nothing locks the points": signals at Stop, no time running, no route locked. Then the
  crew's lever is live whenever the control point is at rest, which is what CATS does in
  an `ABS` block (CATS). The dispatcher's consent is by radio and rule, not in the logic.
- What the field unit must add is the exclusive hand-over. Once the crew takes the
  points, office demands for that switch are refused and its signals stay at Stop until
  the crew gives it back.
- The office should be told. CATS has an indication for exactly this (Switch Unlock,
  letter U). On a lever machine it would be a lamp.

*Owner, 2026-12-04: agreed.* "Nothing locks the points" is the precise test, and the
exclusive hand-over is needed.

**How a US&S CTC machine handled a dual-control switch.** Supplied by the owner as a
summary; I have not checked its details (relay names, the OS lamp and bell, the PRR lock
lamp) against a source.
- The office has nothing special: an ordinary two-position switch lever and its N and R
  lamps. No lock lever, no hand-throw lever. Consent is by radio.
- When the crew moves the field selector from Power to Hand, the correspondence circuits
  open. In the office both switch lamps go dark (out of correspondence).
- In the field, the home signals over the switch are forced to Stop and cannot be
  cleared. A switch control from the office is ignored, because the selector has broken
  the motor circuit.
- To give it back, the crew lines the points, returns the selector to Power and locks
  it. Correspondence is reported again. If the points agree with the dispatcher's lever,
  the lamp relights; if not, the lamps stay dark until the dispatcher moves his lever to
  match and codes.

Reading for Codeline (mine, to be confirmed):
- This answers the default for a CTC-machine office: consent by radio only, no lock
  lever.
- Nothing new is needed on the code line. Local control is reported as the existing out
  of correspondence, `(NORMAL) (REVERSE)`, whatever the points really are.
- All of it is in the field unit: a local-control state for the switch, which holds its
  signals at Stop and refuses office demands, entered only when nothing locks the points.
- The prototype has two things at the switch: a selector (Power or Hand) and the points
  lever. Seth's fascia has one toggle per switch. With one toggle, taking control can be
  inferred from the lever moving, but there is no clear event for giving it back.

*Owner, 2026-12-04: how control is given back without a selector.* The crew lines the
switch back to normal with the fascia lever, makes sure the train is clear of the
controlled block (or inside an undetected spur), and reports clear by radio. The
dispatcher then removes Track Authority on the panel. The give-back event is the
dispatcher's.

What CATS does when authority is removed, from a summary the owner supplied. The three
features it names exist in the source under these labels; I have not traced their code.
- Lock lights: "Turn Locked Light On" and "Turn Unlocked Light On" commands per switch
  (`SwitchPoints.java`). Seth uses them on one switch, `F040`.
- "Lock Turnout Decoders" (`gui/DecoderInterlock.java`): for decoders that accept a lock
  command.
- "Reverse Local Operations" (`gui/LocalEnforcement.java`): where the fascia is wired
  straight to the machine, CATS sees the points move without authority and drives them
  back.
- CATS lets the dispatcher remove authority with the switch left reversed. It shows the
  position and refuses conflicting routes.

Reading for Codeline (mine, to be confirmed):
- In a model with no selector, both events belong to the dispatcher: grant and remove.
  A panel like CATS has them as block functions. A CTC machine has them only as a lock
  lever. So on a CTC-machine office, exclusive hand-over enforced by the field unit needs
  either a lock lever in the office or a selector input at the switch. With neither, the
  hand-over rests on the rule and the blocking device alone.
- "Reverse Local Operations" is a repair for hardware Codeline does not have: the field
  unit drives every motor, so a crew's lever can only ask.

*Owner, 2026-12-04: perhaps no hand-over state is needed.* Taking crew control and
taking back dispatcher control both depend on "nothing locks the points". So the field
lockout may be held only while something locks the points.

My analysis (to be confirmed). The rule would be: a dual-control power switch follows
the latest demand, from the office or from the crew's lever, when nothing locks the
points; a demand that arrives while something locks them is refused. No state, no grant
or remove event.

| Situation | What locks the points | Outcome |
|---|---|---|
| A signal is cleared over the switch; the crew moves the lever | route locking | crew refused |
| The crew's train is on the OS circuit; the dispatcher codes | detector locking | dispatcher refused |
| Non-OS switch, the crew's train in the covering circuit; the dispatcher codes | covering circuit, for office demands | dispatcher refused |
| The crew took the points; the dispatcher has not acted | nothing | office lamps dark (out of correspondence with his lever), so he is told |
| The crew's train stands on undetected track or clear of the circuits, about to move over the switch; the dispatcher codes | **nothing** | **the points move and a signal may clear** |

- The rule holds wherever the train working the switch is detected at the switch.
- The one hole is a working train the logic cannot see. That is the case the prototype's
  selector, a lock lever, or a block authority covers: each is a statement that someone
  is there which lasts while no circuit shows it.
- So the layering may be: the stateless rule is the base behaviour of a dual-control
  power switch; a lock lever or a block authority is an overlay that adds a lasting
  hold, where the owner wants the logic and not only the rule to cover the hole.
- This base behaviour is what CATS does in an `ABS` block (CATS).

*Owner, 2026-12-04: confirmed.* This layering (the stateless rule as the base, a lasting
hold as an optional overlay) is what the owner had in mind.

*Owner, 2026-12-04: the hole is closed by how the track is drawn.* On SPCoast, at Gilroy,
Corporal and Sargent, the industry-to-main route has a detection block before the
insulated joint and signal on the industry leg.

My reading of why that closes it (to be confirmed):
- The working train waiting on the industry leg is detected, so the logic and the
  dispatcher can see it.
- Its move over the switch is governed by a signal. It does not move until that signal
  clears, and a cleared signal is route locking. The detection block before the signal is
  that signal's approach circuit, so taking the signal away runs time.
- So the hole is left only where a train moves over the switch with no signal: on verbal
  authority past Stop, or from a leg that has neither signal nor detection.
- This turns the hole into something that can be read from the track plan: a
  dual-control power switch with a leg that has no signal and no detection before it.
  The derivation could report it, and the owner could then choose the overlay there.

Mine, not yet confirmed:
- A dispatcher-controlled switch in wholly undetected track should be refused, or allowed
  only as a stated choice.

### 9.2 Seth's railroad: which switch legs the track plan leaves open

The owner asked for this count. Method (`cats_legs.py`): from each switch point, walk
outward along each of its three legs, through other switches, until every way in reaches
a signal that faces the switch or the track ends. A leg is **open** if that walk crosses
a block (CATS) with no detector. A dead end on detected track is not counted: a train
there is in the switch's own covering circuit.

| Kind (from the file) | Switch points | With an open leg |
|---|---|---|
| `dual`: motor, fascia input, no `SPUR` | 18 | 3 |
| `locked`: motor, fascia input, `SPUR` | 7 | 7 |
| no motor | 9 | 5 |

- **Every `locked` switch point leads to undetected track**, and 15 of the 18 `dual` ones
  are closed on all three legs by signals and detection. The `SPUR` flag marks exactly
  the switches where the track plan leaves the hole open.
- The 3 open `dual` switch points: `TO.M012` and `TO.West Milpitas Yard` (both reach the
  undetected Milpitas Yard) and `TO.NCRY.Back` (reaches `NCRy` and Niles Industries).
- The undetected blocks (CATS) involved are eight: Nummi Industrial, Sand-Spur,
  Pleasanton-Lead, JPB, Milpitas Yard, NCRy, Niles Industries, Pabrico.
- Of the 9 switch points with no motor, 3 lie wholly inside undetected yards, 2 are the
  hand-thrown yard throat switches with point contacts, and 4 are the staging ladder,
  which is fully signalled.

Reading (mine): on this railroad the overlay is needed at 10 of 25 crew-operated motor
switch points. For the other 15 the stateless base rule is enough, because Seth drew
them as SPCoast is drawn. CATS nevertheless requires Track Authority at all 25, because
it decides by discipline (CATS) of the block and not by what the track plan closes.

Limits: the walk treats any facing signal as closing a way in, and does not check that
the signal can show a route over this switch. Block (CATS) detection is taken from the
presence of an occupancy input.

## 10. Not yet done

- Trace `PROTECTIONLOCK` and `ROUTELOCK` propagation, and compare with Codeline's traffic
  locking between control points.
- Check the right-hand column of section 3 against `src/codeline/engine`.
- Read route creation (`layout/ctc`) and time locking in detail.
- Find where Stop and Proceed becomes lamps, and what Seth's six templates show for it.
