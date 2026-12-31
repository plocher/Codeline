// Object:TRACK_CIRCUIT as the catalog states it (docs/DataModelObjects.md,
// section 10). One scenario here for each Gherkin scenario there, under the
// feature's name; a comment marks where a step had to be made exact.
//
// The detection is a stand-in sensor appliance behind the real ISensor
// (codeline/testing/EngineStandIns.h): it reports inside its tick and proves
// its health a tick later, as a remote appliance does. The last scenarios put
// the same object over a real sensor core, in process and over MQTT.
//
// Where the catalog says "only the interlocking calls" a command, the
// scenario calls it, as the interlocking would.
#include "codeline/model/TrackCircuit.h"
#include "codeline/testing/ApplianceRig.h"
#include "codeline/testing/EngineStandIns.h"
#include "scenario.h"

using namespace codeline;
using codeline::model::TrackCircuit;
using codeline::model::TrackCircuitProvisioning;
using codeline::testing::DirectRigOf;
using codeline::testing::MqttRigOf;
using codeline::testing::RigOf;
using codeline::testing::SensorTraits;
using codeline::testing::StandInHealth;
using codeline::testing::StandInSensor;

static constexpr uint32_t kTickMs = 10;
static constexpr uint32_t kDelayMs = model::kReportDelayMs;  // interlocking.report_delay

// A track circuit and its detection. Every tick gives the appliance, then the
// object, the same now_ms, as a field unit does.
struct Bench {
  StandInSensor detection;
  TrackCircuit tc;
  uint32_t now = 1000;

  explicit Bench(const TrackCircuitProvisioning& p = {}) : tc(p, detection) {}

  void tick() {
    now += kTickMs;
    detection.tick(now);
    tc.tick(now);
  }
  void pass(uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) tick();
  }
  // "the track is reported occupied / vacant": the report reaches the object in this tick.
  void reportOccupied() {
    detection.shunt(true);
    tick();
  }
  void reportVacant() {
    detection.shunt(false);
    tick();
  }
  // "the report of the track is lost": the appliance that makes it cannot be reached.
  void loseReport() {
    detection.setHealth(StandInHealth::Unavailable);
    tick();
  }
  // The report returns, and the appliance proves its health again (two ticks: asked, answered).
  void returnReport() {
    detection.setHealth(StandInHealth::Ok);
    tick();
    tick();
  }
};

// The Background of "Feature: A track circuit".
struct Vacant : Bench {
  Vacant() : Bench(TrackCircuitProvisioning{"1T", kDelayMs}) {
    reportVacant();
    pass(2 * kDelayMs);  // the appliance is proven, and interlocking.report_delay has passed
  }
};

// ---- Feature: A track circuit about which nothing is known ----

SCENARIO("a track circuit about which nothing is known: it reads occupied") {
  Bench b;
  CHECK(b.tc.occupied());
  CHECK(!b.tc.terms().TR);
  // and it goes on reading occupied while nothing reports, however long
  for (int i = 0; i < 50; ++i) {
    b.now += kTickMs;
    b.tc.tick(b.now);
  }
  CHECK(b.tc.occupied());
}

// ---- Feature: A track circuit ----

SCENARIO("a track circuit: it follows the report") {
  Vacant b;
  CHECK(!b.tc.occupied());
  b.reportOccupied();
  CHECK(b.tc.occupied());
  b.reportVacant();
  b.pass(kDelayMs);
  CHECK(!b.tc.occupied());
}

SCENARIO("a track circuit: occupied is believed at once, and vacant only after the report delay") {
  Vacant b;
  b.reportOccupied();
  CHECK(b.tc.occupied());
  b.reportVacant();
  CHECK(b.tc.occupied());
  b.pass(kDelayMs - kTickMs);
  CHECK(b.tc.occupied());  // one tick short of the delay
  b.tick();
  CHECK(!b.tc.occupied());
  CHECK(b.tc.terms().TR);
}

SCENARIO("a track circuit: a report of occupied within the report delay starts the time again") {
  Vacant b;
  b.reportOccupied();
  b.reportVacant();
  b.pass(kDelayMs / 2);
  b.reportOccupied();
  b.reportVacant();
  b.pass(kDelayMs / 2);
  CHECK(b.tc.occupied());  // more than the delay after the first report of vacant
  b.pass(kDelayMs / 2);
  CHECK(!b.tc.occupied());
}

// A sensor core in process, with no holdoff of its own, is proven usable and reports vacant
// within the object's first tick.
SCENARIO("a track circuit: reported vacant from the start, it still waits the report delay") {
  DirectRigOf<SensorTraits> rig;
  rig.nv().save("holdoff.make_ms", 0);
  rig.nv().save("holdoff.dropout_ms", 0);
  TrackCircuit tc(TrackCircuitProvisioning{"1T", kDelayMs}, rig.app());
  uint32_t now = 1000;
  rig.tick(now);
  CHECK(!rig.app().state());  // reported vacant before the object's first tick
  tc.tick(now);
  CHECK(tc.occupied());
  for (uint32_t t = kTickMs; t < kDelayMs; t += kTickMs) {
    rig.tick(now + t);
    tc.tick(now + t);
  }
  CHECK(tc.occupied());  // one tick short of the delay
  rig.tick(now + kDelayMs);
  tc.tick(now + kDelayMs);
  CHECK(!tc.occupied());
}

SCENARIO("a track circuit: a report that is lost reads occupied") {
  Vacant b;
  b.loseReport();
  CHECK(b.tc.occupied());
  b.pass(5 * kDelayMs);
  CHECK(b.tc.occupied());
}

SCENARIO("a track circuit: a report that returns is believed") {
  Vacant b;
  b.loseReport();
  b.returnReport();  // reported vacant, by an appliance proven again
  CHECK(b.tc.occupied());
  b.pass(kDelayMs);
  CHECK(!b.tc.occupied());
}

SCENARIO("a track circuit: shunted, it reads occupied whatever is reported") {
  Vacant b;
  b.tc.shunt();
  b.tick();
  CHECK(b.tc.occupied());
  CHECK(b.tc.terms().SH);
  b.reportVacant();
  CHECK(b.tc.occupied());
  b.pass(5 * kDelayMs);
  CHECK(b.tc.occupied());
}

SCENARIO("a track circuit: unshunted, it follows the report again") {
  Vacant b;
  b.tc.shunt();
  b.tick();
  b.tc.unshunt();
  b.tick();  // a shunt is not delayed: the next tick
  CHECK(!b.tc.occupied());
  CHECK(!b.tc.terms().SH);
  b.reportOccupied();
  CHECK(b.tc.occupied());
}

// ---- The same object over a real sensor appliance ----
//
// Not a scenario of the catalog. A sensor core bridges the gaps of a train by its own holdoff
// (holdoff.dropout_ms, below this object); the track circuit adds the report delay to it.

static void overAnAppliance(RigOf<SensorTraits>& rig) {
  TrackCircuit tc(TrackCircuitProvisioning{"829T1", kDelayMs}, rig.app());
  uint32_t now = 1000;
  auto pass = [&](uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) {
      now += kTickMs;
      rig.tick(now);
      tc.tick(now);
    }
  };
  CHECK(tc.occupied());  // nothing is known
  pass(2000);            // the appliance starts occupied and reports vacant after its holdoff
  CHECK(!tc.occupied());

  rig.driver().shunt(true);  // a train enters
  pass(kTickMs);
  CHECK(tc.occupied());

  rig.driver().shunt(false);  // it leaves
  pass(1500);                 // the appliance's holdoff runs from the tick that first saw the track clear
  CHECK(rig.app().state());   // one tick short of it: the appliance still reports occupied
  CHECK(tc.occupied());
  pass(kTickMs);
  CHECK(!rig.app().state());  // the appliance reports vacant
  CHECK(tc.occupied());
  pass(kDelayMs - kTickMs);   // one tick short of the report delay
  CHECK(tc.occupied());
  pass(kTickMs);
  CHECK(!tc.occupied());
}

SCENARIO("a track circuit over a sensor appliance in process: the report delay adds to the appliance's holdoff") {
  DirectRigOf<SensorTraits> rig;
  overAnAppliance(rig);
}

SCENARIO("a track circuit over a sensor appliance on MQTT: the report delay adds to the appliance's holdoff") {
  MqttRigOf<SensorTraits> rig;
  overAnAppliance(rig);
}

SCENARIO("a track circuit over a sensor appliance on MQTT: an appliance that cannot be reached reads occupied") {
  MqttRigOf<SensorTraits> rig;
  TrackCircuit tc(TrackCircuitProvisioning{"829T1", kDelayMs}, rig.app());
  uint32_t now = 1000;
  auto pass = [&](uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) {
      now += kTickMs;
      rig.tick(now);
      tc.tick(now);
    }
  };
  pass(2000);
  CHECK(!tc.occupied());
  rig.broker().dropConnection(rig.applianceClient());  // its will says UNAVAILABLE
  pass(kTickMs);
  CHECK(tc.occupied());
}

int main() { return codeline::scenario::run(); }
