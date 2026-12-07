Feature: An interlocking's processor is the one its wire reaches
  An interlocking's field unit runs on a processor. The drawing states which by a wire from the interlocking's
  Processor pin to the processor's.
  The wire alone states it (ADR 0012 §4): "the one Processor on the sheet" is retired. Without the wire the
  relation is missing, never guessed, whether the sheet holds one processor or two.
  The file written from the smallest such drawing is a valid Layout Data Model File.

  Background:
    Given these symbols, with no scaffolding:
      | Ref | Symbol                       | Sheet | Value   | Role      | Kind         | Name    | Board  |
      | RR1 | Railroad-Office:Railroad     | /     | SPCoast | STRUCTURE | RAILROAD     | SPCoast |        |
      | P1  | Railroad-Office:Processor    | /X/   | Alpha   | STRUCTURE | PROCESSOR    | Alpha   | cpNode |
      | IX1 | Railroad-Office:Interlocking | /X/   | X       | STRUCTURE | INTERLOCKING | X       |        |

  Scenario: the wire states the processor, and the file written is valid
    Given these nets:
      | Net | Pins                       |
      | n1  | IX1.Processor P1.Processor |
    When the drawing is imported
    Then the file holds at "interlockings/X":
      """
      {"given": {"Kind": "INTERLOCKING"}, "relations": {"processor": "Alpha"}}
      """
    And no error is reported
    And no diagnostic "unit.processor" is reported
    And the file is valid

  Scenario: the wire decides when two processors share the sheet
    Given these symbols, with no scaffolding:
      | Ref | Symbol                    | Sheet | Value | Role      | Kind      | Name | Board  |
      | P2  | Railroad-Office:Processor | /X/   | Beta  | STRUCTURE | PROCESSOR | Beta | cpNode |
    And these nets:
      | Net | Pins                       |
      | n1  | IX1.Processor P1.Processor |
    When the drawing is imported
    Then the file holds at "interlockings/X/relations":
      """
      {"processor": "Alpha"}
      """
    And the keys at "layout/processors" are "Alpha Beta"
    And no diagnostic "unit.processor.missing" is reported

  Scenario: no wire is missing even with one processor on the sheet
    Given these nets:
      | Net | Pins |
    When the drawing is imported
    Then the diagnostics "unit.processor" are:
      | Code                   | On  | Level   |
      | unit.processor.missing | IX1 | missing |
    And the file holds nothing at "interlockings/X/relations"
    And the file holds at "interlockings/X":
      """
      {"given": {"Kind": "INTERLOCKING"}}
      """

  Scenario: no wire is missing with two processors on the sheet
    Given these symbols, with no scaffolding:
      | Ref | Symbol                    | Sheet | Value | Role      | Kind      | Name | Board  |
      | P2  | Railroad-Office:Processor | /X/   | Beta  | STRUCTURE | PROCESSOR | Beta | cpNode |
    And these nets:
      | Net | Pins |
    When the drawing is imported
    Then the diagnostics "unit.processor" are:
      | Code                   | On  | Level   |
      | unit.processor.missing | IX1 | missing |
    And the file holds nothing at "interlockings/X/relations"
