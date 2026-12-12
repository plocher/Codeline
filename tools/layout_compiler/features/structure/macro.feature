Feature: A macro in a field is replaced by the field of the one symbol in scope that it names
  A field may hold a macro, <Role:Kind:Field>. It is replaced by that field of the one symbol of that Role and
  Kind in scope, and the file states the result.
  Two such symbols in scope are an error: the macro does not choose. A macro that names a field its symbol does
  not have is an error.

  Background:
    Given these symbols, with no scaffolding:
      | Ref | Symbol                       | Sheet | Value   | Role      | Kind         | Name    | Board  |
      | RR1 | Railroad-Office:Railroad     | /     | SPCoast | STRUCTURE | RAILROAD     | SPCoast |        |
      | P1  | Railroad-Office:Processor    | /X/   | Alpha   | STRUCTURE | PROCESSOR    | Alpha   | cpNode |
      | IX1 | Railroad-Office:Interlocking | /X/   | X       | STRUCTURE | INTERLOCKING | X       |        |
    And these nets:
      | Net | Pins                       |
      | n1  | IX1.Processor P1.Processor |

  Scenario: a macro expands in scope
    Given these symbols, with no scaffolding:
      | Ref | Symbol                       | Sheet | Value | Role              | Kind | Name | Topic                                  |
      | E1  | Railroad-Office:Encoding-AAR | /     | AAR   | CODELINE_ENCODING | AAR  | AAR  | ctc/<STRUCTURE:RAILROAD:Name>/codeline/ |
    When the drawing is imported
    Then the file holds at "layout/codelines/AAR/given":
      """
      {"Kind": "AAR", "Topic": "ctc/SPCoast/codeline/"}
      """
    And no diagnostic "macro." is reported

  Scenario: a macro with two in scope is an error
    Given these symbols, with no scaffolding:
      | Ref | Symbol                       | Sheet | Value | Role              | Kind     | Name  | Topic                                  |
      | RR2 | Railroad-Office:Railroad     | /     | Other | STRUCTURE         | RAILROAD | Other |                                        |
      | E1  | Railroad-Office:Encoding-AAR | /     | AAR   | CODELINE_ENCODING | AAR      | AAR   | ctc/<STRUCTURE:RAILROAD:Name>/codeline/ |
    When the drawing is imported
    Then the diagnostics "macro." are:
      | Code        | On | Level |
      | macro.scope | E1 | error |

  Scenario: a macro names a missing field
    Given these symbols, with no scaffolding:
      | Ref | Symbol                       | Sheet | Value | Role              | Kind | Name | Topic                     |
      | E1  | Railroad-Office:Encoding-AAR | /     | AAR   | CODELINE_ENCODING | AAR  | AAR  | <STRUCTURE:RAILROAD:Nope> |
    When the drawing is imported
    Then the diagnostics "macro." are:
      | Code        | On | Level |
      | macro.field | E1 | error |
