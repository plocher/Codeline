Feature: An appliance's fields are written as drawn
  Every field a symbol states lands in the appliance's given as drawn. A field nothing reads is kept, never dropped
  (the owner, 2026-10-26; ADR 0011 §2). A Milepost is a number. An empty token field says there is deliberately no
  token; an absent one is not done yet (ADR 0008 §4.7): an empty Indication is stated, and any other empty field is
  absent.

  Scenario: an appliance states its milepost
    A Milepost that is not a number is an error on its symbol.
    Given this drawing of interlocking "X":
      | Ref | Symbol                       | Role      | Kind          | Appliance | Name | CP Name | Milepost |
      | H1  | Railroad-Trackplan:House     | STRUCTURE | CONTROL_POINT |           |      | East    |          |
      | L1  | Railroad-Trackplan:AUXILIARY | APPLIANCE |               | lamp      | HBA  |         | 83.4     |
      | L2  | Railroad-Trackplan:AUXILIARY | APPLIANCE |               | lamp      | NFLK |         | north    |
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/HBA":
      """
      {"given": {"Appliance": "lamp", "Milepost": "83.4"},
       "derived": {"controlPoint": "X:East"}}
      """
    And the diagnostics "milepost" are:
      | Code            | On | Level |
      | milepost.number | L2 | error |

  Scenario: every stated field lands in given as drawn
    Given this drawing of interlocking "X":
      | Ref | Symbol                       | Role      | Kind          | Appliance | Name | CP Name | Display       | Column |
      | H1  | Railroad-Trackplan:House     | STRUCTURE | CONTROL_POINT |           |      | East    |               |        |
      | L1  | Railroad-Trackplan:AUXILIARY | APPLIANCE |               | lamp      | NFLK |         | North flasher | 7      |
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/NFLK/given":
      """
      {"Appliance": "lamp", "Display": "North flasher", "Column": "7"}
      """

  Scenario: an empty Indication is stated and any other empty field is absent
    Given this drawing of interlocking "X":
      | Ref | Symbol                       | Role      | Kind          | Appliance | Name | CP Name |
      | H1  | Railroad-Trackplan:House     | STRUCTURE | CONTROL_POINT |           |      | East    |
      | L1  | Railroad-Trackplan:AUXILIARY | APPLIANCE |               | lamp      | HBA  |         |
      | L2  | Railroad-Trackplan:AUXILIARY | APPLIANCE |               | lamp      | NFL  |         |
    And the symbol "L1" is drawn with the field Indication left empty
    And the symbol "L1" is drawn with the field Milepost left empty
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/HBA/given":
      """
      {"Appliance": "lamp", "Indication": ""}
      """
    And the file holds at "interlockings/X/appliances/NFL/given":
      """
      {"Appliance": "lamp"}
      """
