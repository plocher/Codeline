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
// What a machine does between power-on and the first output write is the
// board's, and it is not known here. Nothing relies on it: the feedback says
// where the points are, and points that are not at the remembered end are
// driven back by the standing rule. (Good practice for the board is in
// docs/BuildingAppliances.md.)
//   - The driver is told that end (resume()), and nothing is commanded. A
//     driver with one held output writes it for that end, because such an
//     output always calls for one end or the other. No other driver drives anything:
//     the points did not move while the power was off.
//   - With no feedback and no memory (new from the factory) nothing is driven
//     and the state is UNKNOWN.
//
// Positioning actuator (a servo; Cluster:POSITION, present only where the
// driver has one). The two saved positions, the speed and what happens after
// arrival are settings given to the driver. position.current reads where the
// actuator is; written in OFFLINE it puts the actuator there (bench work, to
// find the two ends), and the turnout is then at neither end until it is
// commanded again. A driver that can tell a jammed actuator raises STALL,
// once per episode.
//
// Timers are read only while the thing they time is active, so a turnout
// idle for 2^32 ms does not see a timer wrap back into range.
#pragma once

#include <cstdint>

#include "codeline/appliance/ITurnout.h"
#include "codeline/appliance/MaintenanceCore.h"
#include "codeline/generated/TurnoutAppliance.h"

namespace codeline {

class TurnoutCore final : public MaintenanceCore<ITurnout, ITurnoutObserver, TurnoutSchema> {
public:
  TurnoutCore(ITurnoutDriver& driver, INvStore& nv) : MaintenanceCore(nv, driver), driver_(driver) {}

  // ---- Cluster:TURNOUT ---------------------------------------------------

  // Operational: accepted ONLINE and OFFLINE. Repeating the command the
  // points are already moving toward changes nothing (a code line re-sends
  // its controls), so it cannot restart emulated transit.
  void setAlignment(TurnoutCommand cmd) override {
    if (!booted() || cmd == TurnoutCommand::Unchanged || !canDrive()) return;
    cycle_.throws_left = 0;  // an operational command ends a bench cycle, also one the points already move toward
    if (moving_ && cmd == target_) return;
    command(cmd);
  }

  TurnoutState state() const override { return alignment_; }

private:
  struct Cycle {
    uint32_t throws_left = 0;
    uint32_t dwell_ms = 0;
    bool dwelling = false;
  };

  ITurnoutDriver& driver_;

  ElapsedMillis emulated_timer_{clock_};  // read only while emulating_
  ElapsedMillis dwell_timer_{clock_};     // read only while cycle_.dwelling
  ElapsedMillis watchdog_timer_{clock_};  // read only while watching_
  ElapsedMillis astray_timer_{clock_};    // read only while astray_ and not yet faulted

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
  bool astray_ = false;          // a motor, no command out, and the feedback does not show the last commanded end
  bool astray_faulted_ = false;  // FEEDBACK_UNCOMMANDED raised for this episode
  bool nudged_ = false;          // the actuator was put somewhere by hand on the bench: at neither end by intent
  bool jam_raised_ = false;      // STALL raised for this jam
  TurnoutDriverInfo info_;   // what the driver states about itself, read at restart
  Cycle cycle_;

  // ---- settings ----

  uint32_t feedbackBits() const { return get(Attr::TurnoutFeedbackBits); }
  uint32_t simTransitMs() const { return get(Attr::TurnoutSimTransitMs); }
  uint32_t watchdogMs() const { return get(Attr::TurnoutWatchdogMs); }

  uint32_t suppliedBits() const {
    return info_.feedback == FeedbackSupplied::Both ? 2 : info_.feedback == FeedbackSupplied::None ? 0 : 1;
  }
  // The setting asks for more feedback bits than the driver supplies.
  bool asksTooMuch() const { return feedbackBits() > suppliedBits(); }

  // ---- the swap: the one place the railroad's NORMAL and REVERSE meet the machine's ----
  //
  // A motor or a pair of contacts can be connected either way round. The
  // maintainer says so here, and nothing below or above knows of it: the
  // driver sees its machine's own ends, the engine sees the railroad's.

  // Every turnout with a motor has swap_command: which route is NORMAL is a
  // functional choice, whatever moves the points. Feedback from contacts has
  // its own swap. Feedback that is the driver's own belief names the end the
  // driver was told, so it is exchanged whenever the command is.
  bool swapCommand() const { return info_.motor && get(Attr::TurnoutSwapCommand) != 0; }
  bool swapFeedback() const { return info_.contacts ? get(Attr::TurnoutSwapFeedback) != 0 : swapCommand(); }

  static TurnoutCommand otherEnd(TurnoutCommand c) {
    return c == TurnoutCommand::Normal ? TurnoutCommand::Reverse : c == TurnoutCommand::Reverse ? TurnoutCommand::Normal : c;
  }
  // The end the machine is told, for the end the railroad asks for.
  TurnoutCommand toMachine(TurnoutCommand c) const { return swapCommand() ? otherEnd(c) : c; }
  // The feedback as the railroad names it.
  TurnoutContacts contacts() const {
    const TurnoutContacts c = driver_.readContacts();
    return swapFeedback() ? TurnoutContacts{c.reverse, c.normal} : c;
  }
  // Which bits the driver supplies, as the railroad names them.
  FeedbackSupplied supplied() const {
    if (!swapFeedback()) return info_.feedback;
    return info_.feedback == FeedbackSupplied::Normal    ? FeedbackSupplied::Reverse
           : info_.feedback == FeedbackSupplied::Reverse ? FeedbackSupplied::Normal
                                                         : info_.feedback;
  }

  MotorControl motorControl() const { return static_cast<MotorControl>(get(Attr::TurnoutMotorControl)); }
  // The driver must be told how to drive and has not been, or was told a mode
  // it cannot do. Nothing is driven: no mode is ever substituted for another.
  bool driveInvalid() const {
    if (!info_.drive) return false;
    return motorControl() == MotorControl::Unset || (motorControl() == MotorControl::Pulsed && !info_.pulse);
  }
  bool canDrive() const { return info_.motor && !driveInvalid(); }

  void configurePosition() {
    if (!info_.position) return;
    driver_.setPositions(static_cast<uint16_t>(get(Attr::PositionNormal)), static_cast<uint16_t>(get(Attr::PositionReverse)),
                         static_cast<uint16_t>(get(Attr::PositionSpeed)), static_cast<IdlePower>(get(Attr::PositionIdlePower)));
  }

  void configureDrive() {
    if (!info_.drive) return;
    driver_.setDrive(motorControl(), static_cast<PulseLength>(get(Attr::TurnoutPulse)));
  }

  // ---- MaintenanceCore hooks ----

  bool present(int i) const override {
    if (i == idx(Attr::TurnoutMotorControl)) return info_.drive;
    if (i == idx(Attr::TurnoutPulse)) return info_.pulse;
    if (i == idx(Attr::TurnoutSwapCommand)) return info_.motor;
    if (i == idx(Attr::TurnoutSwapFeedback)) return info_.contacts;
    if (i == idx(Attr::PositionCurrent) || i == idx(Attr::PositionNormal) || i == idx(Attr::PositionReverse) ||
        i == idx(Attr::PositionSpeed) || i == idx(Attr::PositionIdlePower))
      return info_.position;
    return true;
  }

  void onStored(int i) override {
    // What the old setting faked means nothing under the new one.
    if (i == idx(Attr::TurnoutFeedbackBits)) {
      forgetEmulation();
      endWatch();
      report(evaluate(contacts()));  // under the new setting, at once: the points did not move
    }
    if (i == idx(Attr::TurnoutMotorControl)) {
      // The driver drops its outputs on a change of mode: no move survives it.
      cycle_.throws_left = 0;
      moving_ = false;
      motor_on_ = false;
      endWatch();
    }
    if (i == idx(Attr::TurnoutMotorControl) || i == idx(Attr::TurnoutPulse)) configureDrive();
    if (i == idx(Attr::TurnoutSwapCommand)) {
      // The maintainer sees the result at once: the turnout is sent again
      // to the end it was last commanded to, which is now the machine's
      // other end, so the points move. Never commanded: nothing to send.
      cycle_.throws_left = 0;
      const TurnoutCommand end = lastCommanded();
      if (end != TurnoutCommand::Unchanged && canDrive()) {
        // What the feedback and the faked bits said was about the other end.
        emulated_ = otherEnd(end);
        emulating_ = false;
        alignment_ = evaluate(contacts());
        command(end);
      }
      report(evaluate(contacts()));
    }
    if (i == idx(Attr::TurnoutSwapFeedback)) {
      // The contacts read as before; what they are called changes at once.
      forgetEmulation();
      endWatch();
      mirror(Attr::TurnoutFeedbackSupplied, static_cast<uint32_t>(supplied()));
      report(evaluate(contacts()));
    }
    if (i == idx(Attr::PositionNormal) || i == idx(Attr::PositionReverse) || i == idx(Attr::PositionSpeed) ||
        i == idx(Attr::PositionIdlePower))
      configurePosition();
    // Bench work: the actuator goes where the maintainer puts it, and nothing is watched.
    if (i == idx(Attr::PositionCurrent)) {
      cycle_.throws_left = 0;
      moving_ = false;
      endWatch();
      nudged_ = true;
      driver_.nudgeTo(static_cast<uint16_t>(get(Attr::PositionCurrent)));
    }
  }

  // Restart step 1: cancel cycle and motion. The motor is dealt with in enterStartup().
  void stopActivity() override {
    cycle_.throws_left = 0;
    moving_ = false;
    endWatch();
    stalled_ = false;
    astray_ = false;
    astray_faulted_ = false;
    nudged_ = false;
    forgetEmulation();
  }

  // Restart step 3. What the driver is does not change while it runs, but it
  // is read here so a restart is the one place it takes effect.
  void verifyHardware() override {
    info_ = driver_.info();
    configureDrive();
    configurePosition();
    mirror(Attr::TurnoutMotor, info_.motor ? 1 : 0);
    mirror(Attr::TurnoutFeedbackSupplied, static_cast<uint32_t>(supplied()));
    if (asksTooMuch()) raiseFault<FaultType::ConfigError>("turnout.feedback_bits asks for more bits than the driver supplies");
    if (driveInvalid()) {
      raiseFault<FaultType::ConfigError>(motorControl() == MotorControl::Unset
                                             ? "turnout.motor_control is not set: the motor is not driven"
                                             : "turnout.motor_control asks for PULSED, which this turnout cannot do");
    }
    shorted_ = contactsShorted(contacts());
    if (shorted_) raiseFault<FaultType::ShortedContacts>("both point contacts closed");
  }

  bool faultConditionPresent() const override {
    return contactsShorted(contacts()) || stalled_ || astray_faulted_ || asksTooMuch() || driveInvalid() ||
           (info_.position && driver_.jammed());
  }

  // Restart step 5. POST: a TURNOUT never moves on its own (maintenance.post
  // defaults false), and no non-moving self-test is defined, so none runs.
  // Startup State: the turnout is where it was left.
  void enterStartup() override {
    resumePosition();  // first: a driver that supplies feedback from its own belief is told the end
    const TurnoutContacts c = contacts();
    fakeFarEndByHand(c, true);
    alignment_ = evaluate(c);
    if (observer_) observer_->onStateChanged(alignment_);
  }

  void tickDomain() override {
    updateAlignment();
    updatePosition();
    updateCycle();
  }

  void updatePosition() {
    if (!info_.position) return;
    mirror(Attr::PositionCurrent, driver_.positionNow());
    const bool jam = !silent() && driver_.jammed();
    // Once per move: a stalled actuator's current comes and goes as the ramp passes where the shaft is stuck.
    if (jam && !jam_raised_) raiseFault<FaultType::Stall>("the actuator is driven and does not move");
    if (jam) jam_raised_ = true;
    else if (!moving_) jam_raised_ = false;
  }

  // One cycle is a throw to the far end and back, dwelling at each end.
  void startCycle(uint16_t count, uint32_t dwell_ms) override {
    if (!canDrive()) return;
    cycle_.throws_left = 2u * count;
    cycle_.dwell_ms = dwell_ms;
    cycle_.dwelling = false;
    command(alignment_ == TurnoutState::Reverse ? TurnoutCommand::Normal : TurnoutCommand::Reverse);
  }


  // ---- alignment ----

  static TurnoutState toState(TurnoutCommand c) {
    return c == TurnoutCommand::Normal ? TurnoutState::Normal : TurnoutState::Reverse;
  }

  TurnoutCommand lastCommanded() const { return static_cast<TurnoutCommand>(get(Attr::TurnoutLastCommanded)); }
  void remember(TurnoutCommand end) {
    if (end != lastCommanded()) save(Attr::TurnoutLastCommanded, static_cast<uint32_t>(end));  // one write per change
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
    if (canDrive()) driver_.resume(toMachine(end));
  }

  void command(TurnoutCommand cmd) {
    driver_.driveMotor(toMachine(cmd));
    motor_on_ = true;
    nudged_ = false;
    jam_raised_ = false;
    remember(cmd);
    target_ = cmd;
    moving_ = true;
    at_command_ = contacts();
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
    if (silent()) {
      moving_ = false;
      endWatch();
    }
  }

  // Nothing answers below the driver: whatever was under way is no longer
  // watched. The state turns UNKNOWN by itself (blind()).
  void onSilence() override {
    cycle_.throws_left = 0;
    moving_ = false;
    endWatch();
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
        const bool reverse_bit = supplied() == FeedbackSupplied::Reverse;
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
    const bool reverse_bit = supplied() == FeedbackSupplied::Reverse;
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
    const TurnoutContacts c = contacts();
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
    const bool expects = info_.motor && last != TurnoutCommand::Unchanged && feedbackBits() > 0 && !blind(c) && !nudged_;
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

};

}  // namespace codeline
