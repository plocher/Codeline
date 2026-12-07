Feature: A derail beside its switch, as written
  A dependent derail drawn on its switch's leg: the two ports that meet are a link, the derail joins its switch's
  circuit and has no OS circuit of its own (it lies in its switch's: the owner, 2026-11-09), and it states its
  switch, read from the gang id (ADR 0003 D8; the owner, 2026-11-13). The importer states the two wires and the
  switch relation; the rest is derived from them, and is read here to show that the importer stated enough.

  Scenario: a derail joins its switch's circuit, and ports that meet are a link
    Given this drawing of interlocking "X":
      | Ref | Symbol                         | Role      | Kind          | Appliance | Style          | Name | TC    | IndicationCeiling | CP Name |
      | H1  | Railroad-Trackplan:House       | STRUCTURE | CONTROL_POINT |           |                |      |       |                   | Gilroy  |
      | SW1 | Railroad-Trackplan:Switch_Lock | APPLIANCE |               | switch    | lock           | 795  | 795T1 |                   | Gilroy  |
      | D1  | Railroad-Trackplan:Derail      | APPLIANCE |               | switch    | derail,powered | 795D |       | STOP/RESTRICTING  | Gilroy  |
      | J1  | Railroad-Trackplan:IRJ-Signal  | TRACK     | IRJ_SIGNAL    |           |                |      |       |                   | Gilroy  |
    And these nets:
      | Net | Pins       |
      | rr  | SW1.R D1.R |
      | dc  | D1.C J1.A  |
    When the drawing is imported
    Then no error is reported
    And the file holds at "interlockings/X/track/links":
      """
      [{"derived": {"ports": ["X:795.R", "X:795D.R"], "circuit": "X:795T1"}}]
      """
    And the file holds at "interlockings/X/track/joints[J1]/derived/circuits":
      """
      {"governed": "X:795T1"}
      """
    And the file holds at "interlockings/X/appliances/795D":
      """
      {"given": {"Appliance": "switch", "Style": "derail,powered", "IndicationCeiling": "STOP/RESTRICTING", "CP Name": "Gilroy"},
       "relations": {"C": ["<J1.governed>"], "R": ["X:795.R"], "switch": "X:795"},
       "derived": {"track": "X:795T1", "circuits": {"track": "X:795T1"}, "controlPoint": "X:Gilroy"}}
      """
    And the file holds at "interlockings/X/appliances/795/derived/derails":
      """
      ["X:795D"]
      """
