Feature: The faces of a train order board, as written
  A train order board (Appliance train_order; the owner, 2026-11-03, 2026-11-08) is an
  operator-controlled non-vital indicator at a timetable station. Its faces are the pins of its
  field mast device (Appliance train_order_mast): a head or a fascia lever (Appliance lever,
  Style train_order) whose IND wire reaches a face pin is that face's. The importer's part: each
  head's and lever's board and face, the lever's bindings, and the diagnostics about the drawing.

  Background:
    Given this drawing of interlocking "X":
      | Ref | Symbol                                       | Role      | Kind          | Appliance        | Style       | IC      | Address | Name   | Station | Milepost | CP Name | Interlocking |
      | ST1 | Railroad-Trackplan:Station                   | STRUCTURE | STATION       |                  |             |         |         | Gilroy |         | 77.9     |         |              |
      | H1  | Railroad-Trackplan:House                     | STRUCTURE | CONTROL_POINT |                  |             |         |         |        |         |          | East    |              |
      | TC1 | Railroad-Trackplan:Track Circuit             | APPLIANCE |               | track_circuit    |             |         |         | 1NAT   |         |          |         |              |
      | NX1 | Railroad-Trackplan:NextCP                    | TRACK     | NEXT_CP       |                  |             |         |         |        |         |          |         | Lick         |
      | TO1 | Railroad-Trackplan:Train Order Mast Double   | APPLIANCE |               | train_order      | double      |         |         | Gilroy | Gilroy  |          |         |              |
      | DM1 | Railroad-Field:Device-TrainOrder-Mast-Double | DEVICE    |               | train_order_mast |             |         |         | Gilroy |         |          |         |              |
      | HE  | Railroad-Field:Device-Head-Semaphore-UQ      | DEVICE    |               | head             | UQ          |         |         |        |         |          |         |              |
      | HW  | Railroad-Field:Device-Head-Semaphore-UQ      | DEVICE    |               | head             | UQ          |         |         |        |         |          |         |              |
      | LE  | Railroad-Field:Local-TrainOrder              | DEVICE    |               | lever            | train_order |         |         |        |         |          |         |              |
      | LW  | Railroad-Field:Local-TrainOrder              | DEVICE    |               | lever            | train_order |         |         |        |         |          |         |              |
      | X1  | Railroad-HardwareIO:Driver-I2C-MAX7311       | IODRIVER  |               |                  |             | MAX7311 | 0x20    |        |         |          |         |              |

  Scenario: its faces are its field mast's pins, each with its head and its lever
    The owner, 2026-11-08: a head's or a lever's IND wire reaches a face pin of the train order
    mast device; the lever's STOP and SLOW bind to the driver pins their wires reach; the mast
    device itself binds nothing.
    Given these nets:
      | Net | Pins                |
      | w   | TC1.TC NX1.To       |
      | bus | P1.IOBus X1.IOBus   |
      | e   | DM1.E HE.IND LE.IND |
      | w2  | DM1.W HW.IND LW.IND |
      | es  | LE.STOP X1.A0       |
      | el  | LE.SLOW X1.A1       |
      | ws  | LW.STOP X1.A2       |
    When the drawing is imported
    Then no error is reported
    And no diagnostic "train_order. head. lever." is reported
    And the file holds at "interlockings/X/devices":
      """
      [{"given": {"Appliance": "train_order_mast", "Name": "Gilroy"}, "derived": {"serves": "X:Gilroy"}},
       {"given": {"Appliance": "head", "Style": "UQ"}, "relations": {"appliance": "X:Gilroy", "part": "E"}, "derived": {"serves": "X:Gilroy"}},
       {"given": {"Appliance": "head", "Style": "UQ"}, "relations": {"appliance": "X:Gilroy", "part": "W"}, "derived": {"serves": "X:Gilroy"}},
       {"given": {"Appliance": "lever", "Style": "train_order"}, "derived": {"serves": "X:Gilroy"},
        "relations": {"appliance": "X:Gilroy", "part": "E", "bindings": {"SLOW": {"route": "Alpha/0x20/A1", "sense": "high"},
                                                                      "STOP": {"route": "Alpha/0x20/A0", "sense": "high"}}}},
       {"given": {"Appliance": "lever", "Style": "train_order"}, "derived": {"serves": "X:Gilroy"},
        "relations": {"appliance": "X:Gilroy", "part": "W", "bindings": {"STOP": {"route": "Alpha/0x20/A2", "sense": "high"}}}}]
      """
    And the head "HE" is on face "E" of "Gilroy"
    And the head "HW" is on face "W" of "Gilroy"
    And the lever "LE" is on face "E" of "Gilroy"
    And the lever "LW" is on face "W" of "Gilroy"
    And the lever "LE" binds "SLOW" to "Alpha/0x20/A1"
    And the lever "LW" binds "STOP" to "Alpha/0x20/A2"
    And the file is valid

  Scenario: a lever wired to no face is missing its face and states no board, each lever by itself
    Not yet drawn (the owner, 2026-11-08). The levers are anonymous: each is located by its symbol.
    Given these nets:
      | Net | Pins              |
      | w   | TC1.TC NX1.To     |
      | bus | P1.IOBus X1.IOBus |
      | es  | LE.STOP X1.A0     |
    When the drawing is imported
    Then the diagnostics "lever." are:
      | Code       | On                                | Level   |
      | lever.face | Railroad-Field:Local-TrainOrder() | missing |
      | lever.face | Railroad-Field:Local-TrainOrder() | missing |
    And the file holds at "interlockings/X/devices":
      """
      [{"given": {"Appliance": "train_order_mast", "Name": "Gilroy"}, "derived": {"serves": "X:Gilroy"}},
       {"given": {"Appliance": "head", "Style": "UQ"}},
       {"given": {"Appliance": "head", "Style": "UQ"}},
       {"given": {"Appliance": "lever", "Style": "train_order"}, "relations": {"bindings": {"STOP": {"route": "Alpha/0x20/A0", "sense": "high"}}}},
       {"given": {"Appliance": "lever", "Style": "train_order"}}]
      """

  Scenario: a lever wired to two faces is an error
    Wrong, not merely not yet drawn (the owner, 2026-11-08).
    Given these nets:
      | Net | Pins               |
      | w   | TC1.TC NX1.To      |
      | bus | P1.IOBus X1.IOBus  |
      | ew  | DM1.E DM1.W LE.IND |
    When the drawing is imported
    Then the diagnostics "lever.faces" are:
      | Code        | On                                | Level |
      | lever.faces | Railroad-Field:Local-TrainOrder() | error |

  Scenario: a head on two face pins is reported as a head on two masts is, and is asked for no letter or Name
    A head is anonymous (issue #80): it is located by its symbol.
    Given these nets:
      | Net | Pins               |
      | w   | TC1.TC NX1.To      |
      | ew  | DM1.E DM1.W HE.IND |
    When the drawing is imported
    Then the diagnostics "head.masts" are:
      | Code       | On                                        |
      | head.masts | Railroad-Field:Device-Head-Semaphore-UQ() |
    And no diagnostic "head.letter identity.name" is reported
