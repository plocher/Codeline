Feature: A JMRI driver is keyed by its Kind and the device it serves
  An encoded driver, a JMRI object reached over MQTT, carries no address (ADR 0005 S4, R11; the owner, 2026-10-24).
  Its key is its Kind and the name of the device it serves. A Turnout's command and feedback symbols are one
  driver. A Mast is a device row with its IND binding.
  A driver's bus is its IOBus wire alone (ADR 0012 §4): a driver on no bus is missing, never given to the one
  processor on the sheet.
  A drawn Address is a stated field, never the key, and is reported as information (the owner, 2026-11-10).
  The functions in a key come from the pin names alone (the owner, 2026-11-11). A Turnout's M, N and R on the
  switch's M, N and R keep TURNOUT.777, one object. A Sensor's S on the switch's OCC is SENSOR.777.OCC, and on
  the pins of lock lever 777 it is SENSOR.777.WLK, .WLQ and .WLQK.
  An encoded driver without Kind has no key and is not written.

  Background: switch 777 with a JMRI Turnout, mast 784EAB with a JMRI SignalMast, and the JMRI encoding on MQTT
    Given these symbols, with no scaffolding:
      | Ref | Symbol                                       | Sheet | Value   | Role        | Kind         | Name    | Board  | Appliance | IC        |
      | RR1 | Railroad-Office:Railroad                     | /     | SPCoast | STRUCTURE   | RAILROAD     | SPCoast |        |           |           |
      | P1  | Railroad-Office:Processor                    | /X/   | Alpha   | STRUCTURE   | PROCESSOR    | Alpha   | cpNode |           |           |
      | IX1 | Railroad-Office:Interlocking                 | /X/   | X       | STRUCTURE   | INTERLOCKING | X       |        |           |           |
      | T1  | Railroad-Office:Transport-MQTT               | /X/   | MQTT    | TRANSPORT   | MQTT         | MQTT    |        |           |           |
      | E1  | Railroad-Office:Encoding-JMRI                | /X/   | JMRI    | IO_ENCODING | JMRI         | JMRI    |        |           |           |
      | D1  | Railroad-Office:Device-Switch                | /X/   | 777     | DEVICE      |              | 777     |        | switch    |           |
      | M1  | Railroad-Office:Mast                         | /X/   | 784EAB  | DEVICE      |              | 784EAB  |        | mast      |           |
      | J1  | Railroad-Office:Driver-JMRI-Turnout          | /X/   |         | IODRIVER    | TURNOUT      |         |        |           | MQTT-JMRI |
      | J2  | Railroad-Office:Driver-JMRI-Turnout-Feedback | /X/   |         | IODRIVER    | TURNOUT      |         |        |           | MQTT-JMRI |
      | J3  | Railroad-Office:Driver-JMRI-SignalMast       | /X/   |         | IODRIVER    | SIGNALMAST   |         |        |           | MQTT-JMRI |
    And these nets:
      | Net | Pins                                    |
      | n1  | IX1.Processor P1.Processor T1.Processor |
      | m   | D1.M J1.M                               |
      | n   | D1.~{N} J2.~{N}                         |
      | r   | D1.~{R} J2.~{R}                         |
      | i   | M1.IND J3.IND                           |
      | t   | E1.Transport T1.Transport               |

  Scenario: a JMRI driver is keyed by its Kind and the device it serves
    Given these nets:
      | Net | Pins                                |
      | bus | P1.IOBus J1.IOBus J2.IOBus J3.IOBus |
    When the drawing is imported
    Then no error is reported
    And processor "Alpha" has the drivers "TURNOUT.777, SIGNALMAST.784EAB"
    And the driver "TURNOUT.777" on "Alpha" is drawn by "J1, J2"
    And the file holds at "layout/processors/Alpha/drivers/TURNOUT.777":
      """
      {"given": {"IC": "MQTT-JMRI", "Kind": "TURNOUT"}}
      """
    And the file holds at "layout/processors/Alpha/drivers/SIGNALMAST.784EAB/given":
      """
      {"IC": "MQTT-JMRI", "Kind": "SIGNALMAST"}
      """
    And the file holds at "interlockings/X/devices":
      """
      [{"given": {"Appliance": "switch", "Name": "777"},
        "relations": {"bindings": {"M": {"route": "Alpha/TURNOUT.777/M", "sense": "high"},
                                   "N": {"route": "Alpha/TURNOUT.777/N", "sense": "low"},
                                   "R": {"route": "Alpha/TURNOUT.777/R", "sense": "low"}}},
        "derived": {"serves": "X:777"}},
       {"given": {"Appliance": "mast", "Name": "784EAB"},
        "relations": {"bindings": {"IND": {"route": "Alpha/SIGNALMAST.784EAB/IND", "sense": "high"}}},
        "derived": {"serves": "X:784EAB"}}]
      """
    And the file holds at "layout/ioEncodings/JMRI":
      """
      {"given": {"Kind": "JMRI"}, "relations": {"transport": "MQTT", "processor": "Alpha"}}
      """
    And no diagnostic "driver.address identity.name" is reported
    And the file is valid

  Scenario: a driver on no bus is missing, not given to the one processor on the sheet
    Given these nets:
      | Net | Pins |
    When the drawing is imported
    Then there are no keys at "layout/processors/Alpha/drivers"
    And the diagnostics "driver.bus" are:
      | Code               | On | Level   |
      | driver.bus.missing | J1 | missing |
      | driver.bus.missing | J2 | missing |
      | driver.bus.missing | J3 | missing |

  Scenario: a drawn Address is stated beside the key the wires give
    The command states an Address its feedback does not, which is the one error of this drawing.
    Given the symbol "J1" also has these fields, exactly as drawn:
      | Field   | Value |
      | Address | MT777 |
    And these nets:
      | Net | Pins                                |
      | bus | P1.IOBus J1.IOBus J2.IOBus J3.IOBus |
    When the drawing is imported
    Then processor "Alpha" has the drivers "TURNOUT.777, SIGNALMAST.784EAB"
    And the driver "TURNOUT.777" on "Alpha" is written with Address "MT777"
    And the diagnostics "driver. entity. identity. unit. binding. transport. encoding." are:
      | Code                      | On                | Level   |
      | driver.address.override   | J1                | info    |
      | entity.conflict           | J2                | error   |
      | driver.jmri.signal_system | SIGNALMAST.784EAB | missing |
      | unit.codeline.missing     | IX1               | missing |
      | binding.direction         | D1                | missing |
      | binding.direction         | D1                | missing |
      | binding.direction         | D1                | missing |
      | binding.direction         | M1                | missing |

  Scenario: a driver pin named like the device pin adds nothing, and one named otherwise reads its function
    Given the symbol "D1" also has these fields, exactly as drawn:
      | Field   | Value  |
      | Pin.M   | binary |
      | Pin.N   | binary |
      | Pin.R   | binary |
      | Pin.OCC | binary |
    And these symbols, with no scaffolding:
      | Ref | Symbol                                      | Sheet | Value | Role     | Appliance | Style | Name | IC        | Kind   | Pin.WLK | Pin.WLQ | Pin.WLQK |
      | LL  | Railroad-Office:Local-Lock                  | /X/   | 777   | DEVICE   | lever     | lock  | 777  |           |        | binary  | binary  | binary   |
      | K0  | Railroad-Office:Driver-JMRI-Sensor-Feedback | /X/   |       | IODRIVER |           |       |      | MQTT-JMRI | SENSOR |         |         |          |
      | K1  | Railroad-Office:Driver-JMRI-Sensor-Feedback | /X/   |       | IODRIVER |           |       |      | MQTT-JMRI | SENSOR |         |         |          |
      | K2  | Railroad-Office:Driver-JMRI-Sensor-Feedback | /X/   |       | IODRIVER |           |       |      | MQTT-JMRI | SENSOR |         |         |          |
      | K3  | Railroad-Office:Driver-JMRI-Sensor-Feedback | /X/   |       | IODRIVER |           |       |      | MQTT-JMRI | SENSOR |         |         |          |
    And these nets:
      | Net | Pins                                                                    |
      | bus | P1.IOBus J1.IOBus J2.IOBus J3.IOBus K0.IOBus K1.IOBus K2.IOBus K3.IOBus |
      | occ | D1.~{OCC} K0.S                                                          |
      | k   | LL.~{WLK} K1.S                                                          |
      | q   | LL.~{WLQ} K2.S                                                          |
      | qk  | LL.~{WLQK} K3.S                                                         |
    When the drawing is imported
    Then processor "Alpha" has the drivers "TURNOUT.777, SIGNALMAST.784EAB, SENSOR.777.OCC, SENSOR.777.WLK, SENSOR.777.WLQ, SENSOR.777.WLQK"
    And the driver "TURNOUT.777" on "Alpha" is drawn by "J1, J2"
    And the driver "K0" is keyed "SENSOR.777.OCC"
    And the driver "K1" is keyed "SENSOR.777.WLK"
    And the driver "K2" is keyed "SENSOR.777.WLQ"
    And the driver "K3" is keyed "SENSOR.777.WLQK"
    And no error is reported

  Scenario: an encoded driver without Kind has no key
    The Turnout's command symbol states no Kind. It is reported and is no part of any driver: the Turnout is
    drawn by its feedback symbol alone.
    Given the symbol "J1" also has these fields, exactly as drawn:
      | Field | Value   |
      | Kind  | (empty) |
    And these nets:
      | Net | Pins                                |
      | bus | P1.IOBus J1.IOBus J2.IOBus J3.IOBus |
    When the drawing is imported
    Then the diagnostics "driver.kind" are:
      | Code        | On | Level   |
      | driver.kind | J1 | missing |
    And processor "Alpha" has the drivers "TURNOUT.777, SIGNALMAST.784EAB"
    And the driver "TURNOUT.777" on "Alpha" is drawn by "J2"
    And the driver "SIGNALMAST.784EAB" on "Alpha" is drawn by "J3"
