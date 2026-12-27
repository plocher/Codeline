// Object:INTERLOCKING (docs/DataModelObjects.md, section 9): the safety logic
// for the switches, signals and track circuits of one or more related control
// points. It is the wiring between the objects: it reads their terms and
// writes their input terms by calling their commands. It has no terms of its
// own, measures no time, and is the only caller of a switch's and a signal's
// commands.
//
// tick() is one function, to be read top to bottom against "The vital logic,
// as equations" of section 9: steps 1 to 4, then the commands that carry a
// demand. Whoever holds the interlocking (a field unit; a plant in a
// scenario) calls tick() and then ticks every object, each with the same
// now_ms. So every term that the interlocking reads is one tick old, all
// alike, except what it wrote itself earlier in the same tick (LR, in the
// consent to a route).
//
// What reaches it from outside. The catalog says what the interlocking does
// with a control, a crew's lever and the H and D of another place, and not
// how they reach it: the code line, the controls of a fascia and the binding
// for H and D are other objects, and none is built. Until they are, they are
// written here:
//   control(...)        a dispatcher's control. It is judged in the next
//                       tick and then forgotten: nothing is kept.
//   crewLever(...),     a crew's levers. They are levels, and stand until
//   crewLockLever(...)  they are moved.
//   ahead(...)          H and D given by another place, for one route. Not
//                       given until written.
// These few values are inputs that pass through. The interlocking still
// holds no operating state about any object.
//
// A gang is one switch here, in everything: its points are free when those of
// every member are, a demand or a release goes to every member, and it is
// proven at an end when every member is. A member is a switch or a derail that
// states the ID of the switch it follows (SwitchProvisioning::follows), and
// nothing is read out of a name or out of the spelling of an ID. The leader's
// ID stands for the gang: a control or a crew's lever addresses the leader, and
// one for a follower is no demand. switch.authorization is the leader's for
// every member. A follower is added after its leader. One whose leader is not
// there, follows another, or that has no motor itself is not added, and the
// interlocking is then not valid().
//
// No heap: at most kMaxSignals signals, kMaxSwitches switches and kMaxRoutes
// routes, in itself. An add past the bound answers kNone, and the
// interlocking is then not valid().
//
// How this object reads the catalog where the text leaves room, or where
// the literal text cannot run CP Corporal (each is marked CATALOG below and
// is in the slice's report):
// - Step 1, TP: with no route lined from a signal there is no "first track
//   circuit", and the text then says osOccupied(). That reads as a train
//   that took the signal, and the signal's step 4 drops every request of a
//   signal none of whose own routes is lined (828 at LEFT for the route of
//   830WAB). Here it is osVacant() unless a lined route's first track circuit
//   is occupied.
// - Step 2, "each track circuit in rear of W": the track circuits of the
//   sections up to and including the one that holds W.
// - A LOCKED switch whose lock is in place is asked for NORMAL. Nobody's
//   demand counts for it, so by the text a LOCKED switch with a motor has no
//   demand after a start, is never proven, and is never released.
// - The stop() for a request that does not get its consent spares a fleeted
//   signal, and a signal that a lined route of another signal needs at that
//   position.
//
// Not built: an automatic
// block signal inside the interlocking's steps, H given by a mast of this
// interlocking to a route in rear, "H given" and "traffic outbound" toward
// another place, outOfService() and inService(), the release to the crews,
// and the rules for the controls of one packet.
#pragma once

#include <cstdint>
#include <string_view>

#include "codeline/model/Route.h"
#include "codeline/model/Signal.h"
#include "codeline/model/Switch.h"
#include "codeline/model/TrackCircuit.h"

namespace codeline::model {

struct InterlockingProvisioning {
  const char* id = "";    // interlocking.id, that of its place; must outlive the object
  const char* name = "";  // interlocking.name, a label; must outlive the object
};

class Interlocking {
public:
  using SignalId = uint8_t;
  using SwitchId = uint8_t;
  using RouteId = uint8_t;
  static constexpr uint8_t kMaxSignals = 4;
  static constexpr uint8_t kMaxSwitches = 8;
  static constexpr uint8_t kMaxRoutes = 16;
  static constexpr uint8_t kNone = 0xFF;

  explicit Interlocking(const InterlockingProvisioning& provisioning = {}) : provisioning_(provisioning) {}

  Interlocking(const Interlocking&) = delete;
  Interlocking& operator=(const Interlocking&) = delete;

  // ---- how the interlocking is made ----
  SignalId add(Signal& signal) {
    if (signal_count_ == kMaxSignals) return invalid();
    signals_[signal_count_].s = &signal;
    return signal_count_++;
  }
  // `os`: the track circuit that covers the switch, its OS section; none where it refers to none.
  // A switch that follows another joins the gang of that switch, which is added before it.
  SwitchId add(Switch& sw, TrackCircuit* os = nullptr) {
    if (switch_count_ == kMaxSwitches) return invalid();
    uint8_t leader = switch_count_;
    if (sw.follows()[0] != '\0') {
      leader = leaderWithId(sw.follows());
      if (leader == kNone || !sw.operation() || sw.operation() == Operation::Manual) return invalid();
    }
    switches_[switch_count_].leader = leader;
    switches_[switch_count_].w = &sw;
    switches_[switch_count_].os = os;
    return switch_count_++;
  }
  // The route's signals and switches are added before it. The route becomes a route of its mast.
  RouteId add(const Route& route) {
    if (route_count_ == kMaxRoutes || route.section_count == 0 || !route.signal()) return invalid();
    for (uint8_t s = 0; s < route.section_count; ++s) {
      for (uint8_t n = 0; n < route.sections[s].switch_count; ++n) {
        if (gangOf(*route.sections[s].switches[n].sw) == kNone) return invalid();
      }
    }
    RouteSlot& slot = routes_[route_count_];
    slot.r = route;
    slot.id = route.signal()->addRoute(route.mast, route.shows);
    if (slot.id == Signal::kNone) return invalid();
    return route_count_++;
  }
  bool valid() const { return valid_; }
  const char* id() const { return provisioning_.id; }
  const char* name() const { return provisioning_.name; }

  // ---- what reaches it from outside ----
  // The dispatcher's control for a switch states an end.
  void control(SwitchId w, SwitchDirection end) {
    if (w < switch_count_) switches_[w].control = end;
  }
  // The dispatcher's control for the lock of a switch states locked, or unlocked.
  void controlLock(SwitchId w, bool locked) {
    if (w < switch_count_) switches_[w].lock_control = locked ? LockControl::Locked : LockControl::Unlocked;
  }
  // The dispatcher's control for a signal states a direction, or stop.
  void control(SignalId s, SignalDemand demand) {
    if (s < signal_count_) {
      signals_[s].has_control = true;
      signals_[s].control = demand;
    }
  }
  // The dispatcher's control for fleeting.
  void controlFleet(SignalId s, bool fleeted) {
    if (s < signal_count_) signals_[s].fleet_control = fleeted ? FleetControl::Fleet : FleetControl::Stick;
  }
  // The crew's lever for a switch stands at an end. NEITHER: there is no such lever.
  void crewLever(SwitchId w, SwitchDirection end) {
    if (w < switch_count_) switches_[w].crew_lever = end;
  }
  // The crew's lock lever stands at unlock, or at locked.
  void crewLockLever(SwitchId w, bool unlock) {
    if (w < switch_count_) switches_[w].crew_unlock = unlock;
  }
  // H and D that another place gives for the route.
  void ahead(RouteId r, bool h, bool d) {
    if (r < route_count_) {
      routes_[r].h_given = h;
      routes_[r].d_given = d;
    }
  }

  // ---- each tick ----
  void tick() {
    // 1. Each signal S: the track just beyond it and just in rear of it.
    for (uint8_t i = 0; i < signal_count_; ++i) {
      Signal& S = *signals_[i].s;
      bool os_vacant = true;  // CATALOG: vacant where no route is lined from S; the text says occupied
      const Route* lined_to[2] = {nullptr, nullptr};
      for (uint8_t k = 0; k < route_count_; ++k) {
        const Route& r = routes_[k].r;
        if (r.signal() != &S || !lined(r)) continue;
        if (!firstTrackCircuitVacant(r)) os_vacant = false;
        const uint8_t d = r.direction() == SignalDemand::Right ? 1 : 0;
        if (!lined_to[d]) lined_to[d] = &r;
      }
      if (os_vacant) S.osVacant(); else S.osOccupied();

      const Route* l = lined_to[0];
      if (l && approachKnownVacant(*l)) S.approachVacantLeft(); else S.approachOccupiedLeft();
      if (l && dFromInFront(*l)) S.aheadProceedLeft(); else S.aheadStopLeft();
      const Route* r = lined_to[1];
      if (r && approachKnownVacant(*r)) S.approachVacantRight(); else S.approachOccupiedRight();
      if (r && dFromInFront(*r)) S.aheadProceedRight(); else S.aheadStopRight();
    }

    // 2. Each switch W. It comes before the routes: a route is consented to only with its
    //    switches already held.
    bool gang_free[kMaxSwitches];
    for (bool& free : gang_free) free = true;
    for (uint8_t i = 0; i < switch_count_; ++i) {
      const Switch& W = *switches_[i].w;
      bool free = true;
      for (uint8_t k = 0; k < route_count_; ++k) {
        const Route& r = routes_[k].r;
        const int section = sectionOf(r, W);
        if (section < 0) continue;
        // each signal S with a route over W: S.LAS AND S.RAS
        const Signal& S = *r.signal();
        if (!S.stick(SignalDemand::Left) || !S.stick(SignalDemand::Right)) free = false;
        // each track circuit in rear of W, on a route that is lined over W: TR
        if (lined(r)) {
          for (int s = 0; s <= section; ++s) {  // CATALOG: the section that holds W is counted with those in rear
            if (!trackCircuitsVacant(r.sections[s])) free = false;
          }
        }
      }
      // the track circuit that covers W: TR
      if (switches_[i].os && !switches_[i].os->terms().TR) free = false;
      if (!free) gang_free[switches_[i].leader] = false;  // if one member is not free, none is
    }
    for (uint8_t i = 0; i < switch_count_; ++i) {
      if (gang_free[switches_[i].leader]) switches_[i].w->enable(); else switches_[i].w->disable();
    }

    // 3. Each route r of each mast m of each signal S.
    for (uint8_t k = 0; k < route_count_; ++k) {
      const RouteSlot& slot = routes_[k];
      const Route& r = slot.r;
      Signal& S = *r.signal();
      bool consent = true;
      bool switches_held = true;
      for (uint8_t s = 0; s < r.section_count; ++s) {
        const RouteSection& section = r.sections[s];
        for (uint8_t n = 0; n < section.switch_count; ++n) {
          const uint8_t W = gangOf(*section.switches[n].sw);  // the gang is the term, for a route over any member
          const SwitchDirection end = section.switches[n].end;
          if (gangDemanded(W) != end) consent = false;                      // asked for the end that r needs
          if (gangPosition(W) != end) consent = false;                      // W.NWC or W.RWC, as r needs
          if (gangInLocalHands(W) || wlqk(switches_[W])) consent = false;   // NOT W.WLK, and no release requested
          if (!gangHeld(W)) switches_held = false;                          // NOT W.LR
        }
        if (!trackCircuitsVacant(section)) consent = false;                 // each track circuit T of r: T.TR
        const Signal& Sx = *section.signal;
        if (&Sx != &S && !Sx.asked(section.position)) consent = false;      // each other signal: as r needs
        if (!Sx.stick(opposite(section.position))) consent = false;         // the stick of its other direction
        if (Sx.timing()) consent = false;                                   // and NOT S'.timing
      }
      if (!hFromInFront(slot)) consent = false;                             // H from what is in front of r
      // the stick of S for the direction of m (not cleared yet: the first stage),
      // OR each switch W of r: NOT W.LR (cleared: step 2 has its switches held)
      if (!S.stick(r.direction()) && !switches_held) consent = false;
      if (consent) S.allow(slot.id); else S.deny(slot.id);
    }

    // 4. Each track circuit T that covers a hand-thrown switch W which no route of a signal chooses.
    for (uint8_t i = 0; i < switch_count_; ++i) {
      const Switch& W = *switches_[i].w;
      TrackCircuit* T = switches_[i].os;
      if (!T || W.operation() != Operation::Manual || inAnyRoute(W)) continue;
      if (W.terms().WLK || wlqk(switches_[switches_[i].leader]) || !W.terms().NWC) T->shunt(); else T->unshunt();
    }

    // Then the interlocking calls the commands that carry a demand.
    //
    // First the requests that stood through step 3 of this tick. The controls of this tick come
    // after: a packet that asks two signals for one route (830 LEFT and 828 LEFT) is judged whole,
    // in the next tick, and not signal by signal.
    // A request does not get its consent once the switches that were asked for with it have
    // finished moving, and the stick of the signal's other direction is up: stop().
    for (uint8_t i = 0; i < signal_count_; ++i) {
      Signal& S = *signals_[i].s;
      const SignalDemand d = S.demanded();
      if (S.kind() != SignalKind::Absolute || d == SignalDemand::Stop) continue;
      if (!S.stick(opposite(d))) continue;  // the other direction is still being released: the request waits
      if (S.fleeting()) continue;           // CATALOG: a fleeted signal clears again behind each train
      bool wanted = false;
      for (uint8_t k = 0; k < route_count_; ++k) {
        const RouteSlot& slot = routes_[k];
        const Route& r = slot.r;
        if (r.signal() == &S && r.direction() == d) {
          if (S.routeTerms(slot.id).RC) wanted = true;      // it has its consent
          if (lined(r) && switchMoving(r)) wanted = true;   // it is aligning
        } else if (needs(r, S, d) && lined(r)) {
          wanted = true;  // CATALOG: a lined route of another signal needs S at this position
        }
      }
      if (!wanted) S.stop();
    }

    for (uint8_t i = 0; i < switch_count_; ++i) {
      SwitchSlot& slot = switches_[i];
      Switch& W = *slot.w;
      if (slot.leader != i) {  // a follower: what the leader is asked goes to it as well
        slot.control = SwitchDirection::Neither;
        slot.lock_control = LockControl::None;
        continue;
      }

      // Every command below goes to each member of the gang, so the members' written terms are
      // alike and the leader's are read for them. What a turnout reports is not alike: it is read
      // from every member.
      const auto each = [&](auto&& command) {
        for (uint8_t m = 0; m < switch_count_; ++m) {
          if (switches_[m].leader == i) command(*switches_[m].w);
        }
      };
      each([&](Switch& member) {
        if (&member != &W) member.writeAuthorization(W.authorization());  // the leader's, for every member
      });
      const bool at_normal = gangPosition(i) == SwitchDirection::Normal;

      // The arbiter: the demand that counts.
      SwitchDirection asked = SwitchDirection::Neither;
      if (W.authorization()) switch (*W.authorization()) {  // none stated: nobody's demand counts
        case Authorization::Dispatcher:
          asked = slot.control;
          break;
        case Authorization::Dual:
          if (W.locked()) asked = slot.control;
          else if (W.terms().WL) asked = slot.crew_lever;
          break;
        case Authorization::Locked:
          if (W.terms().WL) asked = slot.crew_lever;
          else if (W.locked()) asked = SwitchDirection::Normal;  // CATALOG: no row; a LOCKED switch is at normal whenever it is locked
          break;
        case Authorization::Crew:
          asked = slot.crew_lever;
          break;
      }
      if (asked == SwitchDirection::Normal) each([](Switch& member) { member.normal(); });
      if (asked == SwitchDirection::Reverse) each([](Switch& member) { member.reverse(); });

      // The dispatcher's release is asked for, and the switch is at NORMAL. Not at NORMAL: nothing.
      if (slot.lock_control == LockControl::Unlocked && at_normal) each([](Switch& member) { member.unlock(); });
      // The crew's lock lever stands at unlock, and the crew's switch lever stands at normal.
      if (slot.crew_unlock && crewLeverAtNormal(slot)) each([](Switch& member) { member.open(); });
      // The crew's lock lever stands at locked, and the switch is proven at NORMAL.
      if (!slot.crew_unlock && at_normal) each([](Switch& member) { member.close(); });
      // The dispatcher's lock is asked for: whatever the switch does.
      if (slot.lock_control == LockControl::Locked) each([](Switch& member) { member.lock(); });

      slot.control = SwitchDirection::Neither;  // nothing that was not acted on is kept
      slot.lock_control = LockControl::None;
    }
    for (uint8_t i = 0; i < signal_count_; ++i) {
      SignalSlot& slot = signals_[i];
      Signal& S = *slot.s;
      if (slot.has_control) {
        if (slot.control == SignalDemand::Left) S.left();
        if (slot.control == SignalDemand::Right) S.right();
        if (slot.control == SignalDemand::Stop) S.stop();  // a control toward stop is always acted on
      }
      if (slot.fleet_control == FleetControl::Fleet) S.fleet();
      if (slot.fleet_control == FleetControl::Stick) S.stick();
      slot.has_control = false;
      slot.fleet_control = FleetControl::None;
    }
  }

  // ---- what is read off the terms ----
  // The state of a route. Nothing stores it.
  RouteState stateOf(RouteId id) const {
    if (id >= route_count_) return RouteState::Idle;
    const RouteSlot& slot = routes_[id];
    const Route& r = slot.r;
    const Signal& S = *r.signal();
    const bool request = S.asked(r.direction());
    const bool rc = S.routeTerms(slot.id).RC.asserted();
    if (!S.stick(r.direction())) return request && rc ? RouteState::Cleared : RouteState::Releasing;
    for (uint8_t s = 0; s < r.section_count; ++s) {
      if (!trackCircuitsVacant(r.sections[s])) return RouteState::Occupied;
    }
    if (request && !rc && lined(r)) return RouteState::Aligning;
    return RouteState::Idle;
  }
  // What the route allows now: what its signal shows for it.
  SignalIndication allows(RouteId id) const {
    return id < route_count_ ? routes_[id].r.signal()->allows(routes_[id].id) : SignalIndication::Stop;
  }
  // WLQK: the dispatcher sees the crew's request for the release of the lock.
  bool releaseRequested(SwitchId w) const { return w < switch_count_ && wlqk(switches_[switches_[w].leader]); }
  // Where the gang of the switch is asked to be, and where it is proven. A switch that follows
  // none and leads none is a gang of one.
  SwitchDirection demanded(SwitchId w) const {
    return w < switch_count_ ? gangDemanded(switches_[w].leader) : SwitchDirection::Neither;
  }
  SwitchDirection position(SwitchId w) const {
    return w < switch_count_ ? gangPosition(switches_[w].leader) : SwitchDirection::Neither;
  }

private:
  enum class LockControl : uint8_t { None, Locked, Unlocked };
  enum class FleetControl : uint8_t { None, Fleet, Stick };

  struct SignalSlot {
    Signal* s = nullptr;
    bool has_control = false;
    SignalDemand control = SignalDemand::Stop;
    FleetControl fleet_control = FleetControl::None;
  };
  struct SwitchSlot {
    Switch* w = nullptr;
    uint8_t leader = 0;  // the leader of its gang; itself, where it follows none
    TrackCircuit* os = nullptr;
    SwitchDirection control = SwitchDirection::Neither;
    LockControl lock_control = LockControl::None;
    SwitchDirection crew_lever = SwitchDirection::Neither;
    bool crew_unlock = false;
  };
  struct RouteSlot {
    Route r;
    Signal::RouteId id = Signal::kNone;  // the route's number at its signal
    bool h_given = false;
    bool d_given = false;
  };

  uint8_t invalid() {
    valid_ = false;
    return kNone;
  }
  static SignalDemand opposite(SignalDemand d) {
    return d == SignalDemand::Left ? SignalDemand::Right : SignalDemand::Left;
  }

  // ---- gangs: each is named by the index of its leader ----
  uint8_t leaderWithId(std::string_view id) const {
    for (uint8_t i = 0; i < switch_count_; ++i) {
      if (switches_[i].leader == i && id == switches_[i].w->id()) return i;
    }
    return kNone;
  }
  uint8_t gangOf(const Switch& W) const {
    for (uint8_t i = 0; i < switch_count_; ++i) {
      if (switches_[i].w == &W) return switches_[i].leader;
    }
    return kNone;
  }
  // The end at which every member is, or NEITHER.
  template <typename End>
  SwitchDirection common(uint8_t gang, End end_of) const {
    if (gang >= switch_count_) return SwitchDirection::Neither;
    const SwitchDirection end = end_of(*switches_[gang].w);
    for (uint8_t i = 0; i < switch_count_; ++i) {
      if (switches_[i].leader == gang && end_of(*switches_[i].w) != end) return SwitchDirection::Neither;
    }
    return end;
  }
  SwitchDirection gangDemanded(uint8_t gang) const {
    return common(gang, [](const Switch& W) { return W.demanded(); });
  }
  SwitchDirection gangPosition(uint8_t gang) const {
    return common(gang, [](const Switch& W) { return W.position(); });
  }
  // WLK of any member: one turnout that is out of service puts the gang in local hands.
  bool gangInLocalHands(uint8_t gang) const {
    for (uint8_t i = 0; i < switch_count_; ++i) {
      if (switches_[i].leader == gang && switches_[i].w->terms().WLK) return true;
    }
    return false;
  }
  // No member may be asked to move.
  bool gangHeld(uint8_t gang) const {
    for (uint8_t i = 0; i < switch_count_; ++i) {
      if (switches_[i].leader == gang && switches_[i].w->terms().LR) return false;
    }
    return true;
  }

  // A route is lined when each of its switches is asked for the end the route needs.
  bool lined(const Route& r) const {
    for (uint8_t s = 0; s < r.section_count; ++s) {
      for (uint8_t n = 0; n < r.sections[s].switch_count; ++n) {
        if (gangDemanded(gangOf(*r.sections[s].switches[n].sw)) != r.sections[s].switches[n].end) return false;
      }
    }
    return true;
  }
  // A switch of the route is asked for the end the route needs and is not yet proven there.
  bool switchMoving(const Route& r) const {
    for (uint8_t s = 0; s < r.section_count; ++s) {
      for (uint8_t n = 0; n < r.sections[s].switch_count; ++n) {
        if (gangPosition(gangOf(*r.sections[s].switches[n].sw)) != r.sections[s].switches[n].end) return true;
      }
    }
    return false;
  }
  static bool trackCircuitsVacant(const RouteSection& section) {
    for (uint8_t n = 0; n < section.track_circuit_count; ++n) {
      if (!section.track_circuits[n]->terms().TR) return false;
    }
    return true;
  }
  static bool firstTrackCircuitVacant(const Route& r) {
    for (uint8_t s = 0; s < r.section_count; ++s) {
      if (r.sections[s].track_circuit_count > 0) return r.sections[s].track_circuits[0]->terms().TR.asserted();
    }
    return true;
  }
  static bool approachKnownVacant(const Route& r) { return r.approach && r.approach->terms().TR; }
  // The section of r that holds W, or -1.
  static int sectionOf(const Route& r, const Switch& W) {
    for (uint8_t s = 0; s < r.section_count; ++s) {
      for (uint8_t n = 0; n < r.sections[s].switch_count; ++n) {
        if (r.sections[s].switches[n].sw == &W) return s;
      }
    }
    return -1;
  }
  // r needs the signal S, which is not the signal of its mast, at the position d.
  static bool needs(const Route& r, const Signal& S, SignalDemand d) {
    for (uint8_t s = 1; s < r.section_count; ++s) {
      if (r.sections[s].signal == &S && r.sections[s].position == d) return true;
    }
    return false;
  }
  bool inAnyRoute(const Switch& W) const {
    const uint8_t gang = gangOf(W);
    for (uint8_t k = 0; k < route_count_; ++k) {
      for (uint8_t i = 0; i < switch_count_; ++i) {
        if (switches_[i].leader == gang && sectionOf(routes_[k].r, *switches_[i].w) >= 0) return true;
      }
    }
    return false;
  }

  // H from what is in front of r: each track circuit of the block in front that this
  // interlocking reads, and the H given by the place at its far end.
  bool hFromInFront(const RouteSlot& slot) const {
    const RouteTail& tail = slot.r.tail;
    for (uint8_t n = 0; n < tail.track_circuit_count; ++n) {
      if (!tail.track_circuits[n]->terms().TR) return false;
    }
    return tail.kind == TailKind::Undetected || slot.h_given;
  }
  bool dFromInFront(const Route& r) const {
    if (r.tail.kind == TailKind::Undetected) return false;
    for (uint8_t k = 0; k < route_count_; ++k) {
      if (&routes_[k].r == &r) return routes_[k].d_given;
    }
    return false;
  }

  // Where the crew's lever is the switch stand itself, the lever at normal is the points at normal.
  static bool crewLeverAtNormal(const SwitchSlot& slot) {
    if (slot.w->operation() == Operation::Manual) return slot.w->position() == SwitchDirection::Normal;
    return slot.crew_lever == SwitchDirection::Normal;
  }
  // WLQK := the crew's lock lever stands at unlock AND (the crew's switch lever stands at normal OR WL).
  static bool wlqk(const SwitchSlot& slot) {
    return slot.crew_unlock && (crewLeverAtNormal(slot) || slot.w->terms().WL);
  }

  InterlockingProvisioning provisioning_;
  SignalSlot signals_[kMaxSignals];
  SwitchSlot switches_[kMaxSwitches];
  RouteSlot routes_[kMaxRoutes];
  uint8_t signal_count_ = 0;
  uint8_t switch_count_ = 0;
  uint8_t route_count_ = 0;
  bool valid_ = true;
};

}  // namespace codeline::model
