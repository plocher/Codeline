// Object:SWITCH (docs/DataModelObjects.md, section 2, and Cluster:SWITCH): a
// railroad track switch. Who may ask for its points, where they are asked to
// be, where they are proven, and what holds them.
//
//   (* commands *)
//   normal():   IF LR AND switch.operation <> MANUAL THEN NWS := TRUE;  RWS := FALSE; END_IF;
//   reverse():  IF LR AND switch.operation <> MANUAL THEN NWS := FALSE; RWS := TRUE;  END_IF;
//   enable():   LR  := TRUE;
//   disable():  LR  := FALSE;
//   unlock():   IF LR AND switch.authorization is LOCKED or DUAL THEN WLS := TRUE; END_IF;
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
//   (* last, where switch.operation <> MANUAL: *)
//   IF switch.demanded <> NEITHER AND switch.demanded <> the end last commanded THEN
//       the turnout is commanded switch.demanded;
//   END_IF;
//
// Only the tick talks to the turnout: a command writes terms and sends
// nothing, so the turnout hears exactly the demands that NASK and RASK saw.
//
// Its part is its turnout, one Appliance:TURNOUT, read through ITurnout. A
// switch with no turnout is dark: nothing reports its points and nothing
// moves them.
// - "The turnout reports NORMAL" is: the appliance is proven usable
//   (ApplianceHealth: online, not faulted, reachable) and its state is NORMAL.
//   The switch never takes its own command as a report.
// - "The turnout is out of service" is not defined by the catalog; it waits
//   for the owner. Read here as: the appliance has proven that a maintainer
//   holds it (maintenance.offline). Such a turnout reports neither end, so
//   the switch is then proven at neither. Marked CATALOG below.
//
// Nothing is presumed about a switch that lacks its authorization or its
// operation. With no operation it is neither a switch with a motor nor a
// hand-thrown one: it takes no demand, sets none from its report, and is proven
// at neither end. With no authorization nobody's demand counts for it
// (Interlocking.h) and it is not released.
//
// DISPATCHER, DUAL or LOCKED points with no motor are refused (docs/Codeline.md
// section 4). A write that asks for it changes nothing. A switch that is made so
// has no authorization.
//
// The object takes the turnout's one observer slot. Make it before the
// turnout's first tick, or the first report is never seen.
//
// Not built, each waiting for the owner: switch.retries (the repeats of a
// command to points that are not at the demand; the catalog has no equation
// for it), and a write of switch.operation (what MANUAL does on a switch that
// needs a motor is not stated, so the object has no such write). switch.location,
// switch.hand, switch.frog, switch.speed.*, switch.freight.* and switch.ceiling.*
// are facts of the drawing that no equation of the switch reads. switch.name is a label: it is
// kept, and nothing refers to it.
#pragma once

#include <cstdint>
#include <optional>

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

// The provisioning attributes. The authorization and the operation have no
// default: one that is left out is not stated.
struct SwitchProvisioning {
  const char* id = "";  // switch.id, which every reference to the switch holds; must outlive the object
  std::optional<Authorization> authorization = std::nullopt;
  std::optional<Operation> operation = std::nullopt;
  uint32_t report_delay_ms = kReportDelayMs;  // interlocking.report_delay, given to the object as its own
  const char* name = "";  // switch.name, a label; must outlive the object
  // The ID of the switch that this one follows, the leader of its gang; empty: it follows none.
  // The switch does not read it: a gang is the interlocking's (Interlocking.h).
  const char* follows = "";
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
    // The attributes are taken together, whatever their order.
    if (provisioning_.authorization && !admits(*provisioning_.authorization)) provisioning_.authorization.reset();
    if (turnout_) turnout_->setObserver(&link_);
  }

  Switch(const Switch&) = delete;
  Switch& operator=(const Switch&) = delete;

  // ---- provisioning attributes ----
  const char* id() const { return provisioning_.id; }
  const char* name() const { return provisioning_.name; }
  const char* follows() const { return provisioning_.follows; }
  // Empty where the design does not state it.
  std::optional<Authorization> authorization() const { return provisioning_.authorization; }
  std::optional<Operation> operation() const { return provisioning_.operation; }
  // switch.authorization is written. All but CREW is refused while switch.operation is MANUAL.
  // Empty: it is no longer stated. The interlocking gives a follower its leader's this way.
  void writeAuthorization(std::optional<Authorization> a) {
    if (!a || admits(*a)) provisioning_.authorization = a;
  }

  // ---- commands ----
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
  void lock() { t_.WLS = false; }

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
      out_of_service = health == Health::Offline;  // CATALOG: "out of service" is not defined; read as maintenance.offline
      if (health == Health::Ok) {
        const TurnoutState reported = turnout_->state();
        reports_normal = reported == TurnoutState::Normal;
        reports_reverse = reported == TurnoutState::Reverse;
      }
    }

    // A hand-thrown switch sets its demand from its report.
    if (handThrown()) {
      t_.NWS = reports_normal;
      t_.RWS = reports_reverse;
    }

    const uint32_t pt = provisioning_.report_delay_ms;
    t_.NWC = NASK_(static_cast<bool>(t_.NWS), pt, now_ms) && reports_normal;
    t_.RWC = RASK_(static_cast<bool>(t_.RWS), pt, now_ms) && reports_reverse;
    t_.WLK = t_.WLS || t_.WL || out_of_service;

    // Last: the turnout is commanded. CATALOG: a command that the turnout does not hear is not
    // repeated; switch.retries has no equation.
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

  bool handThrown() const { return provisioning_.operation == Operation::Manual; }
  bool motor() const { return provisioning_.operation && !handThrown(); }
  bool releasable() const {
    return provisioning_.authorization == Authorization::Locked || provisioning_.authorization == Authorization::Dual;
  }
  bool admits(Authorization a) const {
    return !handThrown() || a == Authorization::Crew;
  }

  SwitchProvisioning provisioning_;
  ITurnout* turnout_;
  Link link_;
  Terms t_;
  TON NASK_, RASK_;  // two timers, not relay names: the demand has stood for the delay
  SwitchDirection sent_ = SwitchDirection::Neither;  // the end last commanded
};

}  // namespace codeline::model
