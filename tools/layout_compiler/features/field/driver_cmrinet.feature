Feature: A CMRInet node and its bits are told apart by Kind
  A CMRI driver's Kind says what it is (the owner, 2026-10-30). Kind NODE is the node, keyed by its Address, on
  its transport. Kind IB or OB is a bit of the node whose bus it is on, keyed IB.n or OB.n by its Kind and Bit,
  never by the pin's electrical type, which the drawing here leaves unstated. NodeType is an ordinary setting.
  A CMRI driver with no Kind, or one other than NODE, IB or OB, is neither the node nor a bit: it is missing and
  not written. A bit without Bit has no key: it is missing and not written.

  Background: a CMRInet transport wired to Alpha, and node 30 on it
    Given these symbols, with no scaffolding:
      | Ref | Symbol                              | Sheet | Value   | Role      | Kind         | Name    | Board  | IC   | Address | NodeType | InputBytes | OutputBytes |
      | RR1 | Railroad-Office:Railroad            | /     | SPCoast | STRUCTURE | RAILROAD     | SPCoast |        |      |         |          |            |             |
      | P1  | Railroad-Office:Processor           | /X/   | Alpha   | STRUCTURE | PROCESSOR    | Alpha   | cpNode |      |         |          |            |             |
      | IX1 | Railroad-Office:Interlocking        | /X/   | X       | STRUCTURE | INTERLOCKING | X       |        |      |         |          |            |             |
      | T1  | Railroad-Office:Transport-CMRInet   | /X/   | CMRInet | TRANSPORT | CMRI         | CMRInet |        |      |         |          |            |             |
      | N1  | Railroad-Office:Driver-CMRInet-Node | /X/   |         | IODRIVER  | NODE         |         |        | CMRI | 30      | C        | 2          | 3           |
    And these nets:
      | Net | Pins                                    |
      | n1  | IX1.Processor P1.Processor T1.Processor |
      | t   | N1.Transport T1.Transport               |

  Scenario: a CMRInet node and its bits are told apart by Kind
    Given these symbols, with no scaffolding:
      | Ref | Symbol                            | Sheet | Role     | IC   | Kind | Bit |
      | B1  | Railroad-Office:Driver-CMRInet-IB | /X/   | IODRIVER | CMRI | IB   | 3   |
      | B2  | Railroad-Office:Driver-CMRInet-OB | /X/   | IODRIVER | CMRI | OB   | 3   |
      | B3  | Railroad-Office:Driver-CMRInet-OB | /X/   | IODRIVER | CMRI | OB   | 17  |
    And these nets:
      | Net | Pins                                |
      | bus | N1.IOBus B1.IOBus B2.IOBus B3.IOBus |
    When the drawing is imported
    Then no error is reported
    And the file holds at "layout/transports/CMRInet/nodes":
      """
      {"30": {"given": {"IC": "CMRI", "Kind": "NODE", "NodeType": "C", "InputBytes": "2", "OutputBytes": "3"},
              "bits": {"IB.3":  {"given": {"IC": "CMRI", "Kind": "IB", "Bit": "3"}},
                       "OB.3":  {"given": {"IC": "CMRI", "Kind": "OB", "Bit": "3"}},
                       "OB.17": {"given": {"IC": "CMRI", "Kind": "OB", "Bit": "17"}}}}}
      """
    And the file is valid

  Scenario: a CMRInet bit with no Kind, or a Kind that is neither IB nor OB, is missing and not written
    Given these symbols, with no scaffolding:
      | Ref | Symbol                                | Sheet | Role     | IC   | Kind   | Bit |
      | B1  | Railroad-Office:Driver-CMRInet-IB     | /X/   | IODRIVER | CMRI |        | 3   |
      | B2  | Railroad-Office:Driver-CMRInet-SENSOR | /X/   | IODRIVER | CMRI | SENSOR | 4   |
      | B3  | Railroad-Office:Driver-CMRInet-IB     | /X/   | IODRIVER | CMRI | IB     | 5   |
    And these nets:
      | Net | Pins                                |
      | bus | N1.IOBus B1.IOBus B2.IOBus B3.IOBus |
    When the drawing is imported
    Then the diagnostics "driver.kind" are:
      | Code        | On                                  | Level   |
      | driver.kind | Railroad-Office:Driver-CMRInet-IB() | missing |
      | driver.kind | B2                                  | missing |
    And the keys at "layout/transports/CMRInet/nodes/30/bits" are "IB.5"

  Scenario: a CMRInet node whose Kind is empty is missing and not written
    Given the symbol "N1" also has these fields, exactly as drawn:
      | Field | Value   |
      | Kind  | (empty) |
    And these symbols, with no scaffolding:
      | Ref | Symbol                            | Sheet | Role     | IC   | Kind | Bit |
      | B1  | Railroad-Office:Driver-CMRInet-IB | /X/   | IODRIVER | CMRI | IB   | 3   |
    And these nets:
      | Net | Pins              |
      | bus | N1.IOBus B1.IOBus |
    When the drawing is imported
    Then the diagnostics "driver.kind" are:
      | Code        | On | Level   |
      | driver.kind | N1 | missing |
    And there are no keys at "layout/transports/CMRInet/nodes"

  Scenario: a CMRInet bit without Bit has no key
    Given these symbols, with no scaffolding:
      | Ref | Symbol                            | Sheet | Role     | IC   | Kind | Bit |
      | B1  | Railroad-Office:Driver-CMRInet-IB | /X/   | IODRIVER | CMRI | IB   |     |
      | B2  | Railroad-Office:Driver-CMRInet-OB | /X/   | IODRIVER | CMRI | OB   | 1   |
    And these nets:
      | Net | Pins                       |
      | bus | N1.IOBus B1.IOBus B2.IOBus |
    When the drawing is imported
    Then the diagnostics "bit.number" are:
      | Code       | On | Level   |
      | bit.number | B1 | missing |
    And the keys at "layout/transports/CMRInet/nodes/30/bits" are "OB.1"
