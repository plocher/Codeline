Feature: A timetable station is a layout entity
  A Station symbol (STRUCTURE, Kind STATION) is layout.stations.<Name>, its Milepost in given (the owner,
  2026-11-03). The interlocking whose sheet it is drawn under is its relation (ADR 0004 D12), absent for one drawn
  under none.
  Two stations with one Name, the case of the letters not compared, are an error. The second is not written.

  Scenario: a timetable station is a layout entity
    Given these symbols, with no scaffolding:
      | Ref | Symbol                       | Sheet | Value   | Role      | Kind         | Name    | Board  | Milepost |
      | RR1 | Railroad-Office:Railroad     | /     | SPCoast | STRUCTURE | RAILROAD     | SPCoast |        |          |
      | P1  | Railroad-Office:Processor    | /X/   | Alpha   | STRUCTURE | PROCESSOR    | Alpha   | cpNode |          |
      | IX1 | Railroad-Office:Interlocking | /X/   | X       | STRUCTURE | INTERLOCKING | X       |        |          |
      | ST1 | Railroad-Office:Station      | /X/   | Gilroy  | STRUCTURE | STATION      | Gilroy  |        | 77.9     |
      | ST2 | Railroad-Office:Station      | /     | Lick    | STRUCTURE | STATION      | Lick    |        |          |
      | ST3 | Railroad-Office:Station      | /X/   | gilroy  | STRUCTURE | STATION      | gilroy  |        | 78       |
    And these nets:
      | Net | Pins                       |
      | n1  | IX1.Processor P1.Processor |
    When the drawing is imported
    Then the file holds at "layout/stations":
      """
      {"Gilroy": {"given": {"Kind": "STATION", "Milepost": "77.9"}, "relations": {"interlocking": "X"}},
       "Lick":   {"given": {"Kind": "STATION"}}}
      """
    And the diagnostics "station." are:
      | Code              | On  | Level |
      | station.duplicate | ST3 | error |
    And the file is valid
