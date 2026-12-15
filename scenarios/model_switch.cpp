// Object:SWITCH as the catalog states it (docs/DataModelObjects.md, section
// 2). One scenario here for each Gherkin scenario there, under the feature's
// name; a comment marks where a step had to be made exact.
//
// The turnout is a stand-in appliance behind the real ITurnout
// (codeline/testing/EngineStandIns.h): a command takes effect some ticks
// after it was sent, and a report is made inside the appliance's tick, as
// with a remote appliance. "The turnout reports X" is a fact of the turnout:
// the points are put there, by the motor where the switch asked for it and by
// hand where the scenario gives the report. The last scenarios put the same
// object over a real turnout core, in process and over MQTT.
//
// Where the catalog says "only the interlocking calls" a command (enable,
// disable, open, close), the scenario calls it, as the interlocking would.
#include "codeline/model/Switch.h"
#include "codeline/testing/EngineStandIns.h"
#include "codeline/testing/TurnoutRig.h"
#include "scenario.h"

using namespace codeline;
using codeline::model::Authorization;
using codeline::model::Operation;
using codeline::model::Switch;
using codeline::model::SwitchDirection;
using codeline::model::SwitchProvisioning;
using codeline::testing::StandInHealth;
using codeline::testing::StandInTurnout;

static constexpr uint32_t kTickMs = 10;
static constexpr uint32_t kDelayMs = model::kReportDelayMs;  // interlocking.report_delay
// The stand-in's binding keeps the report delay: a command is heard within it.
static constexpr uint32_t kLatencyMs = 30;
static constexpr uint32_t kTravelMs = 500;

// A switch and its turnout. Every tick gives the appliance, then the object,
// the same now_ms, as a field unit does.
struct Bench {
  StandInTurnout turnout;
  Switch sw;
  uint32_t now = 1000;

  explicit Bench(const SwitchProvisioning& p) : sw(p, &turnout) {
    turnout.setLatencyMs(kLatencyMs);
    turnout.setTravelMs(kTravelMs);
  }

  void tick() {
    now += kTickMs;
    turnout.tick(now);
    sw.tick(now);
  }
  void pass(uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) tick();
  }
  // "the turnout reports X", where the scenario gives the report: the report reaches the
  // switch in this tick.
  void report(TurnoutState s) {
    turnout.handThrow(s);
    tick();
  }
};

// The Background of "Feature: A power switch that the dispatcher works".
struct Dispatcher : Bench {
  Dispatcher() : Bench(SwitchProvisioning{"1", Authorization::Dispatcher, Operation::Power, kDelayMs}) {
    sw.enable();
    sw.normal();
    pass(2 * kDelayMs);  // the turnout reports NORMAL and is proven usable; the delay has passed
  }
};

// The Background of "Feature: A dual-control switch".
struct Dual : Bench {
  Dual() : Bench(SwitchProvisioning{"7", Authorization::Dual, Operation::Power, kDelayMs}) {
    sw.enable();
    pass(2 * kDelayMs);
  }
};

// The Background of "Feature: A hand-thrown switch".
struct HandThrown : Bench {
  HandThrown() : Bench(SwitchProvisioning{"5", Authorization::Crew, Operation::Manual, kDelayMs}) {}
};

// ---- Feature: A switch about which nothing has been said ----

SCENARIO("a switch about which nothing has been said: it grants nothing") {
  Switch sw(SwitchProvisioning{}, nullptr);
  CHECK(sw.authorization() == Authorization::Crew);
  CHECK(sw.operation() == Operation::Manual);
  CHECK(sw.demanded() == SwitchDirection::Neither);
  CHECK(sw.position() == SwitchDirection::Neither);
  CHECK(!sw.enabled());
  CHECK(sw.locked());
  sw.tick(1000);
  sw.tick(5000);
  CHECK(sw.demanded() == SwitchDirection::Neither);
  CHECK(sw.position() == SwitchDirection::Neither);
  CHECK(!sw.enabled());
  CHECK(sw.locked());
}

// ---- Feature: A power switch that the dispatcher works ----

SCENARIO("a power switch that the dispatcher works: a demand is followed to proof") {
  Dispatcher b;
  CHECK(b.sw.position() == SwitchDirection::Normal);  // the Background
  b.sw.reverse();
  b.tick();
  CHECK(b.sw.demanded() == SwitchDirection::Reverse);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  b.pass(kLatencyMs);
  CHECK(b.turnout.lastCommand() == TurnoutCommand::Reverse);  // the switch moved its turnout
  CHECK(b.turnout.state() == TurnoutState::InTransit);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  b.pass(kDelayMs);
  CHECK(b.sw.position() == SwitchDirection::Neither);  // the delay has passed; the points still move
  b.pass(kTravelMs);
  CHECK(b.turnout.state() == TurnoutState::Reverse);
  CHECK(b.sw.position() == SwitchDirection::Reverse);
  CHECK(b.sw.terms().RWC && !b.sw.terms().NWC);
}

SCENARIO("a power switch that the dispatcher works: a report that is older than the demand is not taken as proof") {
  Dispatcher b;
  b.sw.reverse();
  b.tick();
  b.sw.normal();  // before the turnout has reported anything new
  b.tick();
  CHECK(b.turnout.state() == TurnoutState::Normal);  // the report from before the first demand
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  b.report(TurnoutState::InTransit);  // before the delay has passed
  b.pass(kDelayMs);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  b.report(TurnoutState::Normal);
  CHECK(b.sw.position() == SwitchDirection::Normal);
}

SCENARIO("a power switch that the dispatcher works: a proof drops at once") {
  Dispatcher b;
  b.report(TurnoutState::InTransit);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  CHECK(!b.sw.terms().NWC);
}

SCENARIO("a power switch that the dispatcher works: points that lie where they were not asked are proven at neither end") {
  Dispatcher b;
  b.report(TurnoutState::Reverse);
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  b.pass(2 * kDelayMs);
  CHECK(b.sw.position() == SwitchDirection::Neither);
}

// "The report of the turnout is lost": the appliance cannot be reached. A turnout that reports
// a fault of its own is trusted as little.
SCENARIO("a power switch that the dispatcher works: points that cannot be trusted are proven at neither end") {
  {
    Dispatcher b;
    b.turnout.setHealth(StandInHealth::Unavailable);
    b.tick();
    CHECK(b.sw.position() == SwitchDirection::Neither);
    b.pass(2 * kDelayMs);
    CHECK(b.sw.position() == SwitchDirection::Neither);
  }
  {
    Dispatcher b;
    b.turnout.setHealth(StandInHealth::Faulted);
    b.tick();
    CHECK(b.sw.position() == SwitchDirection::Neither);
  }
}

SCENARIO("a power switch that the dispatcher works: a disabled switch takes no demand") {
  Dispatcher b;
  b.sw.disable();
  b.tick();
  b.sw.reverse();
  b.tick();
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
  b.pass(2 * kDelayMs);
  CHECK(b.turnout.lastCommand() == TurnoutCommand::Normal);  // and its turnout heard nothing
}

SCENARIO("a power switch that the dispatcher works: a demand against a disabled switch is not kept") {
  Dispatcher b;
  b.sw.disable();
  b.sw.reverse();
  b.tick();
  b.sw.enable();
  b.tick();
  CHECK(b.sw.demanded() == SwitchDirection::Normal);
  CHECK(b.sw.enabled());
}

SCENARIO("a power switch that the dispatcher works: a disabled switch goes on proving its points") {
  Dispatcher b;
  b.sw.disable();
  b.tick();
  CHECK(!b.sw.enabled());
  CHECK(b.sw.position() == SwitchDirection::Normal);
  b.report(TurnoutState::InTransit);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  b.report(TurnoutState::Normal);
  CHECK(b.sw.position() == SwitchDirection::Normal);
}

// ---- Feature: A dual-control switch ----

SCENARIO("a dual-control switch: it starts locked") {
  Dual b;
  CHECK(b.sw.locked());
}

SCENARIO("a dual-control switch: the dispatcher gives it to a crew and takes it back") {
  Dual b;
  b.sw.unlock();
  b.tick();
  CHECK(!b.sw.locked());
  b.sw.lock();
  b.tick();
  CHECK(b.sw.locked());
}

SCENARIO("a dual-control switch: a disabled switch is not given to a crew") {
  Dual b;
  b.sw.disable();
  b.sw.unlock();
  b.tick();
  CHECK(b.sw.locked());
}

SCENARIO("a dual-control switch: it can be taken back while it is disabled") {
  Dual b;
  b.sw.unlock();
  b.sw.disable();
  b.tick();
  CHECK(!b.sw.locked());
  b.sw.lock();
  b.tick();
  CHECK(b.sw.locked());
}

SCENARIO("a dual-control switch: taken back while the crew's lock is open, it is locked when the crew's lock closes") {
  Dual b;
  b.sw.unlock();
  b.sw.open();
  b.tick();
  b.sw.lock();
  b.tick();
  CHECK(!b.sw.terms().WLS);
  CHECK(b.sw.terms().WLK);
  CHECK(!b.sw.locked());
  b.sw.close();
  b.tick();
  CHECK(b.sw.locked());
  CHECK(!b.sw.terms().WLK);
}

SCENARIO("a dual-control switch: once the release is taken back, the crew's lock does not open again") {
  Dual b;
  b.sw.unlock();
  b.sw.open();
  b.sw.lock();
  b.sw.close();
  b.tick();
  b.sw.open();
  b.tick();
  CHECK(!b.sw.terms().WL);
  CHECK(b.sw.locked());
}

// ---- Feature: A hand-thrown switch ----

// The catalog's Background does not enable the switch and states no report, so its Then holds
// for a dropped LR alone. The second half shows the switch itself: enabled, with its points
// reported, it still takes no demand.
SCENARIO("a hand-thrown switch: it takes no demand") {
  {
    HandThrown b;  // nothing has reported the points yet
    b.sw.reverse();
    b.sw.tick(b.now);
    CHECK(b.sw.demanded() == SwitchDirection::Neither);
  }
  {
    HandThrown b;
    b.sw.enable();
    b.pass(2 * kDelayMs);
    CHECK(b.sw.demanded() == SwitchDirection::Normal);  // where its points lie
    b.sw.reverse();
    CHECK(b.sw.demanded() == SwitchDirection::Normal);  // not even until the next tick
    b.pass(2 * kDelayMs);
    CHECK(b.sw.demanded() == SwitchDirection::Normal);
    CHECK(b.turnout.commands() == 0);  // and nothing is asked of a turnout with no motor
  }
}

SCENARIO("a hand-thrown switch: its demand follows its points") {
  HandThrown b;
  b.pass(2 * kDelayMs);
  b.report(TurnoutState::Reverse);
  CHECK(b.sw.demanded() == SwitchDirection::Reverse);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  b.pass(kDelayMs - kTickMs);
  CHECK(b.sw.position() == SwitchDirection::Neither);  // one tick short of the delay
  b.tick();
  CHECK(b.sw.position() == SwitchDirection::Reverse);
  b.report(TurnoutState::InTransit);
  CHECK(b.sw.position() == SwitchDirection::Neither);
  CHECK(b.sw.demanded() == SwitchDirection::Neither);
}

SCENARIO("a hand-thrown switch: a dispatcher cannot work points that have no motor") {
  HandThrown b;
  b.sw.writeAuthorization(Authorization::Dispatcher);
  CHECK(b.sw.authorization() == Authorization::Crew);
  b.sw.writeAuthorization(Authorization::Dual);
  CHECK(b.sw.authorization() == Authorization::Crew);
  b.sw.writeAuthorization(Authorization::Locked);  // a crew, after a release: no motor is needed
  CHECK(b.sw.authorization() == Authorization::Locked);
  // and a switch cannot be created so
  Switch made(SwitchProvisioning{"5", Authorization::Dispatcher, Operation::Manual, kDelayMs}, nullptr);
  CHECK(made.authorization() == Authorization::Crew);
}

SCENARIO("a hand-thrown switch: dark, it is proven at neither end") {
  Switch sw(SwitchProvisioning{"5", Authorization::Crew, Operation::Manual, kDelayMs}, nullptr);
  for (uint32_t now = 1000; now < 2000; now += kTickMs) sw.tick(now);
  CHECK(sw.position() == SwitchDirection::Neither);
  CHECK(sw.demanded() == SwitchDirection::Neither);
}

// ---- Stated by the catalog's equations and its text, with no Gherkin scenario there ----

SCENARIO("a switch is in local hands while it is released, and while a maintainer has its turnout out of service") {
  Dual b;
  CHECK(!b.sw.terms().WLK);
  b.sw.unlock();
  b.tick();
  CHECK(b.sw.terms().WLK);  // released
  b.sw.lock();
  b.tick();
  CHECK(!b.sw.terms().WLK);

  b.sw.normal();
  b.pass(2 * kDelayMs);
  CHECK(b.sw.position() == SwitchDirection::Normal);
  b.turnout.setHealth(StandInHealth::Offline);  // a maintainer takes the turnout
  b.tick();
  CHECK(b.sw.terms().WLK);
  CHECK(b.sw.locked());                                // the dispatcher gave nothing
  CHECK(b.sw.position() == SwitchDirection::Neither);  // and its report is not a proof
  b.turnout.setHealth(StandInHealth::Ok);  // back in service; it proves its health again
  b.pass(kDelayMs);
  CHECK(!b.sw.terms().WLK);
  CHECK(b.sw.position() == SwitchDirection::Normal);
}

SCENARIO("a switch with a motor that a crew works takes its demand as any other, and is never released") {
  Bench b(SwitchProvisioning{"3", Authorization::Crew, Operation::Power, kDelayMs});
  b.sw.enable();
  b.sw.reverse();
  b.pass(kLatencyMs + kTravelMs + kDelayMs);
  CHECK(b.sw.position() == SwitchDirection::Reverse);
  b.sw.unlock();  // only a LOCKED or a DUAL switch has a release
  b.tick();
  CHECK(b.sw.locked());
  CHECK(!b.sw.terms().WLS);
}

// ---- The same object over a real turnout appliance ----
//
// Not scenarios of the catalog: the switch over TurnoutCore and its simulated machine, in
// process and behind the MQTT binding.

static void overAnAppliance(testing::TurnoutRig& rig) {
  Switch sw(SwitchProvisioning{"829", Authorization::Dispatcher, Operation::Power, kDelayMs}, &rig.turnout());
  uint32_t now = 1000;
  auto tick = [&] {
    now += kTickMs;
    rig.tick(now);
    sw.tick(now);
  };
  auto pass = [&](uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) tick();
  };
  sw.enable();
  sw.normal();
  pass(1000);
  CHECK(sw.position() == SwitchDirection::Normal);

  sw.reverse();
  tick();
  CHECK(sw.position() == SwitchDirection::Neither);
  pass(testing::kTravelMs / 2);
  CHECK(rig.driver().points() == SimPoints::Between);  // the motor moves the points
  CHECK(sw.position() == SwitchDirection::Neither);
  pass(testing::kTravelMs);
  CHECK(rig.driver().points() == SimPoints::Reverse);
  CHECK(sw.position() == SwitchDirection::Reverse);

  rig.driver().handThrow(SimPoints::Between);  // the points leave the end
  tick();
  tick();
  CHECK(sw.position() == SwitchDirection::Neither);
}

SCENARIO("a switch over a turnout appliance in process: a demand is followed to proof") {
  testing::DirectRig rig;
  overAnAppliance(rig);
}

SCENARIO("a switch over a turnout appliance on MQTT: a demand is followed to proof") {
  testing::MqttRig rig;
  overAnAppliance(rig);
}

SCENARIO("a switch over a turnout appliance on MQTT: an appliance that cannot be reached is proven at neither end") {
  testing::MqttRig rig;
  Switch sw(SwitchProvisioning{"829", Authorization::Dispatcher, Operation::Power, kDelayMs}, &rig.turnout());
  uint32_t now = 1000;
  auto pass = [&](uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) {
      now += kTickMs;
      rig.tick(now);
      sw.tick(now);
    }
  };
  sw.enable();
  sw.normal();
  pass(1000);
  CHECK(sw.position() == SwitchDirection::Normal);
  rig.broker().dropConnection(rig.applianceClient());  // its will says UNAVAILABLE
  pass(kTickMs);
  CHECK(sw.position() == SwitchDirection::Neither);
}

int main() { return codeline::scenario::run(); }
