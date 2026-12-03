// When nothing answers below the driver, for the sensor, mast, control and
// lamp (the turnout's own scenarios are in turnout_bits.cpp). The rule is
// MaintenanceCore's, the same for every appliance:
//
//                       never responded      responded, then stopped
//   own hardware        CONFIG_ERROR         HW_ERROR
//   a proxy             CONFIG_ERROR         a condition, no fault
//
// and each appliance reports its restrictive state while it cannot see its
// hardware:
//   sensor   ACTIVE (occupied)
//   lamp     (ON)   (never reported lit)
//   control  no lever proven
//   mast     holds its prior confirmed state; it never reports STOP on the
//            strength of not seeing
#include <string>

#include "codeline/testing/ApplianceRig.h"
#include "scenario.h"

using namespace codeline;
using namespace codeline::testing;

namespace {

template <class T>
void run(DirectRigOf<T>& rig, uint32_t from, uint32_t to) {
  for (uint32_t t = from + 50; t <= to; t += 50) rig.tick(t);
}

template <class T>
std::string text(DirectRigOf<T>& rig) {
  return T::text(rig.app().state());
}

// Brings each appliance to a state that is not its restrictive one.
void makeLive(DirectRigOf<SensorTraits>& rig) { rig.driver().shunt(false); }
void makeLive(DirectRigOf<LampTraits>& rig) { rig.app().setOn(true); }
void makeLive(DirectRigOf<ControlTraits>&) {}
void makeLive(DirectRigOf<MastTraits>& rig) { rig.app().setIndication(SignalIndication::Clear, true); }

constexpr uint32_t kSettled = 3000;  // past the sensor's 1500 ms dropout and the mast's head travel

// A proxy (a remote node) that responded and then stops: a condition.
template <class T>
void proxyStops(const char* live, const char* restrictive) {
  DirectRigOf<T> rig;
  StateRecorder<T> rec;
  rig.app().setObserver(&rec);
  rig.driver().setProxy(true);
  rig.tick(0);
  makeLive(rig);
  run(rig, 0, kSettled);
  CHECK(text(rig) == live);
  rig.app().exportAttributes();
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.remote_io") == static_cast<uint32_t>(RemoteIo::Ok));

  rec.clear();
  rig.driver().setAnswering(false);  // the node is switched off for maintenance
  run(rig, kSettled, 2 * kSettled);
  CHECK(text(rig) == restrictive);
  CHECK(rec.count(EventKind::Fault) == 0);
  CHECK(rec.count(EventKind::Attributes) == 1);  // announced once, when it began
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.remote_io") == static_cast<uint32_t>(RemoteIo::NotResponding));
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.faulted") == 0);

  rec.clear();
  rig.driver().setAnswering(true);
  run(rig, 2 * kSettled, 3 * kSettled);
  CHECK(text(rig) == live);  // by itself: nothing to clear
  CHECK(!rec.states.empty() && T::text(rec.states.back()) == live);  // and reported again
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.remote_io") == static_cast<uint32_t>(RemoteIo::Ok));
  CHECK(rec.count(EventKind::Fault) == 0);
}

// Hardware of the appliance's own processor that responded and then stops: HW_ERROR.
template <class T>
void ownHardwareStops(const char* live, const char* restrictive) {
  DirectRigOf<T> rig;
  StateRecorder<T> rec;
  rig.app().setObserver(&rec);
  rig.tick(0);
  makeLive(rig);
  run(rig, 0, kSettled);
  rig.app().exportAttributes();
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.remote_io") == UINT32_MAX);  // no remote node: no such attribute

  rec.clear();
  rig.driver().setAnswering(false);
  run(rig, kSettled, 2 * kSettled);
  CHECK(text(rig) == restrictive);
  CHECK(rec.count(EventKind::Fault) == 1);  // once
  CHECK(rec.last(EventKind::Fault) && rec.last(EventKind::Fault)->fault == FaultType::HwError);

  rig.app().offline();
  rig.app().clearFault();
  rig.app().exportAttributes();
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.faulted") == 1);  // still silent
  rig.driver().setAnswering(true);
  run(rig, 2 * kSettled, 3 * kSettled);
  CHECK(text(rig) == live);
  rig.app().clearFault();
  rig.app().exportAttributes();
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.faulted") == 0);
}

// Never responded since power-on: a provisioning fault, whichever layer it is.
template <class T>
void neverResponded(bool proxy, const char* restrictive) {
  DirectRigOf<T> rig;
  StateRecorder<T> rec;
  rig.app().setObserver(&rec);
  rig.driver().setProxy(proxy);
  rig.driver().setAnswering(false);
  rig.tick(0);
  run(rig, 0, kSettled);
  CHECK(text(rig) == restrictive);
  CHECK(rec.count(EventKind::Fault) == 1);
  CHECK(rec.last(EventKind::Fault) && rec.last(EventKind::Fault)->fault == FaultType::ConfigError);
}

}  // namespace

// ---- SENSOR ----
SCENARIO("sensor  a remote node that stops answering: ACTIVE meanwhile, no fault, and it clears again by itself") {
  proxyStops<SensorTraits>("(ACTIVE)", "ACTIVE");
}
SCENARIO("sensor  its own I/O hardware stops answering: ACTIVE, and HW_ERROR until a maintainer clears it") {
  ownHardwareStops<SensorTraits>("(ACTIVE)", "ACTIVE");
}
SCENARIO("sensor  nothing has ever answered: ACTIVE, and CONFIG_ERROR") {
  neverResponded<SensorTraits>(true, "ACTIVE");
  neverResponded<SensorTraits>(false, "ACTIVE");
}

// ---- LAMP ----
SCENARIO("lamp    a remote node that stops answering: never reported lit meanwhile, no fault, lit again by itself") {
  proxyStops<LampTraits>("ON", "(ON)");
}
SCENARIO("lamp    its own I/O hardware stops answering: not lit, and HW_ERROR until a maintainer clears it") {
  ownHardwareStops<LampTraits>("ON", "(ON)");
}
SCENARIO("lamp    nothing has ever answered: not lit, and CONFIG_ERROR") {
  neverResponded<LampTraits>(true, "(ON)");
  neverResponded<LampTraits>(false, "(ON)");
}
SCENARIO("lamp    a command while the remote node is silent is sent and remembered, and shows when it answers") {
  DirectRigOf<LampTraits> rig;
  StateRecorder<LampTraits> rec;
  rig.app().setObserver(&rec);
  rig.driver().setProxy(true);
  rig.tick(0);
  rig.driver().setAnswering(false);
  rig.tick(100);
  rig.app().setOn(true);
  CHECK(rig.driver().lit());           // sent: the appliance does its part
  CHECK(rig.app().state() == false);   // but it cannot be said to be lit
  rig.driver().setAnswering(true);
  rig.tick(200);
  CHECK(rig.app().state() == true);
}

// ---- CONTROL ----
SCENARIO("control a remote node that stops answering: no lever proven meanwhile, no fault, read again by itself") {
  proxyStops<ControlTraits>("(SW1)", "-");
}
SCENARIO("control its own I/O hardware stops answering: no lever proven, and HW_ERROR until a maintainer clears it") {
  ownHardwareStops<ControlTraits>("(SW1)", "-");
}
SCENARIO("control nothing has ever answered: no lever proven, and CONFIG_ERROR") {
  neverResponded<ControlTraits>(true, "-");
  neverResponded<ControlTraits>(false, "-");
}

// ---- SIGNALMAST ----
SCENARIO("mast    a remote node that stops answering: the prior confirmed state is held, never a STOP report, no fault") {
  proxyStops<MastTraits>("CLEAR", "CLEAR");
}
SCENARIO("mast    its own I/O hardware stops answering: the prior state is held, and HW_ERROR until a maintainer clears it") {
  ownHardwareStops<MastTraits>("CLEAR", "CLEAR");
}
SCENARIO("mast    nothing has ever answered: no state is ever reported, and CONFIG_ERROR") {
  DirectRigOf<MastTraits> rig;
  StateRecorder<MastTraits> rec;
  rig.app().setObserver(&rec);
  rig.driver().setAnswering(false);
  rig.tick(0);
  run(rig, 0, kSettled);
  CHECK(rec.states.empty());  // STOP is reported only when it is proven
  CHECK(rec.last(EventKind::Fault) && rec.last(EventKind::Fault)->fault == FaultType::ConfigError);
}
SCENARIO("mast    while the remote node is silent no STOP is reported, even after a STOP command") {
  DirectRigOf<MastTraits> rig;
  StateRecorder<MastTraits> rec;
  rig.app().setObserver(&rec);
  rig.driver().setProxy(true);
  rig.tick(0);
  rig.app().setIndication(SignalIndication::Clear, true);
  run(rig, 0, kSettled);
  rig.driver().setAnswering(false);
  rig.tick(kSettled + 50);
  rec.clear();
  rig.app().setIndication(SignalIndication::Stop, true);  // sent, as always
  run(rig, kSettled + 50, 2 * kSettled);
  CHECK(rec.states.empty());  // not proven: the field unit must not take this for STOP
  rig.driver().setAnswering(true);
  run(rig, 2 * kSettled, 3 * kSettled);
  CHECK(!rec.states.empty() && MastTraits::text(rec.states.back()) == "STOP");  // proven now, and said
}

// ---- the field unit's health proof ----
SCENARIO("health  an appliance whose remote node is silent is not usable, and becomes usable again by itself") {
  DirectRigOf<SensorTraits> rig;
  HealthBinding<SensorTraits> b;
  rig.app().setObserver(&b);
  rig.driver().setProxy(true);
  for (uint32_t t = 0; t <= 2000; t += 50) scan(rig, b, t);
  CHECK(b.health.ok());
  rig.driver().setAnswering(false);
  for (uint32_t t = 2050; t <= 4000; t += 50) scan(rig, b, t);
  CHECK(b.health.health() == Health::RemoteIo);
  rig.driver().setAnswering(true);
  for (uint32_t t = 4050; t <= 6000; t += 50) scan(rig, b, t);
  CHECK(b.health.ok());  // no CLEAR FAULT, no restart
}

int main() { return codeline::scenario::run(); }
