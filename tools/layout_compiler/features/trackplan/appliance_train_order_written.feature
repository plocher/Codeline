Feature: A train order board, as written
  A train order board (Appliance train_order; the owner, 2026-11-03, 2026-11-08) is an
  operator-controlled non-vital indicator at a timetable station, Style single or double as
  drawn, with no pins. The importer's part on the trackplan: the appliance row with its station
  relation. Its faces are its field mast device's (field/device_train_order.feature).

  Background:
    Given this drawing of interlocking "X":
      | Ref | Symbol                                     | Role      | Kind          | Appliance     | Style  | Name   | Station | Milepost | CP Name | Interlocking |
      | ST1 | Railroad-Trackplan:Station                 | STRUCTURE | STATION       |               |        | Gilroy |         | 77.9     |         |              |
      | H1  | Railroad-Trackplan:House                   | STRUCTURE | CONTROL_POINT |               |        |        |         |          | East    |              |
      | TC1 | Railroad-Trackplan:Track Circuit           | APPLIANCE |               | track_circuit |        | 1NAT   |         |          |         |              |
      | NX1 | Railroad-Trackplan:NextCP                  | TRACK     | NEXT_CP       |               |        |        |         |          |         | Lick         |
      | TO1 | Railroad-Trackplan:Train Order Mast Double | APPLIANCE |               | train_order   | double | Gilroy | Gilroy  |          |         |              |

  Scenario: the board is an appliance with its station and no heads
    Which way it faces is the geometry's, and a fragment has none. The trackplan symbol has no
    pins, so the appliance has no heads.
    Given these nets:
      | Net | Pins          |
      | w   | TC1.TC NX1.To |
    When the drawing is imported
    Then no error is reported
    And the file holds at "interlockings/X/appliances/Gilroy/given":
      """
      {"Appliance": "train_order", "Style": "double", "Station": "Gilroy"}
      """
    And the file holds at "interlockings/X/appliances/Gilroy/relations":
      """
      {"station": "Gilroy"}
      """
    And the file holds nothing at "interlockings/X/appliances/Gilroy/heads"
    And the file holds at "layout/stations/Gilroy":
      """
      {"given": {"Kind": "STATION", "Milepost": "77.9"}, "relations": {"interlocking": "X"}}
      """
    And the file is valid

  Scenario: a pin of the board on the track is an error, and is no track pin
    Given these nets:
      | Net | Pins                |
      | w   | TC1.TC NX1.To TO1.H |
    When the drawing is imported
    Then the diagnostics "train_order.track" are:
      | Code              | On  | Level |
      | train_order.track | TO1 | error |
    And the file holds at "interlockings/X/track/ends[NX1]/relations/track":
      """
      ["X:1NAT.TC"]
      """
