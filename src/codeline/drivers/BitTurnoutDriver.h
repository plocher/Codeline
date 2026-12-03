// A turnout whose machine is worked by bits: a Tortoise or other stall motor,
// an MTB motor, a relay, a twin-coil machine, a latching relay, or a bit of a
// remote node that does any of these (including a node that runs a servo
// behind the bit). Implements the ITurnoutDriver port.
//
// What the bits are on is not this driver's business: it is handed bit
// handles (codeline/io/Points.h). The same code runs on an I/O expander pin
// and on a C/MRI bit, and the electrical sense is already applied in the
// handle.
//
// Outputs (how NORMAL and REVERSE become bits):
//   none   no motor: a monitored hand-thrown switch. Commands do nothing.
//   one    `reverse` alone, the M bit: asserted means REVERSE, not asserted
//          means NORMAL. A held bit cannot be de-energized, and it is not
//          asserted at power-on, so such a machine starts toward NORMAL until
//          the core's resume() sets the bit for the remembered end. A machine
//          that cannot tolerate that gap needs two outputs or a latching relay.
//   two    `reverse` and `normal`, one per direction (an H-bridge, two coils).
//
// Drive (turnout.motor_control, set by the core through setDrive()):
//   UNSET     the factory setting: every output is de-asserted and no command
//             drives anything. Held drive burns out a coil that must be
//             pulsed, so it exists only where someone wrote CONSTANT, and a
//             mode this wiring cannot do is treated as UNSET, never replaced
//             by another mode.
//   CONSTANT  the output stays asserted until the next command.
//   PULSED    the output is asserted for the pulse length (turnout.pulse:
//             SHORT 50 ms, NORMAL 150 ms, LONG 300 ms) and then released.
//             With two outputs, the output of the commanded end is pulsed.
//             With one output, each pulse changes the position (a latching
//             or impulse relay), so the driver must know where the points
//             are before it pulses: from a feedback bit when one says so,
//             otherwise from what it last commanded. For that reason a
//             one-output turnout can be PULSED only if it has a feedback bit.
//
// Feedback: `n` and `r`, each optional. The driver supplies what is bound:
// none, Normal, Reverse or both. NORMAL means "where the points go when the
// core says NORMAL", so the N bit belongs at that end.
#pragma once

#include <cstdint>

#include "codeline/appliance/ITurnout.h"
#include "codeline/core/TickClock.h"
#include "codeline/io/Points.h"

namespace codeline {

struct BitTurnoutPins {
  io::IBitOut* reverse = nullptr;  // asserted: drive to REVERSE. Alone, it is the M bit.
  io::IBitOut* normal = nullptr;   // asserted: drive to NORMAL (two-output machines only)
  io::IBitIn* n = nullptr;         // asserted: the points are at NORMAL
  io::IBitIn* r = nullptr;         // asserted: the points are at REVERSE
  io::IBitOut* beacon = nullptr;   // the identify lamp, if there is one
};

class BitTurnoutDriver final : public ITurnoutDriver {
public:
  explicit BitTurnoutDriver(const BitTurnoutPins& pins) : pins_(pins) {
    // A `normal` output with no `reverse` output is not a wiring this driver knows.
    if (pins_.reverse == nullptr) pins_.normal = nullptr;
  }

  static constexpr uint32_t pulseMs(PulseLength p) {
    return p == PulseLength::Short ? 50 : p == PulseLength::Long ? 300 : 150;
  }

  // ---- driver port ----

  void driveMotor(TurnoutCommand dir) override {
    commanded_ = dir;
    ++drive_count_;
    if (outputs() == 0 || mode_ == MotorControl::Unset) return;
    if (dir == TurnoutCommand::Unchanged) {
      release();
      return;
    }
    const bool to_reverse = dir == TurnoutCommand::Reverse;
    if (mode_ == MotorControl::Constant) {
      pins_.reverse->write(to_reverse);
      if (pins_.normal) pins_.normal->write(!to_reverse);
      return;
    }
    if (outputs() == 2) {
      pins_.reverse->write(to_reverse);
      pins_.normal->write(!to_reverse);
      startPulse();
      return;
    }
    // One output, pulsed: a pulse changes the position, so pulse only if the
    // points are not already where the command wants them.
    if (believedAt() != dir) {
      pins_.reverse->write(true);
      startPulse();
    }
    believed_ = dir;
  }

  TurnoutContacts readContacts() const override {
    return TurnoutContacts{pins_.n != nullptr && pins_.n->read(), pins_.r != nullptr && pins_.r->read()};
  }

  void setIdentifyBeacon(bool on) override {
    beacon_ = on;
    if (pins_.beacon) pins_.beacon->write(on);
  }

  TurnoutDriverInfo info() const override {
    TurnoutDriverInfo i;
    i.motor = outputs() > 0;
    i.drive = i.motor;
    i.feedback = pins_.n && pins_.r ? FeedbackSupplied::Both
                 : pins_.n          ? FeedbackSupplied::Normal
                 : pins_.r          ? FeedbackSupplied::Reverse
                                    : FeedbackSupplied::None;
    i.pulse = outputs() == 2 || (outputs() == 1 && i.feedback != FeedbackSupplied::None);
    return i;
  }

  void setDrive(MotorControl mode, PulseLength pulse) override {
    if (outputs() == 0) return;
    if (mode == MotorControl::Pulsed && !info().pulse) mode = MotorControl::Unset;  // cannot: drive nothing
    if (mode != mode_) {
      // Nothing stays asserted across a change of mode. The next command sets the outputs.
      quiet();
      believed_ = TurnoutCommand::Unchanged;
    }
    mode_ = mode;
    pulse_ms_ = pulseMs(pulse);
  }

  // The points are at `end` after a restart. One held output is set for it:
  // left not asserted it would drive to NORMAL. One pulsed output remembers it,
  // so the next command knows whether to pulse. Two outputs do nothing: with
  // both released the points stay where they are.
  void resume(TurnoutCommand end) override {
    if (outputs() != 1 || end == TurnoutCommand::Unchanged) return;
    if (mode_ == MotorControl::Constant) pins_.reverse->write(end == TurnoutCommand::Reverse);
    if (mode_ == MotorControl::Pulsed) believed_ = end;
  }

  void tick(uint32_t now_ms) override {
    clock_.advanceTo(now_ms);
    if (pulsing_ && pulse_timer_ >= pulse_ms_) release();
  }

  bool healthy() const override {
    return ok(pins_.reverse) && ok(pins_.normal) && ok(pins_.n) && ok(pins_.r) && ok(pins_.beacon);
  }

  bool usesProxy() const override {
    return onProxy(pins_.reverse) || onProxy(pins_.normal) || onProxy(pins_.n) || onProxy(pins_.r) || onProxy(pins_.beacon);
  }

  bool silenceIsProxy() const override {
    return !healthy() && proxyOrOk(pins_.reverse) && proxyOrOk(pins_.normal) && proxyOrOk(pins_.n) && proxyOrOk(pins_.r) &&
           proxyOrOk(pins_.beacon);
  }

  // ---- observation (scenarios) ----

  TurnoutCommand commanded() const { return commanded_; }  // the last driveMotor()
  uint32_t driveCount() const { return drive_count_; }
  bool beacon() const { return beacon_; }
  bool pulsing() const { return pulsing_; }

private:
  template <class Bit>
  static bool ok(const Bit* b) {
    return b == nullptr || b->healthy();
  }

  template <class Bit>
  static bool onProxy(const Bit* b) {
    return b != nullptr && b->viaProxy();
  }

  template <class Bit>
  static bool proxyOrOk(const Bit* b) {
    return b == nullptr || b->healthy() || b->viaProxy();
  }

  int outputs() const { return pins_.reverse == nullptr ? 0 : pins_.normal == nullptr ? 1 : 2; }

  // Stop asserting. A single held output stays as it is: a bit is NORMAL or
  // REVERSE and has no third state.
  void release() {
    pulsing_ = false;
    if (outputs() == 2) {
      pins_.reverse->write(false);
      pins_.normal->write(false);
    } else if (outputs() == 1 && mode_ == MotorControl::Pulsed) {
      pins_.reverse->write(false);
    }
  }

  // De-assert every output, also a single held one.
  void quiet() {
    pulsing_ = false;
    pins_.reverse->write(false);
    if (pins_.normal) pins_.normal->write(false);
  }

  void startPulse() {
    pulsing_ = true;
    pulse_timer_ = 0;
  }

  // One output, pulsed: where the points are now. A feedback bit that is
  // asserted settles it. Otherwise the driver's own memory does, and with no
  // memory yet, the end that the one silent bit does not watch.
  TurnoutCommand believedAt() const {
    const TurnoutContacts c = readContacts();
    if (c.normal != c.reverse) return c.normal ? TurnoutCommand::Normal : TurnoutCommand::Reverse;
    if (believed_ != TurnoutCommand::Unchanged) return believed_;
    if (pins_.n && !pins_.r) return TurnoutCommand::Reverse;
    if (pins_.r && !pins_.n) return TurnoutCommand::Normal;
    return TurnoutCommand::Unchanged;  // both bits bound and neither asserted: in transit, pulse
  }

  BitTurnoutPins pins_;
  TickClock clock_;
  ElapsedMillis pulse_timer_{clock_};  // read only while pulsing_
  MotorControl mode_ = MotorControl::Unset;
  uint32_t pulse_ms_ = pulseMs(PulseLength::Normal);
  bool pulsing_ = false;
  TurnoutCommand believed_ = TurnoutCommand::Unchanged;  // one output, pulsed: where the last pulse sent the points
  TurnoutCommand commanded_ = TurnoutCommand::Unchanged;
  uint32_t drive_count_ = 0;
  bool beacon_ = false;
};

}  // namespace codeline
