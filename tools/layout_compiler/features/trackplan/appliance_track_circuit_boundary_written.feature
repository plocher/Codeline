Feature: A boundary track circuit, as written
  A boundary track circuit is a detector at a joint, Appliance track_circuit with Style boundary,
  its A and B on the two nets there. It is an appliance with relations.A and .B; it names no
  circuit (the marker on each net does). What it counts toward is derived, and the model's
  feature of the same rule states it. (ADR 0013 §10)

  Background: a detector at signal location 831/832, between 832T and 834T
    Given this drawing of interlocking "X":
      | Ref | Symbol                                           | Role      | Kind          | Appliance     | Style    | Name  | CP Name | Indication |
      | H1  | Railroad-Trackplan:House                         | STRUCTURE | CONTROL_POINT |               |          |       | East    |            |
      | TC1 | Railroad-Trackplan:Track Circuit                 | APPLIANCE |               | track_circuit |          | 832T  |         |            |
      | J1  | Railroad-Trackplan:IRJ-Signals                   | TRACK     | IRJ_SIGNALS   |               |          |       |         |            |
      | M1  | Railroad-Trackplan:Signal Mast Single PERMISSIVE | APPLIANCE | PERMISSIVE    | mast          | single   | 831NA |         |            |
      | M2  | Railroad-Trackplan:Signal Mast Single PERMISSIVE | APPLIANCE | PERMISSIVE    | mast          | single   | 832SA |         |            |
      | TC3 | Railroad-Trackplan:Track Circuit IR Boundary     | APPLIANCE |               | track_circuit | boundary | 833T  |         | 833TK      |

  Scenario: a boundary is an appliance on the two nets at its joint and names no circuit
    Its control point is the one house of the interlocking, as for any appliance that states none.
    Given these symbols too:
      | Ref | Symbol                           | Role      | Appliance     | Name |
      | TC2 | Railroad-Trackplan:Track Circuit | APPLIANCE | track_circuit | 834T |
    And these nets:
      | Net | Pins                  |
      | a   | J1.A TC1.TC TC3.A     |
      | b   | J1.B TC2.TC TC3.B     |
      | sa  | J1.SIGNAL_A M1.SIGNAL |
      | sb  | J1.SIGNAL_B M2.SIGNAL |
    When the drawing is imported
    Then no error is reported
    And the file holds at "interlockings/X/appliances/833T":
      """
      {"given": {"Appliance": "track_circuit", "Style": "boundary", "Indication": "833TK"},
       "relations": {"A": ["<J1.A>", "X:832T.TC"], "B": ["<J1.B>", "X:834T.TC"]},
       "derived": {"circuits": {"A": "X:832T", "B": "X:834T"}, "controlPoint": "X:East"}}
      """
    And the file holds at "interlockings/X/track/joints[J1]/relations/A":
      """
      ["X:832T.TC", "X:833T.A"]
      """
    And no diagnostic "circuit track" is reported
    And the file is valid

  Scenario: a boundary with no marker on a side names the joint alone there
    That the side is then dark, and not named for the boundary, is the model's
    (appliance_track_circuit_boundary.feature there).
    Given these nets:
      | Net | Pins                  |
      | a   | J1.A TC1.TC TC3.A     |
      | b   | J1.B TC3.B            |
      | sa  | J1.SIGNAL_A M1.SIGNAL |
      | sb  | J1.SIGNAL_B M2.SIGNAL |
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/833T/relations":
      """
      {"A": ["<J1.A>", "X:832T.TC"], "B": ["<J1.B>"]}
      """
    And no diagnostic "circuit" is reported

  Scenario: both pins of a boundary on one wire are shorted, and nothing else is
    Given these symbols too:
      | Ref | Symbol                           | Role      | Appliance     | Name |
      | TC2 | Railroad-Trackplan:Track Circuit | APPLIANCE | track_circuit | 834T |
    And these nets:
      | Net | Pins                    |
      | a   | J1.A TC1.TC TC3.A TC3.B |
      | b   | J1.B TC2.TC             |
      | sa  | J1.SIGNAL_A M1.SIGNAL   |
      | sb  | J1.SIGNAL_B M2.SIGNAL   |
    When the drawing is imported
    Then the diagnostics "track.shorted" are:
      | Code          | On  | Level |
      | track.shorted | TC3 | error |
