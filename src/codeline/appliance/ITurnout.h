// Appliance:TURNOUT, C++ binding: the typed logical API on top (ITurnout),
// the observer it reports through, and the narrow driver port underneath
// (ITurnoutDriver). See docs/bindings/Cpp.md section 3.
#pragma once

#include "codeline/appliance/IDriver.h"
#include <cstdint>

#include "codeline/appliance/IMaintenance.h"
#include "codeline/generated/Enums.h"

namespace codeline {

struct ITurnoutObserver {
  virtual ~ITurnoutObserver() = default;
  virtual void onStateChanged(TurnoutState state) = 0;
  virtual void onEvent(const ApplianceEvent& ev) = 0;
};

// Identical for the local core and for a remote appliance behind MQTT.
struct ITurnout : public IMaintenance {
  virtual void setAlignment(TurnoutCommand cmd) = 0;
  virtual TurnoutState state() const = 0;  // last confirmed physical state
  virtual void setObserver(ITurnoutObserver* o) = 0;
  virtual void tick(uint32_t now_ms) = 0;
};

struct TurnoutContacts {
  bool normal;
  bool reverse;
};

// What a turnout driver states about itself. The core reads it at each restart
// and shows it as turnout.motor and turnout.feedback_supplied.
struct TurnoutDriverInfo {
  bool motor = true;                                   // it can move the points
  FeedbackSupplied feedback = FeedbackSupplied::Both;  // the point feedback bits it supplies
  // It must be told how to drive its outputs (turnout.motor_control: CONSTANT
  // or PULSED) and drives nothing until it is. A driver for which the question
  // has no meaning (a servo, a simulated machine) leaves this false.
  bool drive = false;
  bool pulse = false;  // it can do PULSED (turnout.pulse is the length)
  // Its feedback bits are contacts someone connected, which can be connected
  // the other way round (turnout.swap_feedback). False where the driver
  // supplies the bits from its own belief (a servo's ramp, a simulated
  // machine): those bits name the end the driver was told, so they follow
  // turnout.swap_command.
  bool contacts = false;
  // It has a positioning actuator (a servo): Cluster:POSITION is present.
  bool position = false;
};

// A driver is written against NORMAL and REVERSE and turns them into whatever
// its machine needs: a held bit, a pulse, a servo position, a bit on a remote
// node. At this port NORMAL and REVERSE are the machine's own two ends as it
// is connected. They are the railroad's NORMAL and REVERSE unless the
// maintainer has swapped them: the core exchanges the two words on the way
// down (turnout.swap_command) and the two bits on the way up
// (turnout.swap_feedback), so a driver never knows of a swap.
struct ITurnoutDriver : IDriver {
  virtual void driveMotor(TurnoutCommand dir) = 0;  // Unchanged = de-energize
  // The bits the driver supplies (info().feedback); the others read false.
  virtual TurnoutContacts readContacts() const = 0;
  virtual TurnoutDriverInfo info() const = 0;
  // Only for a driver whose info().drive is true: how it drives its outputs.
  // UNSET, or a mode it cannot do, means: stop driving the motor, and drive
  // nothing. How a driver stops is its own business; one whose device cannot
  // stop driving says so in its documentation and leaves the output as it is.
  // A driver never substitutes one mode for another: a coil that must be
  // pulsed burns out when it is held.
  virtual void setDrive(MotorControl /*mode*/, PulseLength /*pulse*/) {}
  // At restart, after setDrive(): the points are at `end` and must stay
  // there. Not a command: nothing is to move. A driver whose output always
  // calls for one end or the other (one held output) writes it for `end`; a driver that keeps its own idea of where the
  // points are takes `end` as that idea. Not called when no end is known.
  virtual void resume(TurnoutCommand /*end*/) {}

  // ---- only for a driver whose info().position is true (Cluster:POSITION) ----
  // Positions and speed are hundredths of a percent (25.00 % = 2500).
  virtual void setPositions(uint16_t /*normal*/, uint16_t /*reverse*/, uint16_t /*speed*/, IdlePower /*idle*/) {}
  // Bench work: put the actuator at this position now. Not a command: the
  // points are then at neither saved end until the next driveMotor().
  virtual void nudgeTo(uint16_t /*position*/) {}
  virtual uint16_t positionNow() const { return 0; }
  // The actuator is driven and cannot move (only a driver that can tell).
  virtual bool jammed() const { return false; }
};

}  // namespace codeline
