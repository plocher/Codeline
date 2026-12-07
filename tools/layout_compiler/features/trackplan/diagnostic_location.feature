Feature: Where a diagnostic is located
  A rule check of the derivation names the model path of what it is about, and every entity of a
  relationship. The importer appends the place in the drawing: the sheet and
  library:symbol(Name), never a KiCad reference (the owner, 2026-11-13). An import diagnostic is
  located in the drawing only, in KiCad terms; it has no model path. (ADR 0012 §3.3)

  Background: one switch inside three signal joints of house East
    Given this drawing of interlocking "X":
      | Ref | Symbol                                      | Role      | Kind           | Appliance     | Style  | Name   | TC    | CP Name | Direction |
      | H1  | Railroad-Trackplan:House                    | STRUCTURE | CONTROL_POINT  |               |        |        |       | East    |           |
      | SW1 | Railroad-Trackplan:Switch_Lock              | APPLIANCE |                | switch        | lock   | 835    | 835T1 | East    |           |
      | J1  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | J2  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | J3  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | M1  | Railroad-Trackplan:Mast_Double              | APPLIANCE | CONTROLLED     | mast          | double | 836NAB |       |         |           |
      | M2  | Railroad-Trackplan:Mast_Single              | APPLIANCE | CONTROLLED     | mast          | single | 836SA  |       |         |           |
      | TC1 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1NAT   |       | East    |           |
      | TC2 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1SAT   |       | East    |           |
      | TC3 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 2SAT   |       | East    |           |
      | NX1 | Railroad-Trackplan:NextCP                   | TRACK     | NEXT_CP        |               |        |        |       |         |           |
      | R1  | Railroad-Trackplan:GCOR Rule 9.14 DoT_Right | POLICY    | GCOR_RULE_9_14 |               |        |        |       |         | RIGHT     |

  Scenario: a derived diagnostic keeps its model path, and the importer adds the symbol
    The derivation names the model path; the importer appends the sheet and library:symbol(Name).
    A row has no Name: its id is in the model path, and its symbol is named without one.
    Given these symbols too:
      | Ref | Symbol                        | Role      | Kind       | Appliance | Style | Name  |
      | M3  | Railroad-Trackplan:Mast_Dwarf | APPLIANCE | CONTROLLED | mast      | dwarf | 836SB |
    And these nets:
      | Net | Pins                      |
      | c   | SW1.C J1.A                |
      | n   | SW1.N J2.A                |
      | r   | SW1.R J3.A                |
      | w   | J1.B TC1.TC NX1.To R1.To  |
      | e1  | J2.B TC2.TC               |
      | e2  | J3.B TC3.TC               |
      | s1  | J1.SIGNAL M1.SIGNAL       |
      | s2  | J2.SIGNAL M2.SIGNAL       |
    When the drawing is imported
    Then the one diagnostic "mast.joint" has the model path "interlockings/X/appliances/836SB"
    And the one diagnostic "mast.joint" is located in the drawing at "/X/Railroad-Trackplan:Mast_Dwarf(836SB)"
    And the printed line of the one diagnostic "mast.joint" ends with "at /X/Railroad-Trackplan:Mast_Dwarf(836SB)"
    And the one diagnostic "next_cp.interlocking" has the model path "interlockings/X/track/ends/<NX1>"
    And the one diagnostic "next_cp.interlocking" is located in the drawing at "/X/Railroad-Trackplan:NextCP()"

  Scenario: an import diagnostic is located in the drawing, not the model
    The switch's N and R are on one wire: track.shorted is the importer's own finding.
    Given these symbols too:
      | Ref | Symbol                        | Role      | Kind       | Appliance | Style | Name  |
      | M3  | Railroad-Trackplan:Mast_Dwarf | APPLIANCE | CONTROLLED | mast      | dwarf | 836SB |
    And these nets:
      | Net | Pins                      |
      | c   | SW1.C J1.A                |
      | n   | SW1.N SW1.R J2.A J3.A     |
      | w   | J1.B TC1.TC NX1.To R1.To  |
      | e1  | J2.B TC2.TC               |
      | e2  | J3.B TC3.TC               |
      | s1  | J1.SIGNAL M1.SIGNAL       |
      | s2  | J2.SIGNAL M2.SIGNAL       |
      | s3  | J3.SIGNAL M3.SIGNAL       |
    When the drawing is imported
    Then the one diagnostic "track.shorted" has no model path and names no entity
    And the one diagnostic "track.shorted" is located in the drawing at "/X/Railroad-Trackplan:Switch_Lock(835)"

  Scenario: the importer locates every party of a relationship
    A rule check names every entity it is about; the importer locates each in the drawing. Here
    the dwarf 836SAB and the mast 836SA both claim head A of signal 836 on side S.
    Given these symbols too:
      | Ref | Symbol                        | Role      | Kind       | Appliance | Style | Name   |
      | M3  | Railroad-Trackplan:Mast_Dwarf | APPLIANCE | CONTROLLED | mast      | dwarf | 836SAB |
    And these nets:
      | Net | Pins                      |
      | c   | SW1.C J1.A                |
      | n   | SW1.N J2.A                |
      | r   | SW1.R J3.A                |
      | w   | J1.B TC1.TC NX1.To R1.To  |
      | e1  | J2.B TC2.TC               |
      | e2  | J3.B TC3.TC               |
      | s1  | J1.SIGNAL M1.SIGNAL       |
      | s2  | J2.SIGNAL M2.SIGNAL       |
      | s3  | J3.SIGNAL M3.SIGNAL       |
    When the drawing is imported
    Then the one diagnostic "mast.letters" names these entities, in order:
      | Entity                            |
      | interlockings/X/appliances/836SAB |
      | interlockings/X/appliances/836SA  |
    And the one diagnostic "mast.letters" is located in the drawing at "/X/Railroad-Trackplan:Mast_Dwarf(836SAB); /X/Railroad-Trackplan:Mast_Single(836SA)"
    And the printed line of the one diagnostic "mast.letters" ends with "[interlockings/X/appliances/836SAB]  at /X/Railroad-Trackplan:Mast_Dwarf(836SAB); /X/Railroad-Trackplan:Mast_Single(836SA)"
