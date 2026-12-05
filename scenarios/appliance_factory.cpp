// The appliance factory (src/codeline/station/ApplianceFactory.h) under the
// station host, on CP Corporal as build/Corporal.station declares it:
//
//   829    commanded: driver bit, pins M, N and R on the MCP23017 at 0x21
//   827    worked by its crew: driver bit, pins N and R only (no motor)
//   827D   the derail that follows 827: driver bit, its own pins M, N and R
//
// What is checked: the declarations the station file carries; that a declared
// turnout really runs on the bit driver and the pins named; and every
// declaration the factory refuses before anything starts. A refusal is only
// ever about what can be seen on paper.
#include <map>
#include <memory>
#include <string>

#include "codeline/mqtt/InMemoryMockBroker.h"
#include "codeline/station/StationHost.h"
#include "scenario.h"

using namespace codeline;

namespace {

const char* k829 = "turnout/Corporal:829";
const char* k827 = "turnout/Corporal:827";
const char* kM = "Corporal/0x21/B5";

struct Corporal {
  mqtt::InMemoryMockBroker broker;
  station::StationSpec spec;
  station::HostConfig config;
  std::unique_ptr<station::StationHost> host;
  mqtt::InMemoryMockBroker::Client office{broker};
  std::string error;
  uint32_t t = 0;

  Corporal() {
    if (!station::loadStationFile("build/Corporal.station", spec, error)) std::printf("    %s\n", error.c_str());
    office.connect("office", nullptr);
  }
  bool start() {
    host = std::make_unique<station::StationHost>(spec, config, [this](const std::string&) {
      return std::make_unique<mqtt::InMemoryMockBroker::Client>(broker);
    });
    return host->start(error);
  }
  // Refused, and the reason says `why`.
  bool refused(const char* why) {
    const bool ok = !start() && error.find(why) != std::string::npos;
    if (!ok) std::printf("    got: %s\n", error.c_str());
    return ok;
  }
  void run(uint32_t ms) {
    for (const uint32_t end = t + ms; t < end;) host->tick(t += 10);
  }
  std::string topic(const char* appliance, const char* leaf) const {
    return spec.appliance_channel + "/" + appliance + "/" + leaf;
  }
  std::string state(const char* appliance) const {
    const std::string* r = broker.retained(topic(appliance, "state"));
    return r ? *r : "";
  }
  // How often `payload` (or anything starting with it) was published on a topic.
  size_t said(const std::string& topic, const std::string& payload) const {
    size_t n = 0;
    for (const auto& m : broker.log()) n += m.topic == topic && m.payload.compare(0, payload.size(), payload) == 0;
    return n;
  }
  void command(const char* appliance, const char* frame) { office.publish(topic(appliance, "cmd"), frame, false); }
  // A control frame on the code line: the field unit is the one that commands a turnout.
  void code(const char* frame) {
    office.publish(station::stationTopic(spec.codeline_channel, spec.chart.station) + "/controls", frame, false);
  }
  station::ApplianceSpec& decl(const char* id) {
    for (station::ApplianceSpec& a : spec.appliances)
      if (a.id == id) return a;
    static station::ApplianceSpec none;
    return none;
  }
};

}  // namespace

// ---- what the station file declares ----

SCENARIO("the station file declares each bound turnout's driver, pins and provisioning, and the chips they are on") {
  Corporal p;
  CHECK(p.spec.chips.size() == 3);
  const station::ApplianceSpec* a = p.spec.appliance("turnout", "Corporal:829");
  CHECK(a != nullptr && a->driver == "bit" && a->pins.size() == 3);
  CHECK(a != nullptr && a->pins[0].key == "M" && a->pins[0].ref == kM);
  CHECK(a != nullptr && a->nv.size() == 2);  // feedback_bits 2, motor_control CONSTANT
  // A switch its crew works has its motor pin like any other: the field unit drives it.
  const station::ApplianceSpec* crew = p.spec.appliance("turnout", "Corporal:827");
  CHECK(crew != nullptr && crew->pins.size() == 3 && crew->pins[0].key == "M" && crew->nv.size() == 2);
  CHECK(p.spec.switch_levers.size() == 2 && p.spec.switch_levers[0].sw == "827" &&
        p.spec.switch_levers[0].id == "Corporal:lever:827");
  // Switch 1 is in the plant though no signal protects a route over it: uncontrolled, with its machine and its lever.
  CHECK(p.spec.switch_levers[1].sw == "1" && p.spec.appliance("turnout", "Corporal:1") != nullptr);
  const station::ApplianceSpec* derail = p.spec.appliance("turnout", "Corporal:827D");  // a follower has its own machine
  CHECK(derail != nullptr && derail->driver == "bit" && derail->pins.size() == 3);
  CHECK(a != nullptr && a->pins[0].sense == io::Sense::AssertedHigh && a->pins[1].sense == io::Sense::AssertedLow);
  CHECK(p.start());
}

// ---- a declared turnout runs on its driver and its pins ----

SCENARIO("a commanded turnout is worked through its M pin, and its state comes from its N and R pins") {
  Corporal p;
  p.config.time_locking_ms = 3000;
  CHECK(p.start());
  p.run(5000);  // startup time locking expires
  CHECK(p.state(k829) == "NORMAL (REVERSE)");
  CHECK(!p.host->hardware().asserted(kM));
  p.code("CHART 85973c19 (829NWS) 829RWS (827WLS) (828WGS) (828EGS) (828HS) (830WGS) (830EGS) (830HS) (1MCS)");
  p.run(100);
  CHECK(p.host->hardware().asserted(kM));           // the bit driver wrote the pin the file names
  CHECK(p.state(k829) == "(NORMAL) (REVERSE)");     // the machine behind the pin left its N contact
  p.run(2000);
  CHECK(p.state(k829) == "(NORMAL) REVERSE");
  CHECK(p.host->hardware().asserted("Corporal/0x21/B7"));  // R
  CHECK(!p.host->hardware().asserted("Corporal/0x21/B6")); // N
  CHECK(p.said(p.topic(k829, "event"), "FAULT") == 0);
}

SCENARIO("a commanded turnout found at REVERSE at start holds its pin from its first tick, and its points never leave") {
  Corporal p;
  p.config.initial.emplace_back(k829, "REVERSE");
  CHECK(p.start());
  p.run(10);
  CHECK(p.host->hardware().asserted(kM));
  p.run(5000);
  CHECK(p.state(k829) == "(NORMAL) REVERSE");
  CHECK(p.said(p.topic(k829, "state"), "(NORMAL) (REVERSE)") == 0);  // never in transit
  CHECK(p.said(p.topic(k829, "state"), "NORMAL (REVERSE)") == 0);    // never driven toward NORMAL
}

SCENARIO("a commanded turnout thrown by hand against a held motor pin: commanded again, and a machine that does not answer is FEEDBACK_UNCHANGED") {
  Corporal p;
  p.config.initial.emplace_back(k829, "REVERSE");
  p.config.time_locking_ms = 3000;
  CHECK(p.start());
  p.run(5000);  // the field unit has admitted the turnout (REVERSE is its demand), and startup time locking is over
  CHECK(p.host->simulate(k829, "NORMAL"));
  p.run(500);
  CHECK(p.said(p.topic(k829, "state"), "NORMAL (REVERSE)") == 1);  // the truth is reported at once
  CHECK(p.said(p.topic(k829, "cmd"), "(NORMAL) REVERSE") == 1);    // and the field unit says REVERSE again
  CHECK(p.host->hardware().asserted(kM));  // the pin never left REVERSE: this simulated machine stays where the hand put it
  p.run(33000);
  CHECK(p.said(p.topic(k829, "event"), "FAULT FEEDBACK_UNCHANGED") == 1);
  CHECK(p.said(p.topic(k829, "event"), "FAULT FEEDBACK_UNCOMMANDED") == 0);
}

SCENARIO("a turnout declared with no motor pin is only read: found reversed it reports, and no fault is ever raised") {
  Corporal p;
  p.decl("Corporal:827").pins.erase(p.decl("Corporal:827").pins.begin());  // no M
  p.decl("Corporal:827").nv.pop_back();                                    // and so no drive mode
  p.config.initial.emplace_back(k827, "REVERSE");
  CHECK(p.start());
  p.run(40000);  // past the 30 s feedback watchdog
  CHECK(p.state(k827) == "(NORMAL) REVERSE");
  CHECK(p.said(p.topic(k827, "event"), "FAULT") == 0);
  p.command(k827, "NORMAL (REVERSE)");  // nothing can move it
  p.run(40000);
  CHECK(p.state(k827) == "(NORMAL) REVERSE");
  CHECK(p.said(p.topic(k827, "event"), "FAULT") == 0);
}

SCENARIO("the chip a turnout is on stops answering: UNKNOWN and HW_ERROR; when it answers the state returns by itself") {
  Corporal p;
  CHECK(p.start());
  p.run(500);
  CHECK(p.host->hardware().setAnswering("Corporal/0x21", false));
  p.run(500);
  CHECK(p.state(k829) == "NORMAL REVERSE");  // UNKNOWN
  CHECK(p.said(p.topic(k829, "event"), "FAULT HW_ERROR") == 1);
  CHECK(p.state("turnout/Corporal:827D") == "NORMAL (REVERSE)");  // not on that chip
  p.host->hardware().setAnswering("Corporal/0x21", true);
  p.run(500);
  CHECK(p.state(k829) == "NORMAL (REVERSE)");
}

// ---- a servo ----

namespace {
const char* kServo = "Corporal/0x50/A1";
// 829 worked by a servo on a servo board, its point contacts where they were.
void onServo(Corporal& p) {
  p.spec.chips.push_back({"Corporal", "0x50", "PCA9685", "servo"});
  p.decl("Corporal:829").driver = "servo";
  p.decl("Corporal:829").pins[0].ref = kServo;
  p.config.time_locking_ms = 3000;
}
uint16_t shaft(Corporal& p) {
  station::Hardware::Servo s;
  return p.host->hardware().servo(kServo, s) ? s.board->shaft(s.index) : 0;
}
const char* k829Reverse = "CHART 85973c19 (829NWS) 829RWS (827WLS) (828WGS) (828EGS) (828HS) (830WGS) (830EGS) (830HS) (1MCS)";
}  // namespace

SCENARIO("a turnout declared on the servo driver: its shaft is ramped to the saved position, and its state comes from its N and R pins") {
  Corporal p;
  onServo(p);
  CHECK(p.start());
  p.run(5000);
  CHECK(p.state(k829) == "NORMAL (REVERSE)" && shaft(p) == 2500);
  p.code(k829Reverse);
  p.run(500);
  CHECK(p.state(k829) == "(NORMAL) (REVERSE)");  // the linkage left the N contact
  CHECK(shaft(p) > 2500 && shaft(p) < 7500);     // on the ramp
  p.run(3000);
  CHECK(p.state(k829) == "(NORMAL) REVERSE" && shaft(p) == 7500);
  CHECK(p.host->hardware().asserted("Corporal/0x21/B7") && !p.host->hardware().asserted("Corporal/0x21/B6"));
  CHECK(p.said(p.topic(k829, "event"), "FAULT") == 0);
}

SCENARIO("a servo that is jammed never reports the end: the field unit repeats its command three times and gives up") {
  Corporal p;
  onServo(p);
  CHECK(p.start());
  p.run(5000);
  station::Hardware::Servo s;
  CHECK(p.host->hardware().servo(kServo, s));
  s.board->jam(s.index, true);
  p.code(k829Reverse);
  p.run(40000);
  CHECK(p.state(k829) == "NORMAL (REVERSE)" && shaft(p) == 2500);  // it never left
  CHECK(p.said(p.topic(k829, "cmd"), "(NORMAL) REVERSE") == 4);    // the command, and three repeats
  s.board->jam(s.index, false);
}

SCENARIO("refused: a servo with no channel, and a servo's channel on a chip that positions none") {
  Corporal p;
  p.decl("Corporal:829").driver = "servo";
  CHECK(p.refused("is on a MCP23017, which positions no servo"));
  Corporal q;
  onServo(q);
  q.decl("Corporal:829").pins.erase(q.decl("Corporal:829").pins.begin());
  CHECK(q.refused("the servo driver needs its servo's channel (M)"));
}

SCENARIO("refused: a servo on a PCA9685 of the LED driver flavor, or of no declared flavor (same IC, another board)") {
  Corporal p;
  onServo(p);
  p.spec.chips.back().flavor = "led";
  CHECK(p.refused("is on a PCA9685 that is an LED driver, not a servo driver"));
  Corporal q;
  onServo(q);
  q.spec.chips.back().flavor.clear();
  CHECK(q.refused("is on a PCA9685 that is not declared a servo driver"));
  Corporal r;
  r.spec.chips.push_back({"Corporal", "0x51", "MCP23017", "servo"});
  CHECK(r.refused("a MCP23017 has no flavor"));
}

// ---- what the factory refuses, before anything starts ----

SCENARIO("refused: a driver name that is not known for the kind of appliance") {
  Corporal p;
  p.decl("Corporal:829").driver = "stepper";
  CHECK(p.refused("no turnout driver is named stepper"));
  Corporal q;
  q.spec.appliances.push_back({"sensor", "Corporal:829T1", "bit", {{"OCC", "Corporal/0x21/B8"}}, {}});
  CHECK(q.refused("no sensor driver is named bit"));
}

SCENARIO("refused: a pin on a chip that is not declared, a pin the chip does not have, a chip that gives no bits") {
  Corporal p;
  p.decl("Corporal:829").pins[0].ref = "Corporal/0x29/B5";
  CHECK(p.refused("is on a chip that is not declared"));
  Corporal q;
  q.decl("Corporal:829").pins[0].ref = "Corporal/0x21/B9";
  CHECK(q.refused("a MCP23017 has no pin B9"));
  Corporal r;
  r.spec.chips.push_back({"Corporal", "0x50", "PCA9685", ""});
  r.decl("Corporal:829").pins[0].ref = "Corporal/0x50/A1";
  CHECK(r.refused("is on a PCA9685, which gives no bits"));
  Corporal s;
  s.spec.chips.push_back({"Corporal", "0x60", "TLC5947", ""});
  CHECK(s.refused("TLC5947 is not an IC this host knows"));
  Corporal u;
  u.spec.chips.push_back(u.spec.chips.front());
  CHECK(u.refused("is declared twice"));
}

SCENARIO("refused: a pin claimed twice, by another appliance or by the same one") {
  Corporal p;
  p.decl("Corporal:827").pins[1].ref = "Corporal/0x21/B6";  // 829's N
  CHECK(p.refused("Corporal/0x21/B6 is already claimed by turnout Corporal:827 N"));
  Corporal q;
  q.decl("Corporal:829").pins[2].ref = q.decl("Corporal:829").pins[1].ref;  // R on N's pin
  CHECK(q.refused("is already claimed by turnout Corporal:829 N"));
}

SCENARIO("refused: a pin key the driver does not know, a key bound twice, a bit driver with no pin, sim with pins") {
  Corporal p;
  p.decl("Corporal:829").pins.emplace_back("OCC", "Corporal/0x21/B8");
  CHECK(p.refused("the bit driver has no pin OCC"));
  Corporal q;
  q.decl("Corporal:829").pins.emplace_back("N", "Corporal/0x21/B8");
  CHECK(q.refused("pin N is bound twice"));
  Corporal r;
  r.decl("Corporal:827").pins.clear();
  r.decl("Corporal:827").nv.clear();
  CHECK(r.refused("the bit driver is bound to no pin"));
  Corporal s;
  s.decl("Corporal:827").driver = "sim";
  CHECK(s.refused("the sim driver takes no pins"));
}

SCENARIO("refused: provisioning the declared pins cannot honour") {
  Corporal p;
  p.decl("Corporal:829").pins.pop_back();  // R gone; feedback_bits is still 2
  CHECK(p.refused("turnout.feedback_bits is 2, and 1 feedback pins are bound"));
  Corporal q;
  q.decl("Corporal:827").pins.erase(q.decl("Corporal:827").pins.begin());  // no M pin, and still a drive mode
  CHECK(q.refused("turnout.motor_control is set, and no output pin (M) is bound"));
  Corporal r;
  r.decl("Corporal:829").pins.resize(1);  // M alone
  r.decl("Corporal:829").nv = {{"turnout.feedback_bits", "0"}, {"turnout.motor_control", "PULSED"}};
  CHECK(r.refused("one output cannot be PULSED with no feedback pin"));
  Corporal s;
  s.decl("Corporal:829").nv.push_back({"turnout.motor_control", "SOMETIMES"});
  CHECK(s.refused("cannot store turnout.motor_control=SOMETIMES"));
}

SCENARIO("allowed: one held output with no feedback pin, and an output nobody has yet said how to drive") {
  Corporal p;
  p.decl("Corporal:829").pins.resize(1);
  p.decl("Corporal:829").nv = {{"turnout.feedback_bits", "0"}, {"turnout.motor_control", "CONSTANT"}};
  CHECK(p.start());
  Corporal q;
  q.decl("Corporal:829").nv = {{"turnout.feedback_bits", "2"}};  // motor_control left UNSET: nothing is driven
  CHECK(q.start());
  q.run(500);
  q.command(k829, "(NORMAL) REVERSE");
  q.run(500);
  CHECK(!q.host->hardware().asserted(kM));
}

SCENARIO("refused: a declaration for an appliance the station does not have, and one declared twice in the file") {
  Corporal p;
  p.spec.appliances.push_back({"turnout", "Corporal:999", "sim", {}, {}});
  CHECK(p.refused("the station has no such appliance"));
  station::StationSpec spec;
  std::string error;
  const char* twice =
      "station X\nappliance turnout X:1 driver=sim pins=- nv=-\nappliance turnout X:1 driver=sim pins=- nv=-\n";
  CHECK(!station::parseStation(twice, spec, error) && error.find("is declared twice") != std::string::npos);
  CHECK(!station::parseStation("station X\nappliance turnout X:1 pins=- nv=-\n", spec, error));  // no driver
}

int main() { return codeline::scenario::run(); }
