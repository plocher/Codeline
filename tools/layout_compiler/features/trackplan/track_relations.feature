Feature: A track pin's relations name what its wire reaches
  The owner, 2026-10-27: a track pin's relations name every row or port its wire reaches, unnamed rows by id, so a
  reader walks the track through relations alone, never through circuit names. Every side that names another is
  named back by it, a pin never names its own symbol, and the order the drawing is read in changes nothing.

  Scenario: unnamed rows on dark track name each other by id
    Two unnamed rows on dark track with nothing between them state their connection; nothing is reported.
    Given this drawing of interlocking "X":
      | Ref | Symbol                    | Role      | Kind          | CP Name |
      | H1  | Railroad-Trackplan:House  | STRUCTURE | CONTROL_POINT | East    |
      | J1  | Railroad-Trackplan:IRJ    | TRACK     | IRJ           |         |
      | B1  | Railroad-Trackplan:Bumper | TRACK     | BUMPER        |         |
    And these nets:
      | Net  | Pins        |
      | dark | J1.A B1.EoT |
    When the drawing is imported
    Then no error is reported
    And no diagnostic "track" is reported
    And the file holds at "interlockings/X/track/joints[J1]/relations":
      """
      {"A": ["<B1.EoT>"]}
      """
    And the file holds at "interlockings/X/track/ends[B1]/relations":
      """
      {"EoT": ["<J1.A>"]}
      """

  Scenario: a pin never names its own symbol
    A joint whose two sides share one wire is an error, and still neither side names the other.
    Given this drawing of interlocking "X":
      | Ref | Symbol                           | Role      | Kind          | Appliance     | Name | CP Name |
      | H1  | Railroad-Trackplan:House         | STRUCTURE | CONTROL_POINT |               |      | East    |
      | J1  | Railroad-Trackplan:IRJ           | TRACK     | IRJ           |               |      |         |
      | TC1 | Railroad-Trackplan:Track Circuit | APPLIANCE |               | track_circuit | 1SAT |         |
    And these nets:
      | Net | Pins             |
      | a   | J1.A J1.B TC1.TC |
    When the drawing is imported
    Then the diagnostics "joint.loop" are:
      | Code       | On   | Level |
      | joint.loop | <J1> | error |
    And the file holds at "interlockings/X/track/joints[J1]/relations":
      """
      {"A": ["X:1SAT.TC"], "B": ["X:1SAT.TC"]}
      """

  Scenario: the relations do not depend on the order of the drawing
    The drawing of track_joint_signal.feature with its symbols, its nets and each net's pins in the reverse order:
    every track side states what it states there.
    Given this drawing of interlocking "X":
      | Ref | Symbol                                      | Role      | Kind           | Appliance     | Style  | Name   | TC    | CP Name | Direction |
      | R1  | Railroad-Trackplan:GCOR Rule 9.14 DoT_Right | POLICY    | GCOR_RULE_9_14 |               |        |        |       |         | RIGHT     |
      | NX1 | Railroad-Trackplan:NextCP                   | TRACK     | NEXT_CP        |               |        |        |       |         |           |
      | TC3 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 2SAT   |       | East    |           |
      | TC2 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1SAT   |       | East    |           |
      | TC1 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1NAT   |       | East    |           |
      | M3  | Railroad-Trackplan:Mast_Dwarf               | APPLIANCE | CONTROLLED     | mast          | dwarf  | 836SB  |       |         |           |
      | M2  | Railroad-Trackplan:Mast_Single              | APPLIANCE | CONTROLLED     | mast          | single | 836SA  |       |         |           |
      | M1  | Railroad-Trackplan:Mast_Double              | APPLIANCE | CONTROLLED     | mast          | double | 836NAB |       |         |           |
      | J3  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | J2  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | J1  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | SW1 | Railroad-Trackplan:Switch_Lock              | APPLIANCE |                | switch        | lock   | 835    | 835T1 | East    |           |
      | H1  | Railroad-Trackplan:House                    | STRUCTURE | CONTROL_POINT  |               |        |        |       | East    |           |
    And these nets:
      | Net | Pins                      |
      | h4  | M3.H HD.M                 |
      | h3  | M2.H HC.M                 |
      | h2  | M1.H2 HB.M                |
      | h1  | M1.H1 HA.M                |
      | s3  | M3.SIGNAL J3.SIGNAL       |
      | s2  | M2.SIGNAL J2.SIGNAL       |
      | s1  | M1.SIGNAL J1.SIGNAL       |
      | e2  | TC3.TC J3.B               |
      | e1  | TC2.TC J2.B               |
      | w   | R1.To NX1.To TC1.TC J1.B  |
      | r   | J3.A SW1.R                |
      | n   | J2.A SW1.N                |
      | c   | J1.A SW1.C                |
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/835/relations":
      """
      {"C": ["<J1.governed>"], "N": ["<J2.governed>"], "R": ["<J3.governed>"]}
      """
    And the file holds at "interlockings/X/appliances/1NAT/relations":
      """
      {"TC": ["<J1.approach>", "<NX1.track>", "<R1.track>"]}
      """
    And the file holds at "interlockings/X/appliances/1SAT/relations":
      """
      {"TC": ["<J2.approach>"]}
      """
    And the file holds at "interlockings/X/appliances/2SAT/relations":
      """
      {"TC": ["<J3.approach>"]}
      """
    And the file holds at "interlockings/X/track/joints[J1]/relations":
      """
      {"governed": ["X:835.C"], "approach": ["<NX1.track>", "<R1.track>", "X:1NAT.TC"], "mast": "X:836NAB"}
      """
    And the file holds at "interlockings/X/track/joints[J2]/relations":
      """
      {"governed": ["X:835.N"], "approach": ["X:1SAT.TC"], "mast": "X:836SA"}
      """
    And the file holds at "interlockings/X/track/joints[J3]/relations":
      """
      {"governed": ["X:835.R"], "approach": ["X:2SAT.TC"], "mast": "X:836SB"}
      """
    And the file holds at "interlockings/X/track/ends[NX1]/relations":
      """
      {"track": ["<J1.approach>", "<R1.track>", "X:1NAT.TC"]}
      """
    And the file holds at "interlockings/X/track/policies[R1]/relations":
      """
      {"track": ["<J1.approach>", "<NX1.track>", "X:1NAT.TC"]}
      """

  Scenario: across two houses, every side that names another is named back by it
    Two houses, the Christopher shape: switches 813 and 815 (with 815A in its gang) on North, 817 on South; siding
    01T between 813's R and 817's R; 815's R meets 815A's R at a plain joint. Each signal states its house on the
    joint or on the mast (the designer's choice); approach circuit 1NAT states North though South's signal bounds
    it. These are every track side of the drawing, and each names exactly the sides that name it. The file is valid.
    Given this drawing of interlocking "X":
      | Ref | Symbol                            | Role      | Kind          | Appliance     | Style   | Name  | TC     | CP Name |
      | H1  | Railroad-Trackplan:House          | STRUCTURE | CONTROL_POINT |               |         |       |        | North   |
      | H2  | Railroad-Trackplan:House          | STRUCTURE | CONTROL_POINT |               |         |       |        | South   |
      | SW1 | Railroad-Trackplan:Switch_Powered | APPLIANCE |               | switch        | powered | 813   | 813T1  | North   |
      | SW2 | Railroad-Trackplan:Switch_Powered | APPLIANCE |               | switch        | powered | 815   | 815T1  | North   |
      | SW3 | Railroad-Trackplan:Switch_Powered | APPLIANCE |               | switch        | powered | 815A  | 815AT1 |         |
      | SW4 | Railroad-Trackplan:Switch_Powered | APPLIANCE |               | switch        | powered | 817   | 817T1  | South   |
      | J1  | Railroad-Trackplan:IRJ-Signal     | TRACK     | IRJ_SIGNAL    |               |         |       |        | North   |
      | J2  | Railroad-Trackplan:IRJ-Signal     | TRACK     | IRJ_SIGNAL    |               |         |       |        |         |
      | J3  | Railroad-Trackplan:IRJ-Signal     | TRACK     | IRJ_SIGNAL    |               |         |       |        | South   |
      | M1  | Railroad-Trackplan:Mast_Single    | APPLIANCE |               | mast          | single  | 814SA |        |         |
      | M2  | Railroad-Trackplan:Mast_Single    | APPLIANCE |               | mast          | single  | 816NA |        | South   |
      | M3  | Railroad-Trackplan:Mast_Single    | APPLIANCE |               | mast          | single  | 818NA |        |         |
      | Q1  | Railroad-Trackplan:IRJ            | TRACK     | IRJ           |               |         |       |        |         |
      | Q2  | Railroad-Trackplan:IRJ            | TRACK     | IRJ           |               |         |       |        |         |
      | Q3  | Railroad-Trackplan:IRJ            | TRACK     | IRJ           |               |         |       |        |         |
      | Q4  | Railroad-Trackplan:IRJ            | TRACK     | IRJ           |               |         |       |        |         |
      | TC1 | Railroad-Trackplan:Track Circuit  | APPLIANCE |               | track_circuit |         | 1SAT  |        |         |
      | TC2 | Railroad-Trackplan:Track Circuit  | APPLIANCE |               | track_circuit |         | 01T   |        | North   |
      | TC3 | Railroad-Trackplan:Track Circuit  | APPLIANCE |               | track_circuit |         | 2NAT  |        |         |
      | TC4 | Railroad-Trackplan:Track Circuit  | APPLIANCE |               | track_circuit |         | 1NAT  |        | North   |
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
    Then the file is valid
    And the file holds at "interlockings/X/appliances/813/relations":
      """
      {"C": ["<J1.governed>"], "N": ["<Q4.A>"], "R": ["<Q1.A>"]}
      """
    And the file holds at "interlockings/X/appliances/815/relations":
      """
      {"C": ["<Q4.B>"], "R": ["<Q3.A>"]}
      """
    And the file holds at "interlockings/X/appliances/815A/relations":
      """
      {"C": ["<J2.governed>"], "R": ["<Q3.B>"]}
      """
    And the file holds at "interlockings/X/appliances/817/relations":
      """
      {"C": ["<J3.governed>"], "R": ["<Q2.B>"]}
      """
    And the file holds at "interlockings/X/appliances/1SAT/relations":
      """
      {"TC": ["<J1.approach>"]}
      """
    And the file holds at "interlockings/X/appliances/01T/relations":
      """
      {"TC": ["<Q1.B>", "<Q2.A>"]}
      """
    And the file holds at "interlockings/X/appliances/2NAT/relations":
      """
      {"TC": ["<J2.approach>"]}
      """
    And the file holds at "interlockings/X/appliances/1NAT/relations":
      """
      {"TC": ["<J3.approach>"]}
      """
    And the file holds at "interlockings/X/track/joints[J1]/relations":
      """
      {"governed": ["X:813.C"], "approach": ["X:1SAT.TC"], "mast": "X:814SA"}
      """
    And the file holds at "interlockings/X/track/joints[J2]/relations":
      """
      {"governed": ["X:815A.C"], "approach": ["X:2NAT.TC"], "mast": "X:816NA"}
      """
    And the file holds at "interlockings/X/track/joints[J3]/relations":
      """
      {"governed": ["X:817.C"], "approach": ["X:1NAT.TC"], "mast": "X:818NA"}
      """
    And the file holds at "interlockings/X/track/joints[Q1]/relations":
      """
      {"A": ["X:813.R"], "B": ["X:01T.TC", "<Q2.A>"]}
      """
    And the file holds at "interlockings/X/track/joints[Q2]/relations":
      """
      {"A": ["<Q1.B>", "X:01T.TC"], "B": ["X:817.R"]}
      """
    And the file holds at "interlockings/X/track/joints[Q3]/relations":
      """
      {"A": ["X:815.R"], "B": ["X:815A.R"]}
      """
    And the file holds at "interlockings/X/track/joints[Q4]/relations":
      """
      {"A": ["X:813.N"], "B": ["X:815.C"]}
      """
    And the file holds nothing at "interlockings/X/track/ends"
    And the file holds nothing at "interlockings/X/track/policies"
