Feature: Block track across sheets, as written
  Block track is drawn from one control point to the next, across sheets; a hierarchical label
  continues the run and pairing comes from the netlist. A track net is read across sheets: each
  side names the other's pins by their own interlocking (a marker by qualified name, an unnamed
  row by its id). The Corporal to Sargent shape: 834T is drawn on Y's sheet and reaches X's
  double joint through the label. (ADR 0013 §7.1)

  Background: 834T drawn on Y's sheet reaches X's double joint through the label
    Given this drawing of interlocking "X":
      | Ref | Symbol                           | Role      | Kind          | Appliance     | Style  | Name  | CP Name |
      | H1  | Railroad-Trackplan:House         | STRUCTURE | CONTROL_POINT |               |        |       | East    |
      | J1  | Railroad-Trackplan:IRJ-Signals   | TRACK     | IRJ_SIGNALS   |               |        |       |         |
      | M1  | Railroad-Trackplan:Mast_Single   | APPLIANCE | PERMISSIVE    | mast          | single | 833NA |         |
      | M2  | Railroad-Trackplan:Mast_Single   | APPLIANCE | PERMISSIVE    | mast          | single | 834SA |         |
      | TC1 | Railroad-Trackplan:Track Circuit | APPLIANCE |               | track_circuit |        | 836T  |         |
    And this drawing of interlocking "Y":
      | Ref | Symbol                           | Role      | Kind          | Appliance     | Name | CP Name |
      | H2  | Railroad-Trackplan:House         | STRUCTURE | CONTROL_POINT |               |      | West    |
      | J2  | Railroad-Trackplan:IRJ           | TRACK     | IRJ           |               |      |         |
      | TC2 | Railroad-Trackplan:Track Circuit | APPLIANCE |               | track_circuit | 834T |         |
    And these nets:
      | Net | Pins                  |
      | ToX | J1.A TC2.TC J2.B      |
      | b   | J1.B TC1.TC           |
      | s1  | J1.SIGNAL_A M1.SIGNAL |
      | s2  | J1.SIGNAL_B M2.SIGNAL |

  Scenario: each side names the other sheet's pins by their own interlocking
    When the drawing is imported
    Then the file holds at "interlockings/X/track/joints[J1]/relations":
      """
      {"A": ["<J2.B>", "Y:834T.TC"], "B": ["X:836T.TC"], "masts": {"A": "X:833NA", "B": "X:834SA"}}
      """
    And the file holds at "interlockings/Y/appliances/834T/relations/TC":
      """
      ["<J1.A>", "<J2.B>"]
      """
    And the file holds at "interlockings/Y/track/joints[J2]/relations/B":
      """
      ["<J1.A>", "Y:834T.TC"]
      """
    And no diagnostic "track joint appliance" is reported

  Scenario: the other sheet's marker names the circuit on this side, and no reference is raised
    The reference derivation's part: plain track across sheets is block track, Y's 834T names X's
    side A, and 833NA governs over it. The importer stated enough for it, and wrote no consumer.
    When the drawing is imported
    Then the file holds at "interlockings/X/track/joints[J1]/derived/circuits":
      """
      {"A": "Y:834T", "B": "X:836T"}
      """
    And the file holds at "interlockings/X/appliances/833NA/derived/circuits":
      """
      {"governed": "Y:834T", "approach": "X:836T"}
      """
    And the file holds at "interlockings/X/appliances/834SA/derived/circuits":
      """
      {"governed": "X:836T", "approach": "Y:834T"}
      """
    And the file holds at "interlockings/Y/track/joints[J2]/derived/circuits":
      """
      {"B": "Y:834T"}
      """
    And no diagnostic "reference circuit" is reported
    And the file holds nothing at "interlockings/X/track/consumers"
