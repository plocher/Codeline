[![Codeline](../images/codeline-logo.svg)](../../README.md)
[Studio](../Studio.md) · [Codeline](../Codeline.md) · **[Smart Appliances](../SmartAppliances.md)**  
↳ **▸ Appliances** · [Clusters](../clusters/README.Clusters.md) · [C++ Binding](../bindings/Cpp.md) · [MQTT Binding](../bindings/MQTT.md) · [Building](../BuildingAppliances.md) · *uPython Binding*
---
---

# Smart Appliance Catalog

This document specifies the concrete **Smart Railroad Appliances** for [**Smart Appliances**](../SmartAppliances.md) (see also [**Codeline**](../Codeline.md)). Each appliance is a transport-agnostic logical endpoint composed from the normative capability clusters in the [**Smart Appliance Capability Cluster Reference**](../clusters/README.Clusters.md), organized into **Part I: Wayside Plant Appliances** and **Part II: Operator & Auxiliary Appliances**.

Every appliance exposes typed one-way asynchronous **COMMANDS**, observable physical **STATE** (cached `state()` + `onStateChanged`), discrete **EVENTS** (`onEvent`), canonical `[<component>.]<cluster>.<attribute>` **ATTRIBUTES**, and cooperative `tick(now_ms)` timing. Universal maintenance rules—including the `OFFLINE`/`ONLINE` gate and logical restart sequence—are defined once in [`Cluster:MAINTENANCE`](../clusters/README.Clusters.md#clustermaintenance); concrete language and wire projections live in companion binding specs such as the [**C++ Binding**](../bindings/Cpp.md) and [**MQTT Binding**](../bindings/MQTT.md).

---

# Part I: Wayside Plant Appliances (Track & Right-of-Way)

## `Appliance:TURNOUT`
*Power, Dual-Control, or Derail Switch Appliance*

### ROLE
`turnout` — power-operated switch machine, dual-control switch, or derail (`829`, `827`, `827D`).

### COMPOSED CLUSTERS
- [`Cluster:MAINTENANCE`](../clusters/README.Clusters.md#clustermaintenance) *(required; `maintenance.post` defaults to `false`)*
- [`Cluster:TURNOUT`](../clusters/README.Clusters.md#clusterturnout) *(required — `setAlignment(TurnoutCommand)` → `state().alignment: TurnoutState`)*
- [`Cluster:POSITION`](../clusters/README.Clusters.md#clusterposition) *(optional — for servo, stepper, or linear actuators; omitted for Tortoise stall motors and twin-coil solenoids)*
- [`Cluster:GROUPS`](../clusters/README.Clusters.md#clustergroups) *(optional)*

### BEHAVIOR & INVARIANTS
1. **Startup State**: Reads the point feedback its driver supplies (see `turnout.feedback_bits`; with `0` bits the state is the remembered end `turnout.last_commanded`, and `UNKNOWN` on a turnout never commanded) without energizing the motor (`maintenance.post` defaults to `false`; even if enabled, `POST` on `TURNOUT` is strictly a non-moving hardware/contact check and never moves points at boot) and emits `state().alignment` (`NORMAL`, `REVERSE`, or `UNKNOWN` when no feedback bit is asserted).
2. **Closed-Loop Transit Sequence**:
   ```text
   Command                        Observed State     Physical Meaning
   ----------------------------   ----------------   -----------------------------------------
   —                              NORMAL             Points locked Normal
   setAlignment(REVERSE)          NORMAL             Reverse command received; motor energized
   —                              IN_TRANSIT         Normal contact opens; points in transit
   —                              REVERSE            Reverse contact closes; points locked Reverse
   ```
3. **Manual Movement, Faults & Out-of-Correspondence State**: While points are moving, obstructed, or positioned manually (hand-throw or dual-control in `HAND`), `state().alignment` tracks physical point contacts—reporting `IN_TRANSIT` while neither end-of-travel contact is closed and the watchdog time has not run out, and `UNKNOWN` after that. Contradictory contacts emit `FaultEvent(SHORTED_CONTACTS)` and report `UNKNOWN`; the transit watchdog of [`Cluster:TURNOUT`](../clusters/README.Clusters.md#clusterturnout) emits `FaultEvent(FEEDBACK_UNCHANGED)` or `FaultEvent(FEEDBACK_INCOMPLETE)` when the supplied feedback does not follow a command in time, and `FaultEvent(FEEDBACK_UNCOMMANDED)` when a turnout with a motor is not at its last commanded end with no command out, and `OVERCURRENT` or `STALL` is emitted when [`Cluster:POSITION`](../clusters/README.Clusters.md#clusterposition) is composed. Operational `setAlignment` remains accepted while `faulted` or `OFFLINE` so points can be backed off an obstruction during troubleshooting.
4. **Crossovers & Dependent Derails**: Each switch machine or derail in a crossover (`815`, `815A`) or switch-and-derail pair (`827`, `827D`) is an independent `Appliance:TURNOUT` endpoint. For a derail, `NORMAL` is derailing and `REVERSE` is non-derailing.

### MAINTENANCE MODE (`OFFLINE`)
- **`cycle(count, dwell_ms)`**: Alternates physical throws between `NORMAL` and `REVERSE` for `count` cycles, pausing `dwell_ms` at each locked end-stop while reporting live `state().alignment`.
- **Direct Calibration & `VITAL` Writes**: Unlocks `turnout.feedback_bits`, `turnout.sim_transit_ms`, `turnout.watchdog_ms`, `turnout.motor_control` (where the driver must be told how to drive its outputs) `turnout.pulse` (where it can pulse them), `turnout.swap_command` and `turnout.swap_feedback` (where a motor or contacts can be connected the other way round), and (when `Cluster:POSITION` is composed) direct actuator positioning (`setAttribute("position.current", ASSIGN | INCREMENT | DECREMENT, ...)`) and preset saves (`setAttribute("position.presets.NORMAL", ASSIGN, pct)` / `REVERSE`).

---

## `Appliance:SENSOR`
*Track Circuit and Binary Contact Detector Appliance*

### ROLE
`sensor` — track occupancy detector (`832T`, `829T1`, `833T`), optical/IR detector, or discrete binary contact (such as a bungalow door monitor).

### COMPOSED CLUSTERS
- [`Cluster:MAINTENANCE`](../clusters/README.Clusters.md#clustermaintenance) *(required)*
- [`Cluster:SENSOR`](../clusters/README.Clusters.md#clustersensor) *(required — read-only; `state().active: bool`)*
- [`Cluster:HOLDOFF`](../clusters/README.Clusters.md#clusterholdoff) *(required on optical/IR detectors; omitted on current-transformer detectors with hardware RC holdoff)*
- [`Cluster:GROUPS`](../clusters/README.Clusters.md#clustergroups) *(optional)*

### BEHAVIOR & INVARIANTS
1. **Startup State**: Evaluates physical detection under active `holdoff.*` parameters and emits `state().active` (`true` or `false`).
2. **Read-Only Reporting**: Exposes no operational commands; emits `state().active` whenever filtered physical detection changes.

### MAINTENANCE MODE (`OFFLINE`)
- **`cycle(count, dwell_ms)`**: No-op (read-only input appliance).
- **Direct Calibration & `VITAL` Writes**: Unlocks `holdoff.make_ms`, `holdoff.dropout_ms`, and `groups.members` while `state().active` continues reporting live physical detection for shunt sensitivity and optical alignment testing.

---

## `Appliance:SIGNALMAST`
*Controlled, Absolute, and Permissive Signal Mast Appliance*

### ROLE
`signalmast` — 1-, 2-, or 3-head wayside signal mast (`830WAB`, `831WA`, `828WA`).

### COMPOSED CLUSTERS
- [`Cluster:MAINTENANCE`](../clusters/README.Clusters.md#clustermaintenance) *(required)*
- [`Cluster:MAST`](../clusters/README.Clusters.md#clustermast) *(required — `setIndication(SignalIndication, lit)`, `setLit(lit)` → `state(): { indication, lit }`)*
- [`Cluster:GROUPS`](../clusters/README.Clusters.md#clustergroups) *(optional — e.g., station dimming or synchronized flasher group)*
- [`Cluster:APB`](../clusters/README.Clusters.md#clusterapb) *(optional — composed on autonomous `ABSOLUTE` / `PERMISSIVE` masts)*
- **Per-Head Sub-Components (`head.A`, `head.B`, `head.C`)**:
  - *Discrete color-light head*: `head.<X>.<COLOR>` (`RED`, `YELLOW`, `GREEN`, `LUNAR`) each composing [`Cluster:ON/OFF`](../clusters/README.Clusters.md#clusteronoff) (+ optional [`Cluster:DIMMING`](../clusters/README.Clusters.md#clusterdimming))
  - *RGB / searchlight / pixel head*: `head.<X>` composing [`Cluster:COLOR`](../clusters/README.Clusters.md#clustercolor) (+ optional [`Cluster:DIMMING`](../clusters/README.Clusters.md#clusterdimming))
  - *Semaphore head*: `head.<X>` composing [`Cluster:POSITION`](../clusters/README.Clusters.md#clusterposition) (+ optional `head.<X>.lamp` composing [`Cluster:ON/OFF`](../clusters/README.Clusters.md#clusteronoff) / [`Cluster:DIMMING`](../clusters/README.Clusters.md#clusterdimming))

### BEHAVIOR & INVARIANTS
1. **Startup State**: Commands all heads/blades to `STOP` and emits `state() = { indication: STOP, lit: true }` once settled at `STOP` *(with `apb.stick = false` and autonomous evaluation starting from `STOP` and `line = { home: false, distant: false }` if `Cluster:APB` is composed)*.
2. **Transition & Optional Head-Proof Reporting**: While a semaphore blade or searchlight vane is moving to a new aspect, the mast emits nothing and holds its prior confirmed `state().indication`, emitting a fresh `state()` report **after every completed command** once all heads reach the commanded aspect—even when the completed indication matches the prior reported value (e.g., `setIndication(STOP)` completing after a cancelled mid-motion move away from `STOP`):
   ```text
   Command                        Observed State     Physical Meaning
   ----------------------------   ----------------   ---------------------------------------------
   —                              STOP               Blade at Stop preset
   setIndication(CLEAR, true)     STOP               (no emit) Actuator moving toward Clear preset
   —                              CLEAR              Actuator reaches Clear preset; emits CLEAR
   setIndication(STOP, true)      CLEAR              (no emit) Actuator returning toward Stop preset
   —                              STOP               Actuator reaches Stop preset; emits STOP
   ```
   Hardware lamp-out / head-proof sensing is **optional** and defaults to assumed-proven ("never faults") for simple LED heads without current-sensing hardware. Drivers that do monitor head health raise a `FaultEvent` on an unrecoverable head failure rather than emitting `STOP`. Because a moving mast emits nothing during motion, vital logic counts a mast as proven at `STOP` **only on a `STOP` report received after the `STOP` command**, not on a prior or cached report.
3. **Approach Lighting (`lit`)**: `setLit(false)` / `setLit(true)` toggles lamp illumination independently of `indication`, allowing a controller to update a dark mast's indication without illuminating it.
4. **Autonomous APB Operation**: When [`Cluster:APB`](../clusters/README.Clusters.md#clusterapb) is composed, the mast exchanges `ApbLineState(home, distant)` with adjacent signals and tracks directional stick (`apb.stick`) locally.

### MAINTENANCE MODE (`OFFLINE`)
- **`cycle(count, dwell_ms)`**: Steps the mast through each valid indication defined by `mast.rulebook` (or each head's lamps/presets) for `count` passes, holding each step for `dwell_ms`.
- **Direct Sub-Component & `VITAL` Writes**: Unlocks `mast.heads`, `mast.rulebook`, `apb.*`, and direct per-head overrides bypassing rulebook translation—e.g., `setAttribute("head.A.position.current", ASSIGN, CLEAR)` (or `INCREMENT`/`DECREMENT`), `setAttribute("head.A.position.presets.CLEAR", ASSIGN, 7250)`, `setAttribute("head.A.color.current", ASSIGN, YELLOW)`, `setAttribute("head.A.RED.onoff.state", ASSIGN, true)`.
- **Standalone APB Hold**: If `Cluster:APB` is composed, autonomous APB evaluation pauses and holds outbound `line = { home: false, distant: false }` while `OFFLINE`.

---

## `Appliance:TRAINORDER`
*Train Order Signal Face Appliance*

### ROLE
`trainorder` — one directional face (`E`/`W` or `N`/`S`) of a depot train-order board (`Gilroy:Gilroy.W`, `Gilroy:Gilroy.E`). A dual-face board is modeled as two independent 1-head appliances (one per traffic direction).

### COMPOSED CLUSTERS
- [`Cluster:MAINTENANCE`](../clusters/README.Clusters.md#clustermaintenance) *(required)*
- [`Cluster:MAST`](../clusters/README.Clusters.md#clustermast) *(required; `mast.heads = 1`, train-order `rulebook` mapped to `STOP` = Form 31, `APPROACH` = Form 19 / Slow, `CLEAR` = No orders)*
- [`Cluster:GROUPS`](../clusters/README.Clusters.md#clustergroups) *(optional)*
- **Sub-Component (`head.A`)**:
  - *Semaphore arm (`UQ3` / `LQ2`)*: `head.A` composing [`Cluster:POSITION`](../clusters/README.Clusters.md#clusterposition) + optional `head.A.lamp` ([`Cluster:ON/OFF`](../clusters/README.Clusters.md#clusteronoff) / [`Cluster:DIMMING`](../clusters/README.Clusters.md#clusterdimming))
  - *Color-light face*: `head.A.<COLOR>` ([`Cluster:ON/OFF`](../clusters/README.Clusters.md#clusteronoff)) or `head.A` ([`Cluster:COLOR`](../clusters/README.Clusters.md#clustercolor) + optional [`Cluster:DIMMING`](../clusters/README.Clusters.md#clusterdimming))

### BEHAVIOR & INVARIANTS
1. **Startup State**: Initializes `head.A` to `STOP` and emits `state() = { indication: STOP, lit: true }`.

### MAINTENANCE MODE (`OFFLINE`)
- **`cycle(count, dwell_ms)`**: Steps `head.A` through `STOP` → `APPROACH` → `CLEAR` for `count` passes, holding each step for `dwell_ms`.
- **Direct Sub-Component & `VITAL` Writes**: Unlocks `mast.rulebook` and direct `head.A` arm/lamp controls (`head.A.position.current`, `head.A.position.presets.APPROACH`, `head.A.lamp.onoff.state`).

---

## `Appliance:CROSSING`
*Highway Grade Crossing Warning Appliance*

### ROLE
`crossing` — highway grade crossing flashers, bell, and gates driven by `setActive(bool)`.

### COMPOSED CLUSTERS
- [`Cluster:MAINTENANCE`](../clusters/README.Clusters.md#clustermaintenance) *(required)*
- [`Cluster:CROSSING`](../clusters/README.Clusters.md#clustercrossing) *(required — `setActive(bool)` → `state(): { flashing, gates_down }`)*
- [`Cluster:GROUPS`](../clusters/README.Clusters.md#clustergroups) *(optional)*
- **Sub-Components**:
  - `flasher` composing [`Cluster:ON/OFF`](../clusters/README.Clusters.md#clusteronoff) (+ optional [`Cluster:DIMMING`](../clusters/README.Clusters.md#clusterdimming))
  - `bell` *(optional)* composing [`Cluster:ON/OFF`](../clusters/README.Clusters.md#clusteronoff)
  - `gate.W`, `gate.E` *(optional)* each composing [`Cluster:POSITION`](../clusters/README.Clusters.md#clusterposition) (presets `UP`, `DOWN`)

### BEHAVIOR & INVARIANTS
1. **Startup State**: Initializes idle (flashers/bell off, gates `UP`) and emits `state() = { flashing: false, gates_down: false }`.
2. **Activation Sequence**: `setActive(true)` energizes flashers and bell (`flashing = true, gates_down = false`), waits `crossing.gate_delay_ms`, lowers gates, and reports `gates_down = true` once gates reach `DOWN`.

### MAINTENANCE MODE (`OFFLINE`)
- **`cycle(count, dwell_ms)`**: Runs `count` complete warning sequences (flashers and bell on, gates lower after `crossing.gate_delay_ms`, hold `dwell_ms`, gates raise, flashers and bell extinguish).
- **Direct Sub-Component & `VITAL` Writes**: Unlocks `crossing.gate_delay_ms` and independent sub-component bench controls (`flasher.onoff.state`, `bell.onoff.state`, `gate.W.position.current`, `gate.W.position.presets.DOWN`) without triggering the full warning sequence (`crossing.flash_hz` and `crossing.bell_muted` remain `RW` anytime).

---

# Part II: Operator & Auxiliary Appliances (Human Control Surfaces & General Lighting)

Part II defines the appliances for operator control surfaces, indicators, and layout lighting: the five **Controls**, **`LAMP`** (binary, dimmable, or color-capable indicators and lighting) and **`LEVER`** (a lever, switch or pushbutton that belongs to no control). **`CONTROL`** (numbered levers, pushbuttons, and feedback indicators) is the as-built form of the controls.

## Controls
*The levers, buttons and lamps with which a dispatcher or a crew asks, and is shown.*

Five appliances, each one object of the data model. A control stands on an office's panel or on a fascia; it is the same appliance in both places, and where it stands decides which logic reads it. A control decides nothing, and its lamps do not follow its lever.

| Appliance | Role | Lever positions (`Cluster:LEVER`) | Lamps (`Cluster:LAMP`) | Defined in |
| :--- | :--- | :--- | :--- | :--- |
| Switch control | `switch_control` | `normal_lever`, `reverse_lever` | `normal_lamp`, `reverse_lamp` | [`Object:SWITCH_CONTROL`](../DataModelObjects.md#4-objectswitch_control) |
| Signal control | `signal_control` | `left_lever`, `stop_lever`, `right_lever` | `left_lamp`, `stop_lamp`, `right_lamp` | [`Object:SIGNAL_CONTROL`](../DataModelObjects.md#5-objectsignal_control) |
| Lock control | `lock_control` | `release_lever` | `released_lamp`, `request_lamp` | [`Object:LOCK_CONTROL`](../DataModelObjects.md#6-objectlock_control) |
| Maintainer call | `maintainer_call` | `call_lever` | `call_lamp` | [`Object:MAINTAINER_CALL`](../DataModelObjects.md#7-objectmaintainer_call) |
| CODE button | `code` | `button` | | [`Object:CODE`](../DataModelObjects.md#8-objectcode) |

Each composes [`Cluster:MAINTENANCE`](../clusters/README.Clusters.md#clustermaintenance) and its own cluster. How a lever's positions are made from contacts (a maintained toggle, two momentary buttons, a rotary switch), and which pins carry them and the lamps, is its encoder ([Building Appliances](../BuildingAppliances.md) 2).

A lamp with no meaning of its own is an [`Appliance:LAMP`](#appliancelamp). An input with no meaning of its own (a single contact, a depot train-order lever, a yard's route selector) is an [`Appliance:LEVER`](#appliancelever). *Not built yet:* all five; the code has [`Appliance:CONTROL`](#appliancecontrol) below ([plocher/Codeline#40](https://github.com/plocher/Codeline/issues/40)).

---

## `Appliance:CONTROL`
*Smart Lever and Feedback Control Appliance*

**To be replaced by the five [Controls](#controls).** This appliance is an I/O card with a maintenance cluster on it: numbered contacts, buttons and lamps. The meaning of each number is held by the engine object that reads it. What follows is the form that the code and the wire have until [plocher/Codeline#40](https://github.com/plocher/Codeline/issues/40).

### ROLE
`control` — multi-channel operator control surface combining switch/lever inputs (`1..N` via [`Cluster:LEVER`](../clusters/README.Clusters.md#clusterlever)), optional momentary pushbuttons (`1..K` via [`Cluster:BUTTON`](../clusters/README.Clusters.md#clusterbutton)), and feedback indicator outputs (`1..M` via `Cluster:LEVER` + per-lamp sub-components).

### COMPOSED CLUSTERS
- [`Cluster:MAINTENANCE`](../clusters/README.Clusters.md#clustermaintenance) *(required)*
- [`Cluster:LEVER`](../clusters/README.Clusters.md#clusterlever) *(required — `setLamps(BitVector)` → `state().switches: BitVector`)*
- [`Cluster:BUTTON`](../clusters/README.Clusters.md#clusterbutton) *(optional — `ButtonEvent(channel, pressed)`)*
- [`Cluster:GROUPS`](../clusters/README.Clusters.md#clustergroups) *(optional — e.g., `groups.members = ["ctc-panel"]` for synchronized panel dimming)*
- **Output Sub-Components** *(optional)*: feedback indicator outputs (`lamp.1..M`) each composing [`Cluster:ON/OFF`](../clusters/README.Clusters.md#clusteronoff) (+ optional [`Cluster:DIMMING`](../clusters/README.Clusters.md#clusterdimming), [`Cluster:COLOR`](../clusters/README.Clusters.md#clustercolor)).

### BEHAVIOR & INVARIANTS
1. **Startup State**: Configures `lever.inputs`, `button.inputs`, and `lever.outputs` from `NV config`, extinguishes `lamp.1..M`, reads physical switch contacts, and emits `state().switches`.

### MAINTENANCE MODE (`OFFLINE`)
- **`cycle(count, dwell_ms)`**: Walks `lamp.1..M` sequentially (or toggles all outputs together) for `count` passes at `dwell_ms` per step to verify panel indicators.
- **Direct Sub-Component & `VITAL` Writes**: Unlocks `lever.inputs`, `lever.outputs`, `lever.input_style`, `button.inputs`, `button.mode`, `groups.members`, and direct per-lamp testing (`setAttribute("lamp.1.onoff.state", ASSIGN, ON)`). Physical `state().switches` and `ButtonEvent` remain live for switch and pushbutton continuity testing.

### EXAMPLE USAGE PROFILES

| Example Role | Example `{id}` | Switch Inputs (`lever.inputs`) | Pushbuttons (`button.inputs`) | Lamp Outputs (`lever.outputs`) | Typical Use |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Local Switch / Derail Plate** | `Corporal:1`, `827` | `2` (`MAINTAINED` or `MOMENTARY_1`/`2`) | `0` | `2` | Normal/Reverse lever contacts and correspondence lamps |
| **Depot Train-Order Lever** | `Gilroy:field:train-order-control:Gilroy.W`, `Gilroy:field:train-order-control:Gilroy.E` | `2` (`MAINTAINED`) | `0` | `0..3` | 3-position order lever (Form 31 / Form 19 / Clear) and repeaters |
| **Electric Switch Lock / Dual-Control** | `lock:827`, `lock:835` | `1` (`MAINTAINED`) | `1` (`LEVEL`) | `1` | Lock/hand status contact, unlock request button, release indicator |
| **Yard Route Selector** | `Watsonville:Arrival` | `N` (`ROTARY`) | `0` | `0..N` | N-position rotary track selector and active-track lamps |
| **CTC Machine Panel Column** | `Corporal` | `N` (`MAINTAINED`) | `1` (`ONESHOT_RELEASE`) | `M` | Station switch/signal/lock levers, CODE button, indication jewels |

*(See [**MQTT Binding: Concrete `CONTROL` Wire Examples**](../bindings/MQTT.md#5-concrete-control-wire-examples) for exact MQTT payloads and [**C++ Binding**](../bindings/Cpp.md) for co-located in-process CTC panel wiring.)*

---

## `Appliance:LAMP`
*General Indicator, Maintainer Call, and Lighting Appliance*

### ROLE
`lamp` — binary, dimmable, or RGB/RGBA indicator, audible output, or lighting fixture (maintainer call lamp/horn, depot and structure lights, or layout room and backdrop lighting).

### COMPOSED CLUSTERS
- [`Cluster:MAINTENANCE`](../clusters/README.Clusters.md#clustermaintenance) *(required)*
- [`Cluster:ON/OFF`](../clusters/README.Clusters.md#clusteronoff) *(required — `on()`, `off()` → `state().state: OnOff`; not built yet: the code still has `setOn(on: bool)` and `onoff.on`, [plocher/Codeline#38](https://github.com/plocher/Codeline/issues/38))*
- [`Cluster:LAMP`](../clusters/README.Clusters.md#clusterlamp) *(optional — `blink()`, `steady()`; an indicator that blinks)*
- [`Cluster:DIMMING`](../clusters/README.Clusters.md#clusterdimming) *(optional — PWM brightness and fade ramp)*
- [`Cluster:COLOR`](../clusters/README.Clusters.md#clustercolor) *(optional — calibrated palette, 16-bit `Rgb16`, or `Hsb16`)*
- [`Cluster:GROUPS`](../clusters/README.Clusters.md#clustergroups) *(optional — synchronized room lighting, station, or panel dimming groups)*

### BEHAVIOR & INVARIANTS
1. **Startup State**: Initializes to `onoff.state = OFF` (preserving saved `dimming.*` and `color.palette` settings) and emits `state().state = OFF`.

### MAINTENANCE MODE (`OFFLINE`)
- **`cycle(count, dwell_ms)`**: Toggles `on` (`true` / `false`)—or sweeps configured palette entries when `Cluster:COLOR` is composed—for `count` passes at `dwell_ms` per step.
- **Direct Calibration & `VITAL` Writes**: Unlocks `groups.members` and `importConfig()`; `onoff.state`, `dimming.*`, and `color.*` remain `RW` in both `ONLINE` and `OFFLINE`.

---

## `Appliance:LEVER`
*A lever, a switch or a pushbutton that belongs to no control.*

### ROLE
`lever`: one pole with one or more positions, read by whatever logic gives the positions their meaning: a depot's train-order lever, a yard's route selector, a single contact. A lever with a meaning of its own is one of the [Controls](#controls).

### COMPOSED CLUSTERS
- [`Cluster:MAINTENANCE`](../clusters/README.Clusters.md#clustermaintenance) *(required)*
- [`Cluster:LEVER`](../clusters/README.Clusters.md#clusterlever) *(required: `lever.positions` positions, `lever.position_1` to `lever.position_<N>`)*

### BEHAVIOR & INVARIANTS
1. **Startup State**: The positions follow the device from the first tick. Nothing is remembered.
2. **In transit**: With no position `ON`, or with more than one, `lever.in_transit` is `ON`; after `lever.settle_ms` that is a `FaultEvent`. A lever of one position is never in transit.

### MAINTENANCE MODE (`OFFLINE`)
- **Direct Calibration & `VITAL` Writes**: Unlocks `lever.positions` and `importConfig()`.

*Not built yet:* [plocher/Codeline#40](https://github.com/plocher/Codeline/issues/40).
