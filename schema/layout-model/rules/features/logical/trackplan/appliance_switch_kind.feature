Feature: A switch that states its Authorization and Operation
  A switch may state the railroad's two questions instead of one Style word (FieldUnit-Subdivision issue 162,
  approved by the owner): Authorization, who may ask for the points (controlled, dual, locked, uncontrolled), and
  Operation, how they move (power, spring, automatic, variable, manual). Anything but manual has a motor, so the
  field unit knows the position and may move the points: the switch is powered. Controlled or dual with manual is no
  switch: the dispatcher could ask for points that no motor moves. When a switch states either property its Style's
  switch word is not read. Otherwise the Style word is read as it always was, and each word is the kind it derives
  as: powered is controlled power, dual is dual power, local is uncontrolled power, lock is locked power (a
  motor behind an electric lock; the owner, 2026-12-04), manual, manual_sensed and spring are uncontrolled manual. A controlled or
  dual switch is the dispatcher's and has a desk switch lever; a locked one has the dispatcher's lock lever; the
  rules of "What works a switch" apply to each kind as to its word.

  Background:
    Given interlocking "X" has house "East"
    And interlocking "X" has these appliances:
      | Name | Appliance     | TC   |
      | 1T   | track_circuit |      |

  Scenario Outline: a switch the dispatcher works, stated by its two properties
    Given interlocking "X" has these appliances:
      | Name | Appliance | Authorization   | Operation   | TC  |
      | 5    | switch    | <authorization> | <operation> | 5T1 |
    And interlocking "X" has these wires:
      | Pins      |
      | 5.N 1T.TC |
    And the desk has these levers for interlocking "X":
      | Name | Style  |
      | 5    | switch |
    When the layout is derived
    Then "5" is powered
    And "5" is the dispatcher's
    And nothing is reported on "5"

    Examples:
      | authorization | operation |
      | controlled    | power     |
      | controlled    | spring    |
      | controlled    | automatic |
      | controlled    | variable  |

  Scenario Outline: each Style word and the kind it derives as
    Given interlocking "X" has these appliances:
      | Name | Appliance | Authorization   | Operation   | TC  |
      | 5    | switch    | <authorization> | <operation> | 5T1 |
    And interlocking "X" has these wires:
      | Pins      |
      | 5.N 1T.TC |
    When the layout is derived
    Then "5" has the same kind as Style "<style>"

    Examples:
      | style         | authorization | operation |
      | powered       | controlled    | power     |
      | dual          | dual          | power     |
      | local         | uncontrolled  | power     |
      | lock          | locked        | power     |
      | manual        | uncontrolled  | manual    |
      | manual_sensed | uncontrolled  | manual    |
      | spring        | uncontrolled  | manual    |

  Scenario: a dual-control switch, stated by its two properties
    Given interlocking "X" has these appliances:
      | Name | Appliance | Authorization | Operation | TC  |
      | 5    | switch    | dual          | power     | 5T1 |
    And interlocking "X" has these wires:
      | Pins      |
      | 5.N 1T.TC |
    And the desk has these levers for interlocking "X":
      | Name | Style  |
      | 5    | switch |
    And interlocking "X" has these devices:
      | Name | Appliance | Style  |
      | 5    | lever     | lock   |
      | 5    | lever     | switch |
    When the layout is derived
    Then "5" is powered
    And "5" is the dispatcher's
    And nothing is reported on "5"

  Scenario Outline: a locked switch, by hand or with a motor
    Given interlocking "X" has these appliances:
      | Name | Appliance | Authorization | Operation   | TC    |
      | 813  | switch    | locked        | <operation> | 813T1 |
    And interlocking "X" has these wires:
      | Pins        |
      | 813.N 1T.TC |
    And the desk has these levers for interlocking "X":
      | Name | Style |
      | 813  | lock  |
    And interlocking "X" has these devices:
      | Name | Appliance | Style  |
      | 813  | lever     | lock   |
      | 813  | lever     | switch |
    When the layout is derived
    Then "813" is <powered>
    And "813" is not the dispatcher's
    And nothing is reported on "813"

    Examples:
      | operation | powered     |
      | manual    | not powered |
      | power     | powered     |

  Scenario: an uncontrolled switch with a motor, worked from its Local-Switch alone
    Given interlocking "X" has these appliances:
      | Name | Appliance | Authorization | Operation | TC  |
      | 5    | switch    | uncontrolled  | power     | 5T1 |
    And interlocking "X" has these wires:
      | Pins      |
      | 5.N 1T.TC |
    And interlocking "X" has these devices:
      | Name | Appliance | Style  |
      | 5    | lever     | switch |
    When the layout is derived
    Then "5" is powered
    And "5" is not the dispatcher's
    And nothing is reported on "5"

  Scenario: the two properties are read before the Style word
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style  | Authorization | Operation | TC  |
      | 5    | switch    | manual | controlled    | power     | 5T1 |
    And interlocking "X" has these wires:
      | Pins      |
      | 5.N 1T.TC |
    And the desk has these levers for interlocking "X":
      | Name | Style  |
      | 5    | switch |
    When the layout is derived
    Then "5" is powered
    And nothing is reported on "5"

  @switch.lever.hand
  Scenario: an uncontrolled hand-throw switch with a lever
    Given interlocking "X" has these appliances:
      | Name | Appliance | Authorization | Operation |
      | 5    | switch    | uncontrolled  | manual    |
    And interlocking "X" has these wires:
      | Pins      |
      | 5.N 1T.TC |
    And the desk has these levers for interlocking "X":
      | Name | Style  |
      | 5    | switch |
    When the layout is derived
    Then it is reported as an error on "5"

  @switch.kind
  Scenario Outline: a switch whose Authorization and Operation are no switch
    Given interlocking "X" has these appliances:
      | Name | Appliance | Authorization   | Operation   |
      | 5    | switch    | <authorization> | <operation> |
    And interlocking "X" has these wires:
      | Pins      |
      | 5.N 1T.TC |
    When the layout is derived
    Then it is reported as an error on "5"
    And "5" is not powered

    Examples:
      | authorization | operation |
      | controlled    | manual    |
      | dual          | manual    |
      | controlled    |           |
      |               | power     |
      | yard          | power     |
      | uncontrolled  | hand      |
