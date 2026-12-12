Feature: A signal joint and the track around it, as drawn
  One switch inside three signal joints of house East: the Sargent shape. A signal joint's sides are approach and
  governed (ADR 0012 §8 and the three-maps table's D15): the governed side is the symbol's A pin, where the route it
  protects begins; the approach side its B pin. Its wires and its circuits use the same names; A and B appear
  nowhere. A track pin's relations name every row or port its wire reaches, unnamed rows by id, so a reader walks
  the track through relations alone, never through circuit names (the owner, 2026-10-27). A row's identity is opaque
  and stable, the KiCad per-instance UUID of its symbol (the table's D10): a step here names a row by its symbol's
  Ref and finds it by that id.

  Background:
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

  Scenario: a switch's legs carry its OS circuit and each joint names the port it meets
    Then no error is reported
    And the file holds at "interlockings/X/track/joints[J1]/relations/mast":
      """
      "X:836NAB"
      """
    And the file holds at "interlockings/X/track/joints[J1]/relations/governed":
      """
      ["X:835.C"]
      """
    And the file holds at "interlockings/X/track/joints[J1]/derived/circuits":
      """
      {"governed": "X:835T1", "approach": "X:1NAT"}
      """
    And the file holds at "interlockings/X/track/joints[J2]/relations/mast":
      """
      "X:836SA"
      """
    And the file holds at "interlockings/X/track/joints[J2]/relations/governed":
      """
      ["X:835.N"]
      """
    And the file holds at "interlockings/X/track/joints[J2]/derived/circuits":
      """
      {"governed": "X:835T1", "approach": "X:1SAT"}
      """
    And the file holds at "interlockings/X/track/joints[J3]/relations/mast":
      """
      "X:836SB"
      """
    And the file holds at "interlockings/X/track/joints[J3]/relations/governed":
      """
      ["X:835.R"]
      """
    And the file holds at "interlockings/X/track/joints[J3]/derived/circuits":
      """
      {"governed": "X:835T1", "approach": "X:2SAT"}
      """
    And the file holds at "interlockings/X/track/ends":
      """
      [{"given": {"Kind": "NEXT_CP"},
        "derived": {"circuits": {"track": "X:1NAT"}},
        "relations": {"track": ["<J1.approach>", "<R1.track>", "X:1NAT.TC"]}}]
      """
    And the file holds at "interlockings/X/track/policies":
      """
      [{"given": {"Kind": "GCOR_RULE_9_14", "Direction": "RIGHT"},
        "derived": {"circuits": {"track": "X:1NAT"}},
        "relations": {"track": ["<J1.approach>", "<NX1.track>", "X:1NAT.TC"]}}]
      """

  Scenario: a signal joint's sides are approach and governed
    Then the file holds at "interlockings/X/track/joints[J2]/relations":
      """
      {"governed": ["X:835.N"], "approach": ["X:1SAT.TC"], "mast": "X:836SA"}
      """
    And the file holds at "interlockings/X/track/joints[J2]/derived":
      """
      {"circuits": {"governed": "X:835T1", "approach": "X:1SAT"}, "controlPoint": "X:East"}
      """
    And the file holds at "interlockings/X/track/joints[J2]/given":
      """
      {"Kind": "IRJ_SIGNAL", "CP Name": "East"}
      """

  Scenario: every track row carries its symbol's UUID as its id
    The five track symbols are the five rows, each found by its symbol's id, and there is no other row.
    Then the row "J1" is in interlocking "X"
    And the row "J2" is in interlocking "X"
    And the row "J3" is in interlocking "X"
    And the row "NX1" is in interlocking "X"
    And the row "R1" is in interlocking "X"
    And the file holds at "interlockings/X/track/joints[J1]/relations/mast":
      """
      "X:836NAB"
      """
    And the file holds at "interlockings/X/track/joints[J3]/relations/mast":
      """
      "X:836SB"
      """
    And the file holds at "interlockings/X/track/ends[NX1]/given":
      """
      {"Kind": "NEXT_CP"}
      """
    And the file holds at "interlockings/X/track/policies[R1]/given":
      """
      {"Kind": "GCOR_RULE_9_14", "Direction": "RIGHT"}
      """
    And the file holds nothing at "interlockings/X/track/joints[3]"
    And the file holds nothing at "interlockings/X/track/ends[1]"
    And the file holds nothing at "interlockings/X/track/policies[1]"

  Scenario: an unnamed approach side names every neighbour on its wire
    J1's approach wire reaches a NextCP, a Rule 9.14 sign and the 1NAT marker: all three, none by circuit.
    Then the file holds at "interlockings/X/track/joints[J1]/relations/approach":
      """
      ["<NX1.track>", "<R1.track>", "X:1NAT.TC"]
      """
    And the file holds at "interlockings/X/appliances/1NAT/relations/TC":
      """
      ["<J1.approach>", "<NX1.track>", "<R1.track>"]
      """
    And the file holds at "interlockings/X/appliances/835/relations":
      """
      {"C": ["<J1.governed>"], "N": ["<J2.governed>"], "R": ["<J3.governed>"]}
      """
    And the file is valid

  Scenario: every side that names another is named back by it
    With the sides the scenarios above state (J1's two, J2's two, 835's three, 1NAT's, the NextCP's and the sign's),
    these are every track side of the drawing, and each names exactly the sides that name it.
    Then the file holds at "interlockings/X/track/joints[J3]/relations":
      """
      {"governed": ["X:835.R"], "approach": ["X:2SAT.TC"], "mast": "X:836SB"}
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
