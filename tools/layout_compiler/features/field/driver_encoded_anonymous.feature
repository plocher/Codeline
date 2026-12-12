Feature: An anonymous device serves under its mast pin, and a driver carries its function pin
  Gilroy's double train order mast, with one lever and one head on its E face, beside a double signal mast (the
  owner, 2026-11-10). A nameless lever or head serves under the mast pin its IND wire reaches, so a sensor on a
  lever pin is keyed by the mast, the face and the lever pin, and a SignalMast on the head by the mast and the face.
  A whole-mast consumer on every position of a mast keeps the mast's key.
  Two sensors on one lever pin are driver.duplicate, never a merge: the key keeps one symbol. An encoded driver
  has no key attribute, so the duplicate is located by its sheet and symbol alone.

  Scenario: two sensors on one lever pin are a duplicate, never merged into one driver
    Given these symbols, with no scaffolding:
      | Ref | Symbol                                       | Sheet | Value   | Role      | Kind         | Name    | Board  | Appliance        | Style       | IC        | Pin.E      | Pin.W      | Pin.STOP | Pin.SLOW | Pin.IND    | Pin.APP    | Pin.A      | Pin.B      |
      | RR1 | Railroad-Office:Railroad                     | /     | SPCoast | STRUCTURE | RAILROAD     | SPCoast |        |                  |             |           |            |            |          |          |            |            |            |            |
      | P1  | Railroad-Office:Processor                    | /X/   | Alpha   | STRUCTURE | PROCESSOR    | Alpha   | cpNode |                  |             |           |            |            |          |          |            |            |            |            |
      | IX1 | Railroad-Office:Interlocking                 | /X/   | X       | STRUCTURE | INTERLOCKING | X       |        |                  |             |           |            |            |          |          |            |            |            |            |
      | DM  | Railroad-Office:Device-TrainOrder-Mast-Double | /X/  | Gilroy  | DEVICE    |              | Gilroy  |        | train_order_mast |             |           | indication | indication |          |          |            |            |            |            |
      | LE  | Railroad-Office:Local-TrainOrder             | /X/   |         | DEVICE    |              |         |        | lever            | train_order |           |            |            | binary   | binary   |            |            |            |            |
      | HE  | Railroad-Office:Device-Head-Semaphore-UQ3    | /X/   |         | DEVICE    |              |         |        | head             | UQ3         |           |            |            |          |          | indication | indication |            |            |
      | M2  | Railroad-Office:Device-Mast-Double           | /X/   | 778NAB  | DEVICE    |              | 778NAB  |        | mast             |             |           |            |            |          |          |            |            | indication | indication |
      | S1  | Railroad-Office:Driver-JMRI-Sensor-Feedback  | /X/   |         | IODRIVER  | SENSOR       |         |        |                  |             | MQTT-JMRI |            |            |          |          |            |            |            |            |
      | S2  | Railroad-Office:Driver-JMRI-Sensor-Feedback  | /X/   |         | IODRIVER  | SENSOR       |         |        |                  |             | MQTT-JMRI |            |            |          |          |            |            |            |            |
      | S3  | Railroad-Office:Driver-JMRI-Sensor-Feedback  | /X/   |         | IODRIVER  | SENSOR       |         |        |                  |             | MQTT-JMRI |            |            |          |          |            |            |            |            |
      | J1  | Railroad-Office:Driver-JMRI-SignalMast       | /X/   |         | IODRIVER  | SIGNALMAST   |         |        |                  |             | MQTT-JMRI |            |            |          |          |            |            |            |            |
      | J2  | Railroad-Office:Driver-JMRI-SignalMast       | /X/   |         | IODRIVER  | SIGNALMAST   |         |        |                  |             | MQTT-JMRI |            |            |          |          |            |            |            |            |
    And these nets:
      | Net | Pins                                                   |
      | n1  | IX1.Processor P1.Processor                             |
      | bus | P1.IOBus S1.IOBus S2.IOBus S3.IOBus J1.IOBus J2.IOBus |
      | e   | DM.E LE.IND HE.IND                                     |
      | es  | LE.~{STOP} S1.S                                        |
      | ew  | LE.~{SLOW} S2.S S3.S                                   |
      | he  | HE.APP J1.IND                                          |
      | ab  | M2.A M2.B J2.IND                                       |
    When the drawing is imported
    Then processor "Alpha" has the drivers "SENSOR.Gilroy.E.STOP, SENSOR.Gilroy.E.SLOW, SIGNALMAST.Gilroy.E, SIGNALMAST.778NAB"
    And the driver "SENSOR.Gilroy.E.SLOW" on "Alpha" is drawn by "S3"
    And the diagnostics "driver.duplicate" are:
      | Code             | On                                            | Level |
      | driver.duplicate | Railroad-Office:Driver-JMRI-Sensor-Feedback() | error |
