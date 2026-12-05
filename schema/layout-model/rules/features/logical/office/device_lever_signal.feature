Feature: A signal lever works the masts of its signal
  A desk signal lever is named for a signal number. It works every mast of its interlocking that states that
  signal number, whichever way each faces; the link is the stated number, never a reading of a mast's Name.
  A CONTROLLED mast is the dispatcher's: a desk signal lever of its signal number must be on a column of the
  office. One with none is missing, like a powered switch that no lever works. An ABSOLUTE or PERMISSIVE mast
  is automatic and has no lever. (ADR 0003 rule 5, ADR 0013 §5; the owner 2026-11-12)

  The complement: a desk signal lever none of whose masts is CONTROLLED works nothing the dispatcher controls; it is
  missing, like a lever with no masts is an error (the owner, 2026-11-13: Corporal's lever 832 before the renumber,
  its masts PERMISSIVE).

  A lever machine's signal is its lever's number. An office that is no lever machine (a screen office, such as
  CATS) has no levers and names its signals as it likes: there a signal is a name, and a CONTROLLED mast is asked
  for no lever. What an office is, its office unit states: Style US&S or GRS is a lever machine, and so is any
  office unit drawn with a column or a lever. (Schema 3.7.0; the owner 2026-12-05; Codeline issue 11)

  Background: Luchessa's signal 784, two masts
    Given interlocking "Luchessa" has these appliances:
      | Name   | Appliance | Style  | Kind       | signal | heads | relations.facing |
      | 784EAB | mast      | double | CONTROLLED | 784    | A,B   | RIGHT            |
      | 784WBC | mast      | double | CONTROLLED | 784    | B,C   | LEFT             |

  Scenario: the desk lever 784 works both masts of signal 784
    Given the desk has these levers for interlocking "Luchessa":
      | Name | Style  |
      | 784  | signal |
    When the layout is derived
    Then lever "784" serves "Luchessa:784"
    And lever "784" works masts "Luchessa:784EAB, Luchessa:784WBC"

  @lever.serves
  Scenario: a signal lever whose number no mast states
    Given the desk has these levers for interlocking "Luchessa":
      | Name | Style  |
      | 786  | signal |
    When the layout is derived
    Then it is reported as an error on "0"

  @mast.lever
  Scenario: a controlled mast with a desk lever
    Given the desk has these levers for interlocking "Luchessa":
      | Name | Style  |
      | 784  | signal |
    When the layout is derived
    Then it is not reported

  @mast.lever
  Scenario: Sargent's 836NAB, 836SA and 836SB are controlled but no desk lever 836 exists
    Given interlocking "Sargent" has these appliances:
      | Name   | Appliance | Style  | Kind       | signal | heads |
      | 836NAB | mast      | double | CONTROLLED | 836    | A,B   |
      | 836SA  | mast      | single | CONTROLLED | 836    | A     |
      | 836SB  | mast      | dwarf  | CONTROLLED | 836    | B     |
    And the desk has these levers for interlocking "Luchessa":
      | Name | Style  |
      | 784  | signal |
    When the layout is derived
    Then it is reported as missing on "836NAB"
    And it is reported as missing on "836SA"
    And it is reported as missing on "836SB"

  @mast.lever
  Scenario: an automatic mast has no lever
    Given interlocking "Sargent" has these appliances:
      | Name  | Appliance | Style  | Kind       | signal | heads |
      | 833NA | mast      | single | PERMISSIVE | 833    | A     |
      | 832SA | mast      | single | ABSOLUTE   | 832    | A     |
    And the desk has these levers for interlocking "Luchessa":
      | Name | Style  |
      | 784  | signal |
    When the layout is derived
    Then it is not reported

  @lever.masts
  Scenario: a signal lever whose masts are all automatic
    Given interlocking "Corporal" has these appliances:
      | Name  | Appliance | Style  | Kind       | signal | heads | relations.facing |
      | 832NA | mast      | single | PERMISSIVE | 832    | A     | LEFT             |
      | 832SA | mast      | single | PERMISSIVE | 832    | A     | RIGHT            |
    And the desk has these levers for interlocking "Corporal":
      | Name | Style  |
      | 832  | signal |
    When the layout is derived
    Then lever "832" works masts "Corporal:832NA, Corporal:832SA"
    And it is reported as missing on "0"

  @lever.masts
  Scenario: a signal lever with one controlled mast among automatic ones
    Given interlocking "Corporal" has these appliances:
      | Name  | Appliance | Style  | Kind       | signal | heads | relations.facing |
      | 832NA | mast      | single | CONTROLLED | 832    | A     | LEFT             |
      | 832SA | mast      | single | PERMISSIVE | 832    | A     | RIGHT            |
    And the desk has these levers for interlocking "Corporal":
      | Name | Style  |
      | 832  | signal |
    When the layout is derived
    Then it is not reported

  @mast.signal
  Scenario: a named signal under a lever machine
    Given office unit "Desk" has Style "US&S"
    And interlocking "Sargent" has these appliances:
      | Name   | Appliance | Style  | Kind       | signal | heads |
      | M010AB | mast      | double | CONTROLLED | M010   | A,B   |
    When the layout is derived
    Then it is reported as an error on "M010AB"

  @mast.signal
  Scenario: a lever machine drawn with a lever and no Style is still a lever machine
    Given interlocking "Sargent" has these appliances:
      | Name   | Appliance | Style  | Kind       | signal | heads |
      | M010AB | mast      | double | CONTROLLED | M010   | A,B   |
    And the desk has these levers for interlocking "Luchessa":
      | Name | Style  |
      | 784  | signal |
    When the layout is derived
    Then it is reported as an error on "M010AB"

  @mast.signal
  Scenario: a named signal under a screen office is accepted
    Given office unit "CATS" has Style "DigiCon"
    And interlocking "Sargent" has these appliances:
      | Name    | Appliance | Style  | Kind       | signal | heads |
      | M010.AB | mast      | double | CONTROLLED | M010   | A,B   |
    When the layout is derived
    Then it is not reported

  @mast.signal
  Scenario: where no office unit is stated nothing is said of a named signal
    Given interlocking "Sargent" has these appliances:
      | Name    | Appliance | Style  | Kind       | signal | heads |
      | M010.AB | mast      | double | CONTROLLED | M010   | A,B   |
    When the layout is derived
    Then it is not reported

  @mast.lever
  Scenario: a controlled mast under a screen office is asked for no lever
    Given office unit "CATS" has Style "DigiCon"
    And interlocking "Sargent" has these appliances:
      | Name    | Appliance | Style  | Kind       | signal | heads |
      | M010.AB | mast      | double | CONTROLLED | M010   | A,B   |
    When the layout is derived
    Then it is not reported

  @mast.letters
  Scenario: the masts of a named signal share its head letters by the same rule
    Given office unit "CATS" has Style "DigiCon"
    And interlocking "Sargent" has these appliances:
      | Name    | Appliance | Style  | Kind       | signal | heads | relations.facing |
      | M010.AB | mast      | double | CONTROLLED | M010   | A,B   | RIGHT            |
      | M010.BC | mast      | double | CONTROLLED | M010   | B,C   | RIGHT            |
    When the layout is derived
    Then it is reported as an error on "M010.BC"
