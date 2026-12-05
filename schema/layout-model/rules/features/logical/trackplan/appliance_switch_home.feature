Feature: Home signals protect a switch the dispatcher controls or releases
  A switch that signals protect is a controlled point (the owner, 2026-12-04). So every way a train can reach a
  switch or derail the dispatcher controls or releases (controlled, dual or locked; Style powered, dual or lock)
  passes a CONTROLLED mast first, on the diverging leg and a spur as on the main. This is a fact of track and
  signals, the same however the layout is cut into sheets. A way in from an end of track with no signal is a mast
  not drawn yet: a train there has no signal to look to for its authority over the switch. An automatic mast
  (ABSOLUTE or PERMISSIVE) that is the last signal before such a switch is reported on the mast, whether the switch
  is in the circuit beyond it or further on. An uncontrolled switch asks for none of this: it may lie between
  control points under automatic signals, with a motor the crew alone works or by hand, and a crew on an
  unsignalled spur behind it has its authority by other means (radio, DTC, a track warrant).

  Background: home signals for the point end and the normal leg of switch 5
    Given interlocking "X" has house "East"
    And interlocking "X" has these appliances:
      | Name  | Appliance | Style  | Kind       |
      | 836NA | mast      | single | CONTROLLED |
      | 836SA | mast      | single | CONTROLLED |
    And interlocking "X" has these joints:
      | Id | Kind       | relations.mast |
      | J1 | IRJ_SIGNAL | X:836NA        |
      | J2 | IRJ_SIGNAL | X:836SA        |
    And interlocking "X" has these ends:
      | Id | Kind     | Name    |
      | E1 | INDUSTRY | Cannery |
      | E2 | INDUSTRY | Main    |

  @switch.home
  Scenario: a home signal on every way in
    Given interlocking "X" has these appliances:
      | Name  | Appliance | Style   | Kind       |
      | 5     | switch    | powered |            |
      | 836SB | mast      | dwarf   | CONTROLLED |
    And interlocking "X" has these joints:
      | Id | Kind       | relations.mast |
      | J3 | IRJ_SIGNAL | X:836SB        |
    And interlocking "X" has these wires:
      | Wire | Pins               |
      | c    | 5.C J1.governed    |
      | n    | 5.N J2.governed    |
      | w    | J1.approach E2.EoT |
      | r    | 5.R J3.governed    |
      | s    | J3.approach E1.EoT |
    When the layout is derived
    Then it is not reported

  @switch.home
  Scenario Outline: a way in from an end of track with no signal
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style   |
      | 5    | switch    | <style> |
    And interlocking "X" has these wires:
      | Wire | Pins       |
      | c    | 5.C J1.governed    |
      | n    | 5.N J2.governed    |
      | w    | J1.approach E2.EoT |
      | r    | 5.R E1.EoT |
    When the layout is derived
    Then it is reported as missing on "5"

    Examples: the dispatcher controls it, shares it with the crew, or releases it
      | style   |
      | powered |
      | dual    |
      | lock    |

  @switch.home
  Scenario: the way with no signal runs through a plain joint to the end of track
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style   |
      | 5    | switch    | powered |
    And interlocking "X" has these joints:
      | Id | Kind |
      | J3 | IRJ  |
    And interlocking "X" has these wires:
      | Wire | Pins        |
      | c    | 5.C J1.governed    |
      | n    | 5.N J2.governed    |
      | w    | J1.approach E2.EoT |
      | r    | 5.R J3.A    |
      | s    | J3.B E1.EoT |
    When the layout is derived
    Then it is reported as missing on "5"

  @switch.home
  Scenario Outline: an uncontrolled switch needs no signal on its spur
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style   |
      | 5    | switch    | <style> |
    And interlocking "X" has these wires:
      | Wire | Pins       |
      | c    | 5.C J1.governed    |
      | n    | 5.N J2.governed    |
      | w    | J1.approach E2.EoT |
      | r    | 5.R E1.EoT |
    When the layout is derived
    Then it is not reported

    Examples: a motor the crew alone works, and by hand
      | style         |
      | local         |
      | manual        |
      | manual_sensed |
      | spring        |

  @mast.powered
  Scenario Outline: an automatic mast is the last signal before the switch, a circuit away
    Given interlocking "X" has these appliances:
      | Name  | Appliance | Style   | Kind   |
      | 5     | switch    | powered |        |
      | 834SA | mast      | single  | <kind> |
    And interlocking "X" has these joints:
      | Id | Kind       | relations.mast |
      | J3 | IRJ        |                |
      | J4 | IRJ_SIGNAL | X:834SA        |
    And interlocking "X" has these wires:
      | Wire | Pins               |
      | c    | 5.C J1.governed    |
      | n    | 5.N J2.governed    |
      | w    | J1.approach E2.EoT |
      | r    | 5.R J3.A           |
      | s    | J3.B J4.governed   |
      | t    | J4.approach E1.EoT |
    When the layout is derived
    Then it is reported as a warning on "834SA"

    Examples:
      | kind       |
      | PERMISSIVE |
      | ABSOLUTE   |

  @mast.powered
  Scenario: an automatic mast before an uncontrolled switch is not reported
    Given interlocking "X" has these appliances:
      | Name  | Appliance | Style  | Kind       |
      | 5     | switch    | local  |            |
      | 834SA | mast      | single | PERMISSIVE |
    And interlocking "X" has these joints:
      | Id | Kind       | relations.mast |
      | J3 | IRJ_SIGNAL | X:834SA        |
    And interlocking "X" has these wires:
      | Wire | Pins               |
      | c    | 5.C J1.governed    |
      | n    | 5.N J2.governed    |
      | w    | J1.approach E2.EoT |
      | r    | 5.R J3.governed    |
      | s    | J3.approach E1.EoT |
    When the layout is derived
    Then it is not reported
