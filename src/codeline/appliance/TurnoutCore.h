// Reference Appliance Core for Appliance:TURNOUT: Cluster:MAINTENANCE plus
// Cluster:TURNOUT over any ITurnoutDriver. Optional POSITION and GROUPS are
// not composed in this slice.
//
// Sources: docs/clusters/README.Clusters.md (MAINTENANCE, TURNOUT),
// docs/appliances/README.Appliances.md (Appliance:TURNOUT),
// docs/bindings/Cpp.md section 3. Gates, attributes, defaults and the faults
// this appliance may raise come from schema/ via codeline/generated/.
//
// Time advances only through tick(now_ms). The first tick() is power-on: it
// runs the RESTART BEHAVIOR sequence, so set the observer before it. Every
// command that arrives before power-on is dropped (nothing reaches the
// driver), and state() is UNKNOWN until then.
//
// Point feedback. turnout.feedback_bits says how many feedback bits the core
// takes from the driver, and so how much it fakes. It says nothing about how
// true a bit is: a contact on the points, a contact in the machine and a
// servo's own ramp are all acceptable sources.
//   0  the driver supplies nothing; the core fakes both ends after
//      turnout.sim_transit_ms. The state is UNKNOWN until the first command.
//   1  the driver supplies one end (Normal or Reverse, by where its sensor
//      sits); the core fakes the other end.
//   2  the driver supplies both ends; the core fakes nothing.
// The driver states what it supplies (ITurnoutDriver::info()). A setting that
// asks for more bits than that is a CONFIG_ERROR at restart, and the state is
// UNKNOWN until the setting is corrected.
//
// The state. A feedback bit that speaks always wins: NORMAL or REVERSE is
// what the supplied (or faked) feedback says, whatever was commanded.
// IN_TRANSIT and UNKNOWN are the two ways of having no position:
//   IN_TRANSIT  the points left an end, or a command is out, and the watchdog
//               time has not run out: they are believed to be moving.
//   UNKNOWN     nothing proves a position and nothing says they are moving:
//               no feedback yet (at start, or 0 bits before the first
//               command), the watchdog time ran out, both contacts closed,
//               the driver's hardware cannot be reached, or feedback_bits
//               asks for more than the driver supplies.
//
// How a motor is driven (held, pulsed, ramped, de-energized at the end)
// belongs to the driver. The core tells the driver to stop driving only on a
// restart. A driver that must be told how (info().drive) has
// turnout.motor_control, which is UNSET from the factory. While it is UNSET,
// or asks for a mode the driver cannot do, nothing is driven, commands are
// dropped and a restart raises CONFIG_ERROR. The state still follows the
// feedback.
//
// Transit watchdog (turnout.watchdog_ms), with 1 or 2 bits. It starts on a
// command, and when the points leave an end without one (a crew throwing a
// monitored switch). If no end is reached in time the state goes from
// IN_TRANSIT to UNKNOWN. After a command, a target not reached in time also
// raises a fault, once per episode, named for what the feedback showed:
//   FEEDBACK_UNCHANGED   no supplied bit changed at any time since the
//                        command went out
//   FEEDBACK_INCOMPLETE  a supplied bit changed (the points were seen to
//                        move), and the commanded end was not reached, also
//                        if the points came back to where they started
// Reaching the commanded end ends the episode at that moment. Points that
// leave it afterwards are a new matter, with no command out.
// A machine that moves the points also moves its feedback, so both have only
// equipment causes (not connected, no power, jammed, burned out): someone
// must change a connection, which is what makes a fault. Arrival, or a new
// command, ends the episode. With 0 bits there is nothing to watch.
//
// With no command out, what the points do depends on whether there is a motor:
//   no motor   a crew throws the switch. Whatever the feedback shows is
//              reported, and nothing is a fault.
//   a motor    only a command moves the points. If for watchdog_ms the
//              feedback does not show the last commanded end,
//              FEEDBACK_UNCOMMANDED is raised, once: linkage, contact or
//              wiring. Before any command was ever given there is nothing to
//              compare with.
//
// Restart (turnout.last_commanded, kept through power-off). A turnout starts
// where it was left; it never moves because it restarted.
//   - The remembered end decides the outputs, with or without feedback. The
//     feedback is reported as it reads. Where the two disagree, that is the
//     "motor, no command out" case above, as at any other time.
//   - The remembered end stands in for the faked bits (0 bits: both; 1 bit:
//     the faked end).
//
// Something below the driver does not respond (driver.healthy() false). The
// layer below has already retried and given up. Which kind of matter it is
// depends on two facts the appliance has:
//   never responded since power-on   CONFIG_ERROR: a wrong address or node
//                                    id, or nothing connected. Provisioning.
//   responded, then stopped:
//     hardware of this processor     HW_ERROR: an I/O chip unplugged or
//                                    unpowered. Someone must change a connection.
//     a proxy (a remote node)        a condition, not a fault: a node switched
//                                    off for maintenance. It ends by itself.
// In every case the state is UNKNOWN while it lasts. A command is still sent
// and remembered: the appliance does its part, and the outputs reach the pins
// when the hardware answers, which is the business of whoever owns the pins.
// The watchdog is cancelled, and no episode is started for a command given
// meanwhile: the situation is already known to be abnormal. When the
// hardware answers, the state is reported again and judged by the standing
// rule for a motor with no command out.
// This relies on the board: between power-on and the first output write the
// machine must not be driven (docs/BuildingAppliances.md). Where a board
// lets a one-output machine run toward NORMAL meanwhile, it is driven back.
//   - The driver is told that end (resume()), and nothing is commanded. A
//     driver with one held output sets it for that end, because "not
//     asserted" is a drive to NORMAL there. No other driver drives anything:
//     the points did not move while the power was off.
//   - With no feedback and no memory (new from the factory) nothing is driven
//     and the state is UNKNOWN.
//
// Timers are read only while the thing they time is active, so a turnout
// idle for 2^32 ms does not see a timer wrap back into range.
#pragma once

#include <cstdint>
#include <string_view>

#include "codeline/appliance/INvStore.h"
#include "codeline/appliance/ITurnout.h"
#include "codeline/core/TickClock.h"
#include "codeline/generated/TurnoutAppliance.h"

namespace codeline {

class TurnoutCore final : public ITurnout {
public:
  TurnoutCore(ITurnoutDriver& driver, INvStore& nv) : driver_(driver), nv_(nv) {
    for (uint8_t i = 0; i < kTurnoutAttrCount; ++i) values_[i] = kTurnoutAttributes[i].default_value;
  }

  // ---- Cluster:TURNOUT ---------------------------------------------------

  // Operational: accepted ONLINE and OFFLINE. Repeating the command the
  // points are already moving toward changes nothing (a code line re-sends
  // its controls), so it cannot restart emulated transit.
  void setAlignment(TurnoutCommand cmd) override {
    if (!booted_ || cmd == TurnoutCommand::Unchanged || !canDrive()) return;
    cycle_.throws_left = 0;  // an operational command ends a bench cycle, also one the points already move toward
    if (moving_ && cmd == target_) return;
    command(cmd);
  }

  TurnoutState state() const override { return alignment_; }
  void setObserver(ITurnoutObserver* o) override { observer_ = o; }

  void tick(uint32_t now_ms) override {
    driver_.tick(now_ms);  // the driver first: what the core reads this tick is current
    clock_.advanceTo(now_ms);
    if (!booted_) {
      booted_ = true;
      restart(false);
      return;
    }
    updateIdentify();
    updateSilence();
    updateAlignment();
    updateCycle();
  }

  // ---- Cluster:MAINTENANCE -----------------------------------------------

  void identify(IdentifyMode mode, uint32_t duration_ms) override {
    if (!accepts(MaintenanceCommand::Identify)) return;
    pulse_ = mode == IdentifyMode::Pulse;
    pulse_ms_ = duration_ms;
    identify_timer_ = 0;
    setBeacon(mode != IdentifyMode::Off);
  }

  void exportAttributes() override {
    if (accepts(MaintenanceCommand::ExportAttributes)) emitMap(EventKind::Attributes);
  }
  void exportConfig() override {
    if (accepts(MaintenanceCommand::ExportConfig)) emitMap(EventKind::Config);
  }

  void offline() override {
    if (!accepts(MaintenanceCommand::Offline) || isOffline()) return;
    set(TurnoutAttr::MaintenanceOffline, 1);
    emit(ApplianceEvent::of(EventKind::Offline));
  }

  void online() override {
    if (accepts(MaintenanceCommand::Online)) restart(isOffline());
  }

  void setAttribute(std::string_view path, SetOp op, AttrValue value) override {
    if (!accepts(MaintenanceCommand::SetAttribute)) return;
    const int i = kTurnoutAttributeTable.indexOf(path);
    if (i < 0 || !present(i) || !writable(kTurnoutAttributes[i])) return;
    uint32_t next = 0;
    if (!applyOp(kTurnoutAttributes[i], values_[i], op, value.raw, next)) return;
    store(i, next);
    announce(kTurnoutAttributes[i]);
  }

  void clearAttribute(std::string_view path) override {
    if (!accepts(MaintenanceCommand::ClearAttribute)) return;
    const int i = kTurnoutAttributeTable.indexOf(path);
    if (i < 0 || !present(i)) return;
    const AttributeInfo& a = kTurnoutAttributes[i];
    // RO-but-clearable counters (fault_count) are gated like VITAL.
    const bool gate_open = a.access == Access::RW || isOffline();
    if (!a.clearable || !gate_open) return;
    store(i, a.default_value);
    announce(a);
  }

  // Clears maintenance.faulted only if the fault condition is resolved.
  void clearFault() override {
    if (!accepts(MaintenanceCommand::ClearFault)) return;
    const bool condition = contactsShorted(driver_.readContacts()) || stalled_ || astray_faulted_ || asksTooMuch() ||
                           driveInvalid() || silenceIsFault();
    if (!condition && nvValid()) set(TurnoutAttr::MaintenanceFaulted, 0);
  }

  // All-or-nothing: one entry that is unknown, not NV config, or out of range
  // rejects the whole import: nothing is written and no ConfigEvent is emitted.
  void importConfig(const AttrMap& config) override {
    if (!accepts(MaintenanceCommand::ImportConfig)) return;
    if (config.count == 0 || !importable(kTurnoutAttributeTable, config)) return;  // empty: nothing to import
    for (uint8_t e = 0; e < config.count; ++e) {
      if (!present(kTurnoutAttributeTable.indexOf(config.entries[e].info->path))) return;  // not on this turnout
    }
    for (uint8_t e = 0; e < config.count; ++e) {
      store(kTurnoutAttributeTable.indexOf(config.entries[e].info->path), config.entries[e].value.raw);
    }
    emitMap(EventKind::Config);
  }

  // One cycle is a throw to the far end and back, dwelling at each end.
  void cycle(uint16_t count, uint32_t dwell_ms) override {
    if (!accepts(MaintenanceCommand::Cycle) || count == 0 || !canDrive()) return;
    cycle_.throws_left = 2u * count;
    cycle_.dwell_ms = dwell_ms;
    cycle_.dwelling = false;
    command(alignment_ == TurnoutState::Reverse ? TurnoutCommand::Normal : TurnoutCommand::Reverse);
  }

private:
  struct Cycle {
    uint32_t throws_left = 0;
    uint32_t dwell_ms = 0;
    bool dwelling = false;
  };

  ITurnoutDriver& driver_;
  INvStore& nv_;
  ITurnoutObserver* observer_ = nullptr;

  TickClock clock_;
  ElapsedMillis emulated_timer_{clock_};  // read only while emulating_
  ElapsedMillis identify_timer_{clock_};  // read only while pulse_
  ElapsedMillis dwell_timer_{clock_};     // read only while cycle_.dwelling
  ElapsedMillis watchdog_timer_{clock_};  // read only while watching_
  ElapsedMillis astray_timer_{clock_};    // read only while astray_ and not yet faulted

  uint32_t values_[kTurnoutAttrCount];
  bool booted_ = false;
  TurnoutState alignment_ = TurnoutState::Unknown;
  TurnoutCommand target_ = TurnoutCommand::Unchanged;  // last command
  bool moving_ = false;     // target not reached yet
  bool motor_on_ = false;   // we energized the motor and have not released it
  TurnoutCommand emulated_ = TurnoutCommand::Unchanged;  // Unchanged = nothing emulated
  bool emulating_ = false;  // emulated transit still running
  bool shorted_ = false;
  bool transit_ = false;     // the points are believed to be moving: no end shows IN_TRANSIT, not UNKNOWN
  bool watching_ = false;    // the watchdog is timing that belief
  bool stalled_ = false;     // the watchdog ran out on a command: a feedback fault raised for this episode
  TurnoutContacts at_command_{};  // what the feedback read when the last command went out
  bool fb_changed_ = false;       // it has read differently at some time since
  bool responded_ = false;       // the hardware below the driver has responded at least once since power-on
  bool silent_ = false;          // it does not respond now
  bool astray_ = false;          // a motor, no command out, and the feedback does not show the last commanded end
  bool astray_faulted_ = false;  // FEEDBACK_UNCOMMANDED raised for this episode
  TurnoutDriverInfo info_;   // what the driver states about itself, read at restart
  bool refaulting_ = false;  // restart re-verifying a fault it already had
  bool pulse_ = false;
  uint32_t pulse_ms_ = 0;
  Cycle cycle_;

  // ---- gates and attributes ----

  bool accepts(MaintenanceCommand c) const {
    if (!booted_) return false;
    return kMaintenanceCommandGates[static_cast<uint8_t>(c)] != CommandGate::Offline || isOffline();
  }

  static constexpr uint8_t idx(TurnoutAttr a) { return static_cast<uint8_t>(a); }
  uint32_t get(TurnoutAttr a) const { return values_[idx(a)]; }
  void set(TurnoutAttr a, uint32_t v) { values_[idx(a)] = v; }
  bool isOffline() const { return get(TurnoutAttr::MaintenanceOffline) != 0; }
  uint32_t feedbackBits() const { return get(TurnoutAttr::TurnoutFeedbackBits); }
  uint32_t simTransitMs() const { return get(TurnoutAttr::TurnoutSimTransitMs); }
  uint32_t watchdogMs() const { return get(TurnoutAttr::TurnoutWatchdogMs); }

  uint32_t suppliedBits() const {
    return info_.feedback == FeedbackSupplied::Both ? 2 : info_.feedback == FeedbackSupplied::None ? 0 : 1;
  }
  // The setting asks for more feedback bits than the driver supplies.
  bool asksTooMuch() const { return feedbackBits() > suppliedBits(); }

  // An attribute that exists only where the driver has the matching capability
  // is absent otherwise: not exported, not settable, not importable.
  bool present(int i) const {
    if (i == idx(TurnoutAttr::TurnoutMotorControl)) return info_.drive;
    if (i == idx(TurnoutAttr::TurnoutPulse)) return info_.pulse;
    return true;
  }

  MotorControl motorControl() const { return static_cast<MotorControl>(get(TurnoutAttr::TurnoutMotorControl)); }
  // The driver must be told how to drive and has not been, or was told a mode
  // it cannot do. Nothing is driven: no mode is ever substituted for another.
  bool driveInvalid() const {
    if (!info_.drive) return false;
    return motorControl() == MotorControl::Unset || (motorControl() == MotorControl::Pulsed && !info_.pulse);
  }
  bool canDrive() const { return info_.motor && !driveInvalid(); }

  void configureDrive() {
    if (!info_.drive) return;
    driver_.setDrive(static_cast<MotorControl>(get(TurnoutAttr::TurnoutMotorControl)),
                     static_cast<PulseLength>(get(TurnoutAttr::TurnoutPulse)));
  }

  bool writable(const AttributeInfo& a) const {
    return a.access == Access::RW || (a.access == Access::Vital && isOffline());
  }

  static bool applyOp(const AttributeInfo& a, uint32_t current, SetOp op, uint32_t operand, uint32_t& out) {
    int64_t next = operand;
    if (op != SetOp::Assign) {
      if (a.type != AttrType::Uint) return false;  // only numbers can be nudged
      next = op == SetOp::Increment ? int64_t(current) + operand : int64_t(current) - operand;
    }
    if (next < int64_t(a.min_value) || next > int64_t(a.max_value)) return false;
    out = static_cast<uint32_t>(next);
    return true;
  }

  void store(int i, uint32_t v) {
    values_[i] = v;
    if (kTurnoutAttributes[i].persistence != Persistence::Volatile) nv_.save(kTurnoutAttributes[i].path, v);
    // What the old setting faked means nothing under the new one.
    if (i == idx(TurnoutAttr::TurnoutFeedbackBits)) {
      forgetEmulation();
      endWatch();
      report(evaluate(driver_.readContacts()));  // under the new setting, at once: the points did not move
    }
    if (i == idx(TurnoutAttr::TurnoutMotorControl)) {
      // The driver drops its outputs on a change of mode: no move survives it.
      cycle_.throws_left = 0;
      moving_ = false;
      motor_on_ = false;
      endWatch();
    }
    if (i == idx(TurnoutAttr::TurnoutMotorControl) || i == idx(TurnoutAttr::TurnoutPulse)) configureDrive();
  }

  void announce(const AttributeInfo& a) {
    emitMap(a.persistence == Persistence::NvConfig ? EventKind::Config : EventKind::Attributes);
  }

  // Returns false if any stored value was out of range (defaults used instead).
  bool loadNv() {
    bool ok = true;
    for (uint8_t i = 0; i < kTurnoutAttrCount; ++i) {
      const AttributeInfo& a = kTurnoutAttributes[i];
      if (a.persistence == Persistence::Volatile) continue;
      uint32_t v = 0;
      if (!nv_.load(a.path, v)) {
        values_[i] = a.default_value;
      } else if (!isValid(a, AttrValue{v})) {
        values_[i] = a.default_value;
        ok = false;
      } else {
        values_[i] = v;
      }
    }
    return ok;
  }

  // For clearFault(): every stored NV value is still in range (as MaintenanceCore::nvValid).
  bool nvValid() const {
    for (uint8_t i = 0; i < kTurnoutAttrCount; ++i) {
      const AttributeInfo& a = kTurnoutAttributes[i];
      uint32_t v = 0;
      if (a.persistence != Persistence::Volatile && nv_.load(a.path, v) && !isValid(a, AttrValue{v})) return false;
    }
    return true;
  }

  // ---- RESTART BEHAVIOR (power-on and online()) ----

  void restart(bool exiting_offline) {
    // 1. Cancel cycle and motion. The motor is dealt with in step 5.
    cycle_.throws_left = 0;
    moving_ = false;
    endWatch();
    stalled_ = false;
    astray_ = false;
    astray_faulted_ = false;
    forgetEmulation();
    // 2. Reload NV config and NV state. What the driver is does not change
    //    while it runs, but it is read here so a restart is the one place it
    //    takes effect.
    info_ = driver_.info();
    const bool config_ok = loadNv();
    configureDrive();
    // 3. Volatile attributes back to their declared defaults; re-verify.
    //    A fault found again here was already counted: a restart is not a
    //    transition from confirmed healthy.
    refaulting_ = get(TurnoutAttr::MaintenanceFaulted) != 0;
    for (uint8_t i = 0; i < kTurnoutAttrCount; ++i) {
      if (kTurnoutAttributes[i].persistence == Persistence::Volatile) values_[i] = kTurnoutAttributes[i].default_value;
    }
    set(TurnoutAttr::TurnoutMotor, info_.motor ? 1 : 0);
    set(TurnoutAttr::TurnoutFeedbackSupplied, static_cast<uint32_t>(info_.feedback));
    pulse_ = false;
    driver_.setIdentifyBeacon(get(TurnoutAttr::MaintenanceId) != 0);
    if (!config_ok) raiseFault<FaultType::ConfigError>("NV config out of range; defaults used");
    if (asksTooMuch()) raiseFault<FaultType::ConfigError>("turnout.feedback_bits asks for more bits than the driver supplies");
    if (driveInvalid()) {
      raiseFault<FaultType::ConfigError>(motorControl() == MotorControl::Unset
                                             ? "turnout.motor_control is not set: the motor is not driven"
                                             : "turnout.motor_control asks for PULSED, which this turnout cannot do");
    }
    silent_ = false;
    updateSilence();
    const TurnoutContacts c = driver_.readContacts();
    shorted_ = contactsShorted(c);
    if (shorted_) raiseFault<FaultType::ShortedContacts>("both point contacts closed");
    refaulting_ = false;
    // 4. POST: a TURNOUT never moves on its own (maintenance.post defaults
    //    false), and this slice defines no non-moving self-test, so none runs.
    // 5. Startup State: the turnout is where it was left.
    resumePosition();
    fakeFarEndByHand(c, true);
    alignment_ = evaluate(c);
    if (observer_) observer_->onStateChanged(alignment_);
    emitMap(EventKind::Config);
    if (exiting_offline) emit(ApplianceEvent::of(EventKind::Online));
  }

  // ---- alignment ----

  static TurnoutState toState(TurnoutCommand c) {
    return c == TurnoutCommand::Normal ? TurnoutState::Normal : TurnoutState::Reverse;
  }

  TurnoutCommand lastCommanded() const { return static_cast<TurnoutCommand>(get(TurnoutAttr::TurnoutLastCommanded)); }
  void remember(TurnoutCommand end) {
    if (end != lastCommanded()) store(idx(TurnoutAttr::TurnoutLastCommanded), static_cast<uint32_t>(end));  // one write per change
  }

  // At restart: take up the position the turnout was left in, without a move.
  void resumePosition() {
    // The remembered end decides the outputs. The feedback is only reported:
    // if it does not show that end, that is the same matter as at any other
    // time (updateAstray()).
    const TurnoutCommand end = lastCommanded();
    releaseMotor();
    if (end == TurnoutCommand::Unchanged) return;  // never commanded: nothing known
    emulated_ = end;  // stands in for the faked bits, already arrived
    emulating_ = false;
    target_ = end;
    if (canDrive()) driver_.resume(end);
  }

  void command(TurnoutCommand cmd) {
    driver_.driveMotor(cmd);
    motor_on_ = true;
    remember(cmd);
    target_ = cmd;
    moving_ = true;
    at_command_ = driver_.readContacts();
    fb_changed_ = false;
    // Emulated contacts take sim_transit_ms only if the points must move.
    emulated_ = cmd;
    emulating_ = alignment_ != toState(cmd);
    emulated_timer_ = 0;
    // The watchdog watches supplied feedback only: with none there is nothing to watch.
    transit_ = true;
    watching_ = feedbackBits() > 0 && !asksTooMuch();
    stalled_ = false;
    watchdog_timer_ = 0;
    // Nothing below responds: the command is sent, but there is nothing to watch.
    if (silent_) {
      moving_ = false;
      endWatch();
    }
  }

  // Silence that needs a person: never responded (provisioning), or hardware
  // of this processor that stopped (a connection). A proxy that responded and
  // then stopped is a condition.
  bool silenceIsFault() const { return silent_ && (!responded_ || !driver_.silenceIsProxy()); }

  void updateSilence() {
    if (driver_.healthy()) {
      responded_ = true;
      silent_ = false;
      return;
    }
    if (silent_) return;
    silent_ = true;
    cycle_.throws_left = 0;  // whatever was under way is no longer watched
    moving_ = false;
    endWatch();
    if (!responded_) {
      raiseFault<FaultType::ConfigError>("nothing has responded below the driver: wrong address or node id, or not connected");
    } else if (!driver_.silenceIsProxy()) {
      raiseFault<FaultType::HwError>("the I/O hardware stopped responding: unplugged or unpowered");
    }
  }

  void endWatch() {
    transit_ = false;
    watching_ = false;
  }

  void releaseMotor() {
    if (!motor_on_) return;
    driver_.driveMotor(TurnoutCommand::Unchanged);
    motor_on_ = false;
  }

  void forgetEmulation() {
    emulated_ = TurnoutCommand::Unchanged;
    emulating_ = false;
  }

  bool contactsShorted(TurnoutContacts c) const { return feedbackBits() == 2 && c.normal && c.reverse; }

  // Nothing the contacts say can be used: the setting is wrong, the hardware
  // cannot be reached, or both contacts are closed.
  bool blind(TurnoutContacts c) const { return asksTooMuch() || !driver_.healthy() || contactsShorted(c); }

  // The end the supplied and faked feedback proves, if it proves one.
  bool provenEnd(TurnoutContacts c, TurnoutState& out) const {
    if (blind(c)) return false;
    const bool emulated_done = emulated_ != TurnoutCommand::Unchanged && !emulating_;
    switch (feedbackBits()) {
      case 2:
        if (c.normal == c.reverse) return false;
        out = c.normal ? TurnoutState::Normal : TurnoutState::Reverse;
        return true;
      case 1: {
        // The driver's one bit is the Reverse bit only if that is all it supplies;
        // otherwise the Normal bit is used. The core fakes the other end.
        const bool reverse_bit = info_.feedback == FeedbackSupplied::Reverse;
        const TurnoutCommand real_end = reverse_bit ? TurnoutCommand::Reverse : TurnoutCommand::Normal;
        const TurnoutCommand faked_end = reverse_bit ? TurnoutCommand::Normal : TurnoutCommand::Reverse;
        if (reverse_bit ? c.reverse : c.normal) {
          out = toState(real_end);
          return true;
        }
        if (emulated_ != faked_end || !emulated_done) return false;
        out = toState(faked_end);
        return true;
      }
      default:
        if (!emulated_done) return false;
        out = toState(emulated_);
        return true;
    }
  }

  TurnoutState evaluate(TurnoutContacts c) const {
    TurnoutState end = TurnoutState::Unknown;
    if (provenEnd(c, end)) return end;
    return transit_ && !blind(c) ? TurnoutState::InTransit : TurnoutState::Unknown;
  }

  void report(TurnoutState now) {
    if (now == alignment_) return;
    alignment_ = now;
    if (observer_) observer_->onStateChanged(alignment_);
  }

  static bool atEnd(TurnoutState s) { return s == TurnoutState::Normal || s == TurnoutState::Reverse; }

  // One bit and no motor (a hand-thrown switch with one contact): nothing is
  // commanded, so the far end is faked from the contact alone. While the
  // contact is open the points are taken to be at the far end, sim_transit_ms
  // after it opened (at once, at a restart).
  void fakeFarEndByHand(TurnoutContacts c, bool at_restart) {
    if (feedbackBits() != 1 || info_.motor || blind(c)) return;
    const bool reverse_bit = info_.feedback == FeedbackSupplied::Reverse;
    const TurnoutCommand far_end = reverse_bit ? TurnoutCommand::Normal : TurnoutCommand::Reverse;
    if (reverse_bit ? c.reverse : c.normal) {
      forgetEmulation();  // the contact speaks for itself
    } else if (emulated_ != far_end) {
      emulated_ = far_end;
      emulating_ = !at_restart;
      emulated_timer_ = 0;
    }
  }

  void updateAlignment() {
    if (emulating_ && emulated_timer_ >= simTransitMs()) emulating_ = false;
    const TurnoutContacts c = driver_.readContacts();
    fakeFarEndByHand(c, false);
    TurnoutState end = TurnoutState::Unknown;
    const bool at_end = provenEnd(c, end);

    // The points left an end with no command out (a crew throws a monitored
    // switch): they are believed to be moving, for the watchdog time.
    if (!at_end && !blind(c) && !moving_ && !transit_ && feedbackBits() > 0 && atEnd(alignment_)) {
      transit_ = true;
      watching_ = true;
      watchdog_timer_ = 0;
    }

    if (moving_ && (c.normal != at_command_.normal || c.reverse != at_command_.reverse)) fb_changed_ = true;

    bool stall = false;
    if (moving_ && at_end && end == toState(target_)) {
      moving_ = false;  // arrival ends the episode
      stalled_ = false;
      endWatch();
    } else if (!moving_ && at_end) {
      endWatch();
    } else if (watching_ && watchdog_timer_ >= watchdogMs()) {
      endWatch();  // the timer is read no more: it may wrap
      stall = moving_;
    }

    updateAstray(c, at_end, end);

    report(evaluate(c));
    const bool shorted = contactsShorted(c);
    if (shorted && !shorted_) raiseFault<FaultType::ShortedContacts>("both point contacts closed");
    shorted_ = shorted;
    if (stall) {
      stalled_ = true;
      if (fb_changed_)
        raiseFault<FaultType::FeedbackIncomplete>("the feedback changed, and the commanded end was not reached in time");
      else
        raiseFault<FaultType::FeedbackUnchanged>("no feedback bit changed after the command in time");
    }
  }

  // A motor, no command out: only a command moves the points, so feedback that
  // does not show the last commanded end for watchdog_ms is an equipment fault.
  void updateAstray(TurnoutContacts c, bool at_end, TurnoutState end) {
    const TurnoutCommand last = lastCommanded();
    const bool expects = info_.motor && last != TurnoutCommand::Unchanged && feedbackBits() > 0 && !blind(c);
    const bool astray = expects && !moving_ && !(at_end && end == toState(last));
    if (!astray) {
      astray_ = false;
      astray_faulted_ = false;
      return;
    }
    if (!astray_) {
      astray_ = true;
      astray_timer_ = 0;
    }
    if (!astray_faulted_ && astray_timer_ >= watchdogMs()) {
      astray_faulted_ = true;  // the timer is read no more: it may wrap
      raiseFault<FaultType::FeedbackUncommanded>("with no command out, the feedback does not show the last commanded end");
    }
  }

  void updateCycle() {
    if (cycle_.throws_left == 0 || moving_) return;
    if (!cycle_.dwelling) {
      cycle_.dwelling = true;
      dwell_timer_ = 0;
    } else if (dwell_timer_ >= cycle_.dwell_ms) {
      cycle_.dwelling = false;
      if (--cycle_.throws_left > 0) {
        command(target_ == TurnoutCommand::Normal ? TurnoutCommand::Reverse : TurnoutCommand::Normal);
      }
    }
  }

  // ---- identify ----

  void setBeacon(bool on) {
    set(TurnoutAttr::MaintenanceId, on ? 1 : 0);
    driver_.setIdentifyBeacon(on);
  }

  void updateIdentify() {
    if (pulse_ && identify_timer_ >= pulse_ms_) {
      pulse_ = false;
      setBeacon(false);
    }
  }

  // ---- events ----

  // Only faults the schema lets Appliance:TURNOUT raise compile.
  template <FaultType T>
  void raiseFault(const char* detail) {
    static_assert(turnoutRaises(T), "schema/appliances/turnout.json does not list this fault");
    const bool was_faulted = get(TurnoutAttr::MaintenanceFaulted) != 0 || refaulting_;
    if (T != FaultType::NonVitalError) set(TurnoutAttr::MaintenanceFaulted, 1);
    if (T == FaultType::NonVitalError || !was_faulted) {
      const uint32_t n = get(TurnoutAttr::MaintenanceFaultCount);
      if (n != UINT32_MAX) store(idx(TurnoutAttr::MaintenanceFaultCount), n + 1);
    }
    ApplianceEvent ev = ApplianceEvent::of(EventKind::Fault);
    ev.fault = T;
    ev.detail = detail;
    emit(ev);
  }

  // Attributes: volatile and NV state. Config: NV config.
  void emitMap(EventKind kind) {
    AttrMap map;
    for (uint8_t i = 0; i < kTurnoutAttrCount; ++i) {
      const bool config = kTurnoutAttributes[i].persistence == Persistence::NvConfig;
      if (present(i) && config == (kind == EventKind::Config)) map.add(&kTurnoutAttributes[i], AttrValue{values_[i]});
    }
    ApplianceEvent ev = ApplianceEvent::of(kind);
    ev.data = &map;
    emit(ev);
  }

  void emit(const ApplianceEvent& ev) {
    if (observer_) observer_->onEvent(ev);
  }
};

}  // namespace codeline
