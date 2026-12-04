# Issue for `plocher/FieldUnit-Subdivision` (and the symbol library in `plocher/Railroad`)

Status: filed on 2026-12-04 as https://github.com/plocher/FieldUnit-Subdivision/issues/159,
with a note that the evaluator might split the flavor (items 1 to 4) from the mast
bindings (item 5). This file is the text as filed; the issue is where it changes from now.

**Title:** The layout file loses the flavor of a PCA9685 board (servo driver or LED PWM driver)

**Owner's point (2026-12-04).** A servo needs a PCA9685 of the servo driver flavor, not the
LED PWM flavor. This is primarily a model check. A generator or runtime check is only a
backup, and it must end in a factory error. That the layout file states only `IC: PCA9685`
is a gap. At Sargent, `0x26` is a PWM LED board and `0x27` is a servo board.

**What the drawings say today.** The library has two symbols, and the sheets use the
right one in each place:

| Symbol | What tells it apart | On the sheets |
| :--- | :--- | :--- |
| `Railroad-HardwareIO:Driver-I2C-PCA9685-Servo` | `min_us`, `max_us`; every `Pin.xx` = `position`; description "A lamp on it is refused." | Sargent `0x27`, GilroyInterchange |
| `Railroad-HardwareIO:Driver-I2C-PCA9685-PWM` | `frequency_hz`; every `Pin.xx` = `level`; description "A servo on it is refused." | Sargent `0x26`, GilroyCalTrain, GilroyInterchange |

Both carry `Role` = `IODRIVER` and `IC` = `PCA9685`. No single attribute states the
flavor. It can be read only from the symbol's name, from which of `min_us` / `max_us` /
`frequency_hz` exist, or from the sixteen `Pin.xx` values.

**What reaches the layout file.** Only the IC:

```text
layout.processors.Sargent.drivers."0x26"   { "given": { "IC": "PCA9685" } }
layout.processors.Sargent.drivers."0x27"   { "given": { "IC": "PCA9685" } }
```

`min_us`, `max_us` and `frequency_hz` are empty on every instance and are dropped. The
`Pin.xx` kinds and the symbol name are not exported. So the two boards are the same in
the model, and "A servo on it is refused" cannot be checked by anything that reads the
layout file.

**Asked for.**

1. `Kind` on the two symbols, preset in the library (owner's decision, 2026-12-04):
   `Kind` = `SERVO` on `Driver-I2C-PCA9685-Servo` and `Kind` = `PWM` on
   `Driver-I2C-PCA9685-PWM`. `Kind` is retired on other symbols but not on a driver
   (`KIND_ROLES` in `tools/contract/lint_symbol_fields.py`): the CMRInet drivers
   (`IB`, `OB`, `NODE`) and the JMRI drivers (`LIGHT`, `SENSOR`, `TURNOUT`, `SIGNALMAST`)
   already state their class this way. A compound `IC` (`PCA9685-servo`) was considered
   and not taken: `IC` would stop naming the chip.
2. The importer writes it to `given` of the driver, beside `IC`.
3. The model check, in the importer: a binding of a servo (a switch's `M`) to a board
   that is not `SERVO`, and a binding of a lamp or any level output to a board that is
   not `PWM`, are errors. The `Pin.xx` kinds (`position`, `level`) already say what each
   pin gives; the check can be stated on them.
4. If the board's settings matter to a consumer (`min_us`, `max_us`, `frequency_hz`),
   export them with their defaults when the sheet leaves them empty, or say that an
   empty value means the driver's default.

5. The importer exports what a mast's heads are bound to: the encoder of each head (its
   `Kind`) and the driver pins behind it, as `relations.bindings` do for a switch machine.
   Without it nothing downstream can drive a real mast, and the check of item 3 has no
   level outputs to check.

**What Codeline does until then (commit `097868d`).** A backup only:

- `tools/station_file.py` takes the flavor from what is bound to the board (stopgap
  `chip.flavor`): a switch motor makes it `servo`, anything else `led`, both on one board
  is a problem. It writes the flavor in the station file's `chip` record.
- The host's factory refuses a servo on a PCA9685 that is `led` or of no declared flavor.
- The weakness: the flavor is inferred from the bindings. A servo drawn by mistake on an
  LED board that carries nothing else in that station passes.
- Sargent `0x26` gets no flavor at all, although the sheet binds four masts to it
  (owner, 2026-12-04). The sheet places `Exp2` (`0x26`) as four units and wires them to
  the mast heads through encoders (`Encoder-RYG`, `Encoder-RGB`, `Encoder-3MUX2A`). None
  of that reaches the layout file: a `head` and a `mast` device carry no
  `relations.bindings`, and no encoder is exported. So the layout file shows a board with
  nothing on it. This is a second, larger gap than the flavor: see "Asked for" 5.

**Effect on Codeline when this is fixed.** `tools/station_file.py` reads the flavor from
`given`, the stopgap `chip.flavor` is removed, and the inference from the bindings stays
only as a cross-check.

**Open.**

- `Driver-GPIO-Digital` and `Driver-GPIO-Pixel` have the same gap: one `IC` (`GPIO`), no
  `Kind`. The draft author's proposal, not yet the owner's: `Kind` = `DIGITAL` | `PIXEL`.
- Whether the importer already writes `given.Kind` for the CMRInet and JMRI drivers (not
  checked).
