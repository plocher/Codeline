// A turnout whose machine is a hobby servo. Implements the ITurnoutDriver
// port, written against NORMAL and REVERSE like every turnout driver: it
// turns them into a ramp between two saved positions.
//
// The driver is handed one position channel (codeline/io/PositionChannel.h).
// What the board is belongs to the channel: on a board that measures current,
// the driver also knows a jammed servo and an empty channel.
//
// Positions (Cluster:POSITION, given by the core through setPositions()):
//   position.normal, position.reverse   where the shaft is at each end
//   position.speed                      the ramp, in percent per second
//   position.idle_power                 after arrival: DETACH stops the drive
//                                       signal (no whine, no heat; the gear
//                                       train and the spring wire hold the
//                                       points), HOLD keeps driving
//
// Feedback. With N and R bits bound, the driver supplies what is bound, as a
// bit driver does. With none bound it supplies both from its own ramp: NORMAL
// or REVERSE once the ramp has arrived at that end, neither while it runs.
// That is no more than the driver's own belief. On a board that measures
// current a jammed servo is never reported as arrived; on a plain board a
// jam is not seen.
//
// The driver does not know where the shaft is until it is told (resume(), at a
// restart with a remembered end) or has moved it. A first move from an
// unknown position is ramped as if from the far end, so its arrival is never
// reported early.
//
// A jammed servo (seen only on a board that measures current) is never
// released and never reported as arrived: the driver keeps driving the target
// until the shaft gets there.
//
// A board that does not answer cannot be ramped. The ramp waits, and when the
// board answers again the move is made from the start, as from the far end:
// with DETACH the board's image holds no position, so nothing else would put
// the shaft where the last command wants it.
//
// Bench work (OFFLINE): nudgeTo() puts the shaft at any position, to find the
// two ends. The turnout is then at neither end until it is commanded again.
#pragma once

#include <cstdint>

#include "codeline/appliance/ITurnout.h"
#include "codeline/core/TickClock.h"
#include "codeline/io/Points.h"
#include "codeline/io/PositionChannel.h"

namespace codeline {

struct ServoTurnoutPins {
  io::IPositionChannel* servo = nullptr;
  io::IBitIn* n = nullptr;        // asserted: the points are at NORMAL (optional)
  io::IBitIn* r = nullptr;        // asserted: the points are at REVERSE (optional)
  io::IBitOut* beacon = nullptr;  // the identify lamp, if there is one
};

class ServoTurnoutDriver final : public ITurnoutDriver {
public:
  explicit ServoTurnoutDriver(const ServoTurnoutPins& pins) : pins_(pins) {}

  // ---- driver port ----

  void driveMotor(TurnoutCommand dir) override {
    commanded_ = dir;
    ++drive_count_;
    if (dir == TurnoutCommand::Unchanged) {  // de-energize: stop where it is
      moving_ = false;
      pins_.servo->detach();
      return;
    }
    if (!known_) {  // ramp as if from the far end: never arrive early
      pos_milli_ = milli(preset(dir == TurnoutCommand::Normal ? TurnoutCommand::Reverse : TurnoutCommand::Normal));
      known_ = true;
    }
    at_ = TurnoutCommand::Unchanged;
    target_end_ = dir;
    moving_ = true;
    step_timer_ = 0;
    pins_.servo->write(position());
  }

  TurnoutContacts readContacts() const override {
    if (pins_.n || pins_.r) {
      return TurnoutContacts{pins_.n != nullptr && pins_.n->read(), pins_.r != nullptr && pins_.r->read()};
    }
    if (jammed()) return TurnoutContacts{false, false};  // driven and not moving: not arrived
    return TurnoutContacts{at_ == TurnoutCommand::Normal, at_ == TurnoutCommand::Reverse};
  }

  TurnoutDriverInfo info() const override {
    TurnoutDriverInfo i;
    i.motor = true;
    i.position = true;
    i.contacts = pins_.n || pins_.r;
    i.feedback = pins_.n && pins_.r ? FeedbackSupplied::Both
                 : pins_.n          ? FeedbackSupplied::Normal
                 : pins_.r          ? FeedbackSupplied::Reverse
                                    : FeedbackSupplied::Both;  // from the ramp
    return i;
  }

  void setPositions(uint16_t normal, uint16_t reverse, uint16_t speed, IdlePower idle) override {
    normal_ = normal;
    reverse_ = reverse;
    speed_ = speed;
    idle_ = idle;
  }

  // The points are at `end` after a restart. HOLD drives the signal for it
  // again; DETACH leaves the servo limp, where it was left.
  void resume(TurnoutCommand end) override {
    if (end == TurnoutCommand::Unchanged) return;
    known_ = true;
    moving_ = false;
    at_ = end;
    target_end_ = end;
    pos_milli_ = milli(preset(end));
    if (idle_ == IdlePower::Hold) pins_.servo->write(position());
  }

  void nudgeTo(uint16_t pos) override {
    known_ = true;
    moving_ = false;
    at_ = TurnoutCommand::Unchanged;  // at neither saved end
    pos_milli_ = milli(pos);
    pins_.servo->write(pos);
  }

  uint16_t positionNow() const override { return position(); }

  void setIdentifyBeacon(bool on) override {
    beacon_ = on;
    if (pins_.beacon) pins_.beacon->write(on);
  }

  void tick(uint32_t now_ms) override {
    clock_.advanceTo(now_ms);
    const bool answers = pins_.servo->healthy();
    if (answers && !answered_ && at_ != TurnoutCommand::Unchanged) redo();  // it may have missed the move that got us here
    answered_ = answers;
    if (!moving_) return;
    if (!answers) {
      missed_ = true;  // the board saw none of this ramp
      step_timer_ = 0;
      return;
    }
    if (missed_) {
      missed_ = false;
      redo();
    }
    const uint32_t dt = step_timer_;
    step_timer_ = 0;
    const uint32_t target = milli(preset(target_end_));
    const uint32_t step = speed_ * dt;  // hundredths per second times ms = thousandths of a hundredth
    if (pos_milli_ < target) pos_milli_ = target - pos_milli_ <= step ? target : pos_milli_ + step;
    else pos_milli_ = pos_milli_ - target <= step ? target : pos_milli_ - step;
    pins_.servo->write(position());
    if (pos_milli_ != target) return;
    if (jammed()) return;  // driven to the target and not there: keep driving, do not release, do not report
    moving_ = false;
    at_ = target_end_;
    if (idle_ == IdlePower::Detach) pins_.servo->detach();
  }

  bool healthy() const override {
    return pins_.servo->healthy() && !pins_.servo->missing() && ok(pins_.n) && ok(pins_.r) && ok(pins_.beacon);
  }
  bool usesProxy() const override {
    return pins_.servo->viaProxy() || onProxy(pins_.n) || onProxy(pins_.r) || onProxy(pins_.beacon);
  }
  // A missing servo is hardware of this appliance, wherever its board is.
  bool silenceIsProxy() const override {
    if (healthy() || pins_.servo->missing()) return false;
    return (pins_.servo->healthy() || pins_.servo->viaProxy()) && proxyOrOk(pins_.n) && proxyOrOk(pins_.r) &&
           proxyOrOk(pins_.beacon);
  }

  bool jammed() const override { return pins_.servo->measuresCurrent() && pins_.servo->jammed(); }

  // ---- observation (scenarios) ----

  TurnoutCommand commanded() const { return commanded_; }  // the last driveMotor()
  uint32_t driveCount() const { return drive_count_; }
  bool beacon() const { return beacon_; }
  bool moving() const { return moving_; }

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

  // Make the move to target_end_ again from the start, as from the far end.
  void redo() {
    const TurnoutCommand far_end = target_end_ == TurnoutCommand::Normal ? TurnoutCommand::Reverse : TurnoutCommand::Normal;
    pos_milli_ = milli(preset(far_end));
    at_ = TurnoutCommand::Unchanged;
    moving_ = true;
    step_timer_ = 0;
  }

  static uint32_t milli(uint16_t pos) { return static_cast<uint32_t>(pos) * 1000u; }
  uint16_t position() const { return static_cast<uint16_t>(pos_milli_ / 1000u); }
  uint16_t preset(TurnoutCommand end) const { return end == TurnoutCommand::Reverse ? reverse_ : normal_; }

  ServoTurnoutPins pins_;
  TickClock clock_;
  ElapsedMillis step_timer_{clock_};  // read only while moving_
  uint16_t normal_ = 2500;
  uint16_t reverse_ = 7500;
  uint16_t speed_ = 2500;
  IdlePower idle_ = IdlePower::Detach;
  bool answered_ = true;     // the board answered at the last tick
  bool missed_ = false;      // a ramp ran while the board did not answer
  bool known_ = false;       // the driver knows where the shaft is
  bool moving_ = false;      // the ramp is running
  uint32_t pos_milli_ = 0;   // the ramp, in thousandths of a hundredth
  TurnoutCommand at_ = TurnoutCommand::Unchanged;          // the saved end the ramp has arrived at
  TurnoutCommand target_end_ = TurnoutCommand::Unchanged;  // the end the ramp runs to
  TurnoutCommand commanded_ = TurnoutCommand::Unchanged;
  uint32_t drive_count_ = 0;
  bool beacon_ = false;
};

}  // namespace codeline
