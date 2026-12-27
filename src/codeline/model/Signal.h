// Object:SIGNAL (docs/DataModelObjects.md, section 11, and Cluster:SIGNAL):
// the signal masts of one place that are asked for together, and what is
// asked of them: movement to the left, movement to the right, or stop.
//
//   (* commands *)
//   left():    IF RHS THEN FL := FALSE; END_IF;  LHS := TRUE;  RHS := FALSE;
//   right():   IF LHS THEN FL := FALSE; END_IF;  LHS := FALSE; RHS := TRUE;
//   stop():    LHS := FALSE; RHS := FALSE; FL := FALSE;
//   fleet():   IF signal.kind = ABSOLUTE THEN FL := TRUE; END_IF;
//   stick():   FL := FALSE;
//   (* commands that only the interlocking calls *)
//   allow():   RC := TRUE;     deny():  RC := FALSE;          (* of one route *)
//   osVacant() / osOccupied():                       TP
//   approachVacantLeft() / approachOccupiedLeft():   LAR      (* and Right: RAR *)
//   aheadProceedLeft() / aheadStopLeft():            LD       (* and Right: RD *)
//
//   (* each tick, in this order; R is the same with the letters exchanged *)
//   (* 0. where signal.kind = AUTOMATIC_BLOCK *)
//   SR := NOT TP AND ((H of its route AND NOT LAR) OR SR);
//   (* 1. each route r of each mast to the left; LAS is still last tick's *)
//   H(r)(IN := RC(r) AND LHS AND NOT LAS AND RAS AND NOT TE, PT := the wait of r);
//   D(r) := H(r) AND LD;
//   (* each mast is commanded the best of what its routes give *)
//   (* 2. the direction *)
//   LRC := RC of any route to the left;
//   LSTOP(IN := NOT H of every route to the left, PT := interlocking.report_delay);
//   LGP := LSTOP AND every mast to the left reports STOP;
//   LAS := LGP AND NOT (LHS AND LRC) AND (LAS OR NOT TP OR LAR OR TE);
//   (* 3. the one time element *)
//   TE(IN := (NOT LAS OR NOT RAS) AND LGP AND RGP
//            AND NOT (LHS AND LRC) AND NOT (RHS AND RRC) AND TP, PT := signal.time);
//   (* 4. the request *)
//   IF NOT TP AND NOT FL THEN LHS := FALSE; RHS := FALSE; END_IF;
//   IF TP AND ((LHS AND NOT LAS AND NOT LRC) OR (RHS AND NOT RAS AND NOT RRC)) THEN
//       LHS := FALSE; RHS := FALSE; FL := FALSE;
//   END_IF;
//
// Its parts are its masts, each one Appliance:SIGNALMAST read through IMast.
// "A mast reports STOP" is: the appliance is known usable (ApplianceHealth)
// and its state is STOP. The signal takes each mast's one observer slot; add
// a mast before the mast's first tick.
//
// A signal knows its routes by number and what each may show. It does not
// know which switches a route runs over: the interlocking does, and tells
// the signal with allow() and deny().
//
// No heap: a signal holds at most kMaxMasts masts and kMaxRoutes routes, in
// itself. addMast() and addRoute() answer kNone past the bound, and the
// signal is then not valid().
//
// How this object reads the catalog where the text leaves room (each is
// marked CATALOG below):
// - A direction with no mast has no terms. Its stick and its proof of stop
//   then read as asserted in the equations of the other direction and of TE.
// - Step 1 runs for both directions before step 2 runs for either, so each
//   H reads both sticks as the tick before left them.
// - "The best of what its routes give" needs a ranking of the mast
//   appliance's indications, which the catalog does not give. At most one
//   route of a mast is lined, so the first route that has H is taken.
// - What a route shows for H alone and for H with D are two words given with
//   the route (APPROACH and CLEAR where nothing is said). They carry the
//   route's ceiling.
//
// signal.name is a label: it is kept, and nothing refers to it.
#pragma once

#include <cstdint>

#include "codeline/appliance/ApplianceHealth.h"
#include "codeline/appliance/ISignalMast.h"
#include "codeline/model/Term.h"
#include "codeline/model/Timers.h"

namespace codeline::model {

enum class SignalKind : uint8_t { Absolute, AutomaticBlock };
// A direction of the signal, or stop.
enum class SignalDemand : uint8_t { Left, Stop, Right };

struct SignalProvisioning {
  const char* id = "";  // signal.id; must outlive the object
  SignalKind kind = SignalKind::Absolute;
  // signal.time, the length of the time element. It has no default. 0: none is stated, and the time
  // then never runs out. It is never taken as zero, which would release a signal at once.
  uint32_t time_ms = 0;
  uint32_t report_delay_ms = kReportDelayMs;  // interlocking.report_delay, given to the object as its own
  const char* name = "";  // signal.name, a label; must outlive the object
};

// What the signal is given of one route of one of its masts.
struct SignalRoute {
  uint32_t wait_ms = 0;  // the wait of the route: H is slow to pick up by it (Route::places)
  SignalIndication approach = SignalIndication::Approach;  // what the mast shows for H
  SignalIndication clear = SignalIndication::Clear;        // and for H with D
};

class Signal {
public:
  using MastId = uint8_t;
  using RouteId = uint8_t;
  static constexpr uint8_t kMaxMasts = 4;
  static constexpr uint8_t kMaxRoutes = 8;
  static constexpr uint8_t kNone = 0xFF;

  struct Terms {
    Term LHS, RHS;  // Written. The signal is asked for this direction.
    Term FL;        // Written. The signal is fleeted.
    Term TP;        // Input. The OS section is vacant.
    Term LAR, RAR;  // Input. The approach is vacant.
    Term LD, RD;    // Input. What is in front shows approach or better.
    Term LRC, RRC;  // Computed. The interlocking consents to a route of this direction.
    Term LAS, RAS;  // Computed. The approach stick.
    Term LGP, RGP;  // Computed. Every mast of this direction is proven at stop. Slow to pick up.
    Term TE;        // Computed. The time has run.
    Term SR;        // Computed. The directional stick of an automatic block signal.
  };
  struct RouteTerms {
    Term RC;  // Input. The interlocking consents to this route.
    Term H;   // Computed. Home: the route allows better than stop.
    Term D;   // Computed. Distant: it allows better than approach.
  };

  explicit Signal(const SignalProvisioning& provisioning) : provisioning_(provisioning) {}

  Signal(const Signal&) = delete;
  Signal& operator=(const Signal&) = delete;

  // ---- how the signal is made ----
  // A mast that governs movement to the left or to the right.
  MastId addMast(SignalDemand direction, IMast& mast) {
    if (mast_count_ == kMaxMasts || direction == SignalDemand::Stop) {
      valid_ = false;
      return kNone;
    }
    MastSlot& m = masts_[mast_count_];
    m.dir = index(direction);
    m.mast = &mast;
    mast.setObserver(&m.link);
    present_[m.dir] = true;
    return mast_count_++;
  }
  // A route of that mast.
  RouteId addRoute(MastId mast, const SignalRoute& route = {}) {
    if (route_count_ == kMaxRoutes || mast >= mast_count_) {
      valid_ = false;
      return kNone;
    }
    RouteSlot& r = routes_[route_count_];
    r.mast = mast;
    r.given = route;
    return route_count_++;
  }
  bool valid() const { return valid_; }

  const char* id() const { return provisioning_.id; }
  const char* name() const { return provisioning_.name; }
  SignalKind kind() const { return provisioning_.kind; }
  uint8_t mastCount() const { return mast_count_; }
  uint8_t routeCount() const { return route_count_; }
  SignalDemand directionOf(RouteId r) const { return r < route_count_ ? demandOf(dirOf(r)) : SignalDemand::Stop; }
  MastId mastOf(RouteId r) const { return r < route_count_ ? routes_[r].mast : kNone; }

  // ---- commands ----
  void left() {
    if (d_[kR].HS) FL_ = false;
    d_[kL].HS = true;
    d_[kR].HS = false;
  }
  void right() {
    if (d_[kL].HS) FL_ = false;
    d_[kL].HS = false;
    d_[kR].HS = true;
  }
  void stop() {
    d_[kL].HS = false;
    d_[kR].HS = false;
    FL_ = false;
  }
  void fleet() {
    if (provisioning_.kind == SignalKind::Absolute) FL_ = true;
  }
  void stick() { FL_ = false; }

  // ---- commands that only the interlocking calls ----
  void allow(RouteId r) {
    if (r < route_count_) routes_[r].t.RC = true;
  }
  void deny(RouteId r) {
    if (r < route_count_) routes_[r].t.RC = false;
  }
  void osVacant() { TP_ = true; }
  void osOccupied() { TP_ = false; }
  void approachVacantLeft() { d_[kL].AR = true; }
  void approachOccupiedLeft() { d_[kL].AR = false; }
  void approachVacantRight() { d_[kR].AR = true; }
  void approachOccupiedRight() { d_[kR].AR = false; }
  void aheadProceedLeft() { d_[kL].D = true; }
  void aheadStopLeft() { d_[kL].D = false; }
  void aheadProceedRight() { d_[kR].D = true; }
  void aheadStopRight() { d_[kR].D = false; }

  // ---- each tick ----
  void tick(uint32_t now_ms) {
    // Its parts, read once.
    for (uint8_t i = 0; i < mast_count_; ++i) {
      MastSlot& m = masts_[i];
      if (m.link.health.attributesDue(now_ms)) m.mast->exportAttributes();
      m.reports_stop = m.link.health.ok() && m.mast->state().indication == SignalIndication::Stop;
    }

    const bool automatic = provisioning_.kind == SignalKind::AutomaticBlock;
    if (automatic) {
      // An automatic block signal has no lever: the request of its direction is held asserted.
      for (uint8_t d = 0; d < 2; ++d) d_[d].HS = present_[d];

      // 0. The directional stick. H is still last tick's.
      for (uint8_t d = 0; d < 2; ++d) {
        if (present_[d]) SR_ = !TP_ && ((anyH(d) && !d_[d].AR) || SR_);
      }
    }

    // 1. Each route. CATALOG: both directions before step 2 of either, so both sticks are last tick's.
    for (uint8_t i = 0; i < route_count_; ++i) {
      RouteSlot& r = routes_[i];
      const uint8_t d = dirOf(i);
      const uint8_t o = other(d);
      const bool in = r.t.RC && d_[d].HS && !stick(d) && stick(o) && !TE_;
      r.t.H = r.H(in, r.given.wait_ms, now_ms);
      r.t.D = r.t.H && d_[d].D;
    }
    // Each mast is commanded the best of what its routes give.
    for (uint8_t i = 0; i < mast_count_; ++i) {
      MastSlot& m = masts_[i];
      const SignalIndication best = bestOf(i);
      if (!m.commanded_once || best != m.commanded) {
        m.mast->setIndication(best, true);
        m.commanded = best;
        m.commanded_once = true;
      }
    }

    // 2. The direction.
    for (uint8_t d = 0; d < 2; ++d) {
      if (!present_[d]) continue;  // CATALOG: a direction with no mast has no terms
      Dir& dir = d_[d];
      dir.RC = anyRC(d);
      const bool stop_commanded = dir.STOP(!anyH(d), provisioning_.report_delay_ms, now_ms);
      dir.GP = stop_commanded && everyMastReportsStop(d);
      dir.AS = dir.GP && !(dir.HS && dir.RC) && (dir.AS || !TP_ || dir.AR || TE_);
    }

    // 3. The one time element.
    te_in_ = (!stick(kL) || !stick(kR)) && proven(kL) && proven(kR) && !(d_[kL].HS && d_[kL].RC) &&
             !(d_[kR].HS && d_[kR].RC) && TP_;
    const bool ran_out = TE_timer_(te_in_, provisioning_.time_ms, now_ms);
    TE_ = provisioning_.time_ms != 0 && ran_out;

    // 4. The request.
    if (!automatic) {
      if (!TP_ && !FL_) {  // a train took the signal
        d_[kL].HS = false;
        d_[kR].HS = false;
      }
      if (TP_ && ((d_[kL].HS && !stick(kL) && !d_[kL].RC) || (d_[kR].HS && !stick(kR) && !d_[kR].RC))) {
        d_[kL].HS = false;  // consent was withdrawn, and no train took it
        d_[kR].HS = false;
        FL_ = false;
      }
    }
  }

  // ---- the terms, and the logical attributes read from them ----
  Terms terms() const {
    Terms t;
    t.LHS = d_[kL].HS;
    t.RHS = d_[kR].HS;
    t.FL = FL_;
    t.TP = TP_;
    t.LAR = d_[kL].AR;
    t.RAR = d_[kR].AR;
    t.LD = d_[kL].D;
    t.RD = d_[kR].D;
    t.LRC = d_[kL].RC;
    t.RRC = d_[kR].RC;
    t.LAS = d_[kL].AS;
    t.RAS = d_[kR].AS;
    t.LGP = d_[kL].GP;
    t.RGP = d_[kR].GP;
    t.TE = TE_;
    t.SR = SR_;
    return t;
  }
  RouteTerms routeTerms(RouteId r) const { return r < route_count_ ? routes_[r].t : RouteTerms{}; }

  SignalDemand demanded() const {
    if (d_[kL].HS && !d_[kR].HS) return SignalDemand::Left;
    if (d_[kR].HS && !d_[kL].HS) return SignalDemand::Right;
    return SignalDemand::Stop;
  }
  SignalDemand direction() const {
    if (anyH(kL)) return SignalDemand::Left;
    if (anyH(kR)) return SignalDemand::Right;
    return SignalDemand::Stop;
  }
  bool timing() const { return te_in_ && !TE_; }
  bool fleeting() const { return FL_.asserted(); }

  // ---- what the interlocking reads, by direction ----
  // The request of a direction (LHS, RHS).
  bool asked(SignalDemand direction) const { return direction != SignalDemand::Stop && d_[index(direction)].HS; }
  // "The stick" of a direction (LAS, RAS).
  bool stick(SignalDemand direction) const { return direction != SignalDemand::Stop && stick(index(direction)); }
  // The interlocking consents to a route of the direction (LRC, RRC), as the last tick left it.
  bool consented(SignalDemand direction) const { return direction != SignalDemand::Stop && anyRC(index(direction)); }

  // What a route allows now, and what a mast was last commanded.
  SignalIndication allows(RouteId r) const {
    if (r >= route_count_) return SignalIndication::Stop;
    const RouteSlot& s = routes_[r];
    return s.t.D ? s.given.clear : s.t.H ? s.given.approach : SignalIndication::Stop;
  }
  SignalIndication commanded(MastId m) const { return m < mast_count_ ? masts_[m].commanded : SignalIndication::Stop; }

private:
  static constexpr uint8_t kL = 0;
  static constexpr uint8_t kR = 1;
  static uint8_t index(SignalDemand d) { return d == SignalDemand::Right ? kR : kL; }
  static SignalDemand demandOf(uint8_t d) { return d == kR ? SignalDemand::Right : SignalDemand::Left; }
  static uint8_t other(uint8_t d) { return d == kL ? kR : kL; }

  struct Link final : IMastObserver {
    ApplianceHealth health;
    void onStateChanged(MastState) override { health.onState(); }
    void onEvent(const ApplianceEvent& ev) override { health.onEvent(ev); }
  };
  struct MastSlot {
    uint8_t dir = kL;
    IMast* mast = nullptr;
    Link link;
    bool reports_stop = false;
    bool commanded_once = false;
    SignalIndication commanded = SignalIndication::Stop;  // the indication last commanded
  };
  struct RouteSlot {
    MastId mast = 0;
    SignalRoute given;
    RouteTerms t;
    TON H;  // H is slow to pick up by the wait of the route
  };
  struct Dir {
    Term HS, AR, D, RC, AS, GP;
    TON STOP;  // LSTOP, RSTOP: a timer, not a relay name
  };

  uint8_t dirOf(RouteId r) const { return masts_[routes_[r].mast].dir; }
  // CATALOG: the stick and the proof of a direction with no mast read as asserted.
  bool stick(uint8_t d) const { return !present_[d] || d_[d].AS; }
  bool proven(uint8_t d) const { return !present_[d] || d_[d].GP; }
  bool anyH(uint8_t d) const {
    for (uint8_t i = 0; i < route_count_; ++i) {
      if (dirOf(i) == d && routes_[i].t.H) return true;
    }
    return false;
  }
  bool anyRC(uint8_t d) const {
    for (uint8_t i = 0; i < route_count_; ++i) {
      if (dirOf(i) == d && routes_[i].t.RC) return true;
    }
    return false;
  }
  bool everyMastReportsStop(uint8_t d) const {
    for (uint8_t i = 0; i < mast_count_; ++i) {
      if (masts_[i].dir == d && !masts_[i].reports_stop) return false;
    }
    return true;
  }
  // CATALOG: no ranking of indications is given; the first route of the mast that has H is taken.
  SignalIndication bestOf(MastId m) const {
    for (uint8_t i = 0; i < route_count_; ++i) {
      if (routes_[i].mast == m && routes_[i].t.H) return allows(i);
    }
    return SignalIndication::Stop;
  }

  SignalProvisioning provisioning_;
  MastSlot masts_[kMaxMasts];
  RouteSlot routes_[kMaxRoutes];
  uint8_t mast_count_ = 0;
  uint8_t route_count_ = 0;
  bool valid_ = true;
  bool present_[2] = {false, false};  // the direction has a mast
  Dir d_[2];
  Term FL_, TP_, TE_, SR_;
  TON TE_timer_;
  bool te_in_ = false;  // TE.IN, for signal.timing
};

}  // namespace codeline::model
