Feature: A track circuit marker named for another interlocking's circuit, as drawn
  The owner, 2026-10-27: Sargent's Corporal:2NAT consumes Corporal's indication 2NATK; the K is added at ingest and
  the drawing is not edited. The marker is a consumer row of the track, not an appliance of the interlocking it is
  drawn in. Its neighbours name it like any local row, by its id.

  Scenario: a marker named for another interlocking's circuit is a consumer row its neighbours name by id
    No interlocking Corporal is drawn here: that is reported on the consumer row, and the file is valid.
    Given this drawing of interlocking "X":
      | Ref | Symbol                           | Role      | Kind          | Appliance     | Name          | CP Name  |
      | H1  | Railroad-Trackplan:House         | STRUCTURE | CONTROL_POINT |               |               | East     |
      | J1  | Railroad-Trackplan:IRJ           | TRACK     | IRJ           |               |               |          |
      | TC1 | Railroad-Trackplan:Track Circuit | APPLIANCE |               | track_circuit | Corporal:2NAT | Corporal |
      | TC2 | Railroad-Trackplan:Track Circuit | APPLIANCE |               | track_circuit | 1SAT          | East     |
    And these nets:
      | Net | Pins        |
      | a   | J1.A TC1.TC |
      | b   | J1.B TC2.TC |
    When the drawing is imported
    Then no error is reported
    And the file holds at "interlockings/X/track/joints":
      """
      [{"given": {"Kind": "IRJ"},
        "derived": {"circuits": {"B": "X:1SAT"}},
        "relations": {"A": ["<TC1.TC>"], "B": ["X:1SAT.TC"]}}]
      """
    And the file holds at "interlockings/X/track/consumers":
      """
      [{"given": {"Appliance": "track_circuit", "Name": "Corporal:2NAT", "CP Name": "Corporal"},
        "relations": {"TC": ["<J1.A>"], "indication": "Corporal:2NATK"}}]
      """
    And the file holds at "interlockings/X/track/consumers[TC1]/relations/indication":
      """
      "Corporal:2NATK"
      """
    And the keys at "interlockings/X/appliances" are "1SAT"
    And the diagnostics "reference" are:
      | Code                   | On    |
      | reference.interlocking | <TC1> |
    And the file is valid
