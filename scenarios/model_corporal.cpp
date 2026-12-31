// CP Corporal whole, on the objects of the Functional Data Model: every route
// of codeline/testing/CorporalModel.h, the moves of docs/Walkthrough.md, and
// three traces of the two stages and the tick's order, each followed tick by
// tick: a signal clearing, a train taking it, and the release with the time
// running.
//
// The dispatcher's controls are written to the interlocking as one packet,
// and what Christopher and Sargent give (H and D) is written by the scenario:
// the code line, the office and the neighbours are not built.
//
// The last scenarios are marked CATALOG. They state what the catalog's text
// does at the whole of Corporal where that is not what its features say for
// the one route of mast 830WAB; each is in the table of proposals under "The
// vital logic, as equations" (docs/DataModelObjects.md, section 9; issue 60).
#include "codeline/testing/CorporalModel.h"
#include "scenario.h"

using namespace codeline;
using codeline::model::RouteState;
using codeline::model::SignalDemand;
using codeline::model::SwitchDirection;
using codeline::testing::CorporalModel;

static constexpr uint32_t kTickMs = CorporalModel::kTickMs;
static constexpr uint32_t kDelayMs = CorporalModel::kDelayMs;
static constexpr uint32_t kTimeMs = CorporalModel::kTimeMs;
static constexpr uint32_t kTravelMs = CorporalModel::kTravelMs;
static constexpr uint32_t kSettleMs = 4 * kDelayMs;

namespace {

// Corporal after its start, with switch 829 where the dispatcher last put it.
struct Corporal : CorporalModel {
  explicit Corporal(SwitchDirection found = SwitchDirection::Normal, Routes routes = Routes::All) : CorporalModel(routes) {
    start();
    cp.control(id829, found);
    pass(kTravelMs + kSettleMs);
  }
  // The Walkthrough's packet: 829 NORMAL, 828 LEFT, 830 LEFT.
  void packetWest() {
    cp.control(id829, SwitchDirection::Normal);
    cp.control(id828, SignalDemand::Left);
    cp.control(id830, SignalDemand::Left);
  }
  void occupy(testing::StandInSensor& s) {
    s.shunt(true);
    pass(kSettleMs);
  }
  void vacate(testing::StandInSensor& s) {
    s.shunt(false);
    pass(kSettleMs);
  }
  bool allAtStop() const {
    return m830WAB.state().indication == SignalIndication::Stop && m830EAB.state().indication == SignalIndication::Stop &&
           m828WA.state().indication == SignalIndication::Stop && m828EA.state().indication == SignalIndication::Stop;
  }
};

}  // namespace

// ---- The start ----

SCENARIO("Corporal at start: every mast is at stop, the time runs once, and then the switches are free") {
  CorporalModel b;
  CHECK(b.cp.valid() && b.sig830.valid() && b.sig828.valid());
  b.pass(kSettleMs);
  CHECK(b.sig830.timing() && b.sig828.timing());
  CHECK(!b.sw829.enabled() && !b.sw827.enabled());
  CHECK(b.m830WAB.lastCommand() == SignalIndication::Stop);
  b.pass(kTimeMs);
  CHECK(!b.sig830.timing() && !b.sig828.timing());
  CHECK(b.sw829.enabled() && b.sw827.enabled());
  // 827 is LOCKED and its lock is in place: it is asked for NORMAL and proves there.
  CHECK(b.sw827.position() == SwitchDirection::Normal);
  CHECK(b.sw827.locked());
  // Nobody has asked for 829 since the start: it has no demand and is proven at neither end.
  CHECK(b.sw829.demanded() == SwitchDirection::Neither);
  CHECK(b.sw829.position() == SwitchDirection::Neither);
}

// ---- docs/Walkthrough.md ----

SCENARIO("the Walkthrough: 829 is found reverse, one packet lines the route west, and mast 830WAB shows approach") {
  Corporal b(SwitchDirection::Reverse);
  CHECK(b.sw829.position() == SwitchDirection::Reverse);  // 829RWK
  CHECK(b.allAtStop());

  b.packetWest();
  b.pass(kDelayMs);
  CHECK(b.sw829.demanded() == SwitchDirection::Normal);
  CHECK(b.t829.state() == TurnoutState::InTransit);       // 829 moves
  CHECK(b.sw829.position() == SwitchDirection::Neither);  // (829NWK) (829RWK)
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Aligning);
  CHECK(b.sig830.demanded() == SignalDemand::Left);       // the request waits for the points
  CHECK(b.allAtStop());

  b.pass(kTravelMs + kSettleMs);
  CHECK(b.sw829.position() == SwitchDirection::Normal);   // 829NWK
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Cleared);
  // Christopher's signal is at stop: H without D, so the route solves to approach.
  CHECK(b.cp.allows(b.r830W) == SignalIndication::Approach);
  CHECK(b.m830WAB.lastCommand() == SignalIndication::Approach);
  CHECK(b.m830WAB.state().indication == SignalIndication::Approach);  // the mast confirms
  CHECK(b.m830EAB.state().indication == SignalIndication::Stop);
  CHECK(b.m828EA.state().indication == SignalIndication::Stop);
  CHECK(b.m828WA.state().indication == SignalIndication::Stop);  // 828 LEFT is the lever; the dwarf has no route
  CHECK(!b.sw829.enabled() && !b.sw827.enabled());
}

SCENARIO("the Walkthrough: Christopher's signal clears, and mast 830WAB goes from approach to clear") {
  Corporal b;
  b.packetWest();
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Approach);
  b.given(b.r830W, true, true);
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Cleared);
}

SCENARIO("the Walkthrough: the signal is cancelled before a train arrives, and the route is free again without the time") {
  Corporal b;
  b.packetWest();
  b.pass(kSettleMs);
  b.cp.control(b.id830, SignalDemand::Stop);
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(!b.sig830.timing());
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Idle);
  CHECK(b.sw829.enabled() && b.sw827.enabled());
  b.cp.control(b.id829, SwitchDirection::Reverse);  // and 829 answers the dispatcher again
  b.tick();
  CHECK(b.sw829.demanded() == SwitchDirection::Reverse);
}

// ---- Three traces, tick by tick ----

// Tick 0 carries the packet. Tick 1 judges it whole and consents. Tick 2 drops the stick: the
// first stage. Tick 3 holds the switches, and only then H is asked for: the second stage. H then
// waits for the one place that Christopher's H passes, there and back.
SCENARIO("trace: a signal clears in two stages, the stick first, and H with the switches held and after the wait") {
  Corporal b;
  CHECK(b.sig830.terms().LAS && b.sig830.terms().RAS);
  CHECK(b.sw829.enabled() && b.sw827.enabled());
  const uint32_t commands = b.m830WAB.commands();

  b.packetWest();
  b.tick();  // the controls become requests
  CHECK(b.sig830.terms().LHS && b.sig828.terms().LHS);
  CHECK(b.sig830.terms().LAS);
  CHECK(!b.sig830.routeTerms(0).H);

  b.tick();  // steps 1 to 3 see the requests; the signal drops its stick
  CHECK(b.sig830.routeTerms(0).RC);
  CHECK(!b.sig830.terms().LAS);
  CHECK(b.sig830.terms().RAS);
  CHECK(!b.sig830.routeTerms(0).H);  // not yet: the switches are not held
  CHECK(b.sw829.enabled() && b.sw827.enabled());
  CHECK(b.m830WAB.commands() == commands);

  b.tick();  // step 2 holds the switches, step 3 consents on NOT LR, and the wait begins
  CHECK(!b.sw829.enabled() && !b.sw827.enabled());
  CHECK(b.sig830.routeTerms(0).RC && !b.sig830.routeTerms(0).H);
  b.pass(2 * kDelayMs - kTickMs);
  CHECK(!b.sig830.routeTerms(0).H);
  CHECK(b.m830WAB.commands() == commands);
  b.tick();  // the wait has passed: the signal gives H
  CHECK(b.sig830.routeTerms(0).H);
  CHECK(!b.sig830.terms().LGP);
  CHECK(b.m830WAB.commands() == commands + 1);
  CHECK(b.m830WAB.lastCommand() == SignalIndication::Approach);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);  // commanded, not yet shown

  b.pass(CorporalModel::kLatencyMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Approach);
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Cleared);
  // The stick of 828 stays up: 828 LEFT has no mast to clear. 830's stick holds 827.
  CHECK(b.sig828.terms().LAS && b.sig828.terms().RAS);
}

SCENARIO("trace: a train takes the signal, the stick returns without the time, and its track holds the switches") {
  Corporal b;
  b.packetWest();
  b.pass(kSettleMs);
  b.occupy(b.s832T);  // the train is on the approach
  CHECK(!b.sig830.terms().LAR);
  CHECK(b.m830WAB.state().indication == SignalIndication::Approach);

  b.s829T1.shunt(true);  // its first wheels pass the mast
  b.tick();              // the track circuit drops TR
  CHECK(b.tc829T1.occupied());
  CHECK(b.sig830.routeTerms(0).H);
  b.tick();              // step 1 gives TP, step 3 denies, step 4 of the signal ends the request
  CHECK(!b.sig830.terms().TP);
  CHECK(!b.sig830.routeTerms(0).H);
  CHECK(b.sig830.demanded() == SignalDemand::Stop);
  CHECK(b.m830WAB.lastCommand() == SignalIndication::Stop);
  CHECK(!b.sig830.terms().LAS);  // the stick is still down: the mast is not proven at stop
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Releasing);

  b.pass(CorporalModel::kLatencyMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(!b.sig830.terms().LAS);  // reported, and the report delay has not passed
  b.pass(kDelayMs);
  CHECK(b.sig830.terms().LGP);
  CHECK(b.sig830.terms().LAS);   // the train took the signal: no time
  CHECK(!b.sig830.timing());
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Occupied);
  CHECK(!b.sw829.enabled() && !b.sw827.enabled());  // detector and route locking

  b.vacate(b.s832T);
  b.occupy(b.s827T1);
  b.vacate(b.s829T1);
  CHECK(!b.sw827.enabled());
  b.vacate(b.s827T1);
  CHECK(b.sw829.enabled() && b.sw827.enabled());
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Idle);
  CHECK(b.allAtStop());
}

SCENARIO("trace: taken away in front of a train, the route holds while the time runs and is free when it has run") {
  Corporal b;
  b.packetWest();
  b.pass(kSettleMs);
  b.occupy(b.s832T);

  b.cp.control(b.id830, SignalDemand::Stop);
  b.tick();
  CHECK(b.sig830.demanded() == SignalDemand::Stop);
  CHECK(!b.sig830.routeTerms(0).H);
  CHECK(b.m830WAB.lastCommand() == SignalIndication::Stop);
  CHECK(!b.sig830.timing());  // the time does not start until the mast is proven at stop

  b.pass(CorporalModel::kLatencyMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(!b.sig830.timing());
  b.pass(kDelayMs);
  CHECK(b.sig830.terms().LGP);
  CHECK(b.sig830.timing());   // proven at stop with the approach occupied: the time runs
  const uint32_t started = b.now;

  while (b.sig830.timing() && b.now - started < 2 * kTimeMs) {
    CHECK(!b.sig830.terms().LAS);
    CHECK(!b.sw829.enabled() && !b.sw827.enabled());
    CHECK(b.cp.stateOf(b.r830W) == RouteState::Releasing);
    b.tick();
  }
  CHECK(b.now - started >= kTimeMs - kDelayMs);  // it began within the delay before `started`
  CHECK(b.now - started <= kTimeMs);
  b.pass(3 * kTickMs);
  CHECK(b.sig830.terms().LAS);
  CHECK(b.sw829.enabled() && b.sw827.enabled());
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Idle);

  b.cp.control(b.id829, SwitchDirection::Reverse);  // a control during the time was not kept; one now counts
  b.tick();
  CHECK(b.sw829.demanded() == SwitchDirection::Reverse);
}

// ---- The other routes ----

SCENARIO("westward to main track 2: 829 reverse and 830 LEFT clear mast 830WAB, and 828 has no part in it") {
  Corporal b;
  b.cp.control(b.id829, SwitchDirection::Reverse);
  b.cp.control(b.id830, SignalDemand::Left);
  b.pass(kTravelMs + 2 * kSettleMs);
  CHECK(b.sig828.demanded() == SignalDemand::Stop);
  CHECK(b.cp.stateOf(b.r830W2) == RouteState::Cleared);
  CHECK(b.cp.stateOf(b.r830W) != RouteState::Cleared);
  CHECK(b.m830WAB.state().indication == SignalIndication::Approach);
  b.given(b.r830W, true, true);  // main track 1 says nothing about main track 2
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Approach);
  b.given(b.r830W2, true, true);
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
  CHECK(b.m830EAB.state().indication == SignalIndication::Stop);
  CHECK(!b.sw829.enabled());
}

SCENARIO("while switch 827 is released to a crew, no mast clears over it, at either end") {
  Corporal b;
  b.cp.controlLock(b.id827, false);
  b.tick();
  b.cp.crewLever(b.id827, SwitchDirection::Normal);
  b.cp.crewLockLever(b.id827, true);
  b.pass(kSettleMs);
  b.packetWest();  // 827 is still at normal
  b.pass(2 * kSettleMs);
  CHECK(b.allAtStop());
  b.cp.crewLever(b.id827, SwitchDirection::Reverse);
  b.pass(kTravelMs + kSettleMs);
  CHECK(b.cp.position(b.id827) == SwitchDirection::Reverse);
  b.cp.control(b.id828, SignalDemand::Right);  // the route to the beet loader is lined
  b.pass(kTravelMs + 2 * kSettleMs);
  CHECK(b.allAtStop());
}

SCENARIO("eastward from main track 1: 828 RIGHT and 830 RIGHT with 829 normal clear mast 828EA") {
  Corporal b;
  b.cp.control(b.id828, SignalDemand::Right);
  b.cp.control(b.id830, SignalDemand::Right);
  b.pass(6 * kDelayMs);  // the H of Sargent passes three places, there and back
  CHECK(b.m828EA.state().indication == SignalIndication::Stop);
  b.pass(kSettleMs);
  CHECK(b.cp.stateOf(b.r828E) == RouteState::Cleared);
  CHECK(b.m828EA.state().indication == SignalIndication::Clear);
  CHECK(b.m830EAB.state().indication == SignalIndication::Stop);  // its route needs 829 reverse
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(!b.sw829.enabled() && !b.sw827.enabled());
}

SCENARIO("eastward from main track 2: 829 reverse and 830 RIGHT clear mast 830EAB, and a train on the single track holds it") {
  Corporal b;
  b.cp.control(b.id829, SwitchDirection::Reverse);
  b.cp.control(b.id830, SignalDemand::Right);
  b.pass(kTravelMs + 3 * kSettleMs);
  CHECK(b.cp.stateOf(b.r830E) == RouteState::Cleared);
  CHECK(b.m830EAB.state().indication == SignalIndication::Clear);
  CHECK(b.m828EA.state().indication == SignalIndication::Stop);
  // CATALOG: step 2 holds a switch by the sticks of "each signal S with a route over W". Signal 830
  // has a route over 827 (that of 830WAB), so 830 cleared to the right, over 829 alone, holds 827.
  CHECK(!b.sw827.enabled());

  b.occupy(b.s832T);  // a train on the single track east: no H from in front
  CHECK(b.m830EAB.state().indication == SignalIndication::Stop);
}

SCENARIO("an eastward signal always runs its time: Corporal does not read its approach") {
  Corporal b;
  b.cp.control(b.id828, SignalDemand::Right);
  b.cp.control(b.id830, SignalDemand::Right);
  b.pass(3 * kSettleMs);
  CHECK(b.m828EA.state().indication == SignalIndication::Clear);
  b.cp.control(b.id828, SignalDemand::Stop);
  b.pass(kSettleMs);
  CHECK(b.m828EA.state().indication == SignalIndication::Stop);
  CHECK(b.sig828.timing());
  CHECK(!b.sw827.enabled());
  b.pass(kTimeMs);
  CHECK(!b.sig828.timing());
  CHECK(b.sw827.enabled());
}

SCENARIO("opposing routes: with the route west cleared, the eastward masts stay at stop") {
  Corporal b;
  b.given(b.r830W, true, true);
  b.packetWest();
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
  b.cp.control(b.id830, SignalDemand::Right);  // the lever of 830 is swung over
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(b.m830EAB.state().indication == SignalIndication::Stop);
  CHECK(b.m828EA.state().indication == SignalIndication::Stop);
  // No route to the right can clear with 828 at LEFT. 830 RIGHT stands as a lever does, as the
  // other signal of the lined route of 828EA, the way 828 LEFT stands for the route of 830WAB.
  // The approach was vacant, so the route west is released without the time.
  CHECK(b.sig830.demanded() == SignalDemand::Right);
  CHECK(b.sig830.terms().LAS && b.sig830.terms().RAS);
  CHECK(b.sw829.enabled());
}

SCENARIO("a route over switch 827 needs the derail 827D proven on the rail, which follows 827 because it says so") {
  Corporal b;
  b.packetWest();
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Approach);
  CHECK(!b.sw827D.enabled());  // the route holds the derail with its leader
  b.t827D.handThrow(TurnoutState::InTransit);  // the derail leaves the rail; 827 has not moved
  b.pass(kSettleMs);
  CHECK(b.sw827.position() == SwitchDirection::Normal);
  CHECK(b.cp.position(b.id827) == SwitchDirection::Neither);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
}

SCENARIO("a turnout of the gang of 827 that is out of service holds every route over 827 at stop") {
  Corporal b;
  b.packetWest();
  b.pass(kSettleMs);
  b.t827D.setHealth(testing::StandInHealth::Offline);
  b.pass(kSettleMs);
  CHECK(b.sw827D.terms().WLK && !b.sw827.terms().WLK);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
}

// ---- What the catalog's text does at the whole of Corporal ----

// CATALOG: step 2 holds a switch by "each track circuit in rear of W, on a route that is lined
// over W". "Lined" has no direction: the opposing route of mast 828EA is lined whenever 829 and
// 827 are at normal, and on it 827T1 is in rear of 829. So 829 is not released behind a westward
// train until 827T1 is vacant too. With the route of 830WAB alone it is (model_route.cpp).
SCENARIO("CATALOG: at the whole of Corporal 829 is not released behind a westward train while 827T1 is occupied") {
  Corporal b;
  b.packetWest();
  b.pass(kSettleMs);
  b.occupy(b.s829T1);
  b.occupy(b.s827T1);
  b.vacate(b.s829T1);
  CHECK(!b.sw829.enabled());  // the feature "The locks release behind the train" has it enabled here
  b.vacate(b.s827T1);
  CHECK(b.sw829.enabled());
}

// CATALOG: step 1 takes TP of a signal from the first track circuit of a route lined from it,
// whatever the direction. The route of 828EA is lined, so a westward train on 827T1 reads as a
// train that took signal 828, and 828 drops its LEFT. "Signal 828 can be left at LEFT" does not
// hold, and a fleeted 830 then waits for 828 to be asked again.
SCENARIO("CATALOG: a westward train on 827T1 ends the request of signal 828, and a fleeted 830 does not clear behind it") {
  Corporal b;
  b.given(b.r830W, true, true);
  b.cp.controlFleet(b.id830, true);
  b.packetWest();
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
  b.occupy(b.s829T1);
  CHECK(b.sig828.demanded() == SignalDemand::Left);
  b.occupy(b.s827T1);
  CHECK(b.sig828.demanded() == SignalDemand::Stop);
  b.vacate(b.s829T1);
  b.vacate(b.s827T1);
  b.pass(kTimeMs);
  CHECK(b.sig830.demanded() == SignalDemand::Left);  // fleeted: the demand stays
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Aligning);
  b.cp.control(b.id828, SignalDemand::Left);  // the dispatcher asks 828 again
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
}

// The demands are applied after steps 1 to 4, so a packet's signal request could meet the consent
// that stood for the switches as they were. It does not: the signal reads its consent a tick
// after its request, and by then the route is no longer lined. The plant has the route 830W alone,
// so that no route of mast 830WAB runs over 829 reverse.
SCENARIO("a packet that moves 829 away and asks for the route over it clears nothing, runs no time, and is not kept") {
  Corporal b(SwitchDirection::Normal, CorporalModel::Routes::WestOnly);
  b.occupy(b.s832T);
  b.cp.control(b.id829, SwitchDirection::Reverse);
  b.cp.control(b.id828, SignalDemand::Left);
  b.cp.control(b.id830, SignalDemand::Left);
  for (uint32_t t = 0; t < kTravelMs + kSettleMs; t += kTickMs) {
    b.tick();
    CHECK(b.sig830.terms().LAS);
    CHECK(!b.sig830.timing());
    CHECK(b.allAtStop());
  }
  CHECK(b.sw829.position() == SwitchDirection::Reverse);
  CHECK(b.sig830.demanded() == SignalDemand::Stop);
  CHECK(b.sig828.demanded() == SignalDemand::Stop);
}

SCENARIO("a packet that moves 829 to reverse and asks for 830 LEFT is for main track 2, and clears nothing until 829 is proven there") {
  Corporal b;
  b.occupy(b.s832T);
  b.cp.control(b.id829, SwitchDirection::Reverse);
  b.cp.control(b.id830, SignalDemand::Left);
  b.tick();
  while (b.sw829.position() != SwitchDirection::Reverse && b.now < 60000) {
    CHECK(b.sig830.terms().LAS);
    CHECK(!b.sig830.timing());
    CHECK(b.allAtStop());
    b.tick();
  }
  b.pass(2 * kSettleMs);
  CHECK(b.cp.stateOf(b.r830W2) == RouteState::Cleared);
  CHECK(b.m830WAB.state().indication == SignalIndication::Approach);
}

int main() { return codeline::scenario::run(); }
