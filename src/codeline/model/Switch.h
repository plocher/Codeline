// Object:SWITCH (docs/DataModelObjects.md, section 2, and Cluster:SWITCH): a
// railroad track switch. Who may ask for its points, where they are asked to
// be, where they are proven, and what holds them.
//
//   (* commands *)
//   normal():   IF LR THEN NWS := TRUE;  RWS := FALSE; END_IF;
//   reverse():  IF LR THEN NWS := FALSE; RWS := TRUE;  END_IF;
//   enable():   LR  := TRUE;
//   disable():  LR  := FALSE;
//   unlock():   IF LR THEN WLS := TRUE; END_IF;
//   lock():     WLS := FALSE;
//   (* commands that only the interlocking calls *)
//   open():     IF WLS THEN WL := TRUE; END_IF;
//   close():    WL := FALSE;
//
//   (* each tick *)
//   NASK(IN := NWS, PT := interlocking.report_delay);
//   RASK(IN := RWS, PT := interlocking.report_delay);
//   NWC := NASK AND the turnout reports NORMAL;
//   RWC := RASK AND the turnout reports REVERSE;
//   WLK := WLS OR WL OR the turnout is out of service;
//
// Its part is its turnout, one Appliance:TURNOUT, read through ITurnout. A
// switch with no turnout is dark: nothing reports its points and nothing
// moves them.
// - "The turnout reports NORMAL" is: the appliance is proven usable
//   (ApplianceHealth: online, not faulted, reachable) and its state is NORMAL.
//   The switch never takes its own command as a report.
// - "The turnout is out of service" is: the appliance has proven that a
//   maintainer holds it (maintenance.offline). Such a turnout reports neither
//   end, so the switch is then proven at neither.
//
// The object takes the turnout's one observer slot. Make it before the
// turnout's first tick, or the first report is never seen.
//
// What the catalog's equations do not state, and this object does (each is
// marked CATALOG below and listed in the slice's report):
// - It sends its demand to its turnout. The tick does it, after the
//   equations, when the demand it sees differs from the one it last sent. So
//   the turnout hears exactly the demands that the timers NASK and RASK saw.
// - The gates of Cluster:SWITCH's table of commands, which the Structured
//   Text above leaves out: no demand where switch.operation is MANUAL, and no
//   unlock() unless switch.authorization is LOCKED or DUAL. The table also
//   gates lock(); there the Structured Text is kept, because a release that
//   cannot be ended is the one unsafe reading.
//
// Not built: switch.retries (the repeats of a command to points that are not
// at the demand; the catalog has no equation for it). switch.location,
// switch.hand, switch.speed.* and switch.ceiling.* are facts of the drawing
// that no equation of the switch reads. switch.name is kept and nothing
// reads it.
#pragma once

#include <cstdint>

#include "codeline/appliance/ApplianceHealth.h"
#include "codeline/appliance/ITurnout.h"
#include "codeline/model/Term.h"
#include "codeline/model/Timers.h"

namespace codeline::model {

// Who may ask for the points to move.
enum class Authorization : uint8_t { Dispatcher, Dual, Locked, Crew };
// How the points move. Anything but Manual has a motor.
enum class Operation : uint8_t { Power, Spring, Automatic, Variable, Manual };
// An end of the switch, or neither.
enum class SwitchDirection : uint8_t { Normal, Neither, Reverse };

// The provisioning attributes. One that is left out has its default: a switch
// about which nothing has been said is thrown by hand, by a crew.
struct SwitchProvisioning {
  const char* name = "";  // switch.name; must outlive the object
  Authorization authorization = Authorization::Crew;
  Operation operation = Operation::Manual;
  uint32_t report_delay_ms = kReportDelayMs;  // interlocking.report_delay, given to the object as its own
};

class Switch {
public:
  struct Terms {
    Term NWS, RWS;  // Written. The points are asked to be at NORMAL, at REVERSE.
    Term LR;        // Input. The points may be asked to move.
    Term WLS;       // Written. The dispatcher's release, as it was delivered.
    Term WL;        // Input. The crew's lock is open.
    Term NWC, RWC;  // Computed. The switch is proven at NORMAL, at REVERSE. Slow to pick up.
    Term WLK;       // Computed. The switch is in local hands.
  };

  // `turnout` may be null: a dark switch.
  Switch(const SwitchProvisioning& provisioning, ITurnout* turnout) : provisioning_(provisioning), turnout_(turnout) {
    // CATALOG: the attributes are taken together, so the order of a Background's table does not
    // matter. DISPATCHER or DUAL with MANUAL is refused, and the default stands.
    if (!admits(provisioning_.authorization)) provisioning_.authorization = Authorization::Crew;
    if (turnout_) turnout_->setObserver(&link_);
  }

  Switch(const Switch&) = delete;
  Switch& operator=(const Switch&) = delete;

  // ---- provisioning attributes ----
  const char* name() const { return provisioning_.name; }
  Authorization authorization() const { return provisioning_.authorization; }
  Operation operation() const { return provisioning_.operation; }
  // switch.authorization is written. DISPATCHER or DUAL is refused while switch.operation is MANUAL.
  void writeAuthorization(Authorization a) {
    if (admits(a)) provisioning_.authorization = a;
  }

  // ---- commands ----
  // CATALOG: `motor()` and `releasable()` are the gates of Cluster:SWITCH's table; the Structured
  // Text of Object:SWITCH has only LR.
  void normal() {
    if (motor() && t_.LR) {
      t_.NWS = true;
      t_.RWS = false;
    }
  }
  void reverse() {
    if (motor() && t_.LR) {
      t_.NWS = false;
      t_.RWS = true;
    }
  }
  void enable() { t_.LR = true; }
  void disable() { t_.LR = false; }
  void unlock() {
    if (releasable() && t_.LR) t_.WLS = true;
  }
  void lock() { t_.WLS = false; }  // CATALOG: ungated, as the Structured Text; the table says "ignored unless LOCKED or DUAL"

  // ---- commands that only the interlocking calls ----
  void open() {
    if (t_.WLS) t_.WL = true;
  }
  void close() { t_.WL = false; }

  // ---- each tick ----
  void tick(uint32_t now_ms) {
    // Its part, read once.
    bool reports_normal = false;
    bool reports_reverse = false;
    bool out_of_service = false;
    if (turnout_) {
      if (link_.health.attributesDue(now_ms)) turnout_->exportAttributes();
      const Health health = link_.health.health();
      out_of_service = health == Health::Offline;
      if (health == Health::Ok) {
        const TurnoutState reported = turnout_->state();
        reports_normal = reported == TurnoutState::Normal;
        reports_reverse = reported == TurnoutState::Reverse;
      }
    }

    // A hand-thrown switch sets its demand from its report.
    if (!motor()) {
      t_.NWS = reports_normal;
      t_.RWS = reports_reverse;
    }

    const uint32_t pt = provisioning_.report_delay_ms;
    t_.NWC = NASK_(static_cast<bool>(t_.NWS), pt, now_ms) && reports_normal;
    t_.RWC = RASK_(static_cast<bool>(t_.RWS), pt, now_ms) && reports_reverse;
    t_.WLK = t_.WLS || t_.WL || out_of_service;

    // CATALOG: no equation sends the demand to the turnout. Sent here, once for each demand
    // that a tick saw. A command that the turnout does not hear is not repeated (switch.retries).
    if (turnout_ && motor()) {
      const SwitchDirection asked = demanded();
      if (asked != sent_ && asked != SwitchDirection::Neither) {
        turnout_->setAlignment(asked == SwitchDirection::Normal ? TurnoutCommand::Normal : TurnoutCommand::Reverse);
        sent_ = asked;
      }
    }
  }

  // ---- the terms, and the logical attributes read from them ----
  const Terms& terms() const { return t_; }
  SwitchDirection demanded() const { return direction(t_.NWS, t_.RWS); }
  SwitchDirection position() const { return direction(t_.NWC, t_.RWC); }
  bool enabled() const { return t_.LR.asserted(); }
  bool locked() const { return !t_.WLS && !t_.WL; }

private:
  struct Link final : ITurnoutObserver {
    ApplianceHealth health;
    void onStateChanged(TurnoutState) override { health.onState(); }
    void onEvent(const ApplianceEvent& ev) override { health.onEvent(ev); }
  };

  static SwitchDirection direction(Term normal, Term reverse) {
    if (normal && !reverse) return SwitchDirection::Normal;
    if (reverse && !normal) return SwitchDirection::Reverse;
    return SwitchDirection::Neither;
  }

  bool motor() const { return provisioning_.operation != Operation::Manual; }
  bool releasable() const {
    return provisioning_.authorization == Authorization::Locked || provisioning_.authorization == Authorization::Dual;
  }
  bool admits(Authorization a) const {
    return motor() || (a != Authorization::Dispatcher && a != Authorization::Dual);
  }

  SwitchProvisioning provisioning_;
  ITurnout* turnout_;
  Link link_;
  Terms t_;
  TON NASK_, RASK_;  // two timers, not relay names: the demand has stood for the delay
  SwitchDirection sent_ = SwitchDirection::Neither;  // the demand last sent to the turnout
};

}  // namespace codeline::model
