# Parts

*What a layout's electronics are built from: elements, devices, chips, boards and
processor boards.*

A part is a definition. The layout file places parts on a processor
([File Form](FileForm.md) 3.20 to 3.23), and
[`Object:PROCESSOR`](DataModelObjects.md#21-objectprocessor) states the rules that the
placed parts obey. A part is also a symbol: Studio draws a placed part from its
definition, and a symbol of a KiCad library names the part that it stands for.

Parts are Codeline's own. The Smart Appliances of `schema/` are a public collection that
others extend; an appliance is what a field unit talks to, and parts are what one
installation makes its appliances from.

## 1. The kinds of part

| Kind | What it is | Made of | Placed as |
| :--- | :--- | :--- | :--- |
| Element | One working part with its terminals. It serves one railroad object. | Terminals | An element that stands alone, or one of a device |
| Device | The logical electrical footprint of one thing on the layout. | Elements | A device |
| Chip | A collection of channels at an address or at a pin. | Channels | A chip that stands alone, or one of a board |
| Board | Chips that come together, with what the board brings. | Chips | A board |
| Processor board | The I/O of the board that a processor runs on. | Pins, buses, network | The `board` of a processor |

An element and a chip are required to say anything. A device and a board are collections:
each saves the designer from stating its members one by one, and each is one symbol.

A sensor, an actuator and a product are what is bought or built: a Tortoise, a Turtle
driver board, a DCCOD detector, a gantry mast. They have no part. The note of a placed
device or element names them.

## 2. A terminal and a channel

A terminal is one electrical connection of an element. A channel is one pin of a chip or
of a processor board. A wiring joins one terminal to one channel.

**A terminal states a direction and a value.** A simulated element is made from these
alone.

| | Values |
| :--- | :--- |
| Direction | `IN`: the processor reads it. `OUT`: the processor drives it. |
| Value | `BIT`: asserted or not. `LEVEL`: from 0 to 100 percent. `POSITION`: where a servo stands. `COLOUR`: what a pixel shows. `COUNT`: the number that a knob stands at. |

A lamp is `OUT` `LEVEL`: 0 percent is off and 100 percent is on.

**A channel states the set of what it can do,** as the pin map of a board does:
`DIGITAL_IN`, `DIGITAL_OUT`, `ANALOG_IN`, `ANALOG_OUT`, `PWM`, `SERVO`, `PIXEL`, `COUNT_IN`, and the
part it can take in a bus (`I2C_SDA`, `I2C_SCL`, `SERIAL_TX`, `SERIAL_RX`). A pin that a
bus uses carries no terminal.

**A channel carries a terminal when it can do one of these:**

| A terminal that is | Is carried by a channel that can do |
| :--- | :--- |
| `IN` `BIT` | `DIGITAL_IN` |
| `OUT` `BIT` | `DIGITAL_OUT` |
| `IN` `LEVEL` | `ANALOG_IN` |
| `OUT` `LEVEL` | `PWM` or `ANALOG_OUT`; or `DIGITAL_OUT`, which gives 0 and 100 percent only |
| `OUT` `POSITION` | `SERVO` |
| `OUT` `COLOUR` | `PIXEL` |
| `IN` `COUNT` | `COUNT_IN` |

A terminal on a channel that cannot carry it is a finding.

A level other than 0 or 100 percent that is asked of a `DIGITAL_OUT` channel is a
finding: a lamp with a brightness of 40 percent, or the yellow of a `HEAD_RGB`, which is
a mix. A `HEAD_RYG` at full brightness works on digital outputs.

A channel of a chip has a number from 0 and a label. The number is its identity, and the
label (`B5`, `P13`) is what the chip's symbol shows. A pin of a processor board has its
printed name (`D3`) and no number.

## 3. An element

| An element states | Example: `MOTOR` |
| :--- | :--- |
| Its name | `MOTOR` |
| The kinds of object it serves | A switch, a derail |
| Its terminals, each with its direction, its value and its sense | `M`: `OUT` `BIT`, asserted `HIGH` |
| Its settings, each with its default | `turnout.motor_control`: `CONSTANT` |

The elements:

| Element | Terminals | It serves | Settings |
| :--- | :--- | :--- | :--- |
| `MOTOR` | `M` (`OUT` `BIT`) | A switch, a derail | `turnout.motor_control` |
| `COILS` | `MN`, `MR` (`OUT` `BIT`) | A switch, a derail | The pulse length |
| `SERVO` | `S` (`OUT` `POSITION`) | A switch, a derail | The positions for NORMAL and REVERSE |
| `POINT_CONTACTS` | `N`, `R` (`IN` `BIT`) | A switch, a derail | None |
| `CONTACT` | `CONTACT` (`IN` `BIT`) | A control of an office or of a crew, an alarm | None |
| `KNOB` | `VALUE` (`IN` `COUNT`) | A selector | The lowest and the highest number, and whether it wraps from one to the other. The highest is the number of the selector's positions unless the element states another. |
| `SENSOR` | `OCC` (`IN` `BIT`) | A track circuit | `holdoff.make_ms`, `holdoff.dropout_ms` |
| `LAMP` | `LAMP` (`OUT` `LEVEL`) | A lamp of an office or of a fascia, an indication of a control | The brightness |
| `HEAD_3MUX2A` | `S0`, `S1` (`OUT` `BIT`) | A head of a mast | None |
| `HEAD_RYG` | `R`, `Y`, `G` (`OUT` `LEVEL`) | A head of a mast | The brightness |
| `HEAD_RGB` | `R`, `G`, `B` (`OUT` `LEVEL`) | A head of a mast | The mix for each colour |
| `HEAD_PIXEL` | `CHAIN` (`OUT` `COLOUR`) | A head of a mast | The mix for each colour |
| `HEAD_ARM` | `ARM` (`OUT` `POSITION`) | A head of a mast | The position for each aspect |

A setting is a stored attribute of a cluster of the element's appliance
([Cluster Reference](clusters/README.Clusters.md)). Its default is the cluster's, unless
the element states its own: `turnout.motor_control` is `CONSTANT` on a `MOTOR`.

A head element says how a head is driven, inside the mast appliance. The form of a mast
and the aspects that it shows are those of
[`Object:SIGNAL`](DataModelObjects.md#11-objectsignal) and
[`Cluster:MAST`](clusters/README.Clusters.md#clustermast).

The object that an element serves says which appliance it is part of:

| Object served | Appliance |
| :--- | :--- |
| A switch or a derail | `Appliance:TURNOUT` |
| A track circuit | `Appliance:SENSOR` |
| A mast | `Appliance:SIGNALMAST` |
| A control, with its indications | `Appliance:CONTROL` |
| A lamp | `Appliance:LAMP` |

An appliance is made of every element that serves its object, and its driver follows
from those elements. The feedback bits of a turnout are the terminals of its
`POINT_CONTACTS` that are wired: both, one, or none. A turnout of a `SERVO` alone has
none.

## 4. A device

| A device states | Example: `SWITCH_OS` |
| :--- | :--- |
| Its name | `SWITCH_OS` |
| Its elements, each with the names of its terminals in the device | A `MOTOR` (`M`), `POINT_CONTACTS` (`N`, `R`), a `SENSOR` (`OCC`) |
| Which elements serve which kind of object | A switch: the `MOTOR` and the `POINT_CONTACTS`. A track circuit: the `SENSOR`. |

A device that serves one object gives it to all its elements. A device that serves
several says which elements take which kind.

A device names the terminals of its elements. An element keeps its own terminal names
unless the device gives others: the `CONTACT` for the normal position of a switch lever
has the terminal `NWS`. The terminal names are unique within the device, so a placed
device states its wiring by terminal name alone, and a terminal name finds its element.

The devices:

| Device | Elements | It serves |
| :--- | :--- | :--- |
| `SWITCH` | `MOTOR`, `POINT_CONTACTS` | A switch or a derail |
| `SWITCH_OS` | `MOTOR`, `POINT_CONTACTS`, `SENSOR` | A switch and its OS section |
| `SWITCH_SENSED` | `POINT_CONTACTS` | A hand-thrown switch |
| `MAST` | One head element for each head, chosen where the mast is placed | A mast |
| `SWITCH_LEVER` | `CONTACT`s `NWS`, `RWS`; `LAMP`s `NWK`, `RWK` | A switch control |
| `SIGNAL_LEVER` | `CONTACT`s `NGS`, `SGS`, `HS`; `LAMP`s `NGK`, `SGK`, `STOP` | A signal control |
| `LOCK_LEVER` | `CONTACT` `WLS` in an office, `WLQ` in the field; `LAMP`s `WLK`, `WLQK` | A lock control |
| `TRAIN_ORDER_LEVER` | `CONTACT`s `STOP`, `SLOW`; `LAMP`s `RED`, `YELLOW`, `GREEN`, each where the lever has it | A train order control |
| `SELECTOR_KNOB` | `KNOB` `VALUE`; `CONTACT` `BUTTON` | A selector: the number is taken when the button is pressed |

## 5. A chip

| A chip states | Example: `MCP23017` |
| :--- | :--- |
| Its name | `MCP23017` |
| How the processor reaches it | An I2C address |
| Its channels: how many, and what each can do | 16; `DIGITAL_IN`, `DIGITAL_OUT` |
| The label of each channel | `A0` to `A7`, `B0` to `B7` |

The chips:

| Chip | Reached by | Channels | Each can do |
| :--- | :--- | :--- | :--- |
| `MCP23017` | I2C address | 16 | `DIGITAL_IN`, `DIGITAL_OUT` |
| `MAX7311` | I2C address | 16 | `DIGITAL_IN`, `DIGITAL_OUT` |
| `MAX7313` | I2C address | 16 | `DIGITAL_IN`, `DIGITAL_OUT`, `PWM` |
| `PCA9685` | I2C address | 16 | `PWM` or `SERVO`, one of them for the whole chip |
| `INA219` | I2C address | None | It measures a current for its board. |
| `PIXEL_CHAIN` | A pin of the processor board | As many as are wired | `PIXEL` |
| `KnobEncoderRGB` | I2C address | `VALUE`, `BUTTON`, `R`, `G`, `B` | `VALUE`: `COUNT_IN`. `BUTTON`: `DIGITAL_IN`. `R`, `G`, `B`: `PWM` |
| `CMRI_NODE` | Its address on a C/MRI line | Its input bits and its output bits | `DIGITAL_IN`, `DIGITAL_OUT` |

The sixteen channels of a `PCA9685` share one frequency. A `PCA9685` with a servo
terminal and a lamp terminal wired to it is a finding.

## 6. A board

| A board states | Example: `cpNode-IOX-Servo` |
| :--- | :--- |
| Its name | `cpNode-IOX-Servo` |
| Its chips | A `PCA9685`, an `INA219` |
| What it brings | A servo wired to it reports a stall. |

A placed board states each of its chips as a chip that stands alone is stated, with its
address. A placed board whose chips differ from its definition is a finding.

The boards:

| Board | Chips | It brings |
| :--- | :--- | :--- |
| `cpNode-IOX` | `MCP23017` | Nothing more. |
| `cpNode-IOX-Servo` | `PCA9685`, `INA219` | Stall detection for each servo. |

## 7. A processor board

| A processor board states | Example |
| :--- | :--- |
| Its name | `cpNode-Xiao` |
| Its pins, each with its printed name and what it can do | `D3`: `DIGITAL_IN`, `DIGITAL_OUT`, `PWM`, `PIXEL` |
| Its buses | I2C |
| Its network | WiFi |

A processor board states I/O and nothing else. What the program on a processor does is
the sum of what the layout file places there:

| Placed on the processor | It brings to the program |
| :--- | :--- |
| A field unit | The vital logic of its interlocking. |
| An office | The office's logic. |
| A transport with its encodings | The code of that transport and of each encoding. |
| A board | What the board brings. |
| A chip | The chip's driver. |
| An element | The core and the driver of its appliance. |

A transport that the processor board cannot carry is a finding: `MQTT` on a board with no
network.

## 8. Not built yet

No part is written as a file, and nothing reads one. The names of the parts in this
document are a first choice. The pins of each processor board are not listed
([Roadmap](Roadmap.md) 6).
