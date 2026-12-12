Feature: The dispatcher's functions follow from the plant, and a derived file holds them
  The office's functions follow from the plant as the data model states it (the owner, 2026-12-05 and 06; Codeline
  issue 14). What the dispatcher controls
  and is shown is a fact of the switches, signals and calls of an interlocking, whatever office works it: a lever
  machine and a screen are the same office drawn two ways. So the set is the same with levers drawn and with none.
  A switch the dispatcher throws gives NORMAL and REVERSE, as controls and as indications. A switch the dispatcher
  releases gives the control RELEASE and the indications RELEASED and REQUEST. A signal is the CONTROLLED masts that
  state it: the control STOP, the indication TIME, and LEFT or RIGHT as both for each way a mast of it faces. A
  maintainer call gives CALL as both. A gang follower and a dependent derail give nothing of their own, nor does an
  uncontrolled switch or an automatic mast. One library works the set out (tools/railroad/office.py) and the
  derivation writes it into the interlocking's derived.functions, where every consumer reads it. Not in it yet: the indications of track circuits and field lamps, since the file does not say which of
  those are the dispatcher's.

  Background:
    Given interlocking "X" has house "East"
    And interlocking "X" has these appliances:
      | Name | Appliance     |
      | 1T   | track_circuit |

  Scenario: switches, a signal and a maintainer call, with no office drawn
    Given interlocking "X" has these appliances:
      | Name  | Appliance | Style           | Kind       | TC   | signal | heads | relations.facing | relations.switch |
      | 5     | switch    | powered         |            | 5T1  |        |       |                  |                  |
      | 7     | switch    | dual            |            | 7T1  |        |       |                  |                  |
      | 9     | switch    | lock            |            | 9T1  |        |       |                  |                  |
      | 6EA   | mast      | single          | CONTROLLED |      | 6      | A     | RIGHT            |                  |
      | 6WA   | mast      | single          | CONTROLLED |      | 6      | A     | LEFT             |                  |
      | 8EA   | mast      | single          | CONTROLLED |      | 8      | A     | RIGHT            |                  |
      | MC    | lamp      | maintainer_call |            |      |        |       |                  |                  |
    When the layout is derived
    Then the dispatcher's set of "X" is
      | Class           | Name | Controls            | Indications         |
      | switch          | 5    | NORMAL, REVERSE     | NORMAL, REVERSE     |
      | switch          | 7    | NORMAL, REVERSE     | NORMAL, REVERSE     |
      | lock            | 9    | RELEASE             | RELEASED, REQUEST   |
      | signal          | 6    | LEFT, RIGHT, STOP   | LEFT, RIGHT, TIME   |
      | signal          | 8    | RIGHT, STOP         | RIGHT, TIME         |
      | maintainer_call | MC   | CALL                | CALL                |

  Scenario: the set is the same when the levers are drawn
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style   | TC  |
      | 5    | switch    | powered | 5T1 |
    And the desk has these levers for interlocking "X":
      | Name | Style  |
      | 5    | switch |
    When the layout is derived
    Then the dispatcher's set of "X" is
      | Class  | Name | Controls        | Indications     |
      | switch | 5    | NORMAL, REVERSE | NORMAL, REVERSE |

  Scenario: a gang follower and a dependent derail are in the set through their leader only
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style          | TC  | relations.switch |
      | 5    | switch    | powered        | 5T1 |                  |
      | 22   | switch    | powered        | 5T1 | X:5              |
      | 5D   | switch    | derail,powered |     | X:5              |
    When the layout is derived
    Then the dispatcher's set of "X" is
      | Class  | Name | Controls        | Indications     |
      | switch | 5    | NORMAL, REVERSE | NORMAL, REVERSE |

  Scenario: what the dispatcher has no part in is not in the set
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style  | Kind       | TC  | signal | heads | relations.facing |
      | 5    | switch    | local  |            | 5T1 |        |       |                  |
      | 7    | switch    | manual |            |     |        |       |                  |
      | 2EA  | mast      | single | PERMISSIVE |     | 2      | A     | RIGHT            |
      | 4EA  | mast      | single | ABSOLUTE   |     | 4      | A     | RIGHT            |
    When the layout is derived
    Then the dispatcher's set of "X" is empty

  Scenario: a spring switch the dispatcher controls, drawn with the two words powered and spring
    Given interlocking "X" has these appliances:
      | Name | Appliance | Style           | TC  |
      | 5    | switch    | powered, spring | 5T1 |
    When the layout is derived
    Then the dispatcher's set of "X" is
      | Class  | Name | Controls        | Indications     |
      | switch | 5    | NORMAL, REVERSE | NORMAL, REVERSE |
