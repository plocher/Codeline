Feature: The track a lamp, contact or actuator stands on, as written
  A lamp's, contact's or actuator's one pin (issue 82): the track pins on its wire, the piece of track the
  derivation then places it on, the maintainer-call wire, and the one pin that is an error. Track with no circuit
  is track like any other (the owner, 2026-11-09). The relation is one-sided: no track pin names the appliance
  back. The piece and its circuit are derived, and are read here to show that the importer stated enough.
  The drawing is the Sargent shape of track_joint_signal.feature: one switch inside three signal joints of house
  East. Each scenario states the three nets it draws something on (r, e1, s1) and adds its own symbols.

  Background:
    Given this drawing of interlocking "X":
      | Ref | Symbol                                      | Role      | Kind           | Appliance     | Style  | Name   | TC    | CP Name | Direction |
      | H1  | Railroad-Trackplan:House                    | STRUCTURE | CONTROL_POINT  |               |        |        |       | East    |           |
      | SW1 | Railroad-Trackplan:Switch_Lock              | APPLIANCE |                | switch        | lock   | 835    | 835T1 | East    |           |
      | J1  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | J2  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | J3  | Railroad-Trackplan:IRJ-Signal               | TRACK     | IRJ_SIGNAL     |               |        |        |       | East    |           |
      | M1  | Railroad-Trackplan:Mast_Double              | APPLIANCE | CONTROLLED     | mast          | double | 836NAB |       |         |           |
      | M2  | Railroad-Trackplan:Mast_Single              | APPLIANCE | CONTROLLED     | mast          | single | 836SA  |       |         |           |
      | M3  | Railroad-Trackplan:Mast_Dwarf               | APPLIANCE | CONTROLLED     | mast          | dwarf  | 836SB  |       |         |           |
      | TC1 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1NAT   |       | East    |           |
      | TC2 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 1SAT   |       | East    |           |
      | TC3 | Railroad-Trackplan:Track Circuit            | APPLIANCE |                | track_circuit |        | 2SAT   |       | East    |           |
      | NX1 | Railroad-Trackplan:NextCP                   | TRACK     | NEXT_CP        |               |        |        |       |         |           |
      | R1  | Railroad-Trackplan:GCOR Rule 9.14 DoT_Right | POLICY    | GCOR_RULE_9_14 |               |        |        |       |         | RIGHT     |
    And these nets:
      | Net | Pins                      |
      | c   | SW1.C J1.A                |
      | n   | SW1.N J2.A                |
      | w   | J1.B TC1.TC NX1.To R1.To  |
      | e2  | J3.B TC3.TC               |
      | s2  | J2.SIGNAL M2.SIGNAL       |
      | s3  | J3.SIGNAL M3.SIGNAL       |
      | h1  | HA.M M1.H1                |
      | h2  | HB.M M1.H2                |
      | h3  | HC.M M2.H                 |
      | h4  | HD.M M3.H                 |

  Scenario: through a switch port, the piece is named by the switch's OS circuit
    Given these symbols too:
      | Ref | Symbol                    | Role      | Appliance | Name |
      | K1  | Railroad-Trackplan:Sensor | APPLIANCE | contact   | HTR  |
    And these nets:
      | Net | Pins                  |
      | r   | SW1.R J3.A K1.SENSOR  |
      | e1  | J2.B TC2.TC           |
      | s1  | J1.SIGNAL M1.SIGNAL   |
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/HTR/relations":
      """
      {"track": ["<J3.governed>", "X:835.R"]}
      """
    And the file holds at "interlockings/X/appliances/HTR/derived/track":
      """
      "X:835T1"
      """
    And the file holds at "interlockings/X/appliances/HTR/derived/circuits":
      """
      {"track": "X:835T1"}
      """
    And no diagnostic "appliance" is reported

  Scenario: the three appliances read alike, whatever their pin is called
    The same track pins for all three, none of them another appliance's pin, and no track pin names them back: the
    marker 1SAT names the joint alone, as it does with none of the three drawn.
    Given these symbols too:
      | Ref | Symbol                      | Role      | Appliance | Name |
      | K1  | Railroad-Trackplan:Sensor   | APPLIANCE | contact   | HTR  |
      | L1  | Railroad-Trackplan:Lamp     | APPLIANCE | lamp      | NFL  |
      | A1  | Railroad-Trackplan:Actuator | APPLIANCE | actuator  | HTR2 |
    And these nets:
      | Net | Pins                                       |
      | r   | SW1.R J3.A                                 |
      | e1  | J2.B TC2.TC K1.SENSOR L1.LAMP A1.ACTUATOR  |
      | s1  | J1.SIGNAL M1.SIGNAL                        |
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/HTR/relations":
      """
      {"track": ["<J2.approach>", "X:1SAT.TC"]}
      """
    And the file holds at "interlockings/X/appliances/NFL/relations":
      """
      {"track": ["<J2.approach>", "X:1SAT.TC"]}
      """
    And the file holds at "interlockings/X/appliances/HTR2/relations":
      """
      {"track": ["<J2.approach>", "X:1SAT.TC"]}
      """
    And the file holds at "interlockings/X/appliances/HTR/derived/track":
      """
      "X:1SAT"
      """
    And the file holds at "interlockings/X/appliances/NFL/derived/track":
      """
      "X:1SAT"
      """
    And the file holds at "interlockings/X/appliances/HTR2/derived/track":
      """
      "X:1SAT"
      """
    And the file holds at "interlockings/X/appliances/1SAT/relations/TC":
      """
      ["<J2.approach>"]
      """
    And the file holds at "interlockings/X/appliances/HTR2/given":
      """
      {"Appliance": "actuator"}
      """
    And the file is valid

  Scenario: track with no circuit is track, and the piece gets a name
    An industry end names its track. Nobody named the piece beyond the joint: it is named from one of its pins, and
    that is reported for information, not as an import error.
    Given these symbols too:
      | Ref | Symbol                      | Role      | Kind     | Appliance | Name       |
      | L1  | Railroad-Trackplan:Lamp     | APPLIANCE |          | lamp      | NFL        |
      | L2  | Railroad-Trackplan:Lamp     | APPLIANCE |          | lamp      | SFL        |
      | J9  | Railroad-Trackplan:IRJ      | TRACK     | IRJ      |           |            |
      | I9  | Railroad-Trackplan:Industry | TRACK     | INDUSTRY |           | BeetLoader |
    And these nets:
      | Net  | Pins                 |
      | r    | SW1.R J3.A           |
      | e1   | J2.B TC2.TC          |
      | s1   | J1.SIGNAL M1.SIGNAL  |
      | dark | J9.A L1.LAMP         |
      | spur | J9.B I9.EoT L2.LAMP  |
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/SFL/derived/track":
      """
      "X:BeetLoader"
      """
    And the file holds at "interlockings/X/appliances/NFL/derived/track":
      """
      "track@<J9.A>"
      """
    And the file holds nothing at "interlockings/X/appliances/NFL/derived/circuits"
    And the file holds nothing at "interlockings/X/appliances/SFL/derived/circuits"
    And the diagnostics "appliance" are:
      | Code                    | On  | Level |
      | appliance.track.unnamed | NFL | info  |
    And the file is valid

  Scenario: a maintainer call on its house is no error, and a lamp on a signal wire or a house's code line pin is
    Given these symbols too:
      | Ref | Symbol                            | Role      | Appliance | Style           | Name |
      | MC1 | Railroad-Trackplan:MaintainerCall | APPLIANCE | lamp      | maintainer_call | 1MC  |
      | L1  | Railroad-Trackplan:Lamp           | APPLIANCE | lamp      |                 | NFL  |
      | L2  | Railroad-Trackplan:Lamp           | APPLIANCE | lamp      |                 | SFL  |
    And these nets:
      | Net | Pins                         |
      | r   | SW1.R J3.A                   |
      | e1  | J2.B TC2.TC                  |
      | s1  | J1.SIGNAL M1.SIGNAL L1.LAMP  |
      | mc  | H1.MC MC1.MC                 |
      | cl  | H1.Codeline L2.LAMP          |
    When the drawing is imported
    Then the file holds at "interlockings/X/appliances/1MC/relations":
      """
      {"house": "X:East"}
      """
    And the file holds nothing at "interlockings/X/appliances/NFL/relations"
    And the file holds nothing at "interlockings/X/appliances/SFL/relations"
    And the diagnostics "appliance" are:
      | Code                | On | Level |
      | appliance.track_pin | L1 | error |
      | appliance.track_pin | L2 | error |
