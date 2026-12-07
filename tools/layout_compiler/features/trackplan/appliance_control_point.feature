Feature: What an appliance's control point is read from, as drawn
  The facts control point propagation reads, as the importer states them: a house, a CP Name where one is drawn,
  the wires, a maintainer call's wire to its house, a virtual circuit's Members. A control point is the house whose
  field unit wires the appliance, not the routes its signals protect. A CP Name that is not drawn is never written
  as given: the control point is derived, and is read here to show that the importer stated enough.

  Scenario: the one house is every appliance's control point
    Approach circuits included. No appliance and no joint of this drawing states a CP Name; only the house does.
    A mast's head positions are its field mast device's pins (issue 80): the mast holds no heads of its own.
    Given this drawing of interlocking "X":
      | Ref | Symbol                                      | Role      | Kind           | Appliance     | Style  | Name   | TC    | CP Name | Direction |
      | H1  | Railroad-Trackplan:House                    | STRUCTURE | CONTROL_POINT  |               |        |        |       | East    |           |
      | SW1 | Railroad-Trackplan:Switch_Lock              | APPLIANCE |                | switch        | lock   | 835    | 835T1 |         |           |
      | J1  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       |         |           |
      | J2  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       |         |           |
      | J3  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       |         |           |
      | M1  | Railroad-Trackplan:Mast_Double              | APPLIANCE | CONTROLLED     | mast          | double | 836NAB |       |         |           |
      | M2  | Railroad-Trackplan:Mast_Single              | APPLIANCE | CONTROLLED     | mast          | single | 836SA  |       |         |           |
      | M3  | Railroad-Trackplan:Mast_Dwarf               | APPLIANCE | CONTROLLED     | mast          | dwarf  | 836SB  |       |         |           |
      | TC1 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1NAT   |       |         |           |
      | TC2 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1SAT   |       |         |           |
      | TC3 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 2SAT   |       |         |           |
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
    Then no error is reported
    And the keys at "interlockings/X/appliances" are "835 836NAB 836SA 836SB 1NAT 1SAT 2SAT"
    And the file holds at "interlockings/X/appliances/835/derived/controlPoint":
      """
      "X:East"
      """
    And the file holds at "interlockings/X/appliances/836NAB/derived/controlPoint":
      """
      "X:East"
      """
    And the file holds at "interlockings/X/appliances/836SA/derived/controlPoint":
      """
      "X:East"
      """
    And the file holds at "interlockings/X/appliances/836SB/derived/controlPoint":
      """
      "X:East"
      """
    And the file holds at "interlockings/X/appliances/1NAT/derived/controlPoint":
      """
      "X:East"
      """
    And the file holds at "interlockings/X/appliances/1SAT/derived/controlPoint":
      """
      "X:East"
      """
    And the file holds at "interlockings/X/appliances/2SAT/derived/controlPoint":
      """
      "X:East"
      """
    And the file holds at "interlockings/X/track/joints[J1]/derived/controlPoint":
      """
      "X:East"
      """
    And the file holds at "interlockings/X/track/joints[J2]/derived/controlPoint":
      """
      "X:East"
      """
    And the file holds at "interlockings/X/track/joints[J3]/derived/controlPoint":
      """
      "X:East"
      """
    And the file holds nothing at "interlockings/X/track/joints[3]"
    And the file holds nothing at "interlockings/X/appliances/836NAB/heads"
    And "835" is written with no CP Name

  Scenario: a maintainer call and its house each state their end of the wire
    Each holder writes its end (the three-maps table's D8). Of two houses, the call's is the one it is wired to.
    Given this drawing of interlocking "X":
      | Ref | Symbol                            | Role      | Kind          | Appliance | Style           | Name | CP Name |
      | H1  | Railroad-Trackplan:House          | STRUCTURE | CONTROL_POINT |           |                 |      | East    |
      | H2  | Railroad-Trackplan:House          | STRUCTURE | CONTROL_POINT |           |                 |      | West    |
      | MC1 | Railroad-Trackplan:MaintainerCall | APPLIANCE |               | lamp      | maintainer_call | 1MC  |         |
    And these nets:
      | Net | Pins         |
      | mc  | H2.MC MC1.MC |
    When the drawing is imported
    Then the keys at "interlockings/X/appliances" are "1MC"
    And the file holds at "interlockings/X/appliances/1MC/derived/controlPoint":
      """
      "X:West"
      """
    And the file holds at "interlockings/X/appliances/1MC/relations":
      """
      {"house": "X:West"}
      """
    And the file holds at "interlockings/X/houses/West/relations":
      """
      {"maintainerCall": "X:1MC"}
      """

  Scenario: a virtual circuit lists its members and follows them
    The Christopher shape of track_relations.feature with a virtual circuit over 1SAT and 01T. 01T states North, so
    the virtual circuit's control point is North.
    Given this drawing of interlocking "X":
      | Ref | Symbol                                   | Role      | Kind          | Appliance     | Style   | Name  | TC     | CP Name | Members  |
      | H1  | Railroad-Trackplan:House                 | STRUCTURE | CONTROL_POINT |               |         |       |        | North   |          |
      | H2  | Railroad-Trackplan:House                 | STRUCTURE | CONTROL_POINT |               |         |       |        | South   |          |
      | SW1 | Railroad-Trackplan:Switch_Powered        | APPLIANCE |               | switch        | powered | 813   | 813T1  | North   |          |
      | SW2 | Railroad-Trackplan:Switch_Powered        | APPLIANCE |               | switch        | powered | 815   | 815T1  | North   |          |
      | SW3 | Railroad-Trackplan:Switch_Powered        | APPLIANCE |               | switch        | powered | 815A  | 815AT1 |         |          |
      | SW4 | Railroad-Trackplan:Switch_Powered        | APPLIANCE |               | switch        | powered | 817   | 817T1  | South   |          |
      | J1  | Railroad-Trackplan:IRJ-Signal            | TRACK     | IRJ_SIGNAL    |               |         |       |        | North   |          |
      | J2  | Railroad-Trackplan:IRJ-Signal            | TRACK     | IRJ_SIGNAL    |               |         |       |        |         |          |
      | J3  | Railroad-Trackplan:IRJ-Signal            | TRACK     | IRJ_SIGNAL    |               |         |       |        | South   |          |
      | M1  | Railroad-Trackplan:Mast_Single           | APPLIANCE |               | mast          | single  | 814SA |        |         |          |
      | M2  | Railroad-Trackplan:Mast_Single           | APPLIANCE |               | mast          | single  | 816NA |        | South   |          |
      | M3  | Railroad-Trackplan:Mast_Single           | APPLIANCE |               | mast          | single  | 818NA |        |         |          |
      | Q1  | Railroad-Trackplan:IRJ                   | TRACK     | IRJ           |               |         |       |        |         |          |
      | Q2  | Railroad-Trackplan:IRJ                   | TRACK     | IRJ           |               |         |       |        |         |          |
      | Q3  | Railroad-Trackplan:IRJ                   | TRACK     | IRJ           |               |         |       |        |         |          |
      | Q4  | Railroad-Trackplan:IRJ                   | TRACK     | IRJ           |               |         |       |        |         |          |
      | TC1 | Railroad-Trackplan:Track Circuit         | APPLIANCE |               | track_circuit |         | 1SAT  |        |         |          |
      | TC2 | Railroad-Trackplan:Track Circuit         | APPLIANCE |               | track_circuit |         | 01T   |        | North   |          |
      | TC3 | Railroad-Trackplan:Track Circuit         | APPLIANCE |               | track_circuit |         | 2NAT  |        |         |          |
      | TC4 | Railroad-Trackplan:Track Circuit         | APPLIANCE |               | track_circuit |         | 1NAT  |        | North   |          |
      | V1  | Railroad-Trackplan:Track Circuit_Virtual | APPLIANCE |               | track_circuit | virtual | 0100T |        |         | 1SAT,01T |
    And these nets:
      | Net | Pins                 |
      | a   | J1.A SW1.C           |
      | b   | J1.B TC1.TC          |
      | c   | SW1.R Q1.A           |
      | d   | Q1.B TC2.TC Q2.A     |
      | e   | Q2.B SW4.R           |
      | f   | SW1.N Q4.A           |
      | g   | Q4.B SW2.C           |
      | h   | SW2.R Q3.A           |
      | i   | Q3.B SW3.R           |
      | j   | SW3.C J2.A           |
      | k   | J2.B TC3.TC          |
      | l   | SW4.C J3.A           |
      | m   | J3.B TC4.TC          |
      | s1  | J1.SIGNAL M1.SIGNAL  |
      | s2  | J2.SIGNAL M2.SIGNAL  |
      | s3  | J3.SIGNAL M3.SIGNAL  |
    When the drawing is imported
    Then no error is reported
    And the file holds at "interlockings/X/appliances/0100T":
      """
      {"given": {"Appliance": "track_circuit", "Style": "virtual", "Members": "1SAT,01T"},
       "derived": {"members": ["X:1SAT", "X:01T"], "controlPoint": "X:North"}}
      """
