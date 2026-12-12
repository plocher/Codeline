Feature: A thing of another interlocking, as drawn
  A qualified name for another interlocking's thing is one-sided (the owner, 2026-10-27): the
  importer writes no appliance for it. A marker is a consumer row; a switch is named by its port.
  That each resolves is the model's check.

  Scenario: a switch of another interlocking is named by its port, and one on no wire is reported as unwritten
    Whether track may be wired to another interlocking's switch is the model's rule
    (reference.track, in the model's track_block.feature).
    Given this drawing of interlocking "X":
      | Ref | Symbol                         | Role      | Kind          | Appliance | Style | Name   | CP Name |
      | H1  | Railroad-Trackplan:House       | STRUCTURE | CONTROL_POINT |           |       |        | East    |
      | J1  | Railroad-Trackplan:IRJ         | TRACK     | IRJ           |           |       |        |         |
      | SW1 | Railroad-Trackplan:Switch_Lock | APPLIANCE |               | switch    | lock  | Y:5    |         |
      | L1  | Railroad-Trackplan:AUXILIARY   | APPLIANCE |               | lamp      |       | Y:SFLK |         |
    And these nets:
      | Net | Pins        |
      | a   | J1.A SW1.R  |
    When the drawing is imported
    Then the file holds at "interlockings/X/track/joints[J1]/relations":
      """
      {"A": ["Y:5.R"]}
      """
    And the file holds nothing at "interlockings/X/appliances"
    And the diagnostics "reference.unwritten" are:
      | Code                | On | Level   |
      | reference.unwritten | L1 | warning |

  Scenario Outline: a consumer marker's token is its Indication field, in the scope its Name names
    The owner, 2026-10-28: a remote consumer marker's token is its Indication field, qualified in
    the scope its Name names.
    Given this drawing of interlocking "X":
      | Ref | Symbol                           | Role      | Kind          | Appliance     | Name          | Indication   | CP Name |
      | H1  | Railroad-Trackplan:House         | STRUCTURE | CONTROL_POINT |               |               |              | East    |
      | J1  | Railroad-Trackplan:IRJ           | TRACK     | IRJ           |               |               |              |         |
      | TC1 | Railroad-Trackplan:Track Circuit | APPLIANCE |               | track_circuit | Corporal:2NAT | <Indication> |         |
    And these nets:
      | Net | Pins        |
      | a   | J1.A TC1.TC |
    When the drawing is imported
    Then the file holds at "interlockings/X/track/consumers[0]/relations/indication":
      """
      "<token>"
      """
    And no diagnostic "consumer" is reported

    Examples:
      | Indication     | token           |
      | 2NATXK         | Corporal:2NATXK |
      | Corporal:2NATK | Corporal:2NATK  |

  Scenario: a consumer marker with no Indication field falls back to its Name and K, at information
    The owner, 2026-10-28: without an Indication field the token is the marker's Name and K,
    reported so that the unconverted show.
    Given this drawing of interlocking "X":
      | Ref | Symbol                           | Role      | Kind          | Appliance     | Name          | CP Name |
      | H1  | Railroad-Trackplan:House         | STRUCTURE | CONTROL_POINT |               |               | East    |
      | J1  | Railroad-Trackplan:IRJ           | TRACK     | IRJ           |               |               |         |
      | TC1 | Railroad-Trackplan:Track Circuit | APPLIANCE |               | track_circuit | Corporal:2NAT |         |
    And these nets:
      | Net | Pins        |
      | a   | J1.A TC1.TC |
    When the drawing is imported
    Then the file holds at "interlockings/X/track/consumers[0]/relations/indication":
      """
      "Corporal:2NATK"
      """
    And the diagnostics "consumer" are:
      | Code                  | On  | Level |
      | consumer.legacy_token | TC1 | info  |
