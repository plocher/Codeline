Feature: A plate on a mast, as written
  A plate (RULE_290_G, RULE_290_R) is a POLICY whose To pin sits on a mast's SIGNAL net. Its row
  states the mast and no track side; that the mast is PERMISSIVE is the derivation's check, and
  the importer passes its finding on, on the plate's row. (ADR 0013 §5)

  Background: two automatic masts back to back on an IRJ-Signals joint, and a plate
    Given this drawing of interlocking "X":
      | Ref | Symbol                                 | Role      | Kind          | Appliance     | Name  | CP Name |
      | H1  | Railroad-Trackplan:House               | STRUCTURE | CONTROL_POINT |               |       | East    |
      | TC1 | Railroad-Trackplan:Track Circuit       | APPLIANCE |               | track_circuit | 832T  |         |
      | TC2 | Railroad-Trackplan:Track Circuit       | APPLIANCE |               | track_circuit | 834T  |         |
      | J1  | Railroad-Trackplan:IRJ-Signals         | TRACK     | IRJ_SIGNALS   |               |       |         |
      | PL1 | Railroad-Trackplan:Signal Mast Plate-G | POLICY    | RULE_290_G    |               |       |         |

  Scenario: a plate states the mast on its net and no track
    Given these symbols too:
      | Ref | Symbol                                           | Role      | Kind       | Appliance | Style  | Name  |
      | M1  | Railroad-Trackplan:Signal Mast Single PERMISSIVE | APPLIANCE | PERMISSIVE | mast      | single | 831NA |
      | M2  | Railroad-Trackplan:Signal Mast Single PERMISSIVE | APPLIANCE | PERMISSIVE | mast      | single | 832SA |
    And these nets:
      | Net | Pins                         |
      | a   | J1.A TC1.TC                  |
      | b   | J1.B TC2.TC                  |
      | sa  | J1.SIGNAL_A M1.SIGNAL        |
      | sb  | J1.SIGNAL_B M2.SIGNAL PL1.To |
    When the drawing is imported
    Then no error is reported
    And the file holds at "interlockings/X/track/policies":
      """
      [{"given": {"Kind": "RULE_290_G"}, "relations": {"mast": "X:832SA"}}]
      """
    And no diagnostic "plate joint track" is reported
    And the file holds at "interlockings/X/track/joints[J1]/relations":
      """
      {"A": ["X:832T.TC"], "B": ["X:834T.TC"], "masts": {"A": "X:831NA", "B": "X:832SA"}}
      """
    And the file holds at "interlockings/X/appliances/832T/relations/TC":
      """
      ["<J1.A>"]
      """
    And the file holds at "interlockings/X/appliances/834T/relations/TC":
      """
      ["<J1.B>"]
      """
    And the file is valid

  Scenario: a plate on no mast states no relation, and is an error on its row
    Given these symbols too:
      | Ref | Symbol                                           | Role      | Kind       | Appliance | Style  | Name  |
      | M1  | Railroad-Trackplan:Signal Mast Single PERMISSIVE | APPLIANCE | PERMISSIVE | mast      | single | 831NA |
      | M2  | Railroad-Trackplan:Signal Mast Single PERMISSIVE | APPLIANCE | PERMISSIVE | mast      | single | 832SA |
    And these nets:
      | Net | Pins                  |
      | a   | J1.A TC1.TC           |
      | b   | J1.B TC2.TC           |
      | sa  | J1.SIGNAL_A M1.SIGNAL |
      | sb  | J1.SIGNAL_B M2.SIGNAL |
      | x   | PL1.To TC2.TC         |
    When the drawing is imported
    Then the diagnostics "plate" are:
      | Code       | On    | Level |
      | plate.mast | <PL1> | error |
    And the file holds nothing at "interlockings/X/track/policies[PL1]/relations"

  Scenario: a plate on a controlled mast is an error on its row
    Given these symbols too:
      | Ref | Symbol                                           | Role      | Kind       | Appliance | Style  | Name  |
      | M1  | Railroad-Trackplan:Signal Mast Single PERMISSIVE | APPLIANCE | PERMISSIVE | mast      | single | 831NA |
      | M2  | Railroad-Trackplan:Signal Mast Single PERMISSIVE | APPLIANCE | CONTROLLED | mast      | single | 832SA |
    And these nets:
      | Net | Pins                         |
      | a   | J1.A TC1.TC                  |
      | b   | J1.B TC2.TC                  |
      | sa  | J1.SIGNAL_A M1.SIGNAL        |
      | sb  | J1.SIGNAL_B M2.SIGNAL PL1.To |
    When the drawing is imported
    Then the diagnostics "plate" are:
      | Code       | On    | Level |
      | plate.mast | <PL1> | error |
