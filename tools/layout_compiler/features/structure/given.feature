Feature: Every field a symbol states is written as given
  A symbol's given is every field the person stated, as KiCad states it (ADR 0011 §2; the relation table's D1, D2,
  D21). Not stated: Role, KiCad's housekeeping (Reference, Value, Footprint, Datasheet, Description, Sheetname,
  Sheetfile, ki_*), the library's Pin.* contract, the field that is the entity's key, and a field that is empty or
  KiCad's "~". Every other field is written, whether or not any reader consumes it.
  A row without identity, a device, keeps its Name.
  One empty field is a statement (the owner, 2026-10-28): a desk lever's empty Control.<pin> or Indication.<pin>
  says the pin binds no token, so it is written as "". An absent one means not done yet. Every other empty field
  is still not stated.
  A Processor field is no longer a second form of the Processor wire (ADR 0012 §4): it stays in given as drawn,
  nothing reads it, and the anchor is the wire's.

  Background:
    Given these symbols, with no scaffolding:
      | Ref | Symbol                       | Sheet | Value   | Role      | Kind         | Name    | Board  |
      | RR1 | Railroad-Office:Railroad     | /     | SPCoast | STRUCTURE | RAILROAD     | SPCoast |        |
      | P1  | Railroad-Office:Processor    | /X/   | Alpha   | STRUCTURE | PROCESSOR    | Alpha   | cpNode |
      | IX1 | Railroad-Office:Interlocking | /X/   | X       | STRUCTURE | INTERLOCKING | X       |        |

  Scenario: given is every stated field less Role, housekeeping, the pin contract, the key and empty fields
    Given these symbols, with no scaffolding:
      | Ref | Symbol                         | Sheet | Value | Role      | Kind | Name | Broker        | Reference | Datasheet | Description | Sheetname | Sheetfile   | ki_keywords | Pin.Processor | Retain |
      | T1  | Railroad-Office:Transport-MQTT | /X/   | MQTT  | TRANSPORT | MQTT | MQTT | 10.0.0.1:1883 | T1        | ~         | A broker    | X         | x.kicad_sch | mqtt        | IN            | yes    |
    And the symbol "T1" also has these fields, exactly as drawn:
      | Field     | Value   |
      | Value     | MQTT    |
      | Footprint | (empty) |
      | Spare     | (space) |
    And these nets:
      | Net | Pins                                    |
      | n1  | IX1.Processor P1.Processor T1.Processor |
    When the drawing is imported
    Then the file holds at "layout/transports/MQTT/given":
      """
      {"Kind": "MQTT", "Broker": "10.0.0.1:1883", "Retain": "yes"}
      """

  Scenario: a house is keyed by its CP Name, which is not written again in its given
    Given these symbols, with no scaffolding:
      | Ref | Symbol                | Sheet | Role      | Kind          | CP Name | Milepost |
      | H1  | Railroad-Office:House | /X/   | STRUCTURE | CONTROL_POINT | East    | 81.3     |
    And these nets:
      | Net | Pins                       |
      | n1  | IX1.Processor P1.Processor |
    When the drawing is imported
    Then the file holds at "interlockings/X/houses":
      """
      {"East": {"given": {"Kind": "CONTROL_POINT", "Milepost": "81.3"}}}
      """

  Scenario: a driver is keyed by its Address, which is not written again in its given
    Given these symbols, with no scaffolding:
      | Ref | Symbol                   | Sheet | Role     | IC       | Address | frequency_hz |
      | U1  | Railroad-Office:MCP23017 | /X/   | IODRIVER | MCP23017 | 0x20    | 50           |
    And these nets:
      | Net | Pins                       |
      | n1  | IX1.Processor P1.Processor |
      | bus | P1.IOBus U1.IOBus          |
    When the drawing is imported
    Then the file holds at "layout/processors/Alpha/drivers":
      """
      {"0x20": {"given": {"IC": "MCP23017", "frequency_hz": "50"}}}
      """

  Scenario: a desk lever keeps its Name, and its empty per-pin token is stated
    Given these symbols, with no scaffolding:
      | Ref | Symbol                     | Sheet | Value | Role        | Appliance | Style | Name | Control.WLS | Indication.WLK |
      | OU1 | Railroad-Office:OfficeUnit | /     | Desk  | OFFICE_UNIT |           | US&S  | Desk |             |                |
      | L1  | Railroad-Office:PanelLock  | /     | 835   | PANEL       | lever     | lock  | 835  | 835WLS      | !835WLK        |
    And the symbol "L1" also has these fields, exactly as drawn:
      | Field           | Value   |
      | Spare           | (empty) |
      | Control.UNUSED  | (empty) |
      | Indication.WLQK | ~       |
    And these nets:
      | Net | Pins                       |
      | n1  | IX1.Processor P1.Processor |
    When the drawing is imported
    Then the file holds at "officeUnits/Desk/devices":
      """
      [{"given": {"Appliance": "lever", "Style": "lock", "Name": "835", "Control.UNUSED": "",
                  "Control.WLS": "835WLS", "Indication.WLK": "!835WLK", "Indication.WLQK": ""}}]
      """
    And the file is valid

  Scenario: a Processor field is given and read by nothing
    A transport wired to Beta whose Processor field says Beta, beside an interlocking wired to Alpha: the field is
    written as drawn and the anchor is the wire's.
    Given these symbols, with no scaffolding:
      | Ref | Symbol                         | Sheet | Value | Role      | Kind      | Name | Board  | Processor |
      | P2  | Railroad-Office:Processor      | /X/   | Beta  | STRUCTURE | PROCESSOR | Beta | cpNode |           |
      | T1  | Railroad-Office:Transport-MQTT | /X/   | MQTT  | TRANSPORT | MQTT      | MQTT |        | Beta      |
    And these nets:
      | Net | Pins                       |
      | n1  | IX1.Processor P1.Processor |
      | n2  | T1.Processor P2.Processor  |
    When the drawing is imported
    Then the file holds at "layout/transports/MQTT":
      """
      {"given": {"Kind": "MQTT", "Processor": "Beta"}, "relations": {"anchors": ["Beta"]}}
      """
    And no error is reported
