// Appliance:TURNOUT, C++ binding: the typed logical API on top (ITurnout),
// the observer it reports through, and the narrow driver port underneath
// (ITurnoutDriver). See docs/bindings/Cpp.md section 3.
#pragma once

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
};

// A driver is written against NORMAL and REVERSE and turns them into whatever
// its machine needs: a held bit, a pulse, a servo position, a bit on a remote
// node. NORMAL is where the points go when the core says NORMAL; the feedback
// bits are relative to that. Polarity is applied below this port, never above.
struct ITurnoutDriver {
  virtual ~ITurnoutDriver() = default;
  virtual void driveMotor(TurnoutCommand dir) = 0;  // Unchanged = de-energize
  // The bits the driver supplies (info().feedback); the others read false.
  virtual TurnoutContacts readContacts() const = 0;
  virtual TurnoutDriverInfo info() const = 0;
  // Only for a driver whose info().drive is true: how it drives its outputs.
  // UNSET, or a mode it cannot do, de-asserts every output and drives nothing.
  // A driver never substitutes one mode for another: a coil that must be
  // pulsed burns out when it is held.
  virtual void setDrive(MotorControl /*mode*/, PulseLength /*pulse*/) {}
  // At restart, after setDrive(): the points are at `end` and must stay
  // there. Not a command: nothing is to move. A driver for which doing nothing
  // would be a drive (one held output: "not asserted" is the NORMAL drive)
  // sets its output for `end`; a driver that keeps its own idea of where the
  // points are takes `end` as that idea. Not called when no end is known.
  virtual void resume(TurnoutCommand /*end*/) {}
  virtual void setIdentifyBeacon(bool on) = 0;
  // Time for what happens below the seam: a ramp, a pulse, a poll. The core
  // calls it at the start of each of its own ticks.
  virtual void tick(uint32_t /*now_ms*/) {}
  // False while something below does not respond and its owner has given up
  // trying: an I/O chip, a remote node, a missing servo.
  virtual bool healthy() const { return true; }
  // While healthy() is false: true if all that is silent is a proxy (a remote
  // node standing in for the hardware), false if hardware of the appliance's
  // own processor is silent. The core treats the two differently.
  virtual bool silenceIsProxy() const { return false; }
};

}  // namespace codeline
