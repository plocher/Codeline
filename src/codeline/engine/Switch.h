// A switch (or derail) as vital logic sees it: one Appliance:TURNOUT.
//
// Harvested from FieldUnit src/Switch.h with the spike's change 2 made real:
// - the engine never invents MOVING from its own command; it learns IN_TRANSIT
//   (or nothing, if the command was lost) by sampling state();
// - the reported position starts Unknown, so nothing is in correspondence
//   before the appliance has reported (spike scenario S5);
// - correspondence (KR) compares the report with the engine's own demand.
//
// Two properties say what the engine does with it (Types.h):
// - Operation: anything but Manual has a motor, and the engine drives it. A
//   Manual switch is only read: it is in correspondence whenever it is
//   proven at either end.
// - Authorization: where the demand comes from. Controlled (and Dual): a
//   control of the code line. Locked: the crew's switch lever, while the crew
//   holds the electric lock (SwitchLever.h; the plant decides when). 
//   Uncontrolled: the crew's switch lever, whenever nothing locks the points.
//   A route over a locked switch also requires its lock proven locked.
//
// A gang: the switches named XXX and XXX[A-Z] (815 and 815A, the two ends of
// a crossover; 827 and its derail 827D) are operated together. XXX is the
// leader, the others are its followers. Each is its own turnout, with its own
// motor and its own point contacts. The gang has one demand, made of the
// leader and passed to every follower, and the leader is proven at an end
// only when every follower is proven there.
//
// Points with a motor do not move by themselves. Points that are not where
// the demand says (they left the end, or never reached it) are therefore a
// fault of the machine, its wiring or its link, and a matter for a
// maintainer; the appliance raises its own fault for it. The engine does a
// little, and then stops: it repeats the command a few times (kRepeats),
// waiting twice as long before each, and then gives the points up until the
// next demand. Repeating forever would cook a solenoid and mend nothing. The
// rule is the same for every driven switch, leader, follower or alone. A
// repeat is sent only while nothing locks the points.
//
// Not built (docs/Roadmap.md, open question 8): the count starts again each
// time the points arrive, so a switch that stutters, and seats only on a
// repeat, is never reported. That is a maintenance problem to surface.
#pragma once

#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

#include "codeline/appliance/ITurnout.h"
#include "codeline/core/TickClock.h"
#include "codeline/engine/ApplianceLink.h"
#include "codeline/engine/TrackCircuit.h"
#include "codeline/engine/Types.h"

namespace codeline::engine {

class ElectricLock;

class Switch {
public:
  // `bind` false: a detached switch that never observes the turnout (a
  // configuration the plant refused).
  Switch(std::string_view name, Authorization authorization, Operation operation, ITurnout& turnout,
         const TickClock& clock, TrackCircuit* os, bool bind = true)
      : name_(name), authorization_(authorization), operation_(operation), turnout_(turnout), link_(turnout, bind),
        os_(os), travel_(clock), retry_(clock) {}

  Switch(const Switch&) = delete;
  Switch& operator=(const Switch&) = delete;

  const std::string& name() const { return name_; }
  Authorization authorization() const { return authorization_; }
  Operation operation() const { return operation_; }
  // It has a motor: the engine drives it.
  bool driven() const { return operation_ != Operation::Manual; }
  // A control of the code line may ask for it (never for a follower).
  bool officeControlled() const {
    return follows_ == nullptr &&
           (authorization_ == Authorization::Controlled || authorization_ == Authorization::Dual);
  }
  // A follower: the switch it follows; nullptr for a switch.
  Switch* follows() const { return follows_; }
  const std::vector<Switch*>& followers() const { return followers_; }
  TrackCircuit* osCircuit() const { return os_; }
  ElectricLock* electricLock() const { return elock_; }

  // How long the points may take to reach the demand before a signal demand
  // waiting on them (README.CodeLine section 5.1 rule 1) is dropped.
  void setTravelTimeoutMs(uint32_t ms) { travel_timeout_ms_ = ms; }

  // ---- vital reads ---------------------------------------------------------
  Position reported() const { return reported_; }
  Position demand() const { return demand_; }  // Unknown: no demand (no motor, or none yet)
  bool healthy() const { return healthy_; }

  // Informative (debug channel); no vital logic reads these.
  Health applianceHealth() const { return link_.health.health(); }
  // How often a command is repeated for points that are not at the demand.
  static constexpr uint8_t kRepeats = 3;
  // The last drive() sent the first repeat of a demand / gave the points up.
  bool corrected() const { return corrected_; }
  bool gaveUpNow() const { return gave_up_now_; }
  // The repeats are spent: nothing more is sent until the next demand.
  bool gaveUp() const { return gave_up_; }
  bool timedOut() const { return timed_out_; }  // the demand was not reached within the travel timeout
  uint32_t travelTimeoutMs() const { return travel_timeout_ms_; }
  uint32_t travelElapsedMs() const { return travel_; }

  // KR. Driven: reported equals the demand at a locked end. Manual: at a
  // locked end. And every follower likewise, at the same end.
  bool inCorrespondence() const {
    if (!ownCorrespondence()) return false;
    for (const Switch* d : followers_)
      if (!d->ownCorrespondence() || d->reported_ != reported_) return false;
    return true;
  }
  bool provenAt(Position p) const { return inCorrespondence() && reported_ == p; }
  // This turnout alone, whatever its followers say (for naming the one that fails).
  bool ownProvenAt(Position p) const { return ownCorrespondence() && reported_ == p; }

  uint8_t locks() const { return locks_; }
  bool WLR() const { return locks_ == 0; }

  // A demand the points have not yet reached, within the travel timeout.
  // Once the timeout has passed it stays passed until the next demand (the
  // timer itself wraps after 2^32 ms).
  bool settling() const {
    return driven() && healthy_ && atEnd(demand_) && reported_ != demand_ && !timed_out_;
  }

  // ---- scan ----------------------------------------------------------------

  // Ingress, once per scan. On admission (first healthy sample since start,
  // or since the appliance was unhealthy) a driven switch forgets any demand
  // it held, adopts the proven physical position (none, if the points are
  // at neither end) and sends nothing: switches stay in their last locked
  // position after a restart (README.CodeLine section 5.1 rule 3) and are
  // re-admitted "using their /state" (Walkthrough section 2). Never an
  // unrequested throw. A driven switch with no demand adopts the points as
  // soon as they are proven at an end.
  void sample(uint32_t now_ms) {
    const bool healthy = admit(link_.health, turnout_, now_ms);
    if (!healthy) {
      healthy_ = false;
      reported_ = Position::Substituted;
      return;
    }
    const Position p = fromState(turnout_.state());
    if (driven() && (!healthy_ || demand_ == Position::Unknown)) {
      demand_ = atEnd(p) ? p : Position::Unknown;
      last_sent_ = demand_;
      timed_out_ = false;
      correct_ = false;
      repeats_ = 0;
      gave_up_ = false;
    }
    healthy_ = true;
    if (driven() && atEnd(demand_) && reported_ == demand_ && p != demand_ && !gave_up_) {
      // The points left the end they were proven at: the first repeat is due at once.
      correct_ = true;
      travel_ = 0;
      timed_out_ = false;
      backoff_ms_ = travel_timeout_ms_;
    }
    reported_ = p;
    if (driven() && atEnd(demand_) && reported_ != demand_ &&
        static_cast<uint32_t>(travel_) >= travel_timeout_ms_)
      timed_out_ = true;
  }

  void clearLocks() { locks_ = 0; }
  void addLock(uint8_t bits) { locks_ |= bits; }

  // An accepted control, or the crew's lever, demands a position; every
  // member of its gang is asked for the same. The plant has already checked
  // WLR for a change against the last scan's locks; drive() checks it again
  // against this scan's. Nothing is sent before drive(), and never to an
  // unhealthy switch: a demand made while it is unhealthy is forgotten on
  // re-admission (sample()).
  void demand(Position p) {
    if (!atEnd(p)) return;
    for (Switch* d : followers_) d->demand(p);
    if (!driven() || p == demand_) return;
    demand_ = p;
    travel_ = 0;
    timed_out_ = false;
    correct_ = false;
    repeats_ = 0;
    gave_up_ = false;
    backoff_ms_ = travel_timeout_ms_;
    retry_ = 0;
  }

  // Egress, once per scan, after this scan's locks are built: one one-way
  // command per change of demand, and only while WLR holds now. A demand
  // this scan's locks forbid (a train reached the OS between the frame and
  // this scan) is dropped, back to the last command sent. Nothing is sent
  // to an unhealthy appliance ("withholds operational /cmd", Walkthrough
  // section 2). True if a demand was dropped (so the plant can say so).
  //
  // With no change of demand: the command is repeated, a few times, while
  // the points are not at the demand (see the head of this file).
  bool drive() {
    corrected_ = gave_up_now_ = false;
    if (!driven() || !healthy_ || !atEnd(demand_)) return false;
    if (demand_ == last_sent_) {
      if (reported_ == demand_) {
        correct_ = false;
        return false;
      }
      if (gave_up_ || !WLR()) return false;
      if (!correct_ && static_cast<uint32_t>(retry_) < backoff_ms_) return false;
      if (repeats_ == kRepeats) {  // the last repeat had its time too
        gave_up_ = gave_up_now_ = true;
        return false;
      }
      turnout_.setAlignment(demand_ == Position::Normal ? TurnoutCommand::Normal : TurnoutCommand::Reverse);
      if (!correct_) backoff_ms_ *= 2;
      correct_ = false;
      retry_ = 0;
      corrected_ = repeats_++ == 0;
      return false;
    }
    if (!WLR()) {
      demand_ = last_sent_;
      return true;
    }
    turnout_.setAlignment(demand_ == Position::Normal ? TurnoutCommand::Normal : TurnoutCommand::Reverse);
    last_sent_ = demand_;
    return false;
  }

private:
  friend class Plant;  // sets elock_, follows_ and followers_ at configuration

  bool ownCorrespondence() const { return atEnd(reported_) && (!driven() || reported_ == demand_); }

  static bool atEnd(Position p) { return p == Position::Normal || p == Position::Reverse; }

  static Position fromState(TurnoutState s) {
    switch (s) {
      case TurnoutState::Normal: return Position::Normal;
      case TurnoutState::Reverse: return Position::Reverse;
      case TurnoutState::InTransit: return Position::InTransit;
      case TurnoutState::Unknown: return Position::Unknown;
    }
    return Position::Unknown;
  }

  std::string name_;
  Authorization authorization_;
  Operation operation_;
  Switch* follows_ = nullptr;
  std::vector<Switch*> followers_;
  ITurnout& turnout_;
  TurnoutLink link_;
  TrackCircuit* os_;
  ElectricLock* elock_ = nullptr;

  bool healthy_ = false;
  Position reported_ = Position::Unknown;
  Position demand_ = Position::Unknown;
  Position last_sent_ = Position::Unknown;
  uint8_t locks_ = 0;
  ElapsedMillis travel_;
  uint32_t travel_timeout_ms_ = 2000;  // layout default (docs/Codeline.md section 4)
  bool correct_ = false;    // the points left the demanded end: repeat the command at the next drive()
  bool corrected_ = false;
  bool gave_up_now_ = false;
  bool gave_up_ = false;
  uint8_t repeats_ = 0;        // repeats sent for this demand
  uint32_t backoff_ms_ = 2000; // the wait before the next timed repeat
  ElapsedMillis retry_;        // since the demand, or the last repeat
  bool timed_out_ = false;  // latched: the demand was not reached within the timeout
};

}  // namespace codeline::engine
