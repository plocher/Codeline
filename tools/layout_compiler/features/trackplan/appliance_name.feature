Feature: An appliance's Name is its own in its interlocking
  An appliance is written under its Name. Two appliances of one interlocking drawn with one Name are an error.

  @appliance.duplicate
  Scenario: two appliances with one name are an error
    The Sargent shape of track_joint_signal.feature, with the single mast drawn under the double mast's Name.
    Given this drawing of interlocking "X":
      | Ref | Symbol                                      | Role      | Kind           | Appliance     | Style  | Name   | TC    | CP Name | Direction |
      | H1  | Railroad-Trackplan:House                    | STRUCTURE | CONTROL_POINT  |               |        |        |       | East    |           |
      | SW1 | Railroad-Trackplan:Switch_Lock              | APPLIANCE |                | switch        | lock   | 835    | 835T1 | East    |           |
      | J1  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | J2  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | J3  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | M1  | Railroad-Trackplan:Mast_Double              | APPLIANCE | CONTROLLED     | mast          | double | 836NAB |       |         |           |
      | M2  | Railroad-Trackplan:Mast_Single              | APPLIANCE | CONTROLLED     | mast          | single | 836NAB |       |         |           |
      | M3  | Railroad-Trackplan:Mast_Dwarf               | APPLIANCE | CONTROLLED     | mast          | dwarf  | 836SB  |       |         |           |
      | TC1 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1NAT   |       | East    |           |
      | TC2 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1SAT   |       | East    |           |
      | TC3 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 2SAT   |       | East    |           |
      | NX1 | Railroad-Trackplan:NextCP                   | TRACK     | NEXT_CP        |               |        |        |       |         |           |
      | R1  | Railroad-Trackplan:GCOR Rule 9.14 DoT_Right | POLICY    | GCOR_RULE_9_14 |               |        |        |       |         | RIGHT     |
    And these nets:
      | Net | Pins                      |
      | c   | SW1.C J1.A                |
      | n   | SW1.N J2.A                |
      | r   | SW1.R J3.A                |
      | w   | J1.B TC1.TC NX1.To R1.To  |
      | e1  | J2.B TC2.TC               |
      | e2  | J3.B TC3.TC               |
      | s1  | J1.SIGNAL M1.SIGNAL       |
      | s2  | J2.SIGNAL M2.SIGNAL       |
      | s3  | J3.SIGNAL M3.SIGNAL       |
      | h1  | HA.M M1.H1                |
      | h2  | HB.M M1.H2                |
      | h3  | HC.M M2.H                 |
      | h4  | HD.M M3.H                 |
    When the drawing is imported
    Then it is reported as an error on "M2"
