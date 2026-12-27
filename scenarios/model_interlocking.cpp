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

// CATALOG: the catalog has the indication at NORMAL (REVERSE) after the control and before the
// points move. NWC needs the demand, so it drops in the tick of the control: the indication is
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

SCENARIO("an interlocking holds what it was built for, and says so past that") {
  model::Interlocking il;
  model::Switch sw({"W"}, nullptr);
  for (uint8_t i = 0; i < model::Interlocking::kMaxSwitches; ++i) CHECK(il.add(sw) == i);
  CHECK(il.valid());
  CHECK(il.add(sw) == model::Interlocking::kNone);
  CHECK(!il.valid());
}

int main() { return codeline::scenario::run(); }
