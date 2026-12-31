[![Codeline](../images/codeline-logo.svg)](../../README.md)
[Studio](../Studio.md) · **[Codeline](../Codeline.md)** · [Smart Appliances](../SmartAppliances.md)  
↳ [Walkthrough](../Walkthrough.md) · **▸ Code Line Interface** · [Code Line MQTT Binding](../bindings/CodeLineMQTT.md)
---
---
# Code Line Interface Reference

This document is the normative, **transport-agnostic** contract between the **Dispatcher Office** (CTC machine, on-screen panel, model board, test runner) and **Vital Field Logic** (see [**Codeline: Three Layers, Two Clean Interfaces**](../Codeline.md#2-three-layers-two-clean-interfaces)). It defines what a station's code line carries and what each end does with it.

It defines only the **logical contract**: terms, packets, transactions, and their rules. How a packet is carried on one transport, and how its terms are spelled on one encoding, live in companion binding specs:

- [**Code Line MQTT Binding**](../bindings/CodeLineMQTT.md) — one topic scheme, retention, the AAR `TOKEN` / `(TOKEN)` text encoding, and packet identity on the wire.

---

## 1. The Code Line Is a Reflection of the Panel

On a US&S machine each panel column was one code-line transaction, and the slots in the column (switch, signal, maintainer call, one extra) fixed what it carried. A digital code line removes the slot limit and keeps the connection:

- **Controls are what the dispatcher controls.** They follow from the plant as the data model states it: each switch the dispatcher throws or releases, each signal, each maintainer call. Every office of the plant presents them: a screen as things to click, always; a lever machine, where one is built, as levers. All have the same chart. Every position of a switch or signal lever is a control term. A two-position lever with one term (a lock lever, a maintainer call) asserts it in one position and drops it in the other: the lock lever's locked position is `RELEASE` dropped.
- **Indications reflect lamps** — on the panel and on the model board. Indications are therefore a superset of what the levers imply: the model board shows track occupancy and other lamps that have no lever.
- **A station's packets are derived** from the project file: the controls from the plant as the model states it, the lamps from the office description. Nobody writes it by hand, and neither end builds its own: the office, the field, and every test tool read the same derived chart.
- **Content is terms, not spellings.** A term is an appliance and a word (switch `829` / `NORMAL`). `829NWS` is how the AAR encoding spells it; a US&S 506 encoding sends the same term as a step. Capacity limits such as the 506's seven term steps belong to an encoding, not to this contract.
- **The office holds no logic.** It never knows how many masts stand at a control point, how routes are wired, or whether a demand is safe. The field decides; the office learns the result only from indications.
- **One office per station.** Exactly one office is the source of a station's controls. Any number of listen-only repeaters (a second model board, a logger, a test tool) may read its indications; none of them sends controls. What stands behind the controls is the office's own business: its executive logic may pass panel levers straight through or add to them (an automated dispatcher, route stacking), but the field sees one source.

---

## 2. Vocabulary

| Term | Meaning |
| :--- | :--- |
| **Office** | Whatever sends controls and shows indications: a CTC machine, an on-screen panel, a model board, a scripted test. Non-vital. |
| **Field** | The Vital Field Logic serving one or more stations. It alone decides whether a control is acted on. |
| **Station** | The unit of addressing and atomicity on a code line. What a station is depends on the encoding (§7.1): on the AAR encoding it is an interlocking (`Corporal`); on a US&S 506 encoding it is one house. |
| **Term** | One named control or indication of a station: `(class, appliance, word)`, such as `(switch, 829, NORMAL)`. |
| **Class** | The kind of appliance a term belongs to: `switch`, `lock`, `signal`, `maintainer_call`, `track_circuit`, `lamp`. It fixes the words the term may use. |
| **Word** | What a term means for its appliance (`NORMAL`, `LEFT`, `OCCUPIED`, …). |
| **Control** | A term sent office → field. It states the dispatcher's intent; the field decides whether to act. |
| **Indication** | A term sent field → office. It reports the plant's proven state and is the office's only source of truth. |
| **Packet identity** | A short digest of the content of a station's two packets (§8). Both ends carry it so a mismatch is detected, never guessed around. |
| **Packet** | One station's complete control content, or its complete indication content: every term, in a fixed order. Each transmission is one packet. A station has two: its control packet and its indication packet. Older text and the code call a station's pair of packets its chart. |
| **Asserted / unasserted** | Each term in a packet is either asserted or unasserted. |
| **Positive-control group** | The terms of one lever or one appliance that are mutually exclusive (§5.2). |
| **Encoding** | How a packet is spelled (AAR tokens, US&S 506 steps). Belongs to a binding. |
| **Transport** | How a spelled packet is moved (MQTT, serial, in-process). Belongs to a binding. |

---

## 3. What a Code Line Carries

### The flow

A code line passes a packet of controls from the office to the field, and a packet of
indications from the field to the office. Nothing else crosses it.

```
office:  levers + CODE  =>  control packet
field:   control packet =>  the interlocking's vital logic  =>  commands of the objects

field:   the objects' terms  =>  the interlocking  =>  indication packet
office:  indication packet   =>  lamps
```

- **Toward the field.** The dispatcher sets levers and presses CODE. The office sends
  the control packet of the station. The interlocking reads each control as a request,
  judges it against the terms of its objects, and calls the command of the object
  where the request is allowed (§5).
- **Toward the office.** The objects hold their terms. The interlocking reads them and
  sends the indication packet. The office lights its lamps from the packet and from
  nothing else.

An object does not talk to the code line. A switch has terms and commands; the
interlocking stands between them and the packet.

**The words.** A **packet** is the complete content of one station in one direction:
every term, in a fixed order. The control packet of Corporal and the control chart of
Corporal are the same thing. A **term** is one named item of a packet, asserted or
unasserted.

### One station, whole: CP Corporal

Corporal has switch 829, switch 827 with its switch lock, signals 828 and 830, a
maintainer call and two track circuits. West is to the left there, so its signal
terms carry `W` and `E`.

A packet is one line. Its terms are in a fixed order, an asserted term is written
bare, and an unasserted term is in parentheses.

```
Control packet: 829NWS (829RWS) (827WLS) (828WGS) (828EGS) 828HS (830WGS) (830EGS) 830HS (1MCS)

Switch 829          normal
Switch 827          locked
Signal 828          stop
Signal 830          stop
Maintainer call 1   not active
```

```
Indication packet: 829NWK (829RWK) (827WLK) (827WLQK) (828WGK) (828EGK) (828TEK) (830WGK) (830EGK) (830TEK) (1MCK) (827T1K) (829T1K)

Switch 829          proven normal
Switch 827          locked, and no crew requests it
Signal 828          at stop, no time running
Signal 830          at stop, no time running
Maintainer call 1   not lit
Track circuit 827T1 vacant
Track circuit 829T1 vacant
```

On the wire a packet is preceded by its identity (§8):
`CHART 85973c19 829NWS (829RWS) ...`.

### What each object puts on the code line

The objects, their commands and their terms are defined in the
[catalog](../DataModelObjects.md). This table says only which of them a packet
carries.

| Object | Control terms, and the commands they become | Indication terms, and what they are read from |
| :--- | :--- | :--- |
| Switch | `NWS`: `normal()`. `RWS`: `reverse()`. | `NWK`: the switch's `NWC`. `RWK`: its `RWC`. |
| Switch lock, of a switch | `WLS`: `unlock()`; unasserted, `lock()`. | `WLK`: the switch's `WLK`. `WLQK`: the crew's request. |
| Signal | `LGS`: `left()`. `RGS`: `right()`. `HS`: `stop()`. `FLS`: `fleet()`; unasserted, `stick()`. *Fleeting is not built.* | `LGK`, `RGK`: `signal.direction`. `TEK`: `signal.timing`. `FLK`: the signal's `FL`. |
| Maintainer call | `MCS` | `MCK` |
| Block | None. | `TK`: the block is occupied ([`Object:BLOCK`](../DataModelObjects.md#34-objectblock)). The program has one object for the track circuit and the block, and its term is `track_circuit.occupied` ([plocher/Codeline#75](https://github.com/plocher/Codeline/issues/75)). |
| Lamp that repeats a field lamp | None. | The lamp is lit. |

The appliance in a term's name is the bare name of the object inside its interlocking
(`829`, `827T1`, `1MC`). For a signal it is the number of the signal lever (`830`),
never a mast: routes, masts and aspects are the field's business.

**A code line's names are not always the object's.** The office asks with `LGS`, and
the signal holds that request as its term `LHS`. The switch proves its points as
`NWC`, and the office hears `NWK`. The two tables above are the whole translation.

**Groups.** The terms of one lever that exclude each other form a positive-control
group (§5.2): `NWS` and `RWS`; `LGS`, `RGS` and `HS`; `NWK` and `RWK`; `LGK`, `RGK`
and `TEK`.

The tables below state the meaning of each term by class and word, as the earlier
form of this section did. The words are the ones ratified in FieldUnit-Subdivision ADR
0016 (`TIME`, `REQUEST`, `CALL` added by the owner), plus `LIT` for a repeated field
lamp, which that ADR does not cover.

### Control terms

| Term | Asserted means | Unasserted means |
| :--- | :--- | :--- |
| `switch` / `NORMAL` | Demand the switch normal. | No demand for normal. |
| `switch` / `REVERSE` | Demand the switch reverse. | No demand for reverse. |
| `signal` / `LEFT` | Demand the signal cleared for movements toward the panel's left (the lever turned left). | No demand left. |
| `signal` / `RIGHT` | Demand the signal cleared toward the right. | No demand right. |
| `signal` / `STOP` | Demand the signal at stop (lever centered): cancel a cleared route, starting time locking if a train approaches. | No stop demand. |
| `signal` / `FLEET` | Fleet the signal: a train that takes it does not end the demand, and the signal clears again behind the train (§5.1 rule 2). *Not built.* | The demand ends under the train. |
| `lock` / `RELEASE` | Release the electric lock so a crew may operate the switch by hand. A release stands until the dispatcher takes it back (§5.1 rule 4). *Not built yet: the code releases a lock for one opening ([plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44)).* | Keep or return the lock locked. |
| `maintainer_call` / `CALL` | Light the field's maintainer call. | Extinguish it. |

### Indication terms

| Term | Asserted means | Unasserted means |
| :--- | :--- | :--- |
| `switch` / `NORMAL` | Switch proven normal: its points are reported there, and that is where they were asked to be. | Not proven normal. |
| `switch` / `REVERSE` | Switch proven reverse. | Not proven reverse. Both unasserted: in transit or out of correspondence. |
| `signal` / `LEFT`, `RIGHT` | A healthy mast of any route **requiring** this lever and direction is confirmed displaying a proceed indication (its stop-proving relay is down)—whether this lever governs the route's mast directly or is co-required by a multi-section route. | No proceed confirmed for any route requiring this lever and direction. |
| `signal` / `FLEET` | The signal is fleeted at the field: it will clear again behind the train. The field gives it only while fleeting is in effect there, so it drops when a `STOP`, a demand for the other direction or a field restart knocks fleeting down, whatever the office's control states. *Not built.* | The signal is not fleeted. |
| `signal` / `TIME` | A route **governed by** this lever is running its time-locking countdown (`TER`), or is awaiting proof of `STOP` once neither `LEFT` nor `RIGHT` is asserted (§5.2 forbids `TIME` with `LEFT`/`RIGHT`). Proof of `STOP` is a `STOP` report from the mast that **follows the `STOP` command** (never a prior or cached report). | No route governed by this lever is timing (or releasing with `GK` dropped). |
| `lock` / `RELEASED` | The switch lock is **not proven locked**: the release is granted, the lock's housing is open, or its appliance is unproven or unhealthy. It is a fail-safe indication, so that protecting signals stay at `STOP` and the office sees why. This is the electric lock that keeps a crew from the hand lever, not the point lock that holds the points in place. | Proven locked: the lock's contact is closed and the release is withheld. *(At field restart, the field withholds release so the physical lock stays locked. While a release stands, `RELEASED` stays asserted, also when the crew has closed the lock again: §5.1 rule 4.)* |
| `lock` / `REQUEST` | A crew requests release at the field: its lock plate stands at unlock requested, and its switch lever stands at normal or the crew's lock is already open ([`Object:INTERLOCKING`](../DataModelObjects.md#9-objectinterlocking)). Non-vital. | No request: the lock plate stands at locked. |
| `maintainer_call` / `CALL` | The maintainer call is lit at the field. | Not lit. |
| `track_circuit` / `OCCUPIED` | The circuit is occupied — or unproven: the field reports occupied whenever it cannot prove vacancy. | Proven vacant. |
| `lamp` / `LIT` | The repeated field lamp is lit. | Dark. |

**Co-required levers on multi-section routes:** When a route is governed by one signal lever (`830` for mast `830WAB`) and also requires another signal lever (`828` LEFT) across an adjacent interlocking section with no intermediate mast, a confirmed proceed indication on `830WAB` asserts `LEFT` (`GK`) on **every** lever required by that route (`830WGK` and `828WGK`), and drops both as soon as `830WAB` ceases to display proceed. The `TIME` (`TEK`) of that route's release is indicated only on the route's governing lever (`830TEK`), never on a lever that the route only co-requires. The co-required lever still bears on the route: when it drops to `STOP`, the route's mast (`830WAB`) drops as well, and while its own `TIME` runs (`828TEK`, for a route that it governs), no route that requires it clears.

---

## 4. Station Content Is Complete and Ordered

- A packet lists **every** term of its station, for its direction, once, in a fixed order (§7.4).
- Every packet that is sent carries **every** one of those terms, asserted or unasserted, in that order. There are no sparse or partial packets: "unchanged" is said explicitly by leaving every word of a group unasserted, never by leaving a term out.
- A packet with a missing, extra, repeated, unknown, or out-of-order term is **malformed**.

---

## 5. Transactions and Positive Control

### 5.1 The Control Transaction & Stored Demand Lifecycle

A **control transaction** is one control packet for one station, sent when the dispatcher presses CODE (or when a test sends one). The field reads it as a whole or not at all (§5.3), and then judges each control in it on its own. One CODE press that covers several stations sends one independent transaction to each. *Not built yet: the code rejects the whole packet where one control is unsafe ([plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44)).*

An accepted transaction updates the field's non-vital control demands (held in volatile application logic / stick circuits, always subordinate to vital locking):

- For a **positive-control group**, an asserted word becomes the new demand; a group with every word unasserted leaves the previous demand **unchanged**.
- A **single term** (`lock` / `RELEASE`, `maintainer_call` / `CALL`) is a level: each packet states it, asserted or unasserted.

Following prototype US&S / GRS / microprocessor CTC practice, stored demands obey three lifecycle rules:

1. **Refused or unfulfilled signal demands are dropped (no field-side route stacking).** A signal demand is held only long enough for switches commanded in the *same* atomic CODE packet to finish throwing and locking in correspondence—for example, sending `829NWS` + `830WGS` in one packet holds `830WGS` while `829` travels to Normal and clears `830WAB` once `829` locks, whereas sending `830WGS` alone while `829` is still moving from an earlier packet (or lined to no valid route) is dropped immediately. If vital locking refuses the demand (occupied block, conflicting route, time locking running), the signal demand is dropped—it does **not** clear automatically later when the hazard clears. The dispatcher must press CODE again. *(Optional route stacking/storage belongs in the office, which monitors indications and transmits a fresh CODE packet once the route is clear. The one demand a field unit may keep is the other direction of a cleared signal, while that signal is released: §5.3.)*
2. **Stick-drop on train passage (no automatic re-clear without Fleeting).** Once a signal clears and a train accepts it (dropping the approach or OS track relay), the signal drops to `STOP` and breaks its stored signal demand. A signal never re-clears automatically for a following train unless the dispatcher has fleeted that signal: with `signal` / `FLEET` asserted, the train does not break the stored demand, the mast still drops under the train, and it clears again when its route checks again. Fleeting is off unless a packet asserts it, and it is stated for one signal. It lives in the field, and the field indicates it (`signal` / `FLEET`). A `STOP` breaks the demand and knocks fleeting down, as do a demand for the other direction and a field restart; the office's toggle then stands out of correspondence with its lamp. *Fleeting is not built.*
3. **Volatile fail-safe reset on field restart.** All non-vital control demands live strictly in volatile memory. After power loss or a field reboot, every stored demand clears to fail-safe: signals at `STOP`, switches left in their last locked physical position ([Codeline](../Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4), electric locks locked, calls off. At this point it seems correct that the field announces itself ([`Object:CODE_LINE`](../DataModelObjects.md#14-objectcode_line); not built yet, [plocher/Codeline#41](https://github.com/plocher/Codeline/issues/41)) and then sends its full indication packet (owner, 2026-12-26), which shows every signal at `STOP`. Vital logic enforces time locking (`TER`) where an approach is occupied or unknown, and **any lined route with a train over one of its switches holds its locks—with sectional release behind the train—until its circuits are proven clear**. *Not written: how the office or a maintainer asks a station for its current indications. A station sends them at start, when one changes, and after each control packet (§5.3), and a `CENSUS` asks for its status alone ([Roadmap](../Roadmap.md) 6, item 26).*
4. **A lock release stands until the dispatcher takes it back.** A crew that closes the lock again in the field does not end the release: while the office's `RELEASE` (`WLS`) stands, the crew may open the lock again, `RELEASED` (`WLK`) stays asserted, and every signal over the lock's switches stays at `STOP`, whatever the points do meanwhile. The release ends when the dispatcher restores the lever (`(WLS)`) and presses CODE. The lock then takes effect as [Codeline](../Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4 says ("Authority Is Handed Over at Normal"): a lock coded while the crew holds the switch goes in by itself when the crew locks, and is not coded again ([`Object:INTERLOCKING`](../DataModelObjects.md#9-objectinterlocking)). A release that ended when the lock closed would fail in two ordinary cases: a lock mechanism that bounces between open and closed, and a diligent crew that locks the switch after lining it, works the spur, and comes back to finish. When the crew puts its lock plate back to locked, `REQUEST` (`WLQK`) drops and the dispatcher sees the lamp change. The dispatcher may then choose to take the release back. The crew may also report by voice, as on the prototype, which the code line does not see. Release state is volatile and clears at field restart (rule 3). *Not built yet: in the code a release is for one opening of the lock ([plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44)).*

Because unfulfilled demands are not queued across transactions, whether a control is **unsafe** (§5.3) is evaluated directly on that control, as the incoming packet asserts it, against live vital locking (and any switch alignment commanded in that same packet).

### 5.2 Positive-Control Rules

| Group state in one packet | Switch controls | Signal controls | Meaning |
| :--- | :--- | :--- | :--- |
| exactly one asserted | `NORMAL` *or* `REVERSE` | `LEFT` *or* `RIGHT` *or* `STOP` | That demand. |
| none asserted | `(NORMAL) (REVERSE)` | `(LEFT) (RIGHT) (STOP)` | Unchanged: keep the previous demand. |
| two or more asserted | `NORMAL REVERSE` | e.g. `LEFT STOP` | **Invalid.** The whole packet is malformed. |

Indication groups follow the same rule: `NORMAL` with `REVERSE`, or `LEFT` with `RIGHT`, is invalid; `TIME` with `LEFT` or `RIGHT` is invalid (a field never proves a proceed aspect while time locking runs on that lever). For indications, "none asserted" means "not proven" (switch out of correspondence, signal at stop), never "unchanged".

### 5.3 What the Field Does with a Packet

| The control packet is … | The field … |
| :--- | :--- |
| **Out of sync** — its packet identity is not the field's | Ignores it as a whole; counts it; sends its current indication packet (which carries the field's packet identity, so the office sees the mismatch). |
| **Malformed** — §4, or an invalid group (§5.2) | Ignores it as a whole, vital and non-vital controls alike; counts it; sends its current indication packet. |
| **Valid, with a control that is unsafe** — that control would violate locking or conflicts with another vital control in the packet | Does not act on **that control**, nor on a control that depends on it (a signal over a switch that was not allowed to move). Acts on every other control of the packet, vital or not. A control toward stop is always acted on. *Not built yet: the code rejects the whole packet ([plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44)).* Sends no refusal. The office learns the outcome from indications: the lever stays out of correspondence with its lamps. |
| **Valid and safe** | Applies it, then reports progress by indications as the plant moves. |

Vital controls: every `switch`, `signal`, and `lock` term. Non-vital: `maintainer_call` / `CALL`. The class names how the field processes a control; it does not make the code line vital.

A code-line control packet arrives as a simultaneous, unordered snapshot of levers. Each term in it is gated by its own vital logic, as each lever of a machine is: a control that is unsafe is not acted on, and it does not hold back a control that is safe and does not depend on it. The checks that span objects (route, approach and time locking) are made first, and each object's own check after them ([**Object:INTERLOCKING**](../DataModelObjects.md#9-objectinterlocking)). Internal vital logic continues running independently of the code line to drop signals on occupancy, faults, or link loss. Leaving a locked switch commanded to its *already-locked* position (e.g. `829NWS` while cancelling `830HS`) is a no-op and is not unsafe. A control is **unsafe** when:

- It is a switch demand that commands movement on a switch with any active lock (`DETECTOR`, `ROUTE`, `TIME`, or electric lock).
- It is one of two signal demands in the same packet that would clear conflicting routes. Neither is acted on.
- It is a signal demand for the other direction of a signal that is cleared. It is not acted on as a proceed: the signal goes to `STOP` at once, the demand is kept as the signal's request only while the signal is released (masts proven at stop, and the time where it must run), and it is then judged as any other. A train that takes the signal ends it. A signal never goes from one direction to the other in one step. *Not built yet: the code does not do this ([plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44)).*
- It is a signal demand over an electric lock whose release (`(WLS)`) the same packet drops (re-locking and clearing must be two separate transactions: restore the lock, then clear once proven locked). The drop of the release is acted on.
- It is a `LEFT` / `RIGHT` signal demand that targets a route with any occupied/unhealthy circuit along the route that would line (not only the OS), or targets a lever whose route is releasing or time-locking. *(A `LEFT` / `RIGHT` demand for which no route is lined is accepted and immediately dropped per §5.1 rule 1.)*
- It is an electric lock `RELEASE` (`WLS`), demanded while any lock bit is set on that lock's switches, any route over those switches is not idle, or any mast on such a route is not proven at `STOP`. *(Checks are scoped to routes over that lock's switches, allowing simultaneous parallel moves elsewhere in the control point. A `RELEASE` that already stands is not a new release and is not checked.)*

The field sends an indication packet after every control packet it receives (accepted or not), whenever any indication changes, and when it starts. **The latest indication packet of a station is always there to read.** A binding keeps it for a reader that comes late, so an office that starts, or a maintainer who looks, has the station's indications as they are now and asks for nothing (for MQTT: [retained indications](../bindings/CodeLineMQTT.md#5-mqtt-transport-guarantees)). It never acts on a control packet sent before its own start—ignoring both vital and non-vital controls (including `maintainer_call` / `CALL`): controls are intent at the moment of CODE, not state. Each binding states how it makes that checkable (for MQTT: [**Replay Protection**](../bindings/CodeLineMQTT.md#5-mqtt-transport-guarantees)).

### 5.4 What the Office Does with a Packet

| The indication packet is … | The office … |
| :--- | :--- |
| **Out of sync** or **malformed** | Discards it as a whole, keeps nothing from it, and shows the station as not current (every lamp of it blinks; [`Object:OFFICE`](../DataModelObjects.md#13-objectoffice)) until a valid packet arrives. |
| **Valid** | Sets every lamp of the station from it. |
| **Absent** because the transport reports the field unavailable | Shows the station as not current. |

The office never infers what is indicated from a lever, and never "corrects" a lamp it believes is wrong. A lever only makes the lamp of what is indicated blink, while the lever stands elsewhere ([`Object:OFFICE`](../DataModelObjects.md#13-objectoffice)). Out-of-correspondence between a lever and its lamp is how the dispatcher learns that the field did not act.

**Where the levers stand when an office starts.** An office sends nothing until it has a valid indication packet from the station. On the first one, it puts each lever at the position whose answering indication is asserted, or at the lever's home position if none is. After that only a person moves a lever. No lever position means "unchanged" to the dispatcher; the office builds every packet from where the levers stand.

**What an office may derive for display.** The code line carries no `STOP` indication and no per-mast term. An office derives the signal lever's red STOP lamp from the lever's indications: lit while neither `LEFT` nor `RIGHT` is asserted, flashing while `TIME` is asserted or while the lever does not stand at stop. A model board may draw a mast as stop or not stop from the indications of that mast's signal lever. Both are display only; neither is sent, and neither is logic. *Not built yet: the on-screen office flashes the stop lamp only while `TIME` is indicated, and no lamp blinks for a lever that stands elsewhere ([plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44)).*

---

## 6. Link Loss

*The model now has a status for each end of a code line (`ONLINE`, `OFFLINE`, `DOWN`), announced on one channel beside the packets: [`Object:CODE_LINE`](../DataModelObjects.md#14-objectcode_line). What follows is the as-built form, in which only the field has a presence and only for failure ([plocher/Codeline#41](https://github.com/plocher/Codeline/issues/41)).*

- **Field loses the office**: in physical field deployments, both field and office must recover when the link returns; while disconnected, stored demands stay as last accepted and the field keeps processing local inputs under its vital logic. No control is ever replayed. *(Optional modeler fallback on prolonged or initial office loss: automatic block signals and no authority; see [**Codeline: Engineering Principles**](../Codeline.md#engineering-principles). A purely simulated host process with no physical field hardware may exit on broker loss.)*
- **Office loses the field**: the binding reports the station unavailable; the office shows it as not current until the field recovers and sends a valid indication packet.

---

## 7. Deriving the Packets from the Project File

A station's two packets are computed from the project file by one deriver, [`tools/codeline_chart.py`](../../tools/codeline_chart.py). It reads the office description (`officeUnits`), the interlockings' appliances, and the code line definitions (`layout.codelines`); it writes nothing back.

### 7.1 Stations

Each interlocking names its code line (`interlockings.<ix>.relations.codeline`), and the code line's encoding says what a station is (`layout.codelines.<line>.derived.station`):

| Encoding | Station | Name |
| :--- | :--- | :--- |
| AAR tokens | The interlocking | `Corporal` |
| US&S 506 | One house of the interlocking | `Luchessa:Gilroy` |

### 7.2 Controls: from the Plant, and from Selectors

The controls are the dispatcher's terms, worked out from the plant as the data model states it and not from drawn levers. One library works them out (`tools/railroad/office.py`), and the derivation writes them into each interlocking's `derived.terms`, so a consumer in any language reads them and none works them out again: *Not built yet: the layout file and its schema still call it `derived.functions` ([plocher/Codeline#44](https://github.com/plocher/Codeline/issues/44)).*

- A **switch the dispatcher throws** (controlled or dual) contributes `NORMAL` and `REVERSE`. A gang follower and a dependent derail contribute nothing: they are worked through their leader.
- A **switch the dispatcher releases** (locked) contributes `RELEASE`.
- A **signal**, which is the `CONTROLLED` masts that state it, contributes `STOP`, and `LEFT` or `RIGHT` for each way a mast of it faces — per signal, not per mast.
- A **maintainer call** contributes `CALL`.
- Where a **desk lever** serves the thing (`derived.serves`), the term goes to the station of that lever (on a 506 line, the house its panel column resolves to) and records its column. With no lever drawn, it goes to the thing's own station, and the station derives all the same: what the field needs does not wait for a lever machine. A panel then has nothing that asserts the term, and every packet it sends states it dropped, which leaves the field's demand unchanged (§5.1). Watsonville's signal `840` is so today. A lever that serves nothing the dispatcher controls is a **problem**.
- Each **selector** contributes `switch` / `NORMAL` and `REVERSE` for every switch named in any of its choices, to the station of that switch.

### 7.3 Indications: from the Plant, and from Model-Board Lamps

- What the dispatcher controls is also indicated, from the same set: switch `NORMAL`/`REVERSE`, signal `LEFT`/`RIGHT`/`TIME`, lock `RELEASED`/`REQUEST`, maintainer `CALL`.
- A **model-board lamp** contributes, for each token it consumes, the term of the one thing that reports that token: a block, a switch's OS section (which is a block), or a field lamp. The term goes to the **reporter's** station, wherever on the board the lamp sits. A lamp lit by an expression over several tokens contributes each token's term.
- A token that no appliance reports, or that several report, is a **problem**: the deriver lists it and exits non-zero. It never invents a term.

### 7.4 Ordering Rule

Terms are ordered by, in turn:

1. **Class**: `switch`, `lock`, `signal`, `maintainer_call`, `track_circuit`, `lamp`.
2. **Appliance name**, in natural order (`9` before `11`).
3. **Plain name**, by Unicode code point, when two names have the same natural order (`01` before `1`).
4. **Word**, in the class's order: `NORMAL, REVERSE`; `RELEASE, RELEASED, REQUEST`; `LEFT, RIGHT, STOP, TIME`.

Where a lever stands on a panel is no part of the order. A column is how one kind of office presents a term; an office with no columns (a screen) has the same packets. A term still records the smallest column of the levers that reflect it, for an office that draws columns.

Lever terms therefore come first and model-board lamps last, and all switches precede all signals, as on the [**Walkthrough**](../Walkthrough.md) packets. The ordering rule and the positive-control groups of §5.2 are each stated once, in `tools/codeline_chart.py`. Encoders and decoders never sort: they read the chart's order. A runtime in another language reads the chart the deriver emits; it does not restate the rule.

### 7.5 Output

For each station the deriver emits its name, interlocking, house, code line, encoding, packet identity, and the ordered `controls` and `indications`. Each term entry carries `class`, `appliance`, `word`, the lever's `column` when it has one, the `sources` (project-file paths of the levers and lamps it reflects), and its AAR spelling `aar` as a convenience for the AAR binding. A signal's `LEFT` / `RIGHT` entries also carry `timetable`, the direction letter of the masts facing that side (needed to spell them, [**MQTT Binding §4**](../bindings/CodeLineMQTT.md#4-spelling-terms-as-aar-tokens)).

---

## 8. Packet Identity

*To be removed (owner, 2026-12-11). Each end is built to know what a complete and correct packet of its station looks like, and rejects any other as malformed, so a packet needs no identity and no leading word ([`Object:CODE_LINE`](../DataModelObjects.md#14-objectcode_line)). What follows, and every mention of "out of sync" in this document, is the as-built form until [plocher/Codeline#41](https://github.com/plocher/Codeline/issues/41).*

The **identity** of a station's packets is a digest of their content, not a hand-kept version number. It is the first **8 lowercase hexadecimal digits** of **SHA-256** over these bytes:

- UTF-8 text, one record per line, **every line ending in LF** (`0x0A`, including the last), fields separated by **TAB** (`0x09`), no other whitespace.
- Line 1: `CHART1` TAB *station*.
- Then one line per control term, in packet order: `C` TAB *class* TAB *appliance* TAB *word* TAB *token*.
- Then one line per indication term, in packet order: `I` TAB *class* TAB *appliance* TAB *word* TAB *token*.
- *token* is the term's spelling on the station's encoding (the AAR token on an AAR line); it is the empty string on an encoding that spells no tokens (US&S 506).

For example, the bytes for station `Test` with one switch `1` begins `CHART1\tTest\nC\tswitch\t1\tNORMAL\t1NWS\n…`.

- **Spelling is part of identity.** Two stations' packets with the same terms but different tokens (a mast renamed from `830NAB` to `830WAB` changes `830NGS` to `830WGS`) have different identities, so the receiver reports **out of sync**, the true cause, rather than **malformed**.
- Every packet carries the identity it was built from. A receiver whose packet identity differs treats the packet as **out of sync** (§5.3, §5.4). Office and field therefore detect a project file that changed on one side only, rather than misreading positions.
- `CHART1` versions this byte form. A change to it is a new tag.
- 32 bits detect accidental mismatch; they are not a security measure.

---

## 9. Out of Scope

- **Vital logic.** Locking, route selection, aspects, time-locking duration: the field's business. The code line carries demands and proven results only.
- **Masts, heads, and aspects.** No per-mast term exists. A mast's state for a richer model board is later work.
- **Addressing and capacity of a particular encoding**: 506 station addresses, step assignments, step limits.
- **Panel layout and lever wiring**: which pin is which lamp. The deriver reads the project file's result, not the drawing.
- **Telemetry, health, firmware info, and publishing the packets' definition on the wire.** It comes from the project file on both ends; only its identity travels.
- **Security.** Authentication and authorization of offices.
- **Local control panels and fascia plates.** They act on appliances through the Smart Appliance Interface, not on the code line.
