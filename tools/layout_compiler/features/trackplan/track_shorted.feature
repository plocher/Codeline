Feature: Two track pins of one symbol on one wire
  A switch's N and R wired to each other with nothing between are shorted; a correct drawing has
  insulated joints between them. The relations cannot state it, since a pin never names its own
  symbol: the importer reports it. One SIGNAL pin of a single joint carries one mast.
  (The owner, 2026-10-28)

  Background: one switch inside three signal joints of house East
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

  Scenario: a switch's N and R on one wire are an error, and neither port names the other
    Given these nets:
      | Net | Pins                      |
      | c   | SW1.C J1.A                |
      | n   | SW1.N SW1.R J2.A J3.A     |
      | w   | J1.B TC1.TC NX1.To R1.To  |
      | e1  | J2.B TC2.TC               |
      | e2  | J3.B TC3.TC               |
      | s1  | J1.SIGNAL M1.SIGNAL       |
      | s2  | J2.SIGNAL M2.SIGNAL       |
      | s3  | J3.SIGNAL M3.SIGNAL       |
    When the drawing is imported
    Then the diagnostics "track.shorted" are:
      | Code          | On  | Level |
      | track.shorted | SW1 | error |
    And the file holds at "interlockings/X/appliances/835/relations/R":
      """
      ["<J2.governed>", "<J3.governed>"]
      """
    And the file holds at "interlockings/X/appliances/835/relations/N":
      """
      ["<J2.governed>", "<J3.governed>"]
      """

  Scenario: a switch with a joint on each leg is not shorted
    Given these nets:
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
    When the drawing is imported
    Then no diagnostic "track.shorted" is reported
