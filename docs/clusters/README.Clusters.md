[![Codeline](../images/codeline-logo.svg)](../../README.md)

[Studio](../Studio.md) · [Codeline](../Codeline.md) · **[Smart Appliances](../SmartAppliances.md)**  
↳ [Appliances](../appliances/README.Appliances.md) · **▸ Clusters** · [C++ Binding](../bindings/Cpp.md) · [MQTT Binding](../bindings/MQTT.md) · [Building](../BuildingAppliances.md) · *uPython Binding*

---

# Smart Appliance Capability Cluster Reference

This document is the normative, **transport-agnostic** library of reusable **Capability Clusters** for [**Smart Appliances**](../SmartAppliances.md) and [**Codeline**](../Codeline.md). It pairs with the [**Smart Appliance Catalog**](../appliances/README.Appliances.md), which defines how concrete railroad appliances compose these clusters.

This reference defines only the **Typed Async Logical API** (types, commands, observable physical state, discrete events, attributes, and lifecycle invariants). Mechanical projections onto concrete in-process languages (starting with C++, open to runtimes such as MicroPython) and network transports live in companion binding specs:

- [**C++ In-Process Binding, Reference Core & Test Harness**](../bindings/Cpp.md) — embedded no-exceptions, zero-heap-churn C++ interfaces, tick-driven `ElapsedMillis` timers, Reference Appliance Core + Driver Port, optional mirror glue, and deterministic functional testing.
- [**MQTT Transport & Text Wire Encoding Binding**](../bindings/MQTT.md) — two-plane/four-topic layout, `TOKEN`/`(TOKEN)` positive-control serialization, sole retained state, dynamic broadcast discovery, and broker LWT mapping.

---

## Interaction Model & Canonical Type System

### Pure Asynchronous Interaction Model

Every cluster follows the same non-blocking, asynchronous interaction model so local in-process callers and networked callers share 100% identical semantics:

- **COMMANDS** *(Controller → Appliance, one-way `void` intent)*: Typed operations expressing intent. Commands never return synchronous RPC status codes; physical completion and management updates always arrive asynchronously through **STATE** and **EVENTS**. Invalid operational values are unrepresentable in strongly typed bindings and rejected at wire codec boundaries; `VITAL` writes sent while `ONLINE` are silently ignored.
- **STATE** *(Appliance → Controller, observable physical truth)*: The appliance's current physical condition, exposed both as a non-blocking cached getter (`state()`, initialized unproven/restrictive until first confirmation) for deterministic evaluation ticks and as a push notification (`onStateChanged`) for observers and transport adapters. State and attributes are the same thing: every functional state variable of a cluster is an exposed attribute, and a variable that is none, such as a loop index, is no state (owner, 2026-12-26). The **STATE** table of a cluster lists the attributes that the appliance reports as its physical condition.
- **EVENTS** *(Appliance → Controller, discrete transient notifications)*: Edge-triggered lifecycle, fault, operator-button, and management notifications delivered via `onEvent`. Transport-level disconnects surface as a logical `UNAVAILABLE` event/condition from the active binding.
- **ATTRIBUTES** *(Cluster-qualified runtime and configuration properties)*: Addressable through [`Cluster:MAINTENANCE`](#clustermaintenance) using canonical `[<component>.]<cluster>.<attribute>` paths—root-level on simple appliances (`position.speed`) and component-qualified on compound appliances (`head.A.position.current`, `head.A.color.palette.YELLOW`, `head.A.RED.onoff.state`).
- **Cooperative Lifecycle (`tick(now_ms)`)**: Every appliance implementation provides a non-blocking `tick(uint32 now_ms)` entry point to advance rollover-safe elapsed timers (motion ramps, holdoff timers, simulated transit delays, flasher cadences, `CYCLE` sweeps, and `IDENTIFY` timeouts) deterministically—without requiring an RTOS thread per appliance or coupling logic directly to a platform wall clock.

### Canonical Types & Access Classes

| Category | Logical Type | Semantics |
| :--- | :--- | :--- |
| **Primitives** | `bool`, `uint8`, `uint16`, `uint32`, `int32`, `float32` | Fixed-width embedded-safe scalars. |
| **Domain Scalars** | `percent` (`uint16` `0..10000` hundredths, i.e., `0.00%`–`100.00%`), `duration_ms` (`uint32`), `hz` (`float32`), `string` *(bounded)*, `endpoint_ref` *(opaque handle)* | Exact units and bounded representations for embedded targets; `endpoint_ref` resolves to a direct in-process object reference (e.g., C++ pointer/reference or Python object) or an endpoint address in networked bindings. |
| **Composites** | `BitVector` *(fixed-width bitmask + channel `count`, `0..32` channels)*, `ColorValue` *(tagged `ColorName` \| `Rgb16(r,g,b)` \| `Hsb16(h,s,b)`)*, `list<T>`, `map<K, V>` | Bounded value structures designed for zero/low heap churn in embedded runtimes; `BitVector` represents atomic all-or-nothing multi-channel frames (`SW1..N`, `LAMP1..M`, maximum `32` channels). |
| **Mutation Ops** | `SetOp`: `ASSIGN` \| `INCREMENT` \| `DECREMENT` | Typed attribute mutation operator (enabling incremental actuator nudging and group membership add/remove without ad-hoc string parsing). |
| **Domain Enums** | `TurnoutCommand` (`NORMAL`, `REVERSE`, `UNCHANGED`), `TurnoutState` (`NORMAL`, `REVERSE`, `IN_TRANSIT`, `UNKNOWN`), `SignalIndication` (`STOP` .. `CLEAR`), `FaultType`, `FeedbackSupplied`, `MotorControl`, `PulseLength`, `MotionProfile`, `IdlePower`, `InputStyle`, `ButtonMode`, `ApbMode`, `IdentifyMode` (`ON`, `OFF`, `PULSE`) | Closed enumerations preventing invalid operational states by construction. |
| **Persistence** | `volatile`, `NV config`, `NV state` | `volatile`: runtime state reset to boot default on restart. `NV config`: provisioned configuration exported/imported via `CONFIG`. `NV state`: persisted runtime counter. |
| **Access Classes** | `RO`, `RW`, `VITAL` | `RO`: read-only. `RW`: writable anytime (`ONLINE` or `OFFLINE`). `VITAL`: read anytime; write requires `maintenance.offline == true`. |

### Design Rules

- **Clusters vs. Appliances**: Each capability is defined once here as a self-contained **Cluster** with uniform **COMMANDS**, **STATE**, **EVENTS**, and **ATTRIBUTES** tables (empty sections omitted). Concrete appliances in the [Smart Appliance Catalog](../appliances/README.Appliances.md) declare their composed clusters, startup states, and timelines.
- **Positive Control & Atomic Frames**: Complementary pairs (`TurnoutCommand`, `TurnoutState`, `ApbLineState`) enforce explicit positive-control semantics (neither asserted = unchanged/unproven; both asserted = invalid/fault). Multi-channel operator frames (`Cluster:LEVER`) are always applied and reported as complete, atomic `BitVector` frames.
- **Unified Attribute Maintenance**: Clusters define no separate management verbs; all attribute writes, nudges, clears, and bulk provisioning flow through `Cluster:MAINTENANCE`.
- **Honest Physical State & Vital Fail-Safe Ownership**: Appliances report honest physical state, `OFFLINE`, and `FAULT`, while the active transport binding reports `UNAVAILABLE` on link loss. Vital fail-safe substitution belongs to the supervisory controller (or `Cluster:APB` on standalone lines), never to individual generic appliances.
- **Orthogonal Dimensions & No Fake Capabilities**: Disabling illumination (e.g., `lit = false` or `onoff.state = OFF`; in the code still `onoff.on`, [plocher/Codeline#38](https://github.com/plocher/Codeline/issues/38)) preserves saved `DIMMING` and `COLOR` attributes. Operational turnout commands always use `TurnoutCommand`, never `POSITION` percentages. Fixed-resistor GPIO LEDs compose `ON/OFF` without `DIMMING` or `COLOR`; Tortoise stall motors compose `TURNOUT` without `POSITION`.
- **Hardware Hygiene Below the Seam**: Contact debouncing, pin polarity (Active-Low), and wiring multiplexers (`3MUX2A`) live in hardware or driver bindings below the Smart Appliance API.

### `FAULT <TYPE>` Registry

`Cluster:MAINTENANCE` defines the `FaultEvent(type: FaultType, detail?: string)` envelope and universal fault types. Domain clusters declare additional `FaultType` values in their own **EVENTS** tables and in the registry below.

| `FaultType` | Declaring Cluster | Meaning |
| :--- | :--- | :--- |
| `HW_ERROR` | [`Cluster:MAINTENANCE`](#clustermaintenance) | Attached peripheral failure (I²C bus, I/O expander, or driver IC) while the controller remains online. |
| `CONFIG_ERROR` | [`Cluster:MAINTENANCE`](#clustermaintenance) | Corrupt, missing, or invalid `NV config`. |
| `OVERCURRENT` | [`Cluster:POSITION`](#clusterposition) | Actuator current exceeded its configured limit. |
| `STALL` | [`Cluster:POSITION`](#clusterposition) | Actuator jammed mechanically or failed to reach target position. |
| `SHORTED_CONTACTS` | [`Cluster:TURNOUT`](#clusterturnout) | Both Normal and Reverse point contacts closed simultaneously. |
| `FEEDBACK_UNCHANGED` | [`Cluster:TURNOUT`](#clusterturnout) | A command went out and no supplied feedback bit changed at any time within the watchdog time. |
| `FEEDBACK_INCOMPLETE` | [`Cluster:TURNOUT`](#clusterturnout) | A command went out, a supplied feedback bit changed (the points were seen to move), and the commanded end was not reached within the watchdog time. |
| `FEEDBACK_UNCOMMANDED` | [`Cluster:TURNOUT`](#clusterturnout) | A turnout with a motor, no command out: for the watchdog time the point feedback has not shown the last commanded end. |
| `VITAL_ERROR` | [`Cluster:MAINTENANCE`](#clustermaintenance) | Catch-all for uncategorized faults that prevent safe operation. |
| `NON_VITAL_ERROR` | [`Cluster:MAINTENANCE`](#clustermaintenance) | Diagnostic fault that does not compromise safe operation (e.g., enclosure over-temperature, low auxiliary rail). |

---

# Part I: General Capability Clusters

## `Cluster:MAINTENANCE`
*Universal cluster — composed by all Smart Appliances.*

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `identify(mode: IdentifyMode, duration_ms?: duration_ms)` | Anytime | Activates (`ON`), deactivates (`OFF`), or pulses (`PULSE`, `duration_ms`) physical identification (LED/tone). Must never actuate moving trackside hardware. Broadcast `identify(OFF)` silences all beacons layout-wide. |
| `exportAttributes()` | Anytime | Emits `AttributesEvent(data)` carrying all volatile runtime attributes across composed clusters. |
| `exportConfig()` | Anytime | Emits `ConfigEvent(data)` carrying all persisted `NV config` attributes across composed clusters (used for live inventory discovery). |
| `offline()` | Anytime | Sets `maintenance.offline = true`, emits `OfflineEvent`, and unlocks `VITAL` writes, `importConfig`, `cycle`, and `clearFault` while keeping operational commands and physical state reporting live for bench testing. |
| `online()` | Anytime | Triggers an in-place **logical restart** *(see **RESTART BEHAVIOR** below)*. |
| `setAttribute(path: AttrPath, op: SetOp, value: AttrValue)` | `RW`: Anytime<br>`VITAL`: `OFFLINE` | Assigns (`ASSIGN`) or nudges (`INCREMENT` / `DECREMENT`) any writable attribute across composed clusters (`RO` targets and `VITAL` writes while `ONLINE` are ignored). Emits `AttributesEvent` on volatile changes or `ConfigEvent` on `NV config` changes. |
| `clearAttribute(path: AttrPath)` | `RW`: Anytime<br>`VITAL`: `OFFLINE` | Resets writable runtime counters/flags (`maintenance.fault_count` → `0`, `apb.stick` → `false`) or empties collection attributes (`groups.members` → `[]`). |
| `clearFault()` | `OFFLINE` | Re-verifies the physical hardware/contact condition and clears `maintenance.faulted` only if resolved. Emits no event; controllers learn the cleared fault state via `exportAttributes()` (typically during `online()` re-admission). |
| `importConfig(config: ConfigMap)` | `OFFLINE` | Bulk `NV config` provisioning via structured cluster-keyed data. Validated **atomically** on every binding (direct and networked): if any entry is unknown, non-`NV config`, or out of range, the entire import is rejected with no partial writes and no `ConfigEvent`. On success, persists all values and emits `ConfigEvent`. |
| `cycle(count: uint16, dwell_ms: duration_ms)` | `OFFLINE` | Exercises the appliance repeatedly for mechanical break-in or lamp/visual inspection, pausing `dwell_ms` at each step. |

### EVENTS

| Event | Payload | Behavior |
| :--- | :--- | :--- |
| `FaultEvent` | `type: FaultType, detail?: string` | Universal fault notification.<br>On any fault except `NON_VITAL_ERROR`, firmware sets `maintenance.faulted = true`, increments `maintenance.fault_count`, and emits `FaultEvent`.<br>On `NON_VITAL_ERROR`, firmware logs the event and increments `maintenance.fault_count` without setting `maintenance.faulted`.<br>**Non-blocking**: Faults latch `maintenance.faulted = true` so supervisory controllers apply vital fail-safe substitution, but do **not** block operational commands (allowing a maintainer to back points off an obstruction after `STALL` unless a hardware driver inhibits actuation).<br>**Declared universal types**: `HW_ERROR`, `CONFIG_ERROR`, `VITAL_ERROR`, `NON_VITAL_ERROR`. |
| `OfflineEvent` / `OnlineEvent` | *(none)* | Emitted whenever `maintenance.offline` transitions (`false` → `true` emits `OfflineEvent`; logical restart completion emits `OnlineEvent`). |
| `UnavailableEvent` | *(none)* | Transport-level loss notification surfaced by networked bindings when a remote endpoint disconnects unexpectedly. |
| `AttributesEvent` | `data: AttributeMap` | Structured cluster-keyed volatile attributes emitted in response to `exportAttributes()` or after volatile `setAttribute()` changes. |
| `ConfigEvent` | `data: ConfigMap` | Structured cluster-keyed `NV config` emitted once on boot (hot-plug announcement), after `importConfig()` or `NV config` `setAttribute()` changes, or in response to `exportConfig()`. |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `maintenance.offline` | `bool`, volatile, `RO` | `false` (`ONLINE`) | Current operational maintenance gate. Always resets to `false` (`ONLINE`) on reboot. |
| `maintenance.id` | `bool`, volatile, `RO` | `false` | Active state of the physical identification beacon. |
| `maintenance.faulted` | `bool`, volatile, `RO` | `false` | Set immediately on boot or runtime if hardware/contact verification fails. |
| `maintenance.fault_count` | `uint32`, NV state, `RO` *(clearable)* | `0` | Increments only on transitions from confirmed healthy to faulted. Reset only via `clearAttribute("maintenance.fault_count")`. |
| `maintenance.post` | `bool`, NV config, `VITAL` | `true` *(non-moving)*<br>`false` *(`TURNOUT`)* | Briefly exercises attached physical hardware on boot. Defaults `false` for moving actuators that may interfere with objects on the layout (`TURNOUT`). |
| `maintenance.remote_io` | `RemoteIo` (`OK` \| `NOT_RESPONDING`), volatile, `RO` | `OK` | *Present only on an appliance whose driver works through a remote node (a C/MRI node).* `NOT_RESPONDING` while that node does not answer. Announced with `AttributesEvent` when it changes. A controller holds the appliance as not usable while it reads `NOT_RESPONDING`, and takes it back by itself when it reads `OK`. See [when nothing answers below the driver](#clusterturnout). |
| `maintenance.node` | `string`, volatile, `RO` | `""` | *(Post-M3; omitted from M2 schema until shared-socket nodes arrive.)* Runtime identifier of the hosting microcontroller/gateway node when multiple appliances share one networked transport session (empty `""` for in-process or dedicated per-appliance sessions). Reported in `AttributesEvent` so networked bindings can apply node-level LWT without member lists. |

### RESTART BEHAVIOR *(Power-On and Exiting `OFFLINE`)*
Both power-on boot and `online()` execute the same initialization sequence (on `online()`, in-place without tearing down the active transport session):
1. Cancel any active `cycle()` or direct bench overrides, leaving device in a deterministic "end of cycle" state.
2. Reload persisted `NV config` and refresh `groups.members` multicast registrations.
3. Reset volatile attributes to their declared boot defaults (`maintenance.offline = false`, `maintenance.id = false`) and re-verify hardware/contacts (`maintenance.faulted`).
4. Run POST if `maintenance.post == true`.
5. Enter the appliance's declared **Startup State**, emit initial **STATE**, `ConfigEvent`, and *(when exiting `OFFLINE`)* `OnlineEvent` last. *(For an appliance whose startup state requires physical completion before confirming—such as a `SIGNALMAST` moving heads back to `STOP`—`ConfigEvent` and `OnlineEvent` emit immediately and initial **STATE** emits as soon as the heads reach `STOP`.)*

#### Controller Health Proof & Re-Admission
Because `FaultEvent`, `OfflineEvent`, and `OnlineEvent` are transient (unretained on networked bindings), `clearFault()` emits no event, and step 3 re-verifies faults *before* `OnlineEvent` in step 5, **STATE** and discrete events alone cannot prove that an appliance is both `ONLINE` and unfaulted. A supervisory controller therefore treats every appliance's health as **unproven** (applying vital fail-safe substitution) at controller startup, after `UnavailableEvent` recovery (including controller transport reconnect or a shared host node going `UNAVAILABLE`), and after `OnlineEvent`, until it calls `exportAttributes()` and receives an `AttributesEvent` confirming `maintenance.offline == false` and `maintenance.faulted == false`. Once proven healthy, live `OfflineEvent`, `FaultEvent` (other than `NON_VITAL_ERROR`), and `UnavailableEvent` drop health immediately; any missed or delayed `AttributesEvent` errs restrictively.

---

## `Cluster:GROUPS`
*Optional addressing cluster — decentralized multicast membership modeled on Matter's `Groups` cluster (e.g., dimming an entire CTC panel, identifying all appliances at a control point, or controlling room lighting zones).*

### COMMANDS *(Curated Multicast Only — No Attribute Writes)*

To prevent broadcast/group commands from overwriting per-device calibration (`dimming.fade_ms`, `color.palette`, `mast.flash_hz`) or triggering hazardous vital state changes (`offline()`, `cycle()`, `importConfig()`), multicast accepts **only** a curated, domain-namespaced command set with an optional `group` filter (`group = none` targets all appliances; `group = slug` filters to appliances whose `groups.members` contains `slug`):

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `exportConfig(group?: string)` | Anytime | Matching live appliances emit `ConfigEvent(data)` *(networked bindings apply `0–250 ms` jitter)*. |
| `identify(mode: IdentifyMode, duration_ms?: duration_ms, group?: string)` | Anytime | Activates (`ON`), silences (`OFF`), or pulses (`PULSE`, `duration_ms`) physical identification beacons across matching appliances. |
| `light(action: LightGroupAction, group?: string)` | Operational (`ONLINE`) | Domain-namespaced lighting fan-out across matching appliances:<br>• `DIM(brightness: percent)`: Smoothly sets brightness on any `DIMMING`-capable member (CTC panels, lamps, dimmable heads) using each device's own `dimming.fade_ms`.<br>• `ON` / `OFF`: Toggles `Appliance:LAMP` fixtures *(never extinguishes wayside signal masts or CTC indication jewels)*.<br>• `COLOR(value: ColorValue)`: Sets active color on `COLOR`-capable `Appliance:LAMP` fixtures *(never overrides wayside signal aspects or per-device `color.palette`)*.<br><br>**Silent ignore**: Appliances that do not compose the target domain or capability silently ignore the command without raising a `FaultEvent`. The domain namespace (`LIGHT`, etc.) remains extensible for future curated multicast commands. |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `groups.members` | `list<string>`, NV config, `VITAL` | `[]` | Group slugs this appliance belongs to (e.g., `["ctc-panel", "corporal"]`). Updated point-to-point via `setAttribute("groups.members", INCREMENT, slug)` (join & persist), `DECREMENT` (leave & persist), `ASSIGN` (replace list), or `clearAttribute("groups.members")` (leave all). |

### LIFECYCLE & MULTI-GROUP RULES
- **Decentralized Membership**: No central group-registry server exists. A controller defines a group by adding its slug to each member's `groups.members` list; each appliance persists membership in `NV config` and matches incoming multicast commands locally.
- **Dynamic Reconstruction**: Invoking layout-wide `exportConfig()` across live appliances reconstructs every active group and member directly from their `groups.members` attributes.
- **Dissolution**: Removing a slug from the last member leaves zero stale group state.
- **Last-Write-Wins Across Overlapping Groups**: An appliance in multiple groups (`["ctc-panel", "corporal"]`) applies incoming group commands in arrival order with no group-priority hierarchy.

---

## `Cluster:ON/OFF`
*Base indicator and relay cluster — binary active/inactive output orthogonal to `DIMMING` and `COLOR`.*

### TYPES

| Type | Values | Behavior |
| :--- | :--- | :--- |
| `OnOff` | `ON`, `OFF` | The two values of a lamp, a relay or a contact. They are the values of a term under other names: `ON` is `ASSERTED` and `OFF` is `UNASSERTED`, and either name may be read or written. |

### COMMANDS

Commands take no arguments ([Data Model Objects](../DataModelObjects.md) 1).

| Command Signature | Gate | Writes | Behavior |
| :--- | :--- | :--- | :--- |
| `on()` | Operational | `onoff.state` | *(Outputs: a root-level [`Appliance:LAMP`](../appliances/README.Appliances.md#appliancelamp), or a named lamp of a control. Omitted on an input, and on sub-components driven by a parent cluster such as `MAST`.)* Turns the output on. `DIMMING` and `COLOR` are not touched. |
| `off()` | Operational | `onoff.state` | Turns the output off. `DIMMING` and `COLOR` settings are preserved for the next `on()`. |

### STATE

| State Field | Type | Behavior |
| :--- | :--- | :--- |
| `state` | `OnOff` | *(Root-level `ON/OFF` appliances such as [`Appliance:LAMP`](../appliances/README.Appliances.md#appliancelamp); omitted on sub-components.)* Initializes to `OFF` on boot. On the wire it is `ON` or `(ON)` ([MQTT Binding](../bindings/MQTT.md)). |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `onoff.state` | `OnOff`, volatile, `VITAL` *(wayside)* / `RW` *(`LAMP`)* | `OFF` | Current binary state: of an output, what `on()` and `off()` wrote; of an input, what the device reports. |

**A named instance is read by its name.** An object that composes several instances
names each for what it is (`switch_control.normal_lamp`, `switch_control.normal_lever`).
The instance's name alone reads its `onoff.state`, and its commands are
`normal_lamp.on()` and `normal_lamp.off()`.

**Not built yet.** The schema, the lamp appliance and its MQTT codec still have
`setOn(on: bool)` and `onoff.on` of type `bool`
([plocher/Codeline#38](https://github.com/plocher/Codeline/issues/38)).

---

## `Cluster:LAMP`
*A lamp that is dark, lit or blinking. It wraps one `ON/OFF` and adds the blink.*

### TYPES

None. It uses `OnOff` of [`Cluster:ON/OFF`](#clusteronoff).

### COMMANDS

`on()` and `off()` are those of the lamp's `ON/OFF`.

| Command Signature | Gate | Writes | Behavior |
| :--- | :--- | :--- | :--- |
| `blink()` | Operational | `lamp.blink` | The lamp blinks while it is on. |
| `steady()` | Operational | `lamp.blink` | The lamp is steady while it is on. |

### EVENTS

None.

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `lamp.blink` | `OnOff`, volatile, `RW` | `OFF` | Written. The lamp is asked to blink. It says nothing about the rate, and a lamp that is off stays dark. |
| `lamp.flash_hz` | `hz`, NV config, `RW` | `1.0` | The rate of the blink, in flashes a second, as [`mast.flash_hz`](#clustermast) is. The lamp is lit for half of each flash and dark for half. |
| `lamp.FL` | `OnOff`, volatile, `RO` | | Computed. The flasher, as this lamp reads it from the tick clock. |
| `lamp.lit` | `OnOff`, volatile, `RO` | `OFF` | Computed. What the lamp shows at this tick. |

```
period   := 1000 / lamp.flash_hz;              (* milliseconds in one flash *)
lamp.FL  := (now_ms MOD period) < period / 2;  (* asserted for the first half of each flash *)
lamp.lit := onoff.state AND (NOT lamp.blink OR lamp.FL);
```

`lamp.FL` is the flasher of a CTC machine, in series with the lamp. Nobody owns it and
nobody writes it: each lamp computes it from the tick clock, the `now_ms` of `tick()`,
and a tool that watches the lamp reads it as it reads any other term.

**Lamps that get the same `now_ms` and have the same `lamp.flash_hz` blink
together.** Nothing else keeps them in step: no lamp reads another, and nothing is
shared between them. Lamps with different `lamp.flash_hz` are different classes of
lamp, each in step with its own class. Lamps on two processors are in step as well as
the two clocks agree, as [`mast.flash_hz`](#clustermast) says of masts.

**The cost of blinking together is the first and the last half of a flash.** The
phase comes from the clock and not from the command. A lamp that is asked to blink is
lit or dark at once, whichever the clock says, for what is left of that half: any time
from none to half a period. From its first change on, every change is at a determinate
time. `off()` and `steady()` cut the last half short in the same way.

**The request and the rate are separate.** `lamp.blink` is only the request. Because
the flasher comes from the clock, no relay can stick and hold a lamp dark, and a
blinking lamp needs no watchdog.

**Not built yet.** [plocher/Codeline#38](https://github.com/plocher/Codeline/issues/38).

---

## `Cluster:DIMMING`
*Optional cluster — PWM lamps, signal heads, flashers, and panel indicators.*

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `dimming.brightness` | `percent` (`0..10000`), NV config, `RW` | `10000` (`100.00%`) | Gamma-corrected intensity corresponding to the `B` axis in HSB. Transitions smoothly over `dimming.fade_ms` when changed (supports live `Cluster:GROUPS` dimming). |
| `dimming.fade_ms` | `duration_ms`, NV config, `RW` | `0` | Incandescent ramp-up / ramp-down and color-transition time (`ms`). |

---

## `Cluster:COLOR`
*Optional cluster — RGB, RGBA, and addressable pixel indicators and lighting.*

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `color.palette` | `map<ColorName, ColorValue>`, NV config, `RW` | AREMA palette | Maps semantic `ColorName` entries to calibrated device `ColorValue` tuples:<br>• *Signal aspects*: `RED`, `YELLOW`, `GREEN`, `LUNAR`, `AMBER`, `WHITE`<br>• *Safety & auxiliary*: `BLUE` *(blue-flag / safety lockout)*, `PURPLE` / `PLUM`<br>• *Direct coordinates*: 16-bit `Rgb16(r, g, b)` or `Hsb16(h, s, b)` (with `b` aligned to `dimming.brightness`). |
| `color.current` | `ColorValue`, volatile, `VITAL` *(wayside)* / `RW` *(`LAMP`)* | `RED` *(signals)*<br>`NONE` *(general)* | Active displayed color value (transitions over `dimming.fade_ms` if composed). |

---

## `Cluster:POSITION`
*Optional actuator cluster — servo, stepper, and linear actuators (composed onto servo turnouts, semaphore blades, train-order arms, and crossing gates; omitted on discrete two-state actuators such as Tortoise stall motors and twin-coil solenoids).*

**Positions are functional, not electrical.** Every position in this cluster is a `percent`, `0.00%` to `100.00%`, carried as hundredths (the same form as Matter's `Percent100ths`).

- `0.00%` and `100.00%` are the two ends of the actuator's usable travel. Turning a percentage into device units (a servo pulse width, a stepper's step count, an encoder count) is the driver's business.
- No attribute of this cluster, and nothing on a binding, carries a device unit. Where the two ends are is a driver-private setting, or it is learned by the driver. `position.range_deg` is metadata and is never used to compute a position.
- The same holds for `position.speed`: percent of travel per second, mapped by the driver. A driver whose step is coarser than `0.01%` rounds.
- So a cluster user can work a servo, a stepper or a linear actuator the same way, and a maintainer sets up two things that do not depend on each other: where the ends of travel are (once per device, in the driver's units, or learned), and where each railroad state is (a preset, in percent, nudged and saved).
- Defaults for the presets depend on what the ends mean. Where the ends are only the board's safe range (as built today), a turnout's presets default to `25%` and `75%`, so a new servo is not driven to its extremes. Where the ends have been learned for the installed linkage, the natural defaults are the ends themselves: `NORMAL` `0%` and `REVERSE` `100%`, and for a three-position semaphore the two ends and the point half way. A linkage is not linear, so such a default is a first approximation that the maintainer nudges and saves; a saved preset stands and is not computed again. Learning cannot tell which end is which state, and a learned end is set a little short of the stop it found, so that a held actuator does not push against it.
- Not built, and what each will need: a stepper has no absolute position after power-on, so its `position.current` is `none` until the driver has homed (the built slice carries a plain number that starts at `0`). An encoder makes `position.current` a measured value, not the driver's belief, and so proves arrival and shows a jam on any board.

**What is built so far** (the slice a servo turnout uses; `schema/clusters/position.json`):

- The cluster is composed *by driver*: its attributes and faults exist on an appliance only where the driver has a positioning actuator. A turnout worked by bits has none of them.
- `position.presets` is carried as two attributes, `position.normal` and `position.reverse`, the two railroad states a turnout has. Each is written explicitly, in `OFFLINE`, from an observed `position.current`.
- `position.current` reads where the actuator is. Written in `OFFLINE` (assigned, or nudged with `INCREMENT` / `DECREMENT`) it puts the actuator there. That is bench work, not a command: the turnout is then at neither end, with no fault, until it is commanded again.
- `position.speed` and `position.idle_power` are as in the table. `idle_power` is the servo's answer to the question that `turnout.motor_control` asks of a coil. Its default, `DETACH`, is the harmless one (no whine, no heat; the gear train and the spring wire hold the points), so a servo has nothing it must be told and no `turnout.motor_control`.
- `STALL` is raised, once per move, by a driver that can tell that its actuator is driven and does not move (a board that measures the servo's current). Such a servo is never released and never reported as arrived. On a plain board a jam cannot be seen: the driver's own ramp is all it knows, and only real point contacts would tell.
- Not built: `position.motion_profile`, `position.range_deg`, `OVERCURRENT`, named presets beyond the two, and learning the travel limits.

### EVENTS

| Event | Payload | Behavior |
| :--- | :--- | :--- |
| `FaultEvent` | `type: OVERCURRENT, detail?: string` | Actuator current exceeded its configured limit. |
| `FaultEvent` | `type: STALL, detail?: string` | Actuator jammed mechanically or failed to reach target position. |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `position.current` | `optional<percent>` (`0..10000`), volatile, `VITAL` | `none` *(unknown)* | Current position (`0.00%`–`100.00%` of the actuator's usable travel; `none` where the driver does not yet know it), reported via `AttributesEvent`. Supports direct assignment (percentage or preset name) and `INCREMENT`/`DECREMENT` nudging via `MAINTENANCE::setAttribute`. |
| `position.presets` | `map<PresetName, percent>`, NV config, `VITAL` | `{}` | Explicit saved numeric positions per railroad state (`NORMAL`/`REVERSE`, `STOP`/`APPROACH`/`CLEAR`, `UP`/`DOWN`), written explicitly from observed `position.current`. |
| `position.motion_profile` | `MotionProfile` (`LINEAR` \| `EASE`), NV config, `VITAL` | `LINEAR` | Velocity profile during actuator travel. |
| `position.speed` | `float32` *(pct/sec)*, NV config, `VITAL` | `25.0` | Actuator travel speed in percent per second. |
| `position.idle_power` | `IdlePower` (`HOLD` \| `DETACH`), NV config, `VITAL` | `DETACH` | Power state after reaching target (prevents servo stall heating). |
| `position.range_deg` | `optional<float32>`, NV config (metadata), `RO` | `none` | Physical angular sweep in degrees if known. |

---

## `Cluster:HOLDOFF`
*Required cluster on smart optical and IR track sensors — bridges inter-car wheel gaps locally; omitted on current-transformer detectors (e.g., DCCODs) whose holdoff is implemented in hardware RC timing.*

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `holdoff.make_ms` | `duration_ms`, NV config, `VITAL` | `0` | Continuous detection duration (`ms`) before asserting `active = true`. Defaults to `0` for immediate detection; set above `0` (e.g., `50–100`) only when ambient-light sensors need brief shadow filtering. |
| `holdoff.dropout_ms` | `duration_ms`, NV config, `VITAL` | `1500` | Continuous clear duration (`ms`) before releasing to `active = false`, bridging inter-car coupler gaps locally. |

---

## `Cluster:LEVER`
*A lever, a switch or a pushbutton: one pole that stands at one of its positions. It wraps one `ON/OFF` for each position.*

### TYPES

None. It uses `OnOff` of [`Cluster:ON/OFF`](#clusteronoff).

### COMMANDS

None. A lever follows its device.

### EVENTS

| Event | Behavior |
| :--- | :--- |
| `FaultEvent` | Raised when `lever.in_transit` has been asserted for longer than `lever.settle_ms`. It is the `FaultEvent` of [`Cluster:MAINTENANCE`](#clustermaintenance), and it stands until the maintainer clears it. Its type is not named yet. |

### ATTRIBUTES

Each position is an instance of [`Cluster:ON/OFF`](#clusteronoff) that is read and
not written. The object that composes the lever names the positions for what they
mean (`normal_lever` and `reverse_lever` of a switch control), and their number is
then a fact of that object. A lever that belongs to no such object
([`Appliance:LEVER`](../appliances/README.Appliances.md#appliancelever)) has
`lever.positions` of them, numbered from 1.

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `lever.positions` | `uint8` (`1..32`), NV config, `VITAL` | `2` | How many positions the lever has. Provisioned only where the composing object does not fix it. |
| `lever.position_<k>` | `OnOff`, volatile, `RO` | `OFF` | Input. The contact of position `k` (`1..lever.positions`) is closed. It follows the device. |
| `lever.settle_ms` | `duration_ms`, NV config, `RW` | `500` | How long a lever may be in transit before that is a fault. |
| `lever.in_transit` | `OnOff`, volatile, `RO` | | Computed. The lever states no position. |

```
lever.in_transit := NOT (exactly one position is ON);
```

**The lever stands at a position when that position alone is `ON`. With none `ON`, or
with more than one, it is in transit.** A switch that breaks before it makes shows
none on its way, and one that makes before it breaks shows two. The lever does not
tell them apart and has no attribute for it. No intent can be read from a lever in
transit: what reads a lever acts on a position only while `lever.in_transit` is
`OFF`.

**The lever holds nothing.** Its positions are its contacts as they are now. What has
to outlast the transit is held one level up, as the stick of a control is.

**A lever in transit for too long is at fault.** The lever of a CTC machine snaps over
and is held by a detent, so it passes between its positions in less than
`lever.settle_ms` and raises nothing. One that stays there has stopped between two
positions (none `ON`), or its device or a wire has failed (none, or several).

**A lever of one position is never in transit.** A pushbutton, or a lever with one
contact, has one position that is `ON` or `OFF`, and neither is a fault.

**The contacts belong to the encoder.** How the positions are made (one contact for
each, a binary-coded rotary switch, two momentary buttons that step a position, a
pushbutton for each position where the last one pressed is kept) and which pins carry
them is the lever's encoder
([Building Appliances](../BuildingAppliances.md) 2).

**Not built yet.** [plocher/Codeline#40](https://github.com/plocher/Codeline/issues/40).

### AS BUILT, TO BE REPLACED

*Operator I/O cluster — hardware-neutral multi-position switch/lever inputs (`1..lever.inputs`) paired with feedback indicator outputs (`1..lever.outputs`).*

The cluster above takes the place of this one. This one states an I/O card: numbered contacts and numbered lamps, whose meaning is held by whatever reads them. The card is what an encoder is given ([Building Appliances](../BuildingAppliances.md) 2). What follows is the form that the code and the wire have until [plocher/Codeline#40](https://github.com/plocher/Codeline/issues/40).

#### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `setLamps(lamps: BitVector)` | Operational | Atomic all-or-nothing state vector specifying every feedback output `1..lever.outputs`. If `lamps.count != lever.outputs`, the entire command is rejected with no partial output change. *(One-way output with no lamp-confirmation channel; electric-lock release withdrawal relies on two-step re-lock-then-clear transactions or an optional controller-side withdrawal dwell.)* |

#### STATE

| State Field | Type | Behavior |
| :--- | :--- | :--- |
| `switches` | `BitVector` *(length `lever.inputs`)* | Complete ordered physical switch/lever contact vector `1..lever.inputs`. Emitted on boot and whenever any physical lever/contact position changes. |

#### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `lever.inputs` | `uint8` (`1..32`), NV config, `VITAL` | `1` | Number of physical switch/lever contact channels (`1..32`, bounded by `BitVector` width). |
| `lever.outputs` | `uint8` (`0..32`), NV config, `VITAL` | `0` | Number of physical feedback indicator outputs (`0..32`, bounded by `BitVector` width). |
| `lever.input_style` | `InputStyle` (`MAINTAINED` \| `MOMENTARY_2` \| `MOMENTARY_1` \| `ROTARY`), NV config, `VITAL` | `MAINTAINED` | Physical switch/lever mechanism (maintained toggle/quadrant, dual momentary pushbuttons, single toggle pushbutton, or N-position rotary). |

---

## `Cluster:BUTTON`
*Optional operator input cluster — hardware-neutral momentary pushbutton(s) (`1..button.inputs`) used alongside `Cluster:LEVER`.*

**To be replaced.** This cluster states an I/O card: numbered pushbuttons, whose meaning is held by whatever reads them. The model has the five controls in its place, each with a lever of named positions ([`Cluster:LEVER`](#clusterlever); a pushbutton is a lever of one position) and named lamps ([`Cluster:LAMP`](#clusterlamp)) ([Data Model Objects](../DataModelObjects.md#4-objectswitch_control)), and the card is what an encoder is given ([Building Appliances](../BuildingAppliances.md) 2). What follows is the form that the code and the wire have until [plocher/Codeline#40](https://github.com/plocher/Codeline/issues/40).

### EVENTS

| Event | Payload | Behavior |
| :--- | :--- | :--- |
| `ButtonEvent` | `channel: uint8` (`1..K`), `pressed: bool` | Emitted on button actuation (`ONESHOT_RELEASE`: emits `pressed = true` once on release; `LEVEL`: emits `pressed = true` on press and `pressed = false` on release). |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `button.inputs` | `uint8` (`0..32`), NV config, `VITAL` | `1` | Number of momentary pushbutton channels (`0..32`, bounded by `BitVector` width; `0` disables buttons when `Cluster:BUTTON` is statically composed on `CONTROL`). |
| `button.mode` | `ButtonMode` (`ONESHOT_RELEASE` \| `LEVEL`), NV config, `VITAL` | `ONESHOT_RELEASE` | `ONESHOT_RELEASE`: emits once on release. `LEVEL`: emits on both press and release edges. |

---

# Part II: Railroad Domain Clusters

## `Cluster:TURNOUT`
*Railroad switch machine cluster — closed-loop normal/reverse point command and correspondence feedback.*

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `setAlignment(cmd: TurnoutCommand)` | Operational | Positive-control command to align and lock points (`NORMAL`, `REVERSE`, or `UNCHANGED`). `UNCHANGED` leaves current alignment untouched. Bindings carrying separate Normal/Reverse flags must reject contradictory `(normal=true, reverse=true)` inputs as invalid. |

### STATE

| State Field | Type | Behavior |
| :--- | :--- | :--- |
| `alignment` | `TurnoutState` (`NORMAL` \| `REVERSE` \| `IN_TRANSIT` \| `UNKNOWN`) | Honest physical point correspondence emitted on boot, during commanded motion, and whenever physical point contacts change (including local hand-throw). `NORMAL` and `REVERSE` are what the feedback says, whatever was commanded. `IN_TRANSIT` and `UNKNOWN` are the two ways of having no position: see **The four states** below. |

### EVENTS

| Event | Payload | Behavior |
| :--- | :--- | :--- |
| `FaultEvent` | `type: SHORTED_CONTACTS, detail?: string` | Both Normal and Reverse point contacts closed simultaneously; `state().alignment` reports `UNKNOWN` because the contacts contradict each other. Only with `turnout.feedback_bits` = `2`. |
| `FaultEvent` | `type: FEEDBACK_UNCHANGED, detail?: string` | The transit watchdog: no supplied feedback bit changed at any time in the `turnout.watchdog_ms` after a command. Once per episode. `state().alignment` reports the end a feedback bit still shows, and `UNKNOWN` if none does. |
| `FaultEvent` | `type: FEEDBACK_INCOMPLETE, detail?: string` | The transit watchdog: a supplied feedback bit changed after a command and the commanded end was not reached within `turnout.watchdog_ms`, also if the points came back to where they started. Once per episode. `state().alignment` reports `UNKNOWN` unless a bit still shows an end. |
| `FaultEvent` | `type: FEEDBACK_UNCOMMANDED, detail?: string` | Only where the driver has a motor, and only after a first command: with no command out, the supplied feedback has not shown the last commanded end for `turnout.watchdog_ms`. Once per episode. `state().alignment` reports what the feedback shows. |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `turnout.feedback_bits` | `uint8` (`0`..`2`), NV config, `VITAL` | `0` | How many point feedback bits the appliance takes from its driver, and so how much it fakes. `0`: fakes both ends after `sim_transit_ms`. `1`: takes one end from the driver and fakes the other. `2`: takes both ends and fakes nothing. |
| `turnout.sim_transit_ms` | `duration_ms`, NV config, `VITAL` | `1000` | Time (`ms`) spent in `IN_TRANSIT` before a faked end is reported, with `feedback_bits` `0` or `1`. |
| `turnout.watchdog_ms` | `duration_ms`, NV config, `VITAL` | `30000` | Transit watchdog time (`ms`). Set it to several times the slowest normal throw. |
| `turnout.motor` | `bool`, volatile, `RO` | *(from the driver)* | The driver can move the points. `false` on a monitored hand-thrown switch, which accepts no command. |
| `turnout.feedback_supplied` | `FeedbackSupplied` (`NONE` \| `NORMAL` \| `REVERSE` \| `BOTH`), volatile, `RO` | *(from the driver)* | Which point feedback bits the driver supplies. |
| `turnout.motor_control` | `MotorControl` (`UNSET` \| `CONSTANT` \| `PULSED`), NV config, `VITAL` | `UNSET` | *Present only where the driver must be told how to drive its outputs.* `UNSET`: nothing is driven. `CONSTANT`: the output stays asserted until the next command (a stall motor). `PULSED`: the output is asserted for the pulse length and released (a twin-coil machine, a latching relay). See **Drive mode** below. |
| `turnout.pulse` | `PulseLength` (`SHORT` \| `NORMAL` \| `LONG`), NV config, `VITAL` | `NORMAL` | *Present only where the driver can pulse its outputs.* `SHORT` = 50 ms, `NORMAL` = 150 ms, `LONG` = 300 ms. |
| `turnout.last_commanded` | `TurnoutCommand`, NV state, `RO` | `UNCHANGED` | The end the turnout was last sent to; `UNCHANGED` if never. Kept through power-off so that the turnout restarts where it was left. Corrected at restart to what the feedback proves. State, not configuration: not in `EXPORT CONFIG`, not importable, written only when it changes. |
| `turnout.swap_command` | `bool`, NV config, `VITAL` | `false` | *Present on every turnout with a motor.* The machine's two ends are the other way round: the appliance exchanges `NORMAL` and `REVERSE` in what it tells the driver. See *Swaps* below. |
| `turnout.swap_feedback` | `bool`, NV config, `VITAL` | `false` | *Present only where the feedback bits are contacts someone connected.* The contacts are connected the other way round: the appliance exchanges the two feedback bits it reads from the driver. |

**What `feedback_bits` means.** It is a contract about how much the driver supplies and how much the appliance fakes. It says nothing about how true a bit is: a contact on the throwbar, a contact inside the machine and a servo's own ramp are all acceptable sources, and none of them is the points.

- **`NORMAL` is where the points go when the appliance commands `NORMAL`.** The feedback bits are relative to that. What level, bit value or polarity carries `NORMAL` or `REVERSE` is decided below the driver port and the cluster states no level. Which of the machine's two ends is the railroad's `NORMAL` is a different question, answered by the two swaps.
- **With one bit**, the driver states which end its bit watches (`feedback_supplied` = `NORMAL` or `REVERSE`), and the appliance fakes the other end. If the driver supplies both, the Normal bit is used.
- **A setting that asks for more bits than the driver supplies** raises `FAULT CONFIG_ERROR` at restart, and `state().alignment` is `UNKNOWN` until the setting is corrected.
- **With `0` bits**, the state at power-on is the remembered end (`turnout.last_commanded`), and `UNKNOWN` on a turnout that was never commanded.

**The four states.** A feedback bit that speaks always wins: `NORMAL` or `REVERSE` is what the supplied or faked feedback says. The other two states both mean "no position", and they are kept apart on purpose. "Not answered" is not a kind of answer.

| State | Meaning |
| :--- | :--- |
| `IN_TRANSIT` | The points left an end, or a command is out, and `watchdog_ms` has not run out. They are believed to be moving. |
| `UNKNOWN` | Nothing proves a position and nothing says the points are moving. |

`UNKNOWN` is reported in these cases:

- At start, when no feedback bit is asserted and the remembered end does not stand in for it (two bits; or one bit whose real end was the last command).
- With `0` bits, before the first command ever given.
- When `watchdog_ms` runs out and no feedback bit is asserted.
- When both contacts are closed (`SHORTED_CONTACTS`).
- While nothing answers below the driver (see below). A stale contact proves nothing.
- When `feedback_bits` asks for more than the driver supplies (`CONFIG_ERROR`).

**Swaps.** A motor and a pair of contacts can each be connected either way round, and an installer should not have to care. The two swaps are the appliance's version of two reversing switches on a machine driver board, one on the command and one on the feedback: connect things however they fall, set the swaps on the bench until a `NORMAL` command gives `NORMAL` points and a `NORMAL` report, and everything above works in the railroad's words.

- The swaps exchange roles, not levels. With `swap_command`, the driver is told `REVERSE` when the appliance is commanded `NORMAL`; with `swap_feedback`, the bit the driver calls Normal is read as the Reverse bit. The driver does not know of either, so every driver has them without code of its own.
- The two are independent: a motor connected backwards with contacts in the right places needs only `swap_command`.
- With feedback, a wrong `swap_command` shows at once: the points arrive at the other contact. With `feedback_bits` `0` nothing in the appliance can show it; someone must look at the points.
- Both are written only in `OFFLINE`, and both act at once, so the maintainer sees the result of what was written. Writing `swap_command` sends the turnout again to the end it was last commanded to, which is now the machine's other end: the points move. On a turnout that was never commanded there is nothing to send. Writing `swap_feedback` evaluates `state().alignment` again at once.
- Every turnout with a motor has `swap_command`, a servo too. Which route through a switch is `NORMAL` is a functional choice; where a servo's shaft stops at each end is an adjustment ([`Cluster:POSITION`](#clusterposition)), and the two are not the same thing.
- A driver that supplies its feedback from its own belief (a servo's ramp, a simulated machine) names the end it was told, so the appliance exchanges that feedback together with the command, and such a turnout has no `swap_feedback`. A servo with contacts bound has it.

**Drive mode.** A coil that must be pulsed burns out when its output is held. So held drive exists only where a person wrote `CONSTANT`:

- `turnout.motor_control` is `UNSET` from the factory. A turnout whose driver needs a mode, and has `UNSET`, drives nothing, drops its commands and raises `FAULT CONFIG_ERROR` at restart.
- A mode the driver cannot do is treated the same way. One output with no feedback bit cannot be `PULSED`: each pulse changes the position, so the driver must know where the points are. No mode is ever substituted for another.
- The mode is changed only in `OFFLINE`. A change means "stop driving the motor", and each driver does that in its own way.
- An output has three states: driven on, driven off, and not driven. Some devices can stop driving an output (a pin made an input, an output disabled, its power removed, a PWM signal turned off) and some cannot; one that cannot ignores the request and stays as it was last written. There is no rule above the driver for that case.
- The reference bit driver makes no choice of its own here: it asks for not driven on every output, and the device below each output carries that out or ignores it. An I/O chip stops driving the pin. A C/MRI node, whose output bit is always 0 or 1, leaves the bit as it was. The code for an output that feeds a solenoid can carry out "not driven" as "off". A pulse that is running is ended first: a pulse ends with its output off by definition.
- What an output does before the driver first writes it is the hardware's and is not known to the appliance; a write to a node that does not answer is lost.
- `state().alignment` still follows the feedback while the mode is wrong.
- A driver for which the question has no meaning has no `turnout.motor_control`: a simulated machine, and a servo, whose own choice is [`position.idle_power`](#clusterposition).

**Transit watchdog.** A machine that moves the points also moves its feedback, and a crew cannot move a motor-driven machine by hand. So with `feedback_bits` `1` or `2`, a command that the supplied feedback does not follow within `watchdog_ms` has only equipment causes: not connected, no power, jammed, burned out. The appliance raises one fault, once, named for what the feedback showed:

- `FEEDBACK_UNCHANGED`: no supplied bit changed at any time since the command went out. The points did not move, or the bit that should have changed is not connected.
- `FEEDBACK_INCOMPLETE`: a supplied bit changed, so the points were seen to move, and the commanded end was not reached. This includes points that left their end and came back to it: the movement does not stop the watchdog, and when the time runs out the command is known not to have worked. With one bit this is rare, because leaving the real contact is arrival at the faked end.

Reaching the commanded end ends the episode at that moment. If the points then leave that end (backlash, a motor that bounces, ballast in a contact), no command is out: that is a new matter, handled as in the next paragraph.

The state then reports the end a feedback bit still shows, and `UNKNOWN` if none does. Arrival or a new command ends the episode; `maintenance.faulted` stays set until a maintainer clears it. With `0` bits there is nothing to watch.

**With no command out.** The same timer runs when the points leave an end with no command out: `IN_TRANSIT` until `watchdog_ms` runs out, then `UNKNOWN`. Whether that is a fault depends on one thing the appliance knows about itself, which is whether it has a motor:

- **No motor** (a monitored hand-thrown switch): a crew moves the points, and that is the only way they move. A switch left between its ends is an operating mistake, which the next crew corrects. Nothing is raised. With one feedback bit, the far end is faked from the contact alone: `IN_TRANSIT` when the contact opens, and the far end `sim_transit_ms` later. One contact cannot tell "between" from "at the far end", so such a switch never reports `UNKNOWN` for being left between.
- **A motor**: only a command moves the points. A crew's pushbuttons on a dual, locked or uncontrolled power switch reach the machine as commands. So if, for `watchdog_ms`, the feedback does not show the last commanded end (between the ends, or at the other end), the cause is linkage, a contact or wiring, and the appliance raises `FEEDBACK_UNCOMMANDED` once. A contact that opens and closes again within that time raises nothing. A turnout that was never commanded has nothing to compare with.

In every case the appliance reports what the feedback shows. The vital logic of the field unit deals with what `IN_TRANSIT` and `UNKNOWN` mean for routes and signals.

**Restart: a turnout starts where it was left.** A switch left at REVERSE comes back at REVERSE. The appliance keeps the end it was last sent to in `turnout.last_commanded`, through power-off. It is saved when the command is given.

- **The remembered end decides the outputs**, with or without feedback. The driver is told that end and nothing is commanded. A driver with one held output writes it for that end, because such an output always calls for one end or the other. No other driver drives anything: the points did not move while the power was off.
- **The feedback is reported as it reads.** If it does not show the remembered end, that is the "motor, no command out" case above, as at any other time: `FEEDBACK_UNCOMMANDED` after `watchdog_ms`, unless the points are back by then.
- **Where the feedback proves nothing**, the remembered end stands in for the faked bits: both with `0` bits, the faked end with `1` bit.
- **A turnout that was never commanded** remembers nothing. Nothing is driven, and with no feedback the state is `UNKNOWN`.
**When nothing answers below the driver.** This rule is the same for every appliance. The layer below has already retried and given up: a single failed bus transaction is not this case. What it is depends on two things the appliance knows: whether anything has ever responded since power-on, and whether the silent thing is hardware of its own processor or a proxy (a remote node that stands in for the hardware, such as a C/MRI node).

| | Never responded since power-on | Responded, then stopped |
| :--- | :--- | :--- |
| **Hardware of this processor** (an I/O chip) | `CONFIG_ERROR`: a wrong address, or nothing connected | `HW_ERROR`: unplugged or unpowered |
| **A proxy** (a remote node) | `CONFIG_ERROR`: a wrong node id, or nothing connected | A condition, not a fault: a node switched off for maintenance. It ends by itself and leaves nothing to clear. `maintenance.remote_io` reads `NOT_RESPONDING` while it lasts. |

The appliance cannot tell a fault from a provisioning mistake inside one cell; the fault's detail names both. In every cell the appliance reports its restrictive state, because it cannot see its hardware:

| Appliance | State while nothing answers |
| :--- | :--- |
| `TURNOUT` | `UNKNOWN` |
| `SENSOR` | active (occupied); when it answers again, as at power-on, from active under `HOLDOFF` |
| `LAMP` | not lit; the commanded value again when it answers |
| `CONTROL` | no lever proven; no button event is made from what happened unseen |
| `SIGNALMAST` | the prior confirmed state is held and nothing is reported. A mast never reports `STOP` on the strength of not seeing: a controller takes proof of `STOP` from a report. |

For a turnout, in every cell:

- The state is `UNKNOWN` while it lasts. A stale contact proves nothing.
- A command is still sent, and remembered. On a local I/O chip it is written to the chip, which does not respond; on a C/MRI node it is written to the host's output image, which goes out in every frame. The points move when the hardware answers. Whether a move is still safe by then is for the field unit, which sees `UNKNOWN` meanwhile.
- The watchdog is cancelled, and none is started for a command given meanwhile: the situation is already known to be abnormal. When the hardware answers, the state is reported again, and the standing rule for a motor with no command out judges what follows.
- Putting the outputs back when the hardware answers is the business of whoever owns the pins: a C/MRI host by sending its image, chip code by writing its image back.
- What a node cannot do with its own pins is not visible here. Only the feedback notices an output that does nothing.

A layer below must report silence only when it has given up, not while it is still trying for the first time. Otherwise a node that starts a moment after its host would raise `CONFIG_ERROR` at every power-on.

**What this does not assume of the board.** What a machine does between power-on and the appliance's first output write is not known to the appliance, and nothing here relies on it. The point feedback exists for that uncertainty: points found away from the remembered end are driven back to it. Keeping the last commanded end in NV and not driving a machine before the first write are good practice for the driver writer and the board designer ([Building Appliances](../BuildingAppliances.md)), not requirements on hardware.

The field unit has the matching rule: at restart it takes the position that the appliance reports, and sends nothing ([Codeline](../Codeline.md#kinds-of-switches-who-asks-and-who-drives) 4). A train on the switch's circuit locks it there, and a control from the office that would move it is refused by the field unit's vital logic, not by the appliance.

**What a fault is.** A fault is a condition that stays until a maintainer or the layout's designer changes a provisioning setting or an electrical or mechanical connection. An operating mistake (a hand-thrown switch left unsecured, a signal passed at stop) is not a fault: it is reported as state, and judged by the logic that knows the rules.

*(Note: how a motor is driven—continuous Tortoise stall holding, a solenoid pulse, a servo ramp—belongs to the hardware driver or [`Cluster:POSITION`](#clusterposition). Points that have not arrived are `IN_TRANSIT` or `UNKNOWN`; vital logic treats both as out of correspondence.)*

---

## `Cluster:SENSOR`
*Binary detection cluster — read-only track circuit, optical detector, or discrete contact state.*

### STATE

| State Field | Type | Behavior |
| :--- | :--- | :--- |
| `active` | `bool` (`true` = Occupied / Triggered, `false` = Vacant / Clear) | Read-only physical detection state emitted on boot and whenever filtered detection changes (after `Cluster:HOLDOFF` if composed). |

---

## `Cluster:MAST`
*Railroad signal mast cluster — rulebook-driven indication translation, multi-head aspect display, and approach lighting.*

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `setIndication(indication: SignalIndication, lit: bool = true)` | Operational | Sets the demanded `SignalIndication` (`STOP`, `RESTRICTING`, `DIVERGING_RESTRICTING`, `APPROACH`, `DIVERGING_APPROACH`, `ADVANCE_APPROACH`, `APPROACH_MEDIUM`, `DIVERGING_CLEAR`, `CLEAR`), translates it to per-head aspects under `mast.rulebook`, and applies approach-lighting state `lit`. |
| `setLit(lit: bool)` | Operational | Controls approach lighting orthogonally without changing the active `SignalIndication`—allowing vital logic to extinguish or illuminate a mast independently of its solved indication. |

### STATE

| State Field | Type | Behavior |
| :--- | :--- | :--- |
| `indication` | `SignalIndication` | Honest physical indication emitted **after every completed command** once all heads (lamps or semaphore blades) have finished moving to the commanded aspect—even if the completed indication equals the prior reported value (so a cancelled mid-motion move still emits a fresh `STOP` report upon settling). While heads are moving, hold the prior confirmed `indication` and do **not** emit a state update until movement completes. Consequently, a supervisory controller counts a mast as proven at `STOP` **only on a `STOP` state report received after the `STOP` command**, never from the last report the mast happened to send earlier. Hardware lamp-out / head-proof sensing is **optional** and defaults to assumed-proven ("never faults") on simple LED heads; drivers that monitor head health raise a `FaultEvent` on an unrecoverable head failure rather than emitting `STOP`. *(No controller-loss watchdog is defined on `Cluster:MAST`; if a mast disconnects, vital logic holds locks indefinitely until the mast recovers and confirms `STOP`.)* |
| `lit` | `bool` | Current approach-lighting illumination state (`true` = illuminated, `false` = dark). |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `mast.rulebook` | `string`, NV config, `VITAL` | `"SP-1990"` | Named rulebook table (e.g., `SPTCO-1960`, `SPTCO-1969`, `SP-1990`, `GCOR-1995`) mapping `(SignalIndication, mast.heads)` → per-head aspects. |
| `mast.heads` | `uint8` (at least `1`), NV config, `VITAL` | `1` | Number of signal heads. They are named from the top: `head.A`, `head.B`, `head.C` and on. **Not built yet:** the schema and the generated tables limit it to 3 ([plocher/Codeline#77](https://github.com/plocher/Codeline/issues/77)). Each head exposes its own composed clusters (`head.A.position.*`, `head.A.color.*`, `head.A.RED.onoff.*`, `head.A.dimming.*`). |
| `mast.flash_hz` | `hz`, NV config, `RW` | `1.0` | Flash cadence (`Hz`, 60 FPM default) for flashing aspects. Flashing masts within an interlocking should phase-lock to a shared plant flasher reference (e.g., wall-clock/NTP or periodic group sync) so adjacent heads stay in unison. |

### `SignalIndication` Permissiveness Ranking
The 9 values below form the normative Smart Appliance `SignalIndication` vocabulary (engines with richer internal indications map them to a value **no more permissive**). Vital route evaluation (least-permissive along a route, most-permissive across routes) and `Cluster:APB` `distant` (`APPROACH` or better) use this explicit permissiveness ranking—**never** enum declaration order:

| Rank | `SignalIndication` Value(s) | `DISTANT` (`APPROACH` or better) |
| :-: | :--- | :-: |
| `0` | `STOP` | No |
| `1` | `RESTRICTING`, `DIVERGING_RESTRICTING` | No |
| `2` | `APPROACH`, `DIVERGING_APPROACH` | Yes |
| `3` | `APPROACH_MEDIUM` | Yes |
| `4` | `ADVANCE_APPROACH` | Yes |
| `5` | `DIVERGING_CLEAR` | Yes |
| `6` | `CLEAR` | Yes |

*(**`DARK` is not a `SignalIndication`.** When a layout project file lists `DARK` in a head's `presents` array, it denotes approach-lighting capability—represented orthogonally as `lit = false` via `setLit(false)` or `setIndication(indication, false)` so an extinguished mast retains its underlying solved indication and vane/blade position.)*

---

## `Cluster:APB`
*Optional wayside logic cluster — single-track Automatic Permissive Block tumble-down and directional stick (`SR`) logic for autonomous `Appliance:SIGNALMAST` endpoints or standalone MSS-style wayside controllers.*

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `onNextSignalChanged(line: ApbLineState)` | Operational | Receives outbound `ApbLineState(home, distant)` from `apb.next_signal`. `home = false` forces `STOP`; `(home = true, distant = false)` allows `APPROACH`; `(home = true, distant = true)` allows `CLEAR`. |

### STATE

| State Field | Type | Behavior |
| :--- | :--- | :--- |
| `line` | `ApbLineState` (`{ home: bool, distant: bool }`) | Outbound line state emitted to the signal in rear. `(home = false, distant = false)` is the **vital fail-safe line state**.<br><br>`home` asserts when `apb.approach_tc` is clear (`active == false`) and (`next_signal.home` is asserted or directional stick `apb.stick` is active).<br>`distant` asserts when governed mast `state().indication` is `APPROACH` or better (rank `≥ 2` in the [`SignalIndication` Permissiveness Ranking](#signalindication-permissiveness-ranking)).<br><br>**Standalone `OFFLINE` / fault behavior**: Because standalone APB runs without a central controller, while `maintenance.offline == true` or `maintenance.faulted == true`, `Cluster:APB` pauses its autonomous solver and holds outbound `line` at `(home = false, distant = false)`, tumbling upstream APB signals in rear to `STOP`. On `online()` logical restart, `apb.*` config reloads, `apb.stick` resets to `false`, and autonomous evaluation resumes from `STOP` and `(home = false, distant = false)`. |

### EVENTS

| Event | Payload | Behavior |
| :--- | :--- | :--- |
| `StickEvent` | `set: bool` | Emitted whenever APB directional stick (`SR`) transitions (`true` = set, `false` = cleared). |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `apb.mode` | `ApbMode` (`ABSOLUTE` \| `PERMISSIVE`), NV config, `VITAL` | `PERMISSIVE` | Selects absolute home/leaving vs. permissive intermediate behavior. |
| `apb.stick` | `bool`, volatile, `VITAL` | `false` | Active state of the directional traffic stick (`SR`); resettable during benchwork via `clearAttribute("apb.stick")`. |
| `apb.governs_tc` | `endpoint_ref`, NV config, `VITAL` | `null` | Reference to the `SENSOR` endpoint immediately in advance of this mast. |
| `apb.approach_tc` | `endpoint_ref`, NV config, `VITAL` | `null` | Reference to the `SENSOR` endpoint in rear (approach block) of this mast. |
| `apb.next_signal` | `endpoint_ref`, NV config, `VITAL` | `null` | Reference to the `APB` peer endpoint of the next signal ahead. |
| `apb.opposing_mast` | `endpoint_ref`, NV config, `VITAL` | `null` | Reference to the opposing `SIGNALMAST` endpoint at the same insulated joint. |

---

## `Cluster:CROSSING`
*Railroad grade-crossing warning cluster — flashers, bell, and gate control with AREMA Part 3 proof.*

### COMMANDS

| Command Signature | Gate | Behavior |
| :--- | :--- | :--- |
| `setActive(active: bool)` | Operational | Manual or interlocking activation / preemption override (`true` = activate warning, `false` = release). |

### STATE

| State Field | Type | Behavior |
| :--- | :--- | :--- |
| `flashing` | `bool` | Physical flasher operation proof. |
| `gates_down` | `bool` | Physical crossing gate-down proof (`(flashing=true, gates_down=false)` while gates are lowering; `(flashing=false, gates_down=false)` when clear and gates up). |

### EVENTS

| Event | Payload | Behavior |
| :--- | :--- | :--- |
| `TestKeyEvent` | *(none)* | Maintainer local crossing test key activated. |

### ATTRIBUTES

| Attribute | Type, Persistence & Access | Default | Behavior |
| :--- | :--- | :--- | :--- |
| `crossing.flash_hz` | `hz`, NV config, `RW` | `0.85` | Alternating flasher cadence (`Hz`; ~50 FPM per AREMA 45–65 FPM standard). |
| `crossing.gate_delay_ms` | `duration_ms`, NV config, `VITAL` | `3000` | Warning flash duration (`ms`) before lowering crossing gates. |
| `crossing.bell_muted` | `bool`, volatile, `RW` | `false` | Silences crossing bell during benchwork or operating sessions without disabling flashers or gates. |
