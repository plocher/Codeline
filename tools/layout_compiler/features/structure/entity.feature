Feature: An entity is one thing with one name, however often it is drawn
  One entity placed twice states one given: each placement's fields are merged, and two placements that state one
  field differently are an error.
  A symbol's name is its key field. The Value fallback is gone (the owner, 2026-10-25): a symbol without its key
  is reported and not written, never named by its KiCad value.

  Background:
    Given these symbols, with no scaffolding:
      | Ref | Symbol                       | Sheet | Value   | Role      | Kind         | Name    | Board  |
      | RR1 | Railroad-Office:Railroad     | /     | SPCoast | STRUCTURE | RAILROAD     | SPCoast |        |
      | P1  | Railroad-Office:Processor    | /X/   | Alpha   | STRUCTURE | PROCESSOR    | Alpha   | cpNode |
      | IX1 | Railroad-Office:Interlocking | /X/   | X       | STRUCTURE | INTERLOCKING | X       |        |
    And these nets:
      | Net | Pins                       |
      | n1  | IX1.Processor P1.Processor |

  Scenario: one entity placed twice with two values of one field is a conflict, and the only error
    Given these symbols, with no scaffolding:
      | Ref | Symbol                         | Sheet | Value | Role      | Kind | Name | Broker |
      | T1  | Railroad-Office:Transport-MQTT | /X/   | MQTT  | TRANSPORT | MQTT | MQTT | a      |
      | T2  | Railroad-Office:Transport-MQTT | /     | MQTT  | TRANSPORT | MQTT | MQTT | b      |
    When the drawing is imported
    Then the diagnostics "entity. transport. unit. railroad. identity." are:
      | Code                     | On  | Level   |
      | entity.conflict          | T1  | error   |
      | transport.anchor.missing | T1  | missing |
      | transport.anchor.missing | T2  | missing |
      | unit.codeline.missing    | IX1 | missing |
    And the keys at "layout/transports" are "MQTT"

  Scenario: a symbol without Name is unnamed, never its value
    Given these symbols, with no scaffolding:
      | Ref | Symbol                     | Sheet | Value | Role        | Style |
      | OU1 | Railroad-Office:OfficeUnit | /     | Desk  | OFFICE_UNIT | US&S  |
    When the drawing is imported
    Then the diagnostics "identity.name entity.name" are:
      | Code          | On  | Level   |
      | identity.name | OU1 | missing |
      | entity.name   | OU1 | missing |
    And there are no keys at "officeUnits"
