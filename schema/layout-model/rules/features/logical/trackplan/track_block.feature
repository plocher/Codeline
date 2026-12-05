Feature: Track drawn from one interlocking's sheet to the next
  Track runs on from one interlocking's drawing to the next, and a wire that crosses between two sheets is how
  the drawing says so: a pin of one interlocking names a pin of the other. The crossing is a fact of the
  drawing, like a label that joins two schematic sheets, and says nothing about the railroad: draw both
  interlockings on one sheet and it is gone. Track joined that way is accepted as plain track: the other
  interlocking's marker names the circuit on this side, and no consumer and no token come of it. Any switch may
  stand on such a wire; whether signals protect a switch is a fact of track and signals, told the same on one
  sheet as on two (appliance_switch_home.feature). A track row named for another interlocking is an error: an
  interlocking names only its own track. Where the next interlocking is drawn, the drawn track replaces the
  NextCP; a NextCP stays for a neighbour that is not drawn, and one marked off_layout says its neighbour never
  will be. (ADR 0013 §7.1, §21 gap 7; the owner 2026-11-13 and 2026-12-04)

  Background: the home signal 836NAB of house East faces the block toward Y
    Given interlocking "X" has house "East"
    And interlocking "X" has these appliances:
      | Name   | Appliance     | Style  | Kind       |
      | 1SAT   | track_circuit |        |            |
      | 836NAB | mast          | double | CONTROLLED |
    And interlocking "X" has these joints:
      | Id | Kind       | relations.mast |
      | J1 | IRJ_SIGNAL | X:836NAB       |

  @reference.track
  Scenario: plain track drawn to the next interlocking's marker is accepted
    Given interlocking "X" has these wires:
      | Wire | Pins                   |
      | g    | J1.governed 1SAT.TC    |
      | b    | J1.approach Y:836T.TC  |
    When the layout is derived
    Then joint "J1" governs over "X:1SAT" and approaches over "Y:836T"
    And it is not reported

  @reference.track
  Scenario Outline: a switch of the next interlocking on the wire that crosses the sheets
    Given interlocking "Y" has these appliances:
      | Name | Appliance | Style   | CP Name |
      | 5    | switch    | <style> | West    |
    And interlocking "X" has these wires:
      | Wire | Pins                |
      | g    | J1.governed 1SAT.TC |
      | b    | J1.approach Y:5.R   |
    When the layout is derived
    Then it is not reported

    Examples: by hand, the crew's, and the dispatcher's
      | style         |
      | manual        |
      | manual_sensed |
      | spring        |
      | local         |
      | lock          |
      | powered       |
      | dual          |

  @reference.track
  Scenario: the legs of two interlockings' local switches on one wire with no joint between
    Two crew-worked switches, one in each interlocking, on one spur (Corporal's and Sargent's switch 1 on the Beet
    Loader spur; the owner, 2026-11-13): neither interlocking claims track that only a non-dispatcher switch stands
    on, so nothing is reported.
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style | CP Name |
      | 1    | switch    | local | East    |
    And interlocking "Y" has these appliances:
      | Name | Appliance | Style | CP Name |
      | 1    | switch    | local | West    |
    And interlocking "X" has these wires:
      | Wire | Pins                |
      | g    | J1.governed 1SAT.TC |
      | n    | 1.N Y:1.N           |
    And interlocking "Y" has these wires:
      | Wire | Pins      |
      | n    | 1.N X:1.N |
    When the layout is derived
    Then it is not reported

  @reference.track
  Scenario: track across the sheets that reaches one local switch of one interlocking
    Given interlocking "Y" has these appliances:
      | Name | Appliance | Style | CP Name |
      | 5    | switch    | local | West    |
    And interlocking "X" has these wires:
      | Wire | Pins                |
      | g    | J1.governed 1SAT.TC |
      | b    | J1.approach Y:5.R   |
    When the layout is derived
    Then it is not reported

  @next_cp.drawn
  Scenario: a NextCP standing on track that is drawn through to its neighbour
    Given interlocking "X" has these ends:
      | Id  | Kind    | Interlocking |
      | NX1 | NEXT_CP | Y            |
    And interlocking "Y" has these ends:
      | Id  | Kind    | Interlocking |
      | NX2 | NEXT_CP | X            |
    And interlocking "X" has these wires:
      | Wire | Pins                            |
      | g    | J1.governed 1SAT.TC             |
      | b    | J1.approach NX1.track Y:836T.TC |
    When the layout is derived
    Then it is reported as a warning on "NX1"

  @next_cp.off_layout
  Scenario: a NextCP to an interlocking that is not in this file
    Given interlocking "X" has these ends:
      | Id  | Kind    | Interlocking |
      | NX1 | NEXT_CP | Hollister    |
    When the layout is derived
    Then it is reported as information on "X"

  @next_cp.off_layout
  Scenario: a NextCP marked off_layout says its neighbour will never be drawn
    Given interlocking "X" has these ends:
      | Id  | Kind    | Interlocking | Style      |
      | NX1 | NEXT_CP | Hollister    | off_layout |
    When the layout is derived
    Then it is not reported

  @next_cp.drawn_neighbour
  Scenario: a NextCP marked off_layout to an interlocking that is in this file
    Given interlocking "X" has these ends:
      | Id  | Kind    | Interlocking | Style      |
      | NX1 | NEXT_CP | Y            | off_layout |
    And interlocking "Y" has these ends:
      | Id  | Kind    | Interlocking |
      | NX2 | NEXT_CP | X            |
    When the layout is derived
    Then it is reported as a warning on "NX1"

  @next_cp.pair
  Scenario: a NextCP whose neighbour has none back
    Given interlocking "X" has these ends:
      | Id  | Kind    | Interlocking |
      | NX1 | NEXT_CP | Y            |
    And interlocking "Y" has these appliances:
      | Name | Appliance     |
      | 836T | track_circuit |
    When the layout is derived
    Then it is reported as an error on "X"

  @next_cp.interlocking
  Scenario: a NextCP that names no interlocking
    Given interlocking "X" has these ends:
      | Id  | Kind    |
      | NX1 | NEXT_CP |
    When the layout is derived
    Then it is reported as missing on "NX1"
