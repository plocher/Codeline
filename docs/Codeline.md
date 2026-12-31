[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · **▸ Codeline** · [Smart Appliances](SmartAppliances.md)  
↳ [Walkthrough](Walkthrough.md)
---

# Codeline: Prototypical Railroad Logic and Architecture

**Codeline** is the operational signaling and control runtime designed in [**Studio**](Studio.md) and backed by [**Smart Appliances**](SmartAppliances.md). Grounded in **AREMA Communications & Signals** practice and historical railroad rulebooks (see [**Background**](Background.md)), Codeline separates *how the railroad operates* from *how the benchwork is wired*.

---

## 1. A Subdivision Governed by Rules, Not Just Wires

On the prototype, traffic density determines where railroads invest in signaling and control. Codeline lets you combine methods of operation, which give authority, and forms of block signaling, which give none, across a single subdivision, each enforcing its own rulebook semantics:

- **Centralized Traffic Control — CTC (Standard Code Rule 261 / GCOR Chapter 10)**: Remote dispatcher control of power switches and absolute home signals from an office CTC machine across high-density junctions and single-track bottlenecks (such as CP Corporal to CP Logan).
- **Current of Traffic (Rule 251 / GCOR 9.14)**: A form of automatic block signaling, and no authority. Directional double track where trains move with the established current of traffic on each track and opposing intermediate signals are omitted (such as Luchessa to Corporal, with a crossover at Christopher, under CTC).
- **Automatic Block & Absolute Permissive Block (ABS / APB)**: Single-track block signaling between control points. APB tumbles opposing signals to `STOP` head-block to head-block while allowing following trains to advance behind one another on permissive intermediate signals.
- **Yard Limits (Rule 93), Restricted Speed (Rule 105), and DTC / TWC**: Unsignaled or lower-density territory—yard mains, industrial leads, and branch lines governed by block authorities or track warrants.

### Engineering Principles

- **AREMA Vital Logic**: Interlocking, route, detector, approach, and time locking follow AREMA reference designs so unsafe dispatcher demands are rejected in the field rather than trusted at the office console.
- **Fail-Safe Restrictiveness & Positive Control**: Uncertainty always resolves toward the more restrictive state (`STOP`, occupied, out-of-correspondence). Code-line commands use **positive control** with explicit complementary terms—`829NWS (829RWS)` demands Switch `829` Normal, `(829NWS) 829RWS` demands Reverse, `(829NWS) (829RWS)` leaves the current alignment unchanged, and asserting both (`829NWS 829RWS`) is rejected as invalid. (See [**Background: Code-Line & Vital Relay Guide**](Background.md#4-uss-code-line-and-arema-vital-relay-guide).)
- **Executive-Owned Vital Fail-Safe Substitution**: Smart Appliances report honest physical state rather than encoding railroad-role fail-safe logic. Inside Codeline, unproven appliances initialize restrictively at startup, and whenever an appliance disconnects (MQTT LWT), enters maintenance (`/event OFFLINE`), or emits a vital fault (`/event FAULT`), Codeline substitutes the role-appropriate fail-safe state in vital logic:
  - Track-circuit `SENSOR` → `ACTIVE` (Occupied)
  - `TURNOUT` → `(NORMAL) (REVERSE)` (Out of correspondence; no route can clear over it; operational switch commands are withheld while unhealthy)
  - `SIGNALMAST` → **`STOP` for indication uses** (office `GK`, next signal's `DISTANT`), and **not proven at `STOP` for locking uses** (`RGKR`, starting `TER`, releasing route locks — because an unhealthy mast may still be displaying a proceed aspect in the field)
  - Electric switch lock `CONTROL` → **not proven locked** (`WLK` / `lock/RELEASED` asserted; protecting signals held at `STOP`). *(On restart, the field withholds its release output so the physical lock stays locked; fail-safe substitution applies whenever the lock's closed contact cannot be proven.)*
- **Re-Admission Without Unrequested Motion**: When an appliance recovers and passes health proof (`exportAttributes()`), vital logic adopts a turnout's current physical position without sending an unrequested throw, and no signal re-clears on its own when an appliance returns.
- **Modeler-Friendly Standalone Fallback**: On the prototype, a dead code line leaves field signals at `STOP` until crews obtain verbal authority. As an explicit modeler's option for solo running without a dispatcher, Codeline's field units can fall back to local trackside operation while the office is lost or offline: electric locks and dual-control switches are unlocked, and the signals work as automatic block signals (ABS), with no authority. At this point it seems correct that they show what the blocks say, that nothing checks an opposing movement, and that two trains can meet between signals: the crews coordinate without the office, by timetable and train order or by voice (owner, 2026-12-26). It is a hack: the absolute home signals act much as permissive ones, which they are not, because their masts get no number plate. [`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking) states the mode.

---

## 2. Three Layers, Two Clean Interfaces

Codeline separates the railroad into three layers connected by two crisp interfaces:

1. **The Dispatcher Office** — US&S CTC machine, software panel, local fascia plates, or automated test runner built on [`Appliance:CONTROL`](appliances/README.Appliances.md#appliancecontrol) and [`Appliance:LAMP`](appliances/README.Appliances.md#appliancelamp) operator surfaces. A physical CTC machine uses **both** interfaces: the **Code Line Interface** toward Vital Field Logic, and the **Smart Appliance Interface** (bound locally in-process—e.g., C++—when its switch/lamp I²C boards sit inside the machine, or over MQTT when decoupled) for its physical levers and lamps.
   - Connected via the **Code Line Interface** *(US&S/AAR positive-control demands and office indications)* to
2. **The Vital Field Logic** — Hardware-agnostic AREMA locking, route evaluation, and block solver.
   - Sitting above the **Smart Appliance Interface** *(typed async logical commands, physical state, and events — bound locally in-process or over MQTT)* over
3. **Smart Appliances** — simulated or physical endpoints; a physical one is stand-alone, a proxy on a remote I/O system, or local (see [**Smart Appliances**](SmartAppliances.md#4-realizing--wiring-smart-appliances) 4).

![Codeline Architecture — Hardware-Agnostic Logic Over the Smart Appliance Interface](images/02-architecture-layers.svg)

Above the **Smart Appliance Interface**, Codeline is 100% hardware-agnostic: the Dispatcher Office and Vital Field Logic never touch a pin number, an I²C address, a C/MRI bit offset, or an LED color. Both interfaces follow the same **Logical Contract + Pluggable Language/Transport Binding** pattern (starting with the [**C++ In-Process Binding**](bindings/Cpp.md) and [**MQTT Binding**](bindings/MQTT.md), while keeping the contract open to runtimes such as MicroPython).

Below the **Smart Appliance Interface**, every endpoint exposes the same typed async contract whether it runs purely in software (simulated), is a stand-alone appliance, runs on local board I/O (local), or is bridged onto a remote I/O system (proxy):

![Smart Appliances Layer — Below the Smart Appliance Interface](images/02b-smart-appliances-layer.svg)

---

## 3. The Code Line Interface vs. The Smart Appliance Interface

Keeping the two interfaces distinct preserves prototype fidelity at the office without leaking relay jargon into generic hardware—while reusing the exact same transport/encoding separation on both seams:

- **Code Line Interface (Office ↔ Vital Field Logic)**: Carries non-vital, complete, atomic station control packets (`CHART 85973c19 829NWS (829RWS) (827WLS) 828WGS (828EGS) (828HS) 830WGS (830EGS) (830HS) (1MCS)`) from free-moving CTC levers down to the field station, and verified complete station indication frames (`CHART 85973c19 829NWK (829RWK) (827WLK) (827WLQK) 828WGK (828EGK) (828TEK) 830WGK (830EGK) (830TEK) (1MCK) (827T1K) (829T1K)`) back up to light panel jewels. The office console never knows how many masts stand at a control point, how many heads a mast carries, or how route equations are wired.
- **Smart Appliance Interface (Vital Field Logic / Office Panels ↔ Hardware)**: Translates solved vital outputs and panel lamp packets into typed, hardware-neutral commands (`setAlignment(NORMAL)`, `setIndication(APPROACH)`, `setLamps(...)` — encoded on MQTT as `NORMAL (REVERSE)`, `APPROACH`, `LAMP1 (LAMP2)`) and consumes closed-loop physical state confirmations before advancing any vital sequence.

---

## 4. Vital Field Logic and Declarative Signal Resolution

When a control packet arrives across the Code Line Interface, the station's vital logic enforces a strict interlocking sequence before any signal clears:

1. **Detector, Route, and Approach/Time Locking**: Verify over-switch (`OS`) and route track circuits are vacant (`(ACTIVE)`), opposing signals are proven at `STOP` (`RGKR` up), and no approach- or time-locking timer (`TER`) is running on the lever. Unsafe demands are rejected with no field motion. At field startup, routes initialize conservatively as if their signals had just dropped (applying time locking wherever an approach circuit is occupied or unknown), and **any lined route with a train over one of its switches holds its locks—with sectional release behind the train—until its circuits are proven clear**.
2. **Switch Alignment & Closed-Loop Correspondence**: Command unaligned turnouts (`TURNOUT`), and with each leader its followers (never commanding an unhealthy turnout). While points are in transit (`(NORMAL) (REVERSE)`), panel switch lamps go dark and vital locking prevents any signal over those points from clearing until every switch in the route reports locked correspondence (`NORMAL (REVERSE)` or `(NORMAL) REVERSE`). Switch travel/correspondence supervision defaults to **`2 000 ms`** at layout scope (overridable per switch).
3. **Declarative Route & Signal Evaluation**: Rather than hand-coding boolean aspect equations per mast, the vital solver derives each mast's indication directly from its route topology:
   - Along each route originating at a mast, check every condition in series—switch positions and correspondence, `OS` and block occupancy, lever authority, and the next signal's indication—and take the **least permissive** result.
   - Across all routes from that mast, take the **most permissive** result. Because any unaligned or unproven route evaluates to `STOP`, at most one physically lined route can ever clear.
   - **Presentable-ceiling rule**: A candidate route whose aspect ceiling its mast cannot present under its rulebook is **not a route** and is excluded during route derivation (so vital logic never locks switches for an aspect that can never display).
   - Track-circuit contact debouncing and inter-car gap bridging live strictly below the seam in [`Cluster:HOLDOFF`](clusters/README.Clusters.md#clusterholdoff); vital logic adds no separate drop-away delay.
4. **Block `HOME` / `DISTANT` Circuits**: Each signal publishes `HOME` (block in rear vacant and directional stick/traffic clear) and `DISTANT` (governed mast at `APPROACH` or better per the [**`SignalIndication` Permissiveness Ranking**](clusters/README.Clusters.md#signalindication-permissiveness-ranking)) to the signal in rear so intermediate ABS/APB signals track trains automatically.
5. **Indication Return, Approach Locking & Time Locking**: Vital logic trusts only physical `/state` confirmation—never its own `/cmd`—and reports `GK` only when a healthy mast of a route requiring that lever is confirmed displaying a proceed aspect (office indications lag confirmation by one scan):
   - **Single snapshot per scan**: Vital logic snapshots every bound appliance's confirmed state and health once at the entry of `tick()`, preventing mid-scan callbacks or arriving packets from tearing an evaluation cycle.
   - **Proof of `STOP` before release or timing**: Whenever a cleared signal drops for **any reason** (dispatcher cancel `HS`, route sensor occupancy/fault, or loss of route condition), stored lever demands for that route drop and route locks stay held—regardless of switch positions—until the mast is healthy and physically confirms `STOP` (`RGKR` picks). Because a moving mast emits nothing while transitioning, a mast counts as proven at `STOP` **only on a `STOP` state report received after the `STOP` command**—never from a prior or cached `STOP` report sent earlier. Even a vacant-approach release waits for this post-command `STOP` confirmation.
   - **Approach vs. unconditional time locking**: Once `STOP` is confirmed, if the route has a bound approach circuit (or inter-plant approach fact) that is proven vacant, locks release immediately; if the approach is occupied, unhealthy, or **not bound to the plant** (such as an approach block outside the control point), vital logic runs the Time Element Relay (`TER`) countdown before releasing the lock relays of the switches (`LR`). `TER` duration defaults to **`15 000 ms`** at layout scope and is overridable per signal/route (reflecting approach length, track speed, and grade).
   - **`TEK` and indefinite lock-hold on unproven `STOP`**: `TEK` illuminates on the route's governing lever while `TER` is counting down—and while awaiting proof of `STOP` once the mast is no longer displaying proceed (since `TIME` and `LEFT`/`RIGHT` are mutually exclusive)—and a lever whose route is releasing or timing cannot clear any route. `Cluster:MAST` has no controller-loss watchdog; if a mast disconnects or never confirms `STOP`, vital logic holds all locks indefinitely (`TEK` remains lit) rather than silently timing out—the dispatcher calls the maintainer (`MC`) to restore and re-admit the mast.
   - **Scoped electric-lock release** *(a release that stands is not built yet: in the code it is for one opening of the lock, [plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44))*: Releasing an electric switch lock (`WLS`) checks only switches and routes using that lock (refusing release if any lock bit is set on those switches, any route over them is not idle, or any mast on them is not proven at `STOP`), permitting simultaneous parallel moves elsewhere in the control point. A release stands until the dispatcher restores the lock lever and codes it; a crew that closes the lock again does not end it ([**Code Line Interface §5.1**](codeline/README.CodeLine.md#51-the-control-transaction--stored-demand-lifecycle), rule 4).

### Kinds of Switches: Who Asks, and Who Drives

**The field unit drives every switch that has a motor.** The office is only one source of the demand. Two facts of a switch say the rest ([`Cluster:SWITCH`](DataModelObjects.md#clusterswitch)):

| Fact | Question | Values |
| :--- | :--- | :--- |
| `switch.authorization` | Who may ask for the points to move? | `DISPATCHER` (the dispatcher, over the code line) · `DUAL` (the dispatcher, who can give the switch to a crew and take it back) · `LOCKED` (a crew, once the lock is released; the dispatcher never moves the points) · `CREW` (the dispatcher has no part) |
| `switch.operation` | How do the points move? | `POWER` · `SPRING` (returns to normal by itself) · `AUTOMATIC` (returns on a trigger) · `VARIABLE` (never returns) · `MANUAL` (thrown by hand, no motor) |

*Not built yet: the code and the station file still say `controlled`, `dual`, `locked` and `uncontrolled` ([plocher/Codeline#39](https://github.com/plocher/Codeline/issues/39)).*

**A drawing says more, and the model keeps four.** The symbol of a switch on a drawing shows the nuances of the prototype in the drawing's own words: controlled, dual, locked, uncontrolled; power, spring, manual. The four authorizations are those nuances reduced to the differences that matter in practice. `DUAL` and `LOCKED` both pass authority between the dispatcher and a crew. They differ in one thing: the dispatcher never changes the position of a `LOCKED` switch.

`DISPATCHER`, `DUAL` or `LOCKED` points with no motor are not a switch, and are refused: points that are thrown by hand cannot be kept locked at normal (owner, 2026-12-26). On a layout a spring switch, a follower, and a switch that a crew throws with a lever on the fascia all have a motor (owner, 2026-12-26).

| Switch | Who asks | Who drives the motor |
| :--- | :--- | :--- |
| `829` (`DISPATCHER`, `POWER`) | The dispatcher, with a switch control of the code line. | The field unit. |
| `827` (`LOCKED`, `POWER`) | The crew, with the switch control on the fascia at the switch, while `switch.locked` is `false` and the crew's lock lever stands at unlock. | The field unit. |
| `827D` (derail of `827`), `815A` (other end of crossover `815`) | Nobody: it follows the leader of its gang. | The field unit, together with the leader. |
| `1` (`CREW`, `POWER`) | The crew, with its switch control, whenever the switch is enabled. | The field unit. |
| a hand-thrown switch (`CREW`, `MANUAL`) | The crew, by hand. | Nobody. The field unit only reads its point contacts. |

- **The Crew's Lever Asks; It Does Not Drive**: The lever is a switch control ([`Object:SWITCH_CONTROL`](DataModelObjects.md#4-objectswitch_control)), the same object as the dispatcher's lever: two positions (normal, reverse) and two lamps (the switch proven normal, proven reverse). The field unit reads where the lever stands on every scan. For a `LOCKED` or a `DUAL` switch the lever is a demand only while `switch.locked` is `false` and, where the crew has a lock lever, while that lever stands at unlock ([section 7](#7-one-object-seen-from-the-office-the-code-line-and-the-field-unit)). For a `CREW` switch it is always a demand. The lockings hold a crew's switch as they hold the dispatcher's: while the interlocking has the switch disabled, the lever stays where the crew put it and is no demand, and the points follow when the switch is enabled again. A lever that states no position is no demand, and the points stay.
- **A Gang Is One Switch to Everyone but the Field Unit**: The layout file states it. A **follower** states the switch of its interlocking it follows, and that switch is the **leader**. The logic reads that relation and never a name, so the two may have any names. *As built: the relation is `relations.switch`, and `tools/station_file.py` still reads `XXX[A-Z]` as a follower of `XXX` where a switch states none ([plocher/Codeline#13](https://github.com/plocher/Codeline/issues/13)).* `815` leads `815A` (the two ends of a crossover); `827` leads `827D` (a switch and its derail). Each is a turnout of its own, with its own motor and its own point contacts. There is **one** demand, made of the leader by the code line or by the crew's lever, and the field unit drives every motor from it. Every `N` and `R` of the gang feeds the safety logic. The leader is proven at an end only when **every** follower is proven at that end; while any of them is in transit, or they disagree, the gang is indicated at neither end. So one switch indication, one route condition and one pair of lever lamps stand for the whole gang, and what locks one locks all. A switch or derail that follows no other is simply a switch: it needs controls of its own, on the office panel or as a crew's lever.
- **Points That Are Not at the Demand Are a Fault**: Points with a motor do not move by themselves. If they leave the demanded end, or never reach it, something is wrong with the machine, its wiring or its link, and a repeated command will often not mend it. The appliance raises its own fault for the maintainer. The field unit does a little and then stops: it repeats the command `switch.retries` times (**three**, unless the switch is provisioned otherwise), at once when points leave the end (after the travel timeout when they never arrived), then after twice the wait each time, and then gives the points up until the next demand. It says so on the debug channel. Repeating without end would burn out a solenoid or a pulsed machine. A repeat is sent only while nothing locks the points. The rule is the same for every switch with a motor: leader, follower or alone. While points are not at the demand, nothing over them is proven, whatever the count. A restart throws nothing: the field unit reads each switch before it commands anything, points found at an end are taken as the demand, and followers found at another end than their leader stay there, unproven, until the next demand of the gang. That holds whatever else a rule asks, so that no train or car standing on or moving over a switch when the field unit restarts is derailed: a locked switch found away from normal is not commanded to normal at restart either (owner, 2026-12-26).
- **Authority Is Handed Over at Normal** *(not built yet, [plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44))*: A `LOCKED` or a `DUAL` switch passes between the dispatcher and a crew only while it is at normal, in either direction. The ask is a request: it is done when `switch.locked` changes, and a request that is refused changes nothing. A `LOCKED` switch is therefore at normal whenever it is locked. A `DUAL` switch comes back at normal, and the dispatcher may then move it. The lock takes effect only with the points at normal and, where the crew has a lock lever, with that lever at lock. Until the dispatcher codes the lock and it takes effect, the crew keeps the switch (owner, 2026-12-26). A crew that has finished with it for a time, off the main track doing local switching, leaves it ready to be locked, with the points at normal, so that the dispatcher can take it back if necessary. The field unit never moves the points to get it back ([`Object:INTERLOCKING`](DataModelObjects.md#9-objectinterlocking)).

- **Two Kinds of Route**: A **reachable route** starts at any point and follows the track to its end, across insulated joints, signals and the boundaries between regimes. A **signal-protected route** is a subset: it starts at a governing signal mast and ends at the next governing signal or change of regime. The vital logic clears signals over signal-protected routes only, and "route" in route locking and in the station file's `route` records means that kind.
- **What Belongs to an Interlocking**: A field unit holds one or more interlockings, and each interlocking has one or more control points. Everything that a field unit drives or reads belongs to one of its interlockings, whether it lies inside or outside the home signals. This is why every appliance carries a CP name. Westward at Corporal, `827` reverse and `827D` reverse lead past the last signal to switch `1`: no signal protects a route over it, and it is Corporal's all the same. The field unit drives it from its crew's switch control, and detector locking holds it like any other.

*Not built yet:* the crew's part of a `DUAL` switch; the `SPRING` and `AUTOMATIC` cycles (both are driven as `POWER`); reachable routes as such (nothing yet walks the track beyond a signal). A layout file that states `Authorization` and `Operation` on a switch is taken at its word (`tools/station_file.py`); the code and the station file still say `controlled`, `dual`, `locked` and `uncontrolled`, and still count three repeats ([plocher/Codeline#39](https://github.com/plocher/Codeline/issues/39)). The drawings still state one word, `Style`, and the two properties are read from it for a switch that states neither ([FieldUnit-Subdivision issue 162](https://github.com/plocher/FieldUnit-Subdivision/issues/162)).

![Signal Resolution Across the Stack](images/03-signal-resolution-pipeline.svg)

See [**Walkthrough: Tracing a Move at CP Corporal**](Walkthrough.md#1-tracing-a-move-at-cp-corporal) for a complete step-by-step trace of this pipeline—including exact Code Line packets, Smart Appliance MQTT traffic, APB tumble-down, and signal cancellation.

---

## 5. Flexible Deployment Topologies

Because both the Code Line Interface and the Smart Appliance Interface are transport-agnostic contracts with pluggable local in-process (e.g., [**C++**](bindings/Cpp.md)) and networked ([**MQTT**](bindings/MQTT.md)) bindings, you choose **where** Vital Field Logic executes—independently of what Smart Appliances (Simulated, Direct, or Proxy) sit below the seam or whether they are co-located in-process or networked over MQTT:

![Flexible Deployment Topologies — Office, Bungalows, and Hybrid Migration](images/06-deployment-topologies.svg)

- **Centralized (Office Host)**: Run both the Dispatcher Office and Vital Field Logic for all control points on the office computer, communicating with Smart Appliances in-process (for local Simulated or Proxy appliances) or over MQTT. Updating routes or rulebooks never requires reflashing field hardware.
- **Distributed (Bungalows)**: Deploy each control point's Vital Field Logic onto its own field bungalow node (such as an ESP32 or Raspberry Pi under the layout), allowing signals, grade crossings, and local locks to keep running even when the office computer is off. When local `cpNode-IOX` I²C cards are attached to the bungalow, its Direct Smart Appliances bind directly in-process (e.g., via C++, immune to Wi-Fi/broker outages) with optional MQTT mirroring for Studio discovery and calibration.
- **Hybrid (Office + Bungalows)**: Run selected stations on the office host while others run autonomously in field bungalows—all sharing the same Code Line and Smart Appliance interfaces. Below the Smart Appliance Interface, any station can freely bind to Simulated, Direct, or legacy Proxy appliances (see [**Smart Appliances**](SmartAppliances.md)).

## 6. Function Above the Contract, Implementation Below

*This section states the design. What the code does not yet do against it is collected in [plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44).*

*Serves R5 and R6 of the [Data Model](DataModel.md).*

An appliance is reached through a typed interface, the Smart Appliance contract. The
Functional Data Model ends at that contract and assumes that every appliance meets it.

The implementation model is below the contract. For each appliance it says how the
contract is met in one place: processor pins and I2C devices, a C/MRI node, JMRI. This
is the pattern known as ports and adapters. The contract is the port, and each
implementation is an adapter.

A simulated appliance is one more adapter. It is the adapter that needs no hardware,
so the implementation model has nothing to say about it. An appliance with no entry in
the implementation model is therefore simulated. A layout whose implementation model
is empty is a simulated layout: the complete Functional Data Model and nothing else.
That it operates is the proof that the Functional Data Model is sufficient.

## 7. One Object, Seen from the Office, the Code Line and the Field Unit

*This section states the design. What the code does not yet do against it is collected in [plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44).*

*Serves R3, R4 and R5 of the [Data Model](DataModel.md).*

A switch is one object in the data model, and it is in three places:

- **In the field unit** it is the switch itself: the [object of the catalog](DataModelObjects.md), held by the
  safety logic. Below it is its turnout appliance, a Smart Appliance, which moves the
  points and reports them. The switch believes only that report.
- **In the office** there is no switch. There is a lever and there are lamps. These are
  objects of their own, because someone builds, names and wires them.
- **Between the two** there are controls and indications on the code line.

The office never commands a switch. It sends a control, and the field unit decides
whether that control becomes a command.

The field unit is the one place that sees every source of demand: a control from the
code line, and a crew's lever at the field unit or on the fascia. The safety logic
above the switch is therefore the arbiter. It passes to the switch only the demand
that is allowed, and the switch does not know who asks:

| `switch.authorization` | `switch.locked` | The crew's lock lever | The demand that reaches the switch |
| :--- | :--- | :--- | :--- |
| `DISPATCHER` | | | The code line's control. |
| `DUAL` | `true` | | The code line's control. |
| `LOCKED` | `true` | | Nobody's. |
| `DUAL` or `LOCKED` | `false` | At unlock | The crew's switch lever. |
| `DUAL` or `LOCKED` | `false` | At lock, before the crew has asked | Nobody's. The crew's switch lever is ignored. |
| `DUAL` or `LOCKED` | `false` | At lock, while the crew has the switch | The crew's switch lever. |
| `DUAL` or `LOCKED` | `false` | There is none | The crew's switch lever. |
| `CREW` | | | The crew's switch lever. |

**A `LOCKED` or a `DUAL` switch has a crew's lock lever on the fascia, or it has none.** At this
point it seems correct that it is one or the other (owner, 2026-12-26). With the lever, the crew asks
by moving it to unlock, and has the switch once the dispatcher has released it as well, in either
order. Without it, the crew asks by voice, outside the data model, and has the switch as soon as the
dispatcher has released it. How the dispatcher takes it back is in
[section 4](#kinds-of-switches-who-asks-and-who-drives) ("Authority Is Handed Over at Normal").

**The office's lock lever decides what the crew has.** At this point it seems correct that a switch
with a lock lever in the office has a crew's switch lever on the fascia, and can have the crew's lock
lever beside it (owner, 2026-12-26).

The arbiter decides only who may ask. A demand that it passes is then checked by the
vital lockings, which refuse a change that is unsafe, by logic and with no lock, and
whoever asks: a crew's lever is checked as the dispatcher's control is. The logic is
that of the AREMA relay circuits, which section 4 states in full. Where this section
and those circuits differ, the circuits are right.

| Locking | The points are not to change while |
| :--- | :--- |
| Detector locking | The OS section is occupied. |
| Route locking | A route over the switch is lined, until its signal is proven at stop. |
| Approach locking | That signal has gone back to stop and a train is on its approach, or the approach is not known to be clear. A time then runs before the points are free. |
| Time locking | That time runs. Where there is no approach circuit, it runs every time. |

The dispatcher's unlock of a switch is refused by the same logic: while a route over
the switch is lined, or a signal over it is not proven at stop.

A switch lock is a different thing. It is a mechanical lock that keeps a crew from
using the hand lever, and the dispatcher's unlock releases it.

A switch is released to a crew when the dispatcher unlocks it. From then until it is
restored:

- The home signals that govern movements over the switch show stop. The safety logic
  lets no signal clear into the place where the crew works.
- One signal is the exception: the one that leads the crew's own train out, over the
  reverse end of the switch. It can clear once the points are proven reverse and the
  track ahead of it is clear.
- A movement over the switch is governed by hand signals and by the dispatcher's
  permission. The dispatcher gives that crew authority to pass the signal at stop at
  that location.
- The signals stay at stop until the crew restores the switch, secures it, and reports
  clear to the dispatcher.
- A crew puts the lock back only with the switch normal. A locked switch that is
  reversed is therefore always released.

The lock here is the one that the dispatcher releases. The prototype has a second one,
the point lock of the switch machine, which holds the points against the stock rail. A
layout has none, and "lined and locked" in a prototype's instructions is "proven" here.

> **Not built yet.** The exception for the signal that leads out, and the refusal of the
> lock away from normal ([Codeline 67](https://github.com/plocher/Codeline/issues/67)).

The designer states who works a switch, as `switch.authorization`. It is an explicit
choice among four, and the drawing has a switch symbol for each. Each choice fixes
what the dispatcher states and what a crew states:

| Authorization | The dispatcher states | A crew states |
| :--- | :--- | :--- |
| `DISPATCHER` | Normal or reverse. | Nothing. |
| `LOCKED` | Normal or unlocked. | Normal or reverse. *Optional:* an unlock request. |
| `DUAL` | Normal, reverse or unlocked. | Normal or reverse. *Optional:* an unlock request. |
| `CREW` | Nothing. | Normal or reverse. |

The field unit lets a crew's lever work on a locked or a dual-control switch from
the dispatcher's release until the dispatcher's lock takes effect (section 4).

A dual-control switch differs from the others in that the dispatcher states one of
three things. The office gives the third with a second lever beside the switch lever,
and the code line carries a control and an indication for it. Each lever takes one column of
a machine, so a dual-control switch takes two, a dispatcher's or a locked switch one, and a crew's
switch none (owner, 2026-12-26).

The crew asks for the unlock, and the dispatcher answers. Operators who use a radio or
a telephone, or who call across the room, need no lever or lamp for that. An owner who
wants the request in band adds a request lever, which is the crew's lock lever
([`Object:LOCK_CONTROL`](DataModelObjects.md#6-objectlock_control)), and an "authorized" lamp on the fascia.
They are the same for a locked and for a dual-control switch, and the code line then
carries the request as an indication.

An appliance is defined by what it promises, whatever is behind it. An appliance that
promises nothing to a field unit is still an appliance: a hand-thrown switch with no
point feedback and no detection is one, and so are the lights of the layout room. It
meets its contract, which toward a field unit is empty.

Only some capabilities are worked from the office: the points of a powered switch, an
absolute signal, the maintainer call, and selected trackside appliances such as alarms
and OS track circuits. Who uses a capability decides what the data model must hold for
it:

- Every capability that a dispatcher controls or monitors has a lever or a lamp in the
  office, a control or an indication on the code line, and a Smart Appliance reachable
  from a field unit.
- Every capability that a crew controls or monitors through a field unit has a lever
  or a lamp at the field unit or on the fascia, and a Smart Appliance reachable from a
  field unit.
- An appliance that both work, such as a locked or a dual-control switch, has one
  Smart Appliance, and both use it.
- An appliance with no such capability needs none of these.

For a switch, by `switch.authorization`:

| Authorization | In the office | On the code line | At the field unit or on the fascia | `Appliance:TURNOUT` |
| :--- | :--- | :--- | :--- | :--- |
| `DISPATCHER` | A switch lever, and lamps for normal and reverse. | Controls for normal and reverse. Indications for normal and reverse. | Nothing. | One, with a motor. |
| `DUAL` | The same, and a second lever and lamp for unlocked. | The same, and a control and an indication for unlocked. | A crew's lever and lamps. *Optional:* a request lever and an "authorized" lamp. | The same one. Both use it. |
| `LOCKED` | A lock lever and a lamp. | A control and an indication for unlocked. | The lock, and a crew's lever and lamps. *Optional:* a request lever and an "authorized" lamp. | One, with a motor. |
| `CREW`, operation not `MANUAL` | Nothing. | Nothing. | A crew's lever and lamps. | One, with a motor. |
| `CREW`, `MANUAL` | Nothing. | Nothing. | Nothing. | One with no motor, if a field unit reads the points. Otherwise none. |

Where the points of a switch are is a fact of the world. On a built layout the world
is the layout, and the data model holds that fact only where a turnout appliance
reports it. Safety logic uses that report alone.

A simulation has no layout, so it supplies a **simulated world**: points that are
somewhere and trains that are somewhere. Every switch has simulated points there,
whatever clusters it has. The simulated world is on the far side of the appliance
contract, where the physical points are on a built layout:

| | Built layout | Simulation |
| :--- | :--- | :--- |
| Powered switch | The turnout appliance moves a machine and reports the points. | The turnout appliance moves the simulated points and reports them. |
| Hand-thrown switch | A hand moves the points, and nothing reads them. | A simulated hand moves the simulated points, and nothing reads them. |

The simulated world is no part of the switch's clusters. The object that is simulated
and the object in a field unit therefore stay one definition. The simulated world is not
defined here.

Validation uses these rules to report what is missing. The generators use them to
produce the code line's controls and indications and the face of the machine from the
appliances, so that nobody states them a second time.

The object that the design tool simulates and the logic that runs in a field unit
follow one definition of clusters and contract. A scenario that passes in simulation
is therefore a true statement about the firmware.
