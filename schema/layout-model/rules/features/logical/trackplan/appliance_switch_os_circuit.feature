Feature: A switch's OS circuit is the one it states
  A switch states its OS circuit in its TC (FieldUnit-Subdivision issue 165; the owner, 2026-12-04: "If there is no
  OS TC, making the data model say there is is a lie"). Only then is it derived an osCircuit: the circuit its points
  stand in. A switch drawn without an OS circuit of its own lies in the circuit that covers its ports, in the
  derail's form: derived.track is the piece it stands on and derived.circuits.track that piece's circuit, and it has
  no osCircuit. That covering circuit locks the office's demands but not the crew's lever. ("Since a derail is a
  switch at heart", the owner.)

  Background:
    Given interlocking "X" has house "East"
    And interlocking "X" has these appliances:
      | Name | Appliance     |
      | 1T   | track_circuit |

  Scenario: a switch that states its OS circuit is derived that osCircuit
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style   | TC  |
      | 5    | switch    | powered | 5T1 |
    And interlocking "X" has these wires:
      | Pins |
      | 5.N  |
    And the desk has these levers for interlocking "X":
      | Name | Style  |
      | 5    | switch |
    When the layout is derived
    Then "5" has derived osCircuit "X:5T1"
    And "5" has no derived circuits

  Scenario: a switch that states no OS circuit lies in the circuit that covers it
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style   |
      | 5    | switch    | powered |
    And interlocking "X" has these wires:
      | Pins      |
      | 5.N 1T.TC |
    And the desk has these levers for interlocking "X":
      | Name | Style  |
      | 5    | switch |
    When the layout is derived
    Then "5" has no derived osCircuit
    And "5" stands on "X:1T"
    And "5" is on circuit "X:1T"
