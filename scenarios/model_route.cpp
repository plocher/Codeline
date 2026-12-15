// Object:ROUTE as the catalog states it (docs/DataModelObjects.md, section
// 12): the equation of a route, its locks, a fleeted signal, and a route at
// start. One scenario here for each Gherkin scenario there, under the
// feature's name; a comment marks where a step had to be made exact.
//
// The features name the route of mast 830WAB at CP Corporal, so they run on
// the hand-built Corporal (codeline/testing/CorporalModel.h) with that one
// route, as their Background gives it. The dispatcher's controls and the H
// and D of Christopher are written by the scenario; nothing else is.
//
// "The route allows X" is read from the signal of its mast, and "mast M is
// commanded X" from the mast appliance.
#include "codeline/testing/CorporalModel.h"
#include "scenario.h"

using namespace codeline;
using codeline::model::RouteState;
using codeline::model::SignalDemand;
using codeline::model::SwitchDirection;
using codeline::testing::CorporalModel;
using codeline::testing::StandInHealth;

static constexpr uint32_t kDelayMs = CorporalModel::kDelayMs;
static constexpr uint32_t kTimeMs = CorporalModel::kTimeMs;
static constexpr uint32_t kSettleMs = 4 * kDelayMs;  // a report and a demand, each with the delay passed

// The Background of "The equation of a route of two sections", before the signals are asked:
// the plant has started, and the time of the start has run.
struct West : CorporalModel {
  explicit West(Routes routes = Routes::WestOnly) : CorporalModel(routes) { start(); }

  // "signal 830 is at LEFT and signal 828 is at LEFT", with switch 829 asked for NORMAL: one packet.
  void ask() {
    cp.control(id829, SwitchDirection::Normal);
    cp.control(id828, SignalDemand::Left);
    cp.control(id830, SignalDemand::Left);
    pass(kSettleMs);
  }
  SignalIndication allowed() const { return cp.allows(r830W); }
  RouteState state() const { return cp.stateOf(r830W); }
  void occupy(testing::StandInSensor& s) {
    s.shunt(true);
    pass(kSettleMs);
  }
  void vacate(testing::StandInSensor& s) {
    s.shunt(false);
    pass(kSettleMs);
  }
};

// The Background of "The locks of a route": what is in front gives H D, and mast 830WAB shows CLEAR.
struct Cleared : West {
  Cleared() {
    given(r830W, true, true);
    ask();
  }
};

// ---- Feature: The equation of a route of two sections ----

SCENARIO("the equation of a route of two sections: with H and without D from what is in front, it allows approach") {
  West b;
  b.given(b.r830W, true, false);
  b.ask();
  CHECK(b.allowed() == SignalIndication::Approach);
  CHECK(b.m830WAB.state().indication == SignalIndication::Approach);
  CHECK(b.state() == RouteState::Cleared);
}

SCENARIO("the equation of a route of two sections: with H and D, it allows clear") {
  West b;
  b.given(b.r830W, true, true);
  b.ask();
  CHECK(b.allowed() == SignalIndication::Clear);
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
}

SCENARIO("the equation of a route of two sections: without H, it allows stop") {
  {
    West b;
    b.given(b.r830W, false, false);
    b.ask();
    CHECK(b.allowed() == SignalIndication::Stop);
    CHECK(b.sig830.demanded() == SignalDemand::Stop);  // and the request is not kept
  }
  {
    Cleared b;  // H is taken away from a mast that shows clear
    b.given(b.r830W, false, false);
    b.tick();
    b.tick();
    CHECK(b.allowed() == SignalIndication::Stop);
    CHECK(b.m830WAB.lastCommand() == SignalIndication::Stop);
  }
}

SCENARIO("the equation of a route of two sections: its own signal at stop holds it at stop") {
  Cleared b;
  b.cp.control(b.id830, SignalDemand::Stop);
  b.tick();
  CHECK(b.allowed() == SignalIndication::Stop);
  CHECK(b.m830WAB.lastCommand() == SignalIndication::Stop);
}

SCENARIO("the equation of a route of two sections: the signal of its second section at stop holds it at stop") {
  Cleared b;
  b.cp.control(b.id828, SignalDemand::Stop);
  b.tick();
  b.tick();
  CHECK(b.allowed() == SignalIndication::Stop);
  CHECK(b.m830WAB.lastCommand() == SignalIndication::Stop);
  {
    West c;  // and it does not clear with 828 at stop
    c.given(c.r830W, true, true);
    c.cp.control(c.id829, SwitchDirection::Normal);
    c.cp.control(c.id830, SignalDemand::Left);
    c.pass(kSettleMs);
    CHECK(c.allowed() == SignalIndication::Stop);
  }
}

SCENARIO("the equation of a route of two sections: while a switch asked for with it is moving, the route is aligning") {
  West b;
  b.given(b.r830W, true, true);
  b.cp.control(b.id829, SwitchDirection::Reverse);  // switch 829 lies at reverse
  b.pass(CorporalModel::kTravelMs + kSettleMs);
  CHECK(b.sw829.position() == SwitchDirection::Reverse);

  b.cp.control(b.id829, SwitchDirection::Normal);  // asked for NORMAL in the same packet
  b.cp.control(b.id828, SignalDemand::Left);
  b.cp.control(b.id830, SignalDemand::Left);
  b.pass(kDelayMs);
  CHECK(b.t829.state() == TurnoutState::InTransit);
  CHECK(b.state() == RouteState::Aligning);
  CHECK(b.allowed() == SignalIndication::Stop);
  CHECK(b.sig830.demanded() == SignalDemand::Left);  // the request waits for the switch
  b.pass(CorporalModel::kTravelMs + kSettleMs);
  CHECK(b.sw829.position() == SwitchDirection::Normal);
  CHECK(b.state() == RouteState::Cleared);
  CHECK(b.allowed() == SignalIndication::Clear);
}

SCENARIO("the equation of a route of two sections: a switch that is not proven holds it at stop") {
  Cleared b;
  b.t829.handThrow(TurnoutState::InTransit);  // switch 829 reports neither end
  b.tick();
  b.tick();
  CHECK(b.allowed() == SignalIndication::Stop);
  CHECK(b.m830WAB.lastCommand() == SignalIndication::Stop);
}

// Signal 828 has its time running from the start: it is taken to have just dropped, and its
// approach is not known vacant.
SCENARIO("the equation of a route of two sections: the time of the signal of its second section holds it at stop") {
  CorporalModel b(CorporalModel::Routes::WestOnly);
  b.given(b.r830W, true, true);
  b.pass(kSettleMs);
  b.sig830.approachVacantLeft();  // not the interlocking's doing: only so that 830 itself is released
  b.pass(kSettleMs);
  CHECK(b.sig828.timing());
  b.cp.control(b.id829, SwitchDirection::Normal);
  b.cp.control(b.id828, SignalDemand::Left);
  b.cp.control(b.id830, SignalDemand::Left);
  b.pass(kSettleMs);
  CHECK(b.sig828.timing());
  CHECK(b.cp.allows(b.r830W) == SignalIndication::Stop);
  CHECK(b.m830WAB.commands() == 1);  // never commanded anything but the STOP of the start
}

SCENARIO("the equation of a route of two sections: an opposing mast that is not proven at stop holds it at stop") {
  Cleared b;
  b.m828EA.setHealth(StandInHealth::Unavailable);  // mast 828EA does not report STOP
  b.tick();
  b.tick();
  b.tick();
  CHECK(b.allowed() == SignalIndication::Stop);
  CHECK(b.m830WAB.lastCommand() == SignalIndication::Stop);
}

// CATALOG: the catalog unlocks lock 827 with the route cleared. A cleared route holds 827
// disabled, and a disabled switch is not released, so that step does nothing (shown last). The
// lock is opened here before the signals are asked.
SCENARIO("the equation of a route of two sections: an open lock holds it at stop") {
  {
    West b;
    b.given(b.r830W, true, true);
    b.cp.control(b.id829, SwitchDirection::Normal);
    b.cp.controlLock(b.id827, false);  // the dispatcher releases lock 827
    b.pass(kSettleMs);
    CHECK(!b.sw827.locked());
    b.cp.control(b.id828, SignalDemand::Left);
    b.cp.control(b.id830, SignalDemand::Left);
    b.pass(kSettleMs);
    CHECK(b.allowed() == SignalIndication::Stop);
  }
  {
    Cleared b;
    b.cp.controlLock(b.id827, false);
    b.pass(kSettleMs);
    CHECK(b.sw827.locked());  // not released under a cleared route
    CHECK(b.allowed() == SignalIndication::Clear);
  }
}

SCENARIO("the equation of a route of two sections: a train in its second section holds it at stop") {
  {
    West b;
    b.given(b.r830W, true, true);
    b.occupy(b.s827T1);
    b.ask();
    CHECK(b.allowed() == SignalIndication::Stop);
  }
  {
    Cleared b;
    b.s827T1.shunt(true);
    b.pass(3 * CorporalModel::kTickMs);
    CHECK(b.allowed() == SignalIndication::Stop);
    CHECK(b.m830WAB.lastCommand() == SignalIndication::Stop);
  }
}

// ---- Feature: The locks of a route ----

SCENARIO("the locks of a route: a cleared route holds its switches") {
  Cleared b;
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
  CHECK(b.state() == RouteState::Cleared);
  CHECK(!b.sw829.enabled());
  CHECK(!b.sw827.enabled());
  b.cp.control(b.id829, SwitchDirection::Reverse);  // and a control for the points changes nothing
  b.pass(kSettleMs);
  CHECK(b.sw829.demanded() == SwitchDirection::Normal);
}

SCENARIO("the locks of a route: a train that enters puts the mast at stop, and the route holds") {
  Cleared b;
  b.s832T.shunt(true);  // the train comes from the approach
  b.pass(kSettleMs);
  b.occupy(b.s829T1);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(b.state() == RouteState::Occupied);
  CHECK(!b.sw829.enabled());
  CHECK(!b.sw827.enabled());
  CHECK(b.sig830.demanded() == SignalDemand::Stop);  // the train took the signal
  CHECK(!b.sig830.timing());
}

SCENARIO("the locks of a route: the locks release behind the train, section by section") {
  Cleared b;
  b.occupy(b.s829T1);
  b.occupy(b.s827T1);
  CHECK(!b.sw829.enabled());
  CHECK(!b.sw827.enabled());
  b.vacate(b.s829T1);
  CHECK(b.sw829.enabled());
  CHECK(!b.sw827.enabled());
  b.vacate(b.s827T1);
  CHECK(b.sw827.enabled());
  CHECK(b.state() == RouteState::Idle);
}

SCENARIO("the locks of a route: taken away with the approach vacant, it releases when the mast is proven at stop") {
  Cleared b;
  CHECK(b.sig830.terms().LAR);  // the approach of the route is vacant
  b.cp.control(b.id830, SignalDemand::Stop);
  b.tick();
  b.tick();
  CHECK(b.state() == RouteState::Releasing);
  CHECK(!b.sw829.enabled());
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(b.state() == RouteState::Idle);
  CHECK(b.sw829.enabled());
  CHECK(!b.sig830.timing());
}

SCENARIO("the locks of a route: taken away with the approach occupied, it holds until the time has run") {
  Cleared b;
  b.occupy(b.s832T);  // the approach of the route is occupied
  b.cp.control(b.id830, SignalDemand::Stop);
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(b.state() == RouteState::Releasing);
  CHECK(b.sig830.timing());
  CHECK(!b.sw829.enabled());
  CHECK(!b.sw827.enabled());
  b.pass(kTimeMs - 2 * kSettleMs);
  CHECK(b.state() == RouteState::Releasing);  // not yet
  b.pass(3 * kSettleMs);
  CHECK(b.state() == RouteState::Idle);
  CHECK(b.sw829.enabled());
  CHECK(b.sw827.enabled());
}

SCENARIO("the locks of a route: the signal of its second section put to stop drops the mast, and the time runs on 830") {
  Cleared b;
  b.occupy(b.s832T);
  b.cp.control(b.id828, SignalDemand::Stop);
  b.tick();
  b.tick();
  CHECK(b.m830WAB.lastCommand() == SignalIndication::Stop);
  b.pass(kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(b.state() == RouteState::Releasing);
  CHECK(b.sig830.timing());
  CHECK(!b.sig828.timing());
  CHECK(b.sig830.demanded() == SignalDemand::Stop);  // 830 dropped its own request
  CHECK(!b.sw827.enabled());  // 827 is held through the release of 830
}

SCENARIO("the locks of a route: a mast that never reports stop holds the locks") {
  Cleared b;
  b.m830WAB.setStuck(true);
  b.cp.control(b.id830, SignalDemand::Stop);
  b.pass(kTimeMs + 4 * kSettleMs);
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
  CHECK(b.state() == RouteState::Releasing);
  CHECK(!b.sw829.enabled());
  CHECK(!b.sw827.enabled());
}

// ---- Feature: A fleeted signal ----

struct Fleeted : West {
  Fleeted() {
    given(r830W, true, true);
    cp.controlFleet(id830, true);
    ask();
  }
  // A train takes the route and is clear of it.
  void runTrain() {
    occupy(s832T);
    occupy(s829T1);
    vacate(s832T);
    occupy(s827T1);
    vacate(s829T1);
    vacate(s827T1);
  }
};

SCENARIO("a fleeted signal: the mast goes to stop under the train, and the demand stays") {
  Fleeted b;
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
  b.occupy(b.s832T);
  b.occupy(b.s829T1);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);
  CHECK(b.sig830.demanded() == SignalDemand::Left);
}

SCENARIO("a fleeted signal: it clears again when the interlocking consents again") {
  Fleeted b;
  b.runTrain();
  CHECK(b.sig830.demanded() == SignalDemand::Left);
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
  CHECK(b.state() == RouteState::Cleared);
  b.runTrain();  // and behind the next train
  CHECK(b.m830WAB.state().indication == SignalIndication::Clear);
}

SCENARIO("a fleeted signal: a coded stop ends the demand and knocks fleeting down") {
  Fleeted b;
  b.cp.control(b.id830, SignalDemand::Stop);
  b.tick();
  CHECK(b.sig830.demanded() == SignalDemand::Stop);
  CHECK(!b.sig830.fleeting());
}

// The indication FLK is the signal's term FL; the code line that carries it is not built.
SCENARIO("a fleeted signal: the indication follows the field unit, not the toggle") {
  Fleeted b;
  CHECK(b.sig830.terms().FL);
  b.cp.control(b.id830, SignalDemand::Stop);
  b.tick();
  CHECK(!b.sig830.terms().FL);
}

SCENARIO("a fleeted signal: without fleeting, the train ends the demand") {
  Fleeted b;
  b.cp.controlFleet(b.id830, false);  // stick() of signal 830
  b.tick();
  CHECK(!b.sig830.fleeting());
  b.occupy(b.s832T);
  b.occupy(b.s829T1);
  CHECK(b.sig830.demanded() == SignalDemand::Stop);
  b.vacate(b.s832T);
  b.occupy(b.s827T1);
  b.vacate(b.s829T1);
  b.vacate(b.s827T1);
  CHECK(b.m830WAB.state().indication == SignalIndication::Stop);  // and it does not clear again
}

// ---- Feature: A route at start ----

SCENARIO("a route at start: it is releasing") {
  CorporalModel b(CorporalModel::Routes::WestOnly);
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Releasing);
  b.tick();
  CHECK(b.cp.stateOf(b.r830W) == RouteState::Releasing);
  CHECK(!b.sw829.enabled());
  CHECK(!b.sw827.enabled());
  CHECK(b.cp.valid() && b.sig830.valid() && b.sig828.valid());
}

int main() { return codeline::scenario::run(); }
