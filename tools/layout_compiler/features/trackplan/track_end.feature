Feature: An end of track and what its pin meets, as drawn
  A NextCP, an Industry and a Bumper are ends of track: one row each, with one track pin. A NextCP draws its one pin
  as To, as every sign does; the model names the side track: one meaning, one side name (the three-maps table's
  D15). An Industry's and a Bumper's side is EoT. An end's Kind and what it states (a NextCP's Interlocking and
  Style) are written as given; an end with a Name is a named row, and what its wire reaches names it by that name.
  Track beyond a plain joint with nothing to name it has no circuit (ADR 0013 §7.1: a regime boundary is a plain
  IRJ; the END_CTC end is retired).

  Scenario: a policy sign's and a NextCP's pin is the track side
    A regime marker and the current-of-traffic sign are read alike, and the NextCP as they are: each is on the
    circuit of the marker its To pin is wired to.
    Given this drawing of interlocking "X":
      | Ref | Symbol                                        | Role      | Kind           | Appliance     | Name | CP Name | Direction | Interlocking |
      | H1  | Railroad-Trackplan:House                      | STRUCTURE | CONTROL_POINT  |               |      | East    |           |              |
      | TC1 | Railroad-Trackplan:Track Circuit              | APPLIANCE |                | track_circuit | 1NAT |         |           |              |
      | R1  | Railroad-Trackplan:GCOR Rule 6.13 Yard Limits | POLICY    | GCOR_RULE_6_13 |               |      |         |           |              |
      | R2  | Railroad-Trackplan:GCOR Rule 9.14 DoT_Right   | POLICY    | GCOR_RULE_9_14 |               |      |         | RIGHT     |              |
      | NX1 | Railroad-Trackplan:NextCP                     | TRACK     | NEXT_CP        |               |      |         |           | Lick         |
    And these nets:
      | Net | Pins                      |
      | w   | TC1.TC R1.To R2.To NX1.To |
    When the drawing is imported
    Then the file holds at "interlockings/X/track/policies[R1]/derived":
      """
      {"circuits": {"track": "X:1NAT"}}
      """
    And the file holds at "interlockings/X/track/policies[R2]/derived":
      """
      {"circuits": {"track": "X:1NAT"}}
      """
    And the file holds at "interlockings/X/track/ends[NX1]/derived":
      """
      {"circuits": {"track": "X:1NAT"}}
      """
    And the file holds at "interlockings/X/track/ends[NX1]/relations":
      """
      {"track": ["<R1.track>", "<R2.track>", "X:1NAT.TC"]}
      """
    And the file holds nothing at "interlockings/X/track/policies[2]"
    And the file holds nothing at "interlockings/X/track/ends[1]"

  Scenario: dark track has no circuit and an end names the port it meets
    Given this drawing of interlocking "X":
      | Ref | Symbol                           | Role      | Kind          | Appliance     | Style  | Name | CP Name |
      | H1  | Railroad-Trackplan:House         | STRUCTURE | CONTROL_POINT |               |        |      | East    |
      | SW1 | Railroad-Trackplan:Switch_Manual | APPLIANCE |               | switch        | manual | 1    |         |
      | J1  | Railroad-Trackplan:IRJ           | TRACK     | IRJ           |               |        |      |         |
      | TC1 | Railroad-Trackplan:Track Circuit | APPLIANCE |               | track_circuit |        | 2SAT |         |
      | I1  | Railroad-Trackplan:Industry      | TRACK     | INDUSTRY      |               |        |      |         |
      | I2  | Railroad-Trackplan:Industry      | TRACK     | INDUSTRY      |               |        |      |         |
    And these nets:
      | Net  | Pins        |
      | ctc  | J1.B TC1.TC |
      | dark | J1.A SW1.C  |
      | in   | I1.EoT SW1.N |
      | ir   | I2.EoT SW1.R |
    When the drawing is imported
    Then no error is reported
    And the file holds at "interlockings/X/track/joints":
      """
      [{"given": {"Kind": "IRJ"},
        "derived": {"circuits": {"B": "X:2SAT"}},
        "relations": {"A": ["X:1.C"], "B": ["X:2SAT.TC"]}}]
      """
    And the file holds at "interlockings/X/track/ends":
      """
      [{"given": {"Kind": "INDUSTRY"}, "relations": {"EoT": ["X:1.N"]}},
       {"given": {"Kind": "INDUSTRY"}, "relations": {"EoT": ["X:1.R"]}}]
      """
    And the file holds at "interlockings/X/track/ends[I1]/relations":
      """
      {"EoT": ["X:1.N"]}
      """
    And the file holds nothing at "interlockings/X/appliances/1/derived/osCircuit"

  Scenario: a named end is what a dark pin meets
    Luchessa's shape (Railroad 0ddd395): a regime boundary, a plain IRJ with END CTC on the circuit side and
    Rule 6.28 beyond, and the industry on the far side with no switch and no circuit between them.
    Given this drawing of interlocking "X":
      | Ref | Symbol                                            | Role      | Kind           | Appliance     | Name            | CP Name |
      | H1  | Railroad-Trackplan:House                          | STRUCTURE | CONTROL_POINT  |               |                 | East    |
      | J1  | Railroad-Trackplan:IRJ                            | TRACK     | IRJ            |               |                 |         |
      | R1  | Railroad-Trackplan:GCOR Rule 10 END_CTC           | POLICY    | GCOR_RULE_10   |               |                 |         |
      | R2  | Railroad-Trackplan:GCOR Rule 6.28 RestrictedSpeed | POLICY    | GCOR_RULE_6_28 |               |                 |         |
      | TC1 | Railroad-Trackplan:Track Circuit                  | APPLIANCE |                | track_circuit | 02T             |         |
      | I1  | Railroad-Trackplan:Industry                       | TRACK     | INDUSTRY       |               | Gilroy Industry |         |
    And these nets:
      | Net  | Pins               |
      | ctc  | J1.B TC1.TC R1.To  |
      | dark | J1.A R2.To I1.EoT  |
    When the drawing is imported
    Then no error is reported
    And the file holds at "interlockings/X/track/joints":
      """
      [{"given": {"Kind": "IRJ"},
        "derived": {"circuits": {"B": "X:02T"}},
        "relations": {"A": ["<R2.track>", "X:Gilroy Industry.EoT"], "B": ["<R1.track>", "X:02T.TC"]}}]
      """
    And the file holds at "interlockings/X/track/ends":
      """
      [{"name": "X:Gilroy Industry",
        "given": {"Kind": "INDUSTRY"},
        "relations": {"EoT": ["<J1.A>", "<R2.track>"]}}]
      """
    And the file holds at "interlockings/X/track/policies":
      """
      [{"given": {"Kind": "GCOR_RULE_10"},
        "derived": {"circuits": {"track": "X:02T"}},
        "relations": {"track": ["<J1.B>", "X:02T.TC"]}},
       {"given": {"Kind": "GCOR_RULE_6_28"},
        "relations": {"track": ["<J1.A>", "X:Gilroy Industry.EoT"]}}]
      """
    And the file is valid

  Scenario: an end's name used twice is an error
    The two symbols share one location, so the diagnostic is on the location and not on either symbol.
    Given this drawing of interlocking "X":
      | Ref | Symbol                      | Role      | Kind          | Name    | CP Name |
      | H1  | Railroad-Trackplan:House    | STRUCTURE | CONTROL_POINT |         | East    |
      | I1  | Railroad-Trackplan:Industry | TRACK     | INDUSTRY      | Cannery |         |
      | I2  | Railroad-Trackplan:Industry | TRACK     | INDUSTRY      | Cannery |         |
    When the drawing is imported
    Then the diagnostics "track.duplicate" are:
      | Code            | On                                   | Level |
      | track.duplicate | Railroad-Trackplan:Industry(Cannery) | error |

  Scenario: a NextCP names where it leads
    Lick is named and not marked off the layout, and no interlocking Lick is drawn: that is reported, once. Hollister
    is marked off_layout and is not reported (ADR 0013 §21 gap 7). A NextCP that names nothing is written so.
    Given this drawing of interlocking "X":
      | Ref | Symbol                    | Role      | Kind          | CP Name | Interlocking | Style      |
      | H1  | Railroad-Trackplan:House  | STRUCTURE | CONTROL_POINT | East    |              |            |
      | NX1 | Railroad-Trackplan:NextCP | TRACK     | NEXT_CP       |         | Lick         |            |
      | NX2 | Railroad-Trackplan:NextCP | TRACK     | NEXT_CP       |         |              |            |
      | NX3 | Railroad-Trackplan:NextCP | TRACK     | NEXT_CP       |         | Hollister    | off_layout |
    When the drawing is imported
    Then the file holds at "interlockings/X/track/ends":
      """
      [{"given": {"Kind": "NEXT_CP", "Interlocking": "Lick"}},
       {"given": {"Kind": "NEXT_CP"}},
       {"given": {"Kind": "NEXT_CP", "Interlocking": "Hollister", "Style": "off_layout"}}]
      """
    And the diagnostics "next_cp.off_layout next_cp.drawn_neighbour" are:
      | Code               | On |
      | next_cp.off_layout | X  |
