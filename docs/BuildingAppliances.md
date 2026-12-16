[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · **[Smart Appliances](SmartAppliances.md)**  
↳ [Appliances](appliances/README.Appliances.md) · [Clusters](clusters/README.Clusters.md) · [C++ Binding](bindings/Cpp.md) · [MQTT Binding](bindings/MQTT.md) · **▸ Building** · *uPython Binding*
---
---

# Building & Wiring Smart Appliances

The [**Smart Appliances specification**](SmartAppliances.md) defines *what* an appliance is and *how* controllers talk to it. This document covers the **physical and driver layer below the Smart Appliance Interface**—how appliances are realized in software, wired to microcontrollers, bridged onto legacy layout buses, and documented for under-benchwork installation.

---

## 1. Reference Appliance Core & Three Pluggable Drivers

![Smart Appliances Layer — Below the Smart Appliance Interface](images/02b-smart-appliances-layer.svg)

Above the Smart Appliance Interface, every appliance speaks the exact same Typed Async Logical API. Below it, a shared **Reference Appliance Core** (`TurnoutCore`, `SensorCore`, `MastCore`, `ControlCore`, `LampCore`—specified in [**`bindings/Cpp.md`**](bindings/Cpp.md) and repeatable in other runtimes such as MicroPython) implements all cluster state machines, `MAINTENANCE` gating, `HOLDOFF` timers, `POSITION` ramps, and `MAST` rulebooks once per runtime—delegating only minimal physical hooks across a narrow **Driver Port** (`ITurnoutDriver`, `ISensorDriver`, `IMastDriver`, ...) to **three interchangeable backends**:

![Implementing Smart Appliances](images/04-smart-vs-wired-realization.svg)

### 1.1 Simulated Appliances (`SimulatedDriver` — Virtual Railroad & Functional Test Fixture)
Plugging an in-memory **`SimulatedDriver`** into the Reference Appliance Core yields the built-in virtual railroad—stepping turnouts through `IN_TRANSIT` timers, rendering signal aspects on screen, and injecting virtual train shunts before any hardware is wired. The same `SimulatedDriver` doubles as the **reference boilerplate stub** for new hardware drivers and as a **deterministic fault-injection test harness** (running the entire functional test suite in microseconds via `tick(now_ms)` over both direct C++ and MQTT loopback; see [**C++ Binding: Functional Test Framework**](bindings/Cpp.md#5-deterministic-functional-test-framework--transport-parity)).

### 1.2 Direct Smart Appliances (`DirectHardwareDriver` — Embedded MCU + Pin Binding)
An ESP32, Raspberry Pi Pico W, or bungalow controller driving local `cpNode-IOX` (`MCP23017`), `PCA9685` servo/PWM boards, NeoPixels, Tortoise motors, and microswitches binds the Reference Core directly to local I/O:

- **Signal Masts across Hardware Types**: Provision one `mast.rulebook` (`SP-1990`, `SPTCO-1960`, `GCOR-1995`) and bind heads to RGB H-2 searchlights (`Cluster:COLOR`), 3- or 4-lamp discrete heads (`Cluster:ON/OFF`), 2-wire `3MUX2A` multiplexed decoders, NeoPixel chains, or servo semaphores (`Cluster:POSITION`). The operational API remains identical across all of them.
- **Switch Feedback by the Bit**: Under [`Cluster:TURNOUT`](clusters/README.Clusters.md#clusterturnout), `turnout.feedback_bits` says how many point feedback bits the appliance takes from its driver: `2` (Normal and Reverse), `1` (one end, at whichever end the sensor sits; the other end is faked), or `0` (both ends faked by a timer when no feedback is installed). The driver states what it supplies, and a transit watchdog raises `FEEDBACK_UNCHANGED` or `FEEDBACK_INCOMPLETE` when supplied feedback does not follow a command. A turnout with no position reports `IN_TRANSIT` only while it is believed to be moving, and `UNKNOWN` otherwise.
- **Positions in Percent, Device Units in the Driver**: A driver for a positioning actuator (servo, stepper, linear actuator) takes and reports positions as `0.00%`–`100.00%` of the actuator's usable travel and maps them to its own pulse widths, steps or counts. It never exposes a device unit in a catalog attribute or on a binding; the two ends of travel are driver-private settings, or the driver learns them. See [`Cluster:POSITION`](clusters/README.Clusters.md#clusterposition).
- **Outputs at Power-On**: A turnout restarts where it was left, and the software does its part by setting its outputs for the remembered end at its first write (see [`Cluster:TURNOUT`](clusters/README.Clusters.md#clusterturnout), "Restart"). What a machine does between power-on and that first write is the board's, and the software neither knows it nor relies on it: the point feedback (`N`, `R`) exists for exactly this uncertainty, and points found away from the remembered end are driven back. What follows is **good practice for whoever designs the board and writes the driver, not a requirement on hardware**: keep the last commanded end in NV; and arrange that the machine is not driven before the first write. Any of these does the second: two outputs per machine that drive nothing until written (pull resistors); a latching relay or another pulsed machine; or, for a machine on one held output, a motor supply that comes on only when the processor is ready (an enable line, or supply sequencing). A board that lets a one-output held machine run while the processor starts still works, because the points are driven back, but they move under whatever stands on them. The same practice suits a remote node: outputs that drive nothing until written, and a host that sends no output frame before every appliance has written its outputs (the requirement on the C/MRI Host and Node engines is [plocher/CMRInet#123](https://github.com/plocher/CMRInet/issues/123)).

### 1.3 Proxy Appliances (Wrapping External `C/MRI`, `LocoNet`, `LCC`, and JMRI Buses)
Binding the Reference Core to a **`ProxyBusDriver`** presents the standard Smart Appliance API upward while bridging low-level bits, packets, or events across existing `C/MRI`, `LocoNet`, `LCC`, or legacy MQTT buses downward:

- **Upgrading 1-Bit Turnouts**: Wrapping a 1-bit C/MRI or MQTT turnout output with `turnout.feedback_bits = 0` gives it realistic `IN_TRANSIT` correspondence and full `OFFLINE` maintenance behavior.
- **Bit-Mapped vs. Smart Bus Nodes**: Against a classic C/MRI SMINI, the Proxy Appliance runs hardware binding and 1 Hz flashing in `OB[]` on the host; against smart Wi-Fi C/MRI nodes (such as Andrew Deak's nodes), the Proxy flips target bits in `OB[]` while the remote node executes incandescent fade ramps and servo profiles locally.

---

## 2. Hardware Bindings & Legacy Layout Import

Simulated endpoints, direct microcontrollers, and legacy bus proxies can run side by side on the same layout, following consistent physical wiring conventions:

- **Default Pin Bundles *or* Manual "Rat's-Nest" Routing**: For new construction, each hardware binding defines a contiguous **pin bundle** (e.g., 6 consecutive outputs on `IOX0` for a 2-head mast, or `M, N, R, OCC` for a switch) so an appliance drops onto a board port in one step. For existing layouts whose wiring grew organically across multiple cards, manual per-wire routing documents the exact pins as wired.
- **Layout-Proof Active-Low Defaults**: To avoid phantom occupancy from floating inputs and reduce short-circuit risk on long harness runs, **Active-Low** is the universal hardware-binding default (grounding inputs to assert, sinking current on outputs), with cascading overrides from layout-wide down to chip type, board, bank, or individual pin.
- **One Declaration per Appliance, a Factory behind It**: What stands below an appliance is data: the name of its driver and the pins the driver is handed. A factory builds the driver from that declaration; nothing about a particular appliance is written in code. In a station file (written from the layout file by `tools/station_file.py`) it reads:

  ```text
  chip Corporal 0x21 MCP23017
  chip Sargent 0x27 PCA9685 servo
  appliance turnout Corporal:829 driver=bit pins=M:Corporal/0x21/B5,N:Corporal/0x21/B6,R:Corporal/0x21/B7 nv=turnout.feedback_bits:2,turnout.motor_control:CONSTANT
  appliance turnout Sargent:1 driver=servo pins=M:Sargent/0x27/A1,N:Sargent/0x20/B4,R:Sargent/0x20/B5 nv=turnout.feedback_bits:2,turnout.motor_control:CONSTANT,position.speed:5000
  ```

  A pin is `processor/chip/pin`: the `route` of the binding in the layout file's `relations.bindings`. The chips are those of `layout.processors`; a PCA9685 is `servo` or `led` as its `Kind` states (`SERVO`, `PWM`). A declaration says which pin carries the motor's command and which carry the point contacts. It says nothing about levels: the operating interface is NORMAL and REVERSE, and which level of a wire means which is how a driver and its board are built (an I/O board that inverts its outputs, a machine driver that turns a level into a polarity). That is the driver's business, below the driver port, and no 1 or 0, high or low, asserted or not is part of the layout file's meaning here, the station file or the engine. `nv` is what a maintainer has provisioned. An appliance with no declaration has the simulated driver of its kind.

  | Driver | For | Pins |
  | :--- | :--- | :--- |
  | `sim` | every kind of appliance | none |
  | `bit` | a turnout (`BitTurnoutDriver`) | `M` (the one output; how this driver encodes NORMAL and REVERSE on it is its own choice, stated in `BitTurnoutDriver.h`), `N`, `R` (the point contacts); each optional. Without `M` the turnout has no motor: it is only read. |
  | `servo` | a turnout (`ServoTurnoutDriver`) | `M` (the servo's channel on a PCA9685 board of the **servo driver** flavor; required), `N`, `R` (the point contacts, on a chip that gives bits; each optional). With no contact bound the driver reports its own ramp. |

  **What is refused before anything starts is only what can be seen on paper:** a driver name that is not known; a pin on a chip that is not declared, or on a chip that gives no bits; a servo on a PCA9685 that is not of the servo driver flavor (the same IC is on LED PWM boards; `tools/station_file.py` checks the board's `Kind`, the factory is the backup); a turnout pin whose binding goes the wrong way; a pin the chip does not have; a pin claimed twice; a pin key the driver does not know; and a provisioned setting the declared pins cannot honour (more `turnout.feedback_bits` than feedback pins; a `turnout.motor_control` with no output; one output `PULSED` with no feedback pin). Whether the hardware is really there cannot be known without talking to it: that is the appliance's `CONFIG_ERROR` ([`Cluster:MAINTENANCE`](clusters/README.Clusters.md#clustermaintenance)), not a refusal.

  The factory is in `src/codeline/station/ApplianceFactory.h`. In the station host no chip is talked to: each declared chip is an in-memory stand-in, the real driver is handed its pins, and a simulated machine is put on the far side of them. On a processor the same declaration would hand the driver pins backed by the chip's library.

  *Not built yet:* chip code for a real I/O expander (the host only simulates one; a machine that goes the other way than the reference bit driver's choice, as on the owner's boards, is described by `turnout.swap_command`, not by a driver of its own); a machine with two outputs has no pin keys; sensors, masts, controls and lamps have only `sim`; and the crew's lever for a switch is a `CONTROL` with only its simulated driver, although the layout file binds its four pins. `CONTROL` is the as-built form of the controls and is to be replaced (next item).
- **An Encoder Stands between an Appliance and the Pins**: Only a Smart Appliance has a device behind it. The railroad objects above it (a switch, a signal, a route, a track circuit, an interlocking) are logic, and touch no pin. The appliance itself states no pins either, because one appliance is built in several ways: a searchlight head is one head, and it is three outputs as an RGB LED, three other outputs as three LEDs, and one output as an addressable pixel. What changes is the **encoder**: the piece that turns what the appliance says into what the pins carry, and back.

  | Fact | Stated by |
  | :--- | :--- |
  | What the appliance is, and what it can be asked and can report | The appliance and its clusters. |
  | How that is carried on pins: the **terminals** (each with a name, a direction and the kind of channel it needs: a bit, a servo position, a PWM level) | The kind of encoder, which names the driver. |
  | Which pin each terminal is on | The binding, `processor/chip/pin`. |

  On a drawing an encoder is a symbol of its own between the appliance and the I/O chip, and the layout file carries it as a row of `encoders`: its `Kind` (`3MUX2A`, two select lines for a three-aspect head), the appliance and part it serves, and the bindings of its terminals (`S0`, `S1`).

  **The kinds of encoder are an open set.** A new way to build an appliance adds a kind and its driver, and changes no object, cluster or appliance. Each kind is one row of a registry: what it serves, its terminals, its driver. Three things are checked against that row and nothing else: a drawing symbol's pins, the keys of the layout file's bindings (each direction, and that the chip's pin offers the channel), and the pin keys the driver takes. The station file's `appliance` record, a list of what is left to wire, and the wiring templates of section 3 are generated from it.

  **A binding on the appliance's own device is shorthand for the plain kind.** A turnout's `M`, `N` and `R` are bound on the switch's device with no symbol between: the encoder is so plain that the drawing leaves it out. The drivers `bit` and `servo` in the table above are two kinds of encoder for a turnout. How many feedback contacts a turnout has is a fact of its kind as well (no feedback terminal, one, or two), where today `turnout.feedback_bits` is provisioned and must agree with the pins. A switch control's plain kind has one terminal for each position of its lever and for each lamp, under the names the control gives them (`normal_lever`, `reverse_lamp`). A lever made of two momentary buttons, or of a rotary switch, is another kind. A selector ([`Object:SELECTOR`](DataModelObjects.md#17-objectselector)) has a kind for each of its forms: a rotary switch with a contact for each position, a rotary switch with a pushbutton, a pushbutton for each position, a rotary encoder with a display. The kind is what tells the firmware and the simulation which of them to make. A kind that keeps the choice (the last button pressed, the position stepped to) keeps it as the detent of a rotary switch does, and the selector sees a lever that stands at one position.

  **An encoder changes how a thing is carried. It adds no behavior.** The test: what a person watching the logic should see is state of the model, and what differs only in the wiring is an encoder. A lamp blinks in [`Cluster:LAMP`](clusters/README.Clusters.md#clusterlamp), and its encoder carries `lamp.lit` to a pin. The exception is hardware that supplies the behavior itself, such as a node that flashes its own outputs. A kind for that node takes the request to blink and has the node flash. It says what is lost: the lamp is in step with its node and not with the clock, and `lamp.lit` is asked for, not observed.

  *Not built yet:* the registry and its three checks (the turnout's pin keys are a table in `tools/station_file.py`); reading the `encoders` rows, so that every mast is simulated ([plocher/Codeline#6](https://github.com/plocher/Codeline/issues/6)); any kind for a control or a lamp ([plocher/Codeline#40](https://github.com/plocher/Codeline/issues/40)). A kind with a display needs two things that no kind has today: a terminal whose channel is a character display, and the labels of its appliance's positions as well as their state. A glyph on a screen is one more kind for a control or a lamp: the click and the drawing are its driver, and the office logic is the same ([plocher/Codeline#14](https://github.com/plocher/Codeline/issues/14)).
- **Migrating Existing JMRI, CATS, or C/MRI Layouts**: Rather than re-entering hundreds of hardware addresses—or keeping JMRI running solely as a middleman—existing JMRI, CATS, or C/MRI configuration files map directly onto **Proxy Appliances** (§1.3) to drive `C/MRI`, `LocoNet`, and `LCC` buses natively.

---

## 3. Benchwork Wiring Documentation & Firmware Packaging

Each Smart Appliance node combines its Reference Appliance Core, hardware driver, pin map, and chosen Local / Mirror / MQTT binding glue into ready-to-deploy microcontroller firmware (Arduino/ESP32 C++ or future MicroPython targets) alongside shop documentation built for working under the layout with a flashlight *(designed to be generated automatically from the layout model by [**Studio**](Studio.md))*:

![Generated Benchwork Documentation: Under-Board Cardstock Template and Wire Harness Diagram](images/05-wiring-documentation.svg)

- **1:1 Under-Board Cardstock Mounting Templates**: For I/O boards such as `cpNode-IOX` (and its PWM and Servo variants), a 1:1 scale cardstock backing sheet mounts directly behind the PCB on its standoffs. Around the perimeter—aligned with each 4-pin pluggable Phoenix terminal block (`Pins 16–1`), daughterboard socket (`IOX-Darlington`, `IOX-Monitor`), I²C header, and address DIP switch (`0x20`)—it prints wire names, colors, appliance IDs, and `[EMULATED]` / `[SPARE]` markers so the board carries its own permanent under-layout documentation.
- **Workbench Wire Harness & Cable Loom Diagrams**: Aviation-style harness drawings (`Loom L-830WAB`, `Loom L-829`) show the exact fan-in from each appliance pigtail, through the multi-conductor cable trunk, to the numbered pins on the mating Phoenix plugs (`J2`, `J12`, `J11`, `J16`) so harnesses can be built, labeled, and continuity-tested at the workbench.
- **NMRA Electrical & Prototype Bungalow Inspection Packets**: Block, turnout, and signal schematics suitable for **NMRA Master Model Railroader (Electrical AP)** documentation, alongside **AREMA / DOT-style bungalow checkout sheets** for verifying lamp current sink, polarity, and OS drop tests.
