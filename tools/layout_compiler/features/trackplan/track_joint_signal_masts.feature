Feature: Two masts on one signal joint
  What only the drawing shows: a single signal joint (IRJ-Signal, Kind IRJ_SIGNAL) has one SIGNAL
  pin, and one pin carries one mast. Two masts on it are an error on the joint. The joint has no
  Name, and there are three of its symbol on the sheet: the finding is located by sheet and
  symbol, never by a KiCad reference.

  Scenario: two masts on one signal joint
    Given this drawing of interlocking "X":
      | Ref | Symbol                                      | Role      | Kind           | Appliance     | Style  | Name   | TC    | CP Name | Direction |
      | H1  | Railroad-Trackplan:House                    | STRUCTURE | CONTROL_POINT  |               |        |        |       | East    |           |
      | SW1 | Railroad-Trackplan:Switch_Lock              | APPLIANCE |                | switch        | lock   | 835    | 835T1 | East    |           |
      | J1  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | J2  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | J3  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | M1  | Railroad-Trackplan:Mast_Double              | APPLIANCE | CONTROLLED     | mast          | double | 836NAB |       |         |           |
      | M2  | Railroad-Trackplan:Mast_Single              | APPLIANCE | CONTROLLED     | mast          | single | 836SA  |       |         |           |
      | M3  | Railroad-Trackplan:Mast_Dwarf               | APPLIANCE | CONTROLLED     | mast          | dwarf  | 836SB  |       |         |           |
      | TC1 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1NAT   |       | East    |           |
      | TC2 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1SAT   |       | East    |           |
      | TC3 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 2SAT   |       | East    |           |
      | NX1 | Railroad-Trackplan:NextCP                   | TRACK     | NEXT_CP        |               |        |        |       |         |           |
      | R1  | Railroad-Trackplan:GCOR Rule 9.14 DoT_Right | POLICY    | GCOR_RULE_9_14 |               |        |        |       |         | RIGHT     |
    And these nets:
      | Net | Pins                          |
      | c   | SW1.C J1.A                    |
      | n   | SW1.N J2.A                    |
      | r   | SW1.R J3.A                    |
      | w   | J1.B TC1.TC NX1.To R1.To      |
      | e1  | J2.B TC2.TC                   |
      | e2  | J3.B TC3.TC                   |
      | s1  | J1.SIGNAL M1.SIGNAL           |
      | s2  | J2.SIGNAL M2.SIGNAL M3.SIGNAL |
    When the drawing is imported
    Then the diagnostics "joint.masts" are:
      | Code        | On                              | Level |
      | joint.masts | Railroad-Trackplan:IRJ-Signal() | error |
