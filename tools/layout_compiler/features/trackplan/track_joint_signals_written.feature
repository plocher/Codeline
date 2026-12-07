Feature: A joint with a mast on each side, as written
  IRJ_SIGNALS joins the joints. Its sides keep their names A and B; SIGNAL_A and SIGNAL_B carry its
  masts, stated as relations.masts, and are no track pins. Nothing is read from rotation.
  What each mast governs and approaches is derived from these facts, and the model's feature of the
  same rule states it. (ADR 0013 §6)

  Background: signal location 831/832 in a block, 832T on side A and 834T on side B
    Given this drawing of interlocking "X":
      | Ref | Symbol                                           | Role      | Kind          | Appliance     | Style  | Name  | CP Name |
      | H1  | Railroad-Trackplan:House                         | STRUCTURE | CONTROL_POINT |               |        |       | East    |
      | TC1 | Railroad-Trackplan:Track Circuit                 | APPLIANCE |               | track_circuit |        | 832T  |         |
      | TC2 | Railroad-Trackplan:Track Circuit                 | APPLIANCE |               | track_circuit |        | 834T  |         |
      | J1  | Railroad-Trackplan:IRJ-Signals                   | TRACK     | IRJ_SIGNALS   |               |        |       |         |
      | M1  | Railroad-Trackplan:Signal Mast Single PERMISSIVE | APPLIANCE | PERMISSIVE    | mast          | single | 831NA |         |
      | M2  | Railroad-Trackplan:Signal Mast Single PERMISSIVE | APPLIANCE | PERMISSIVE    | mast          | single | 832SA |         |

  Scenario: a double joint states a mast on each side, and its sides are A and B
    The masts are reported for their field devices, which this drawing does not have (issue #80);
    nothing is reported about the joint.
    Given these nets:
      | Net | Pins                  |
      | a   | J1.A TC1.TC           |
      | b   | J1.B TC2.TC           |
      | sa  | J1.SIGNAL_A M1.SIGNAL |
      | sb  | J1.SIGNAL_B M2.SIGNAL |
    When the drawing is imported
    Then no error is reported
    And the file holds at "interlockings/X/track/joints[J1]/given":
      """
      {"Kind": "IRJ_SIGNALS"}
      """
    And the file holds at "interlockings/X/track/joints[J1]/relations":
      """
      {"A": ["X:832T.TC"], "B": ["X:834T.TC"], "masts": {"A": "X:831NA", "B": "X:832SA"}}
      """
    And the diagnostics "joint track.kind mast" are:
      | Code        | On    |
      | mast.device | 831NA |
      | mast.device | 832SA |
    And the file is valid

  Scenario: two masts on one SIGNAL pin are an error on the joint, and it states no masts
    Given these nets:
      | Net | Pins                            |
      | a   | J1.A TC1.TC                     |
      | b   | J1.B TC2.TC                     |
      | sa  | J1.SIGNAL_A M1.SIGNAL M2.SIGNAL |
    When the drawing is imported
    Then the diagnostics "joint" are:
      | Code        | On | Level |
      | joint.masts | J1 | error |
    And the file holds nothing at "interlockings/X/track/joints[J1]/relations/masts"

  Scenario: a SIGNAL pin with no mast is absent from the masts, and nothing is reported about the joint
    Given these nets:
      | Net | Pins                  |
      | a   | J1.A TC1.TC           |
      | b   | J1.B TC2.TC           |
      | sa  | J1.SIGNAL_A M1.SIGNAL |
    When the drawing is imported
    Then no diagnostic "joint" is reported
    And the file holds at "interlockings/X/track/joints[J1]/relations/masts":
      """
      {"A": "X:831NA"}
      """
