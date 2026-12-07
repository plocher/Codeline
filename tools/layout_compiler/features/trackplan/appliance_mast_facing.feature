Feature: A mast's Name states its atoms, and its glyph must face the way the Name says
  A mast's Name is shorthand for its atoms, which the importer states (the owner, 2026-11-12): given.signal,
  given.heads and relations.facing. The Name is the appliance's key and is not read downstream. A Name that is
  not the grammar states none of the atoms and is reported as missing (mast.name).
  The glyph's turn must agree with the stated facing (geometry.facing): an unturned mast glyph faces LEFT, one
  turned half way round faces RIGHT, and a quarter turn says nothing. The glyph gives the facing only where the
  Name does not.

  Background:
    Given these symbols, with no scaffolding:
      | Ref | Symbol                       | Sheet | Value   | Role      | Kind         | Name    | Board  |
      | RR1 | Railroad-Office:Railroad     | /     | SPCoast | STRUCTURE | RAILROAD     | SPCoast |        |
      | P1  | Railroad-Office:Processor    | /X/   | Alpha   | STRUCTURE | PROCESSOR    | Alpha   | cpNode |
      | IX1 | Railroad-Office:Interlocking | /X/   | X       | STRUCTURE | INTERLOCKING | X       |        |
    And these nets:
      | Net | Pins                       |
      | n1  | IX1.Processor P1.Processor |

  Scenario: the atoms are stated, and the Name is the key alone
    Given these symbols, with no scaffolding:
      | Ref | Symbol                                        | Sheet | Value  | Role      | Appliance | Kind       | Style  | Name   |
      | M1  | Railroad-Office:Signal Mast Double CONTROLLED | /X/   | 784WBC | APPLIANCE | mast      | CONTROLLED | double | 784WBC |
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/784WBC/given":
      """
      {"Appliance": "mast", "Kind": "CONTROLLED", "Style": "double", "signal": "784", "heads": "B,C"}
      """
    And the file holds at "interlockings/X/appliances/784WBC/relations":
      """
      {"facing": "LEFT"}
      """
    And no diagnostic "mast.name" is reported

  Scenario: a Name that is not the grammar states no signal, no heads and no facing
    Given these symbols, with no scaffolding:
      | Ref | Symbol                                        | Sheet | Value | Role      | Appliance | Kind       | Style  | Name  |
      | M1  | Railroad-Office:Signal Mast Double CONTROLLED | /X/   | EastA | APPLIANCE | mast      | CONTROLLED | double | EastA |
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/EastA/given":
      """
      {"Appliance": "mast", "Kind": "CONTROLLED", "Style": "double"}
      """
    And the file holds nothing at "interlockings/X/appliances/EastA/relations"
    And the diagnostics "mast.name" are:
      | Code      | On | Level   |
      | mast.name | M1 | missing |

  Scenario Outline: a glyph turned <rotation> degrees does not contradict a Name that says LEFT
    Given these symbols, with no scaffolding:
      | Ref | Symbol                                        | Sheet | Value  | Role      | Appliance | Kind       | Style  | Name   |
      | M1  | Railroad-Office:Signal Mast Double CONTROLLED | /X/   | 784WBC | APPLIANCE | mast      | CONTROLLED | double | 784WBC |
    When the drawing is imported with these mast glyphs placed:
      | Interlocking | Appliance | Rotation   |
      | X            | 784WBC    | <rotation> |
    Then "784WBC" states the relation facing "LEFT"
    And no diagnostic "geometry.facing" is reported

    Examples: unturned faces LEFT, and a quarter turn says nothing
      | rotation |
      | 0        |
      | 90       |

  Scenario: a glyph turned half way round under a Name that says LEFT is reported, and the Name's facing stands
    Given these symbols, with no scaffolding:
      | Ref | Symbol                                        | Sheet | Value  | Role      | Appliance | Kind       | Style  | Name   |
      | M1  | Railroad-Office:Signal Mast Double CONTROLLED | /X/   | 784WBC | APPLIANCE | mast      | CONTROLLED | double | 784WBC |
    When the drawing is imported with these mast glyphs placed:
      | Interlocking | Appliance | Rotation |
      | X            | 784WBC    | 180      |
    Then "784WBC" states the relation facing "LEFT"
    And the diagnostics "geometry.facing" are:
      | Code            | On | Level   |
      | geometry.facing | M1 | warning |

  Scenario: where the Name says no facing, the glyph's turn is the statement
    Given these symbols, with no scaffolding:
      | Ref | Symbol                                        | Sheet | Value | Role      | Appliance | Kind       | Style  | Name  |
      | M1  | Railroad-Office:Signal Mast Double CONTROLLED | /X/   | EastA | APPLIANCE | mast      | CONTROLLED | double | EastA |
    When the drawing is imported with these mast glyphs placed:
      | Interlocking | Appliance | Rotation |
      | X            | EastA     | 180      |
    Then "EastA" states the relation facing "RIGHT"
    And no diagnostic "geometry.facing" is reported
