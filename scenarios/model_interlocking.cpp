// Object:INTERLOCKING as the catalog states it (docs/DataModelObjects.md,
// section 9): the arbiter (whose demand for a switch counts), detector locking
// of a switch, and the crew's lock. One scenario here for each Gherkin scenario
// there, under the feature's name; a comment marks where a step had to be made
// exact. The requirements that need a route are in model_route.cpp, and the
// whole of CP Corporal is in model_corporal.cpp.
//
// The bench is the Background of the features: one interlocking, one switch
// over a stand-in turnout, and the track circuit that covers it. A control is
// one packet's worth: it is judged in the next tick and forgotten. A crew's
// lever stands where it was put.
#include <optional>
#include <string_view>

#include "codeline/model/Interlocking.h"
#include "codeline/testing/EngineStandIns.h"
#include "scenario.h"

using namespace codeline;
using codeline::model::Authorization;
using codeline::model::Operation;
using codeline::model::SwitchDirection;

namespace {

constexpr uint32_t kTickMs = 10;
constexpr uint32_t kDelayMs = model::kReportDelayMs;
constexpr uint32_t kTravelMs = 300;
constexpr uint32_t kSettleMs = 4 * kDelayMs;

struct Bench {
  testing::StandInSensor sensor;
  testing::StandInTurnout turnout;
  model::TrackCircuit tc{{"T", kDelayMs}, sensor};
  model::Switch sw;
  model::Interlocking il{{"bench"}};
  model::Interlocking::SwitchId id;
  uint32_t now = 1000;

  Bench(std::optional<Authorization> authorization, Operation operation, bool covered = true)
      : sw({"W", authorization, operation, kDelayMs}, &turnout) {
    turnout.setLatencyMs(30);
    turnout.setTravelMs(operation == Operation::Manual ? testing::kManual : kTravelMs);
    id = il.add(sw, covered ? &tc : nullptr);
    pass(kSettleMs);  // the track is reported vacant, and the switch is free
  }
  void tick() {
    now += kTickMs;
    sensor.tick(now);
    turnout.tick(now);
    il.tick();
    tc.tick(now);
    sw.tick(now);
  }
  void pass(uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) tick();
  }
  void occupy() {
    sensor.shunt(true);
    pass(kSettleMs);
  }
  void vacate() {
    sensor.shunt(false);
    pass(kSettleMs);
  }
};

// "the points are reported NORMAL, switch.demanded is NORMAL": the dispatcher asked for it.
struct Dispatched : Bench {
  explicit Dispatched(Authorization a = Authorization::Dispatcher) : Bench(a, Operation::Power) {
    il.control(id, SwitchDirection::Normal);
    pass(kSettleMs);
  }
};

// Switch 7, with "the dispatcher's control for switch 7 states unlocked".
struct Released : Dispatched {
  Released() : Dispatched(Authorization::Dual) {
    il.controlLock(id, false);
    pass(kSettleMs);
  }
  // "switch.WL is ASSERTED": the crew's switch lever at normal, and its lock lever to unlock.
  void crewOpens() {
    il.crewLever(id, SwitchDirection::Normal);
    il.crewLockLever(id, true);
    pass(kSettleMs);
  }
};

}  // namespace

// ---- Feature: A switch that the dispatcher works ----

SCENARIO("a switch that the dispatcher works: a control for free points becomes a command") {
  Dispatched b;
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
  CHECK(b.sw.position() == SwitchDirection::Normal);
  b.il.control(b.id, SwitchDirection::Reverse);
  b.tick();
  CHECK(b.sw.demanded() == SwitchDirection::Reverse);
  CHECK(b.turnout.lastCommand() == TurnoutCommand::Reverse);
}

SCENARIO("a switch that the dispatcher works: detector locking holds the points under a train") {
  Dispatched b;
  b.occupy();
  CHECK(!b.sw.enabled());
  b.il.control(b.id, SwitchDirection::Reverse);
  b.pass(kSettleMs);
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
  CHECK(b.turnout.lastCommand() == TurnoutCommand::Normal);
}

SCENARIO("a switch that the dispatcher works: a control that was not allowed is not kept") {
  Dispatched b;
  b.occupy();
  b.il.control(b.id, SwitchDirection::Reverse);
  b.pass(kSettleMs);
  b.vacate();
  CHECK(b.sw.enabled());
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
}

// NWC needs the demand, so it drops in the tick of the control: the indication is
// (NORMAL) (REVERSE) from then until the points are proven at REVERSE.
SCENARIO("a switch that the dispatcher works: the indication follows the report") {
  Dispatched b;
  CHECK(b.sw.position() == SwitchDirection::Normal);  // NORMAL (REVERSE)
  b.il.control(b.id, SwitchDirection::Reverse);
  b.tick();
  CHECK(b.turnout.state() == TurnoutState::Normal);    // the points have not moved yet
  CHECK(b.sw.position() == SwitchDirection::Neither);  // (NORMAL) (REVERSE)
  b.pass(kDelayMs);
  CHECK(b.turnout.state() == TurnoutState::InTransit);
  CHECK(b.sw.position() == SwitchDirection::Neither);  // (NORMAL) (REVERSE)
  b.pass(kTravelMs + kSettleMs);
  CHECK(b.turnout.state() == TurnoutState::Reverse);
  CHECK(b.sw.position() == SwitchDirection::Reverse);  // (NORMAL) REVERSE
}

SCENARIO("a switch that the dispatcher works: a crew's lever does not count") {
  Dispatched b;
  b.il.crewLever(b.id, SwitchDirection::Reverse);
  b.pass(kSettleMs);
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
}

// ---- Feature: A dual-control switch ----

SCENARIO("a dual-control switch: while it is locked, the dispatcher's control counts") {
  Dispatched b(Authorization::Dual);
  CHECK(b.sw.locked());
  b.il.crewLever(b.id, SwitchDirection::Reverse);
  b.pass(kSettleMs);
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
  b.il.control(b.id, SwitchDirection::Reverse);
  b.tick();
  CHECK(b.sw.demanded() == SwitchDirection::Reverse);
}

SCENARIO("a dual-control switch: released, and not yet taken by the crew, nobody's demand counts") {
  Released b;
  CHECK(!b.sw.locked());
  b.il.crewLever(b.id, SwitchDirection::Reverse);
  b.pass(kSettleMs);
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
  b.il.control(b.id, SwitchDirection::Reverse);  // nor the dispatcher's
  b.pass(kSettleMs);
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
}

SCENARIO("a dual-control switch: the crew's lock opens only with the crew's switch lever at normal") {
  Released b;
  b.il.crewLever(b.id, SwitchDirection::Reverse);
  b.il.crewLockLever(b.id, true);
  b.pass(kSettleMs);
  CHECK(!b.sw.terms().WL);
  CHECK(!b.il.releaseRequested(b.id));
  b.il.crewLever(b.id, SwitchDirection::Normal);
  b.tick();
  CHECK(b.sw.terms().WL);
  CHECK(b.il.releaseRequested(b.id));
}

SCENARIO("a dual-control switch: a lock coded while the crew's lock is open goes in when the crew locks") {
  Released b;
  b.crewOpens();
  CHECK(b.sw.terms().WL);
  b.il.controlLock(b.id, true);
  b.pass(kSettleMs);
  CHECK(!b.sw.terms().WLS);
  CHECK(!b.sw.locked());
  b.il.crewLockLever(b.id, false);
  b.tick();
  CHECK(!b.sw.terms().WL);
  CHECK(b.sw.locked());
}

SCENARIO("a dual-control switch: while the crew's lock is open, the crew's lever counts") {
  Released b;
  b.crewOpens();
  CHECK(!b.sw.locked());
  b.il.control(b.id, SwitchDirection::Reverse);
  b.pass(kSettleMs);
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
  b.il.crewLever(b.id, SwitchDirection::Reverse);
  b.tick();
  CHECK(b.sw.demanded() == SwitchDirection::Reverse);
}

SCENARIO("a dual-control switch: detector locking holds the points against a crew as well") {
  Released b;
  b.crewOpens();
  b.occupy();
  CHECK(b.sw.terms().WL);
  b.il.crewLever(b.id, SwitchDirection::Reverse);
  b.pass(kSettleMs);
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
}

// ---- Feature: A switch that only a crew works ----

SCENARIO("a switch that only a crew works: the crew's lever counts") {
  Bench b(Authorization::Crew, Operation::Power, false);
  b.il.crewLever(b.id, SwitchDirection::Normal);
  b.pass(kSettleMs);
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
  b.il.crewLever(b.id, SwitchDirection::Reverse);
  b.tick();
  CHECK(b.sw.demanded() == SwitchDirection::Reverse);
  b.il.control(b.id, SwitchDirection::Normal);  // and the dispatcher's control does not
  b.pass(kSettleMs);
  CHECK(b.sw.demanded() == SwitchDirection::Reverse);
}

// ---- Beside the catalog's features ----

SCENARIO("a switch that states no authorization answers nobody: not the dispatcher, and not a crew") {
  Bench b(std::nullopt, Operation::Power);
  CHECK(b.sw.enabled());
  b.il.control(b.id, SwitchDirection::Reverse);
  b.il.crewLever(b.id, SwitchDirection::Reverse);
  b.il.crewLockLever(b.id, true);
  b.il.controlLock(b.id, false);
  b.pass(kSettleMs);
  CHECK(b.sw.demanded() == SwitchDirection::Neither);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  CHECK(b.sw.locked());
  CHECK(b.turnout.commands() == 0);
}

// Step 4 of the vital logic: a hand-thrown switch that no route of a signal chooses shunts the
// track circuit that covers it while it is not proven at normal.
SCENARIO("a hand-thrown switch that no route chooses shunts its track circuit while it is not at normal") {
  Bench b(Authorization::Crew, Operation::Manual);
  CHECK(b.sw.position() == SwitchDirection::Normal);
  CHECK(!b.tc.occupied());
  b.turnout.handThrow(TurnoutState::Reverse);
  b.pass(kSettleMs);
  CHECK(b.sw.position() == SwitchDirection::Reverse);
  CHECK(b.tc.terms().SH);
  CHECK(b.tc.occupied());
  b.turnout.handThrow(TurnoutState::Normal);
  b.pass(kSettleMs);
  CHECK(!b.tc.terms().SH);
  CHECK(!b.tc.occupied());
}

SCENARIO("a switch with a motor does not shunt its track circuit while it moves") {
  Dispatched b;
  b.il.control(b.id, SwitchDirection::Reverse);
  b.pass(kDelayMs);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  CHECK(!b.tc.terms().SH);
}

// ---- A gang ----
//
// docs/Codeline.md section 4 ("A Gang Is One Switch to Everyone but the Field Unit") and the
// table "For one switch / For a gang" of the catalog's section 9. The leader and its follower
// each have a turnout and a track circuit of their own, as the two ends of a crossover do.

namespace {

struct Gang {
  testing::StandInSensor s1, s2;
  testing::StandInTurnout t1, t2;
  model::TrackCircuit tc1{{"T1", kDelayMs}, s1};
  model::TrackCircuit tc2{{"T2", kDelayMs}, s2};
  model::Switch lead, follower;
  model::Interlocking il{{"bench"}};
  model::Interlocking::SwitchId id, id2;
  uint32_t now = 1000;

  explicit Gang(Authorization a, const char* leader_id = "815", const char* follower_id = "815A", const char* follows = "815")
      : lead({leader_id, a, Operation::Power, kDelayMs}, &t1),
        follower({follower_id, std::nullopt, Operation::Power, kDelayMs, "", follows}, &t2) {
    for (testing::StandInTurnout* t : {&t1, &t2}) {
      t->setLatencyMs(30);
      t->setTravelMs(kTravelMs);
    }
    id = il.add(lead, &tc1);
    id2 = il.add(follower, &tc2);
    pass(kSettleMs);
  }
  void tick() {
    now += kTickMs;
    s1.tick(now);
    s2.tick(now);
    t1.tick(now);
    t2.tick(now);
    il.tick();
    tc1.tick(now);
    tc2.tick(now);
    lead.tick(now);
    follower.tick(now);
  }
  void pass(uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) tick();
  }
  void ask(SwitchDirection end) {
    il.control(id, end);
    pass(kTravelMs + kSettleMs);
  }
};

}  // namespace

SCENARIO("a gang has one demand: a control for the leader moves every member") {
  Gang g(Authorization::Dispatcher);
  CHECK(g.il.valid());
  g.ask(SwitchDirection::Normal);
  g.ask(SwitchDirection::Reverse);
  CHECK(g.t1.state() == TurnoutState::Reverse);
  CHECK(g.t2.state() == TurnoutState::Reverse);
  CHECK(g.il.position(g.id) == SwitchDirection::Reverse);
  g.il.control(g.id2, SwitchDirection::Normal);  // nobody asks a follower
  g.pass(kTravelMs + kSettleMs);
  CHECK(g.il.demanded(g.id) == SwitchDirection::Reverse);
  CHECK(g.follower.demanded() == SwitchDirection::Reverse);
}

SCENARIO("a gang is proven at an end only when every member is proven there") {
  Gang g(Authorization::Dispatcher);
  g.ask(SwitchDirection::Normal);
  CHECK(g.il.position(g.id) == SwitchDirection::Normal);
  g.t2.setJammed(true);  // the follower's points stop on their way
  g.ask(SwitchDirection::Reverse);
  CHECK(g.lead.position() == SwitchDirection::Reverse);
  CHECK(g.il.position(g.id) == SwitchDirection::Neither);
  g.t2.setJammed(false);
  g.pass(kSettleMs);
  CHECK(g.il.position(g.id) == SwitchDirection::Reverse);
}

SCENARIO("a train on the track circuit of one member holds every member of its gang") {
  Gang g(Authorization::Dispatcher);
  g.ask(SwitchDirection::Normal);
  g.s2.shunt(true);  // on the follower only
  g.pass(kSettleMs);
  CHECK(!g.lead.enabled() && !g.follower.enabled());
  g.ask(SwitchDirection::Reverse);
  CHECK(g.t1.state() == TurnoutState::Normal);
  CHECK(g.t2.state() == TurnoutState::Normal);
  g.s2.shunt(false);
  g.pass(kSettleMs);
  CHECK(g.lead.enabled() && g.follower.enabled());
}

SCENARIO("the release of a gang is for every member, and the crew's lever then moves them all") {
  Gang g(Authorization::Locked);
  g.pass(kSettleMs);
  CHECK(g.il.position(g.id) == SwitchDirection::Normal);
  g.il.controlLock(g.id, false);
  g.tick();
  CHECK(!g.lead.locked() && !g.follower.locked());
  g.il.crewLever(g.id, SwitchDirection::Normal);
  g.il.crewLockLever(g.id, true);
  g.tick();
  g.il.crewLever(g.id, SwitchDirection::Reverse);
  g.pass(kTravelMs + kSettleMs);
  CHECK(g.il.position(g.id) == SwitchDirection::Reverse);
  CHECK(g.t2.state() == TurnoutState::Reverse);
  g.il.controlLock(g.id, true);
  g.il.crewLever(g.id, SwitchDirection::Normal);
  g.il.crewLockLever(g.id, false);
  g.pass(kTravelMs + kSettleMs);
  CHECK(g.lead.locked() && g.follower.locked());
  CHECK(g.il.position(g.id) == SwitchDirection::Normal);
}

SCENARIO("a gang that is not wholly at normal is not released") {
  Gang g(Authorization::Locked);
  g.pass(kSettleMs);
  g.t2.handThrow(TurnoutState::Reverse);  // the follower's points leave the end
  g.pass(kSettleMs);
  g.il.controlLock(g.id, false);
  g.pass(kSettleMs);
  CHECK(g.lead.locked() && g.follower.locked());
}

SCENARIO("a gang is what its members state, and nothing is read out of an ID") {
  Gang yard(Authorization::Dispatcher, "M010", "22", "M010");  // IDs that suggest nothing
  CHECK(yard.il.valid());
  yard.ask(SwitchDirection::Reverse);
  CHECK(yard.t2.state() == TurnoutState::Reverse);

  Gang apart(Authorization::Dispatcher, "815", "815A", "");  // IDs that suggest a gang; none is stated
  CHECK(apart.il.valid());
  apart.ask(SwitchDirection::Reverse);
  CHECK(apart.t1.state() == TurnoutState::Reverse);
  CHECK(apart.t2.commands() == 0);
  CHECK(apart.il.demanded(apart.id2) == SwitchDirection::Neither);
}

SCENARIO("a follower is refused when its leader is unknown or follows another, and when it has no motor itself") {
  model::Switch lead({"1", Authorization::Dispatcher, Operation::Power}, nullptr);
  model::Switch second({"2", std::nullopt, Operation::Power, kDelayMs, "", "1"}, nullptr);
  const auto refuses = [&](const model::SwitchProvisioning& p) {
    model::Interlocking il;
    il.add(lead);
    il.add(second);
    CHECK(il.valid());
    model::Switch third(p, nullptr);
    return il.add(third) == model::Interlocking::kNone && !il.valid();
  };
  CHECK(refuses({"3", std::nullopt, Operation::Power, kDelayMs, "", "7"}));
  CHECK(refuses({"3", std::nullopt, Operation::Power, kDelayMs, "", "2"}));
  CHECK(refuses({"3", std::nullopt, Operation::Manual, kDelayMs, "", "1"}));
  CHECK(refuses({"3", std::nullopt, std::nullopt, kDelayMs, "", "1"}));
  CHECK(!refuses({"3", std::nullopt, Operation::Spring, kDelayMs, "", "1"}));
}

SCENARIO("an object is identified by its ID, and its name is a label that may be anything or absent") {
  testing::StandInSensor sensor;
  model::TrackCircuit tc({"829T1", kDelayMs, "the junction"}, sensor);
  model::Switch sw({"829", Authorization::Dispatcher, Operation::Spring, kDelayMs, "West switch"}, nullptr);
  model::Signal sig({"830", model::SignalKind::Absolute, 2000, kDelayMs, "West switch"});
  model::Interlocking il({"Corporal"});
  CHECK(std::string_view(tc.id()) == "829T1" && std::string_view(tc.name()) == "the junction");
  CHECK(std::string_view(sw.id()) == "829" && std::string_view(sw.name()) == "West switch");
  CHECK(std::string_view(sig.id()) == "830" && std::string_view(sig.name()) == "West switch");  // a name need not be unique
  CHECK(std::string_view(il.id()) == "Corporal" && std::string_view(il.name()).empty());
}

// ---- What a route is made of ----

namespace {

// A signal with one mast to the left and one route without a switch, over track circuit OS.
struct Plain {
  testing::StandInSensor sOS, sA1, sA2;
  testing::StandInMast mast;
  model::TrackCircuit os{{"OS", kDelayMs}, sOS};
  model::TrackCircuit a1{{"A1", kDelayMs}, sA1};
  model::TrackCircuit a2{{"A2", kDelayMs}, sA2};
  model::Signal sig{{"2", model::SignalKind::Absolute, 2000, kDelayMs}};
  model::Interlocking il;
  model::Interlocking::SignalId id;
  model::Interlocking::RouteId rid = model::Interlocking::kNone;
  model::Route route;
  uint32_t now = 1000;

  explicit Plain(uint32_t delay_ms = kDelayMs) : il({"bench", delay_ms}) {
    route.mast = sig.addMast(model::SignalDemand::Left, mast);
    route.section(sig, model::SignalDemand::Left).on(os);
    id = il.add(sig);
  }
  void start() {
    rid = il.add(route);
    il.ahead(rid, true, true);
    pass(2000 + kSettleMs);
  }
  void tick() {
    now += kTickMs;
    sOS.tick(now);
    sA1.tick(now);
    sA2.tick(now);
    mast.tick(now);
    il.tick();
    os.tick(now);
    a1.tick(now);
    a2.tick(now);
    sig.tick(now);
  }
  void pass(uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) tick();
  }
  // How long H is held back after the stick has dropped.
  uint32_t waited() {
    il.control(id, model::SignalDemand::Left);
    while (sig.terms().LAS) tick();
    tick();  // the second stage: the route is consented to with the stick down
    const uint32_t from = now;
    while (!sig.routeTerms(0).H && now - from < 60000) tick();
    return now - from;
  }
};

}  // namespace

SCENARIO("the wait of a route is twice the report delay of its interlocking for each place that its H passes") {
  for (uint32_t delay_ms : {100u, 250u}) {
    for (uint8_t places : {0, 1, 3}) {
      Plain b(delay_ms);
      CHECK(b.il.reportDelayMs() == delay_ms);
      b.route.places = places;
      b.start();
      CHECK(b.waited() == 2 * delay_ms * places);
    }
  }
}

SCENARIO("the approach of a route is vacant only when each of its track circuits is, and is never known vacant with none") {
  Plain two;
  two.route.inRear(two.a1).inRear(two.a2);
  two.start();
  CHECK(two.sig.terms().LAR);
  two.sA2.shunt(true);
  two.pass(kSettleMs);
  CHECK(!two.sig.terms().LAR);
  two.sA2.shunt(false);
  two.sA1.shunt(true);
  two.pass(kSettleMs);
  CHECK(!two.sig.terms().LAR);
  two.sA1.shunt(false);
  two.pass(kSettleMs);
  CHECK(two.sig.terms().LAR);

  Plain none;
  none.start();
  CHECK(!none.sig.terms().LAR);
}

SCENARIO("a route that was given more than it holds is refused, and not run without what is missing") {
  using model::RouteSection;
  model::Switch sw({"W", Authorization::Dispatcher, Operation::Power}, nullptr);
  const auto refused = [&](auto&& overfill) {
    Plain b;
    b.il.add(sw);
    overfill(b);
    return b.il.add(b.route) == model::Interlocking::kNone && !b.il.valid();
  };
  CHECK(!refused([](Plain&) {}));
  CHECK(refused([](Plain& b) { for (int i = 0; i < RouteSection::kMaxTrackCircuits; ++i) b.route.sections[0].on(b.a1); }));
  CHECK(refused([&](Plain& b) { for (int i = 0; i <= RouteSection::kMaxSwitches; ++i) b.route.sections[0].over(sw, SwitchDirection::Normal); }));
  CHECK(refused([](Plain& b) { for (int i = 0; i <= RouteSection::kMaxTrackCircuits; ++i) b.route.inRear(b.a1); }));
  CHECK(refused([](Plain& b) { for (int i = 0; i <= RouteSection::kMaxTrackCircuits; ++i) b.route.ahead(b.a1); }));
  CHECK(refused([](Plain& b) { for (int i = 0; i < model::Route::kMaxSections; ++i) b.route.section(b.sig, model::SignalDemand::Left); }));
}

SCENARIO("an interlocking holds what it was built for, and says so past that") {
  model::Interlocking il;
  model::Switch sw({"W"}, nullptr);
  for (uint8_t i = 0; i < model::Interlocking::kMaxSwitches; ++i) CHECK(il.add(sw) == i);
  CHECK(il.valid());
  CHECK(il.add(sw) == model::Interlocking::kNone);
  CHECK(!il.valid());
}

int main() { return codeline::scenario::run(); }
