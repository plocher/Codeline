Feature: The SPCoast drawing, imported whole
  The importer's integration gate: a whole KiCad project, the SPCoast test corpus. The corpus is the Railroad
  drawing at the commit tests/layout_model/fixtures/spcoast.corpus.json pins, read through a netlist exported
  now by kicad-cli and deleted at once, with its sheets and its symbol libraries at the same commit. The file
  the importer writes from it is frozen beside the pin as spcoast.layout.json, which is also the fixture of the
  derivation's unit tests. An edit to the live drawing changes nothing here (the owner, 2026-11-14).

  The frozen file states every fact the donor's corpus gates read one by one (its relation table, its
  trackplan, its geometry): a change of any of them shows as a difference from the frozen file. When the
  importer's behaviour changes on purpose, the fixture is built again and the difference is reviewed.

  Without kicad-cli, or without the Railroad repository and the commit, these scenarios are skipped.

  Background:
    Given the SPCoast drawing at its pinned commit

  Scenario: the corpus imports as the frozen fixture
    When it is imported
    Then no error is reported
    And the file is valid
    And the file written is the frozen fixture, byte for byte
    And the file written is read and written back unchanged

  Scenario: the corpus reports what the owner knows of, and every relation is found by its wire
    The importer writes no file while an error stands, and this drawing has none. No relation is missing: each
    is stated by its wire (ADR 0012 section 4), so no fallback is needed. What is reported: the two PCA9685
    boards drawn before their symbols stated a Kind, the twelve CONTROLLED masts of signals with no desk lever
    and, as information, the limits of the seven interlockings.
    When it is imported
    Then these diagnostics are reported, and no other:
      | Code          | Level   | Count |
      | driver.kind   | missing |     2 |
      | mast.lever    | missing |    12 |
      | regime.limits | info    |     7 |

  Scenario: nothing but geometry comes from a coordinate
    ADR 0010, DoD3. The semantic sections are read from fields and wires alone: the same drawing imported
    with no geometry gives the same file, less each interlocking's geometry, the glyphs and the libraries'
    provenance.
    When it is imported
    Then imported with no geometry, the file is the same less its geometry, its glyphs and its libraries' provenance

  Scenario: a sheet moved on the page changes nothing
    ADR 0010, DoD2. A frame's coordinates are relative to its own sheet's drawing: every coordinate of
    Sargent's trackplan sheet translated by one amount reads as the same geometry.
    When it is imported
    Then with every coordinate of the sheet of "Sargent" moved by (17.78, -5.08), the geometry read is the same

  Scenario: the placement the file states puts every pin where KiCad puts it
    ADR 0010 section 4.3. A placement is the anchor's position, a rotation and a mirror. Applied to the glyph,
    it lands each pin of each placed symbol of the corpus where KiCad's own placement does.
    When it is imported
    Then every pin of every placed symbol is where KiCad places it

  Scenario: with the Kind its symbol will state, each PCA9685 of the corpus carries only what suits its board
    Issue 159 of the donor. The corpus predates Kind on the two PCA9685 symbols. Stated as the library will
    state it (SERVO on Driver-I2C-PCA9685-Servo, PWM on Driver-I2C-PCA9685-PWM), Sargent's 0x27 carries
    switch 1's motor and a semaphore's servo encoder, 0x26 the lamps of its masts behind encoders, nothing is
    on the wrong board, and Kind is written beside IC.
    When each "Railroad-HardwareIO:Driver-I2C-PCA9685-Servo" states Kind "SERVO"
    And each "Railroad-HardwareIO:Driver-I2C-PCA9685-PWM" states Kind "PWM"
    Then no "driver.flavor driver.kind" is reported for the drawing so stated
    And the driver "0x26" on "Sargent" of the drawing so stated is written as:
      """
      {"IC": "PCA9685", "Kind": "PWM"}
      """
    And the driver "0x27" on "Sargent" of the drawing so stated is written as:
      """
      {"IC": "PCA9685", "Kind": "SERVO"}
      """
    And a "Railroad-HardwareIO:Driver-I2C-PCA9685-Servo" of the drawing carries on its pins only: DEVICE, ENCODER
    And a "Railroad-HardwareIO:Driver-I2C-PCA9685-PWM" of the drawing carries on its pins only: ENCODER
