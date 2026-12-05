// A turnout whose machine is worked by bits: a Tortoise or other stall motor,
// an MTB motor, a relay, a twin-coil machine, a latching relay, or a bit of a
// remote node that does any of these (including a node that runs a servo
// behind the bit). Implements the ITurnoutDriver port.
//
// The driver's interface is NORMAL and REVERSE. What it writes are output
// states, ON and OFF, of the outputs it was handed, and ONE function decides
// them: outputsFor(). ON and OFF are this driver's words, not levels: what
// level, bit value or polarity an ON output is on a given board is decided
// below, by each link between here and the motor that is provisioned to
// invert (the bit handle's sense, an I/O chip driver that inverts its
// outputs, a machine driver board, how the builder connected the motor).
// This driver knows none of them and assumes nothing about them. It also
// does not know what an output does before it is first written: that is the
// hardware's, and it differs from board to board.
//
// Outputs (how NORMAL and REVERSE become output states, in outputsFor()):
//   none   no motor: a monitored hand-thrown switch. Commands do nothing.
//   one    `reverse` alone, the M output. Held (CONSTANT): ON calls for
//          REVERSE and OFF calls for NORMAL; the output always calls for one
//          end and has no third state. Pulsed: see PULSED.
//   two    `reverse` and `normal`, one per direction (an H-bridge, two coils):
//          the output of the commanded end is ON, the other OFF; both OFF
//          drives nothing.
//
// Drive (turnout.motor_control, set by the core through setDrive()):
//   UNSET     the factory setting: no command drives anything. Held drive
//             burns out a coil that must be pulsed, so it exists only where
//             someone wrote CONSTANT, and a mode this wiring cannot do is
//             treated as UNSET, never replaced by another mode.
//   CONSTANT  the output stays as commanded until the next command.
//   PULSED    the output is ON for the pulse length (turnout.pulse:
//             SHORT 50 ms, NORMAL 150 ms, LONG 300 ms) and then OFF.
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
  io::IBitOut* reverse = nullptr;  // the output for REVERSE. Alone, it is the M output (outputsFor()).
  io::IBitOut* normal = nullptr;   // the output for NORMAL (two-output machines only)
  io::IBitIn* n = nullptr;         // reads true: the points are at NORMAL
  io::IBitIn* r = nullptr;         // reads true: the points are at REVERSE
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
    if (mode_ == MotorControl::Constant) {
      put(outputsFor(dir));
      return;
    }
    if (outputs() == 2) {
      put(outputsFor(dir));
      startPulse();
      return;
    }
    // One output, pulsed: a pulse changes the position, so pulse only if the
    // points are not already where the command wants them.
    if (believedAt() != dir) {
      put(kPulse);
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
    i.contacts = pins_.n || pins_.r;
    i.pulse = outputs() == 2 || (outputs() == 1 && i.feedback != FeedbackSupplied::None);
    return i;
  }

  void setDrive(MotorControl mode, PulseLength pulse) override {
    if (outputs() == 0) return;
    if (mode == MotorControl::Pulsed && !info().pulse) mode = MotorControl::Unset;  // cannot: drive nothing
    if (mode != mode_) {
      // Nothing keeps driving across a change of mode. The next command sets the outputs.
      quiet();
      believed_ = TurnoutCommand::Unchanged;
    }
    mode_ = mode;
    pulse_ms_ = pulseMs(pulse);
  }

  // The points are at `end` after a restart. One held output always calls
  // for one end, so it is written for `end`: whatever it called for before
  // this write is not known here. One pulsed output remembers `end`, so the
  // next command knows whether to pulse. Two outputs are not written: with
  // neither driven the points stay where they are.
  void resume(TurnoutCommand end) override {
    if (outputs() != 1 || end == TurnoutCommand::Unchanged) return;
    if (mode_ == MotorControl::Constant) put(outputsFor(end));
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

  // The state of each output: ON or OFF, this driver's words (see the head of this file).
  struct Outputs {
    bool reverse = false;
    bool normal = false;
  };
  static constexpr Outputs kNoDrive{false, false};  // every output OFF: two outputs, or one pulsed, then drive nothing
  static constexpr Outputs kPulse{true, false};     // one pulsed output: the pulse that changes the position

  // THE mapping: what the outputs are for a command to an end. Nothing else
  // in this driver turns NORMAL or REVERSE into an output state.
  //   one output (held): ON calls for REVERSE, OFF for NORMAL.
  //   two outputs:       the commanded end's output ON, the other OFF.
  Outputs outputsFor(TurnoutCommand end) const {
    const bool reverse = end == TurnoutCommand::Reverse;
    return outputs() == 2 ? Outputs{reverse, !reverse} : Outputs{reverse, false};
  }

  // The one place an output is written. Each handle applies what is
  // provisioned below it.
  void put(Outputs o) {
    pins_.reverse->write(o.reverse);
    if (pins_.normal) pins_.normal->write(o.normal);
  }

  // The drive ends. One held output is not written: it calls for one end or
  // the other and has no state that drives nothing.
  void release() {
    pulsing_ = false;
    if (outputs() == 2 || mode_ == MotorControl::Pulsed) put(kNoDrive);
  }

  // The mode changes: every output OFF, also one held output. The driver
  // cannot know that a held output is not a coil that someone provisioned
  // CONSTANT by mistake, and OFF is the only state in which such a coil is
  // not driven. On a machine whose one output is a polarity, OFF calls for
  // NORMAL; the mode is changed only OFFLINE.
  void quiet() {
    pulsing_ = false;
    put(kNoDrive);
  }

  void startPulse() {
    pulsing_ = true;
    pulse_timer_ = 0;
  }

  // One output, pulsed: where the points are now. A feedback bit that reads
  // true settles it. Otherwise the driver's own memory does, and with no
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
