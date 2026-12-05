// Appliance:TURNOUT: a motor or a pair of contacts connected the other way
// round. turnout.swap_command and turnout.swap_feedback exchange the roles of
// NORMAL and REVERSE between the appliance and its machine, so the installer
// connects things however they fall, sets the two swaps on the bench, and
// everything above works in the railroad's NORMAL and REVERSE.
//
// Each bench is TurnoutCore over BitTurnoutDriver on an I/O expander stand-in
// with a simulated two-output machine behind the pins. `motor_crossed` and
// `contacts_crossed` say how the installer connected that machine.
#include <memory>

#include "codeline/testing/TurnoutRig.h"
#include "scenario.h"

using namespace codeline;
using codeline::io::BitBank;
using codeline::testing::Recorder;
using Kind = SimulatedTurnoutMachine::Kind;

namespace {

constexpr uint32_t kTravel = 2000;
constexpr uint32_t kWatchdog = 30000;
constexpr size_t kRev = BitBank::B(5), kNorm = BitBank::B(4), kN = BitBank::B(6), kR = BitBank::B(7);

struct Bench {
  Bench(bool motor_crossed, bool contacts_crossed, bool with_contacts = true) {
    BitTurnoutPins pins;
    pins.reverse = &bank.pin(kRev);
    pins.normal = &bank.pin(kNorm);
    if (with_contacts) pins.n = &bank.pin(kN), pins.r = &bank.pin(kR);
    SimulatedTurnoutMachine::Wires wires;
    wires.reverse = &bank.wire(motor_crossed ? kNorm : kRev);
    wires.normal = &bank.wire(motor_crossed ? kRev : kNorm);
    wires.n = &bank.wire(contacts_crossed ? kR : kN);
    wires.r = &bank.wire(contacts_crossed ? kN : kR);
    machine = std::make_unique<SimulatedTurnoutMachine>(Kind::Stall, wires, kTravel);
    driver = std::make_unique<BitTurnoutDriver>(pins);
    nv.save("turnout.feedback_bits", with_contacts ? 2 : 0);
    nv.save("turnout.motor_control", static_cast<uint32_t>(MotorControl::Constant));
    core = std::make_unique<TurnoutCore>(*driver, nv);
    core->setObserver(&rec);
  }
  void tick(uint32_t now_ms) {
    machine->tick(now_ms);
    core->tick(now_ms);
  }
  void run(uint32_t from, uint32_t to, uint32_t step = 10) {
    for (uint32_t t = from + step; t <= to; t += step) tick(t);
  }
  // Throws to `end` and lets the machine finish; returns the time afterwards.
  uint32_t throwTo(TurnoutCommand end, uint32_t from) {
    core->setAlignment(end);
    run(from, from + 2 * kTravel);
    return from + 2 * kTravel;
  }
  void boot() {
    tick(0);
    rec.clear();
  }
  void swap(const char* path, bool on) {
    core->offline();
    core->setAttribute(path, SetOp::Assign, AttrValue::boolean(on));
    core->online();
  }
  uint32_t config(const char* path) {
    core->exportConfig();
    return rec.lastValue(EventKind::Config, path);
  }
  uint32_t attribute(const char* path) {
    core->exportAttributes();
    return rec.lastValue(EventKind::Attributes, path);
  }
  TurnoutState state() const { return core->state(); }
  SimPoints points() const { return machine->points(); }

  BitBank bank;
  std::unique_ptr<SimulatedTurnoutMachine> machine;
  std::unique_ptr<BitTurnoutDriver> driver;
  InMemoryNvStore nv;
  std::unique_ptr<TurnoutCore> core;
  Recorder rec;
};

}  // namespace

SCENARIO("a motor connected the other way round runs to the wrong end, and the contacts say so") {
  Bench b(true, false);
  b.boot();
  b.throwTo(TurnoutCommand::Reverse, 0);
  CHECK(b.points() == SimPoints::Normal);     // the machine went the other way
  CHECK(b.state() == TurnoutState::Normal);   // and the contacts, connected right, report where it is
}

SCENARIO("swap_command: a motor connected the other way round goes where the railroad's word says") {
  Bench b(true, false);
  b.boot();
  b.swap("turnout.swap_command", true);
  uint32_t t = b.throwTo(TurnoutCommand::Reverse, 0);
  CHECK(b.points() == SimPoints::Reverse);
  CHECK(b.state() == TurnoutState::Reverse);
  t = b.throwTo(TurnoutCommand::Normal, t);
  CHECK(b.points() == SimPoints::Normal);
  CHECK(b.state() == TurnoutState::Normal);
  b.run(t, t + kWatchdog + 200, 100);
  CHECK(b.rec.count(EventKind::Fault) == 0);
}

SCENARIO("swap_feedback: contacts connected the other way round report the end the points are at") {
  Bench b(false, true);
  b.boot();
  b.swap("turnout.swap_feedback", true);
  uint32_t t = b.throwTo(TurnoutCommand::Reverse, 0);
  CHECK(b.points() == SimPoints::Reverse);
  CHECK(b.state() == TurnoutState::Reverse);
  b.run(t, t + kWatchdog + 200, 100);
  CHECK(b.rec.count(EventKind::Fault) == 0);
}

SCENARIO("both connected the other way round: both swaps, and the turnout works in NORMAL and REVERSE") {
  Bench b(true, true);
  b.boot();
  b.swap("turnout.swap_command", true);
  b.swap("turnout.swap_feedback", true);
  uint32_t t = b.throwTo(TurnoutCommand::Reverse, 0);
  CHECK(b.points() == SimPoints::Reverse);
  CHECK(b.state() == TurnoutState::Reverse);
  t = b.throwTo(TurnoutCommand::Normal, t);
  CHECK(b.points() == SimPoints::Normal);
  CHECK(b.state() == TurnoutState::Normal);
  CHECK(b.rec.count(EventKind::Fault) == 0);
}

SCENARIO("setting swap_command acts at once: the points run to the end that was last commanded") {
  Bench b(true, false);
  b.boot();
  uint32_t t = b.throwTo(TurnoutCommand::Reverse, 0);  // the machine ran the wrong way
  CHECK(b.points() == SimPoints::Normal);
  b.core->offline();
  b.core->setAttribute("turnout.swap_command", SetOp::Assign, AttrValue::boolean(true));
  b.run(t, t + 2 * kTravel);                           // still OFFLINE: the maintainer watches the points
  CHECK(b.points() == SimPoints::Reverse);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.attribute("turnout.last_commanded") == static_cast<uint32_t>(TurnoutCommand::Reverse));
  b.rec.clear();
  b.run(t + 2 * kTravel, t + 2 * kTravel + kWatchdog + 200, 100);
  CHECK(b.rec.count(EventKind::Fault) == 0);
}

SCENARIO("setting swap_command on a turnout that was never commanded sends nothing") {
  Bench b(true, false);
  b.boot();
  b.swap("turnout.swap_command", true);
  b.run(0, 2 * kTravel);
  CHECK(b.driver->driveCount() == 0);
}

SCENARIO("setting swap_feedback changes the reported end at once, with no move") {
  Bench b(false, true);
  b.boot();
  b.throwTo(TurnoutCommand::Reverse, 0);
  CHECK(b.state() == TurnoutState::Normal);   // the crossed contacts name the wrong end
  b.swap("turnout.swap_feedback", true);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.points() == SimPoints::Reverse);
}

SCENARIO("the swaps can be written only OFFLINE") {
  Bench b(true, true);
  b.boot();
  b.core->setAttribute("turnout.swap_command", SetOp::Assign, AttrValue::boolean(true));
  b.core->setAttribute("turnout.swap_feedback", SetOp::Assign, AttrValue::boolean(true));
  CHECK(b.config("turnout.swap_command") == 0);
  CHECK(b.config("turnout.swap_feedback") == 0);
}

SCENARIO("swap_feedback exists only where the feedback comes from contacts") {
  Bench b(false, false, false);
  b.boot();
  CHECK(b.config("turnout.swap_command") == 0);
  CHECK(b.config("turnout.swap_feedback") == UINT32_MAX);
}

// Which route through a switch is NORMAL is a functional choice, so every
// turnout with a motor has swap_command, whatever moves its points. A driver
// that supplies its feedback from its own belief names the end it was told,
// and the appliance exchanges that feedback together with the command.
SCENARIO("swap_command on a turnout whose driver reports its own position: NORMAL is the machine's other end") {
  SimulatedTurnoutDriver driver(kTravel);  // its machine starts at its own NORMAL end
  InMemoryNvStore nv;
  nv.save("turnout.feedback_bits", 2);
  TurnoutCore core(driver, nv);
  Recorder rec;
  core.setObserver(&rec);
  core.tick(0);
  core.exportConfig();
  CHECK(rec.lastValue(EventKind::Config, "turnout.swap_command") == 0);
  CHECK(rec.lastValue(EventKind::Config, "turnout.swap_feedback") == UINT32_MAX);
  core.setAlignment(TurnoutCommand::Normal);
  CHECK(driver.points() == SimPoints::Normal);
  core.offline();
  core.setAttribute("turnout.swap_command", SetOp::Assign, AttrValue::boolean(true));
  for (uint32_t t = 10; t <= 2 * kTravel; t += 10) driver.tick(t), core.tick(t);
  core.online();
  CHECK(driver.points() == SimPoints::Reverse);            // the machine's other end
  CHECK(core.state() == TurnoutState::Normal);             // and the railroad's NORMAL
  CHECK(rec.count(EventKind::Fault) == 0);
}

SCENARIO("a turnout with no motor has no swap_command") {
  BitBank bank;
  BitTurnoutPins pins;
  pins.n = &bank.pin(kN), pins.r = &bank.pin(kR);
  BitTurnoutDriver driver(pins);
  InMemoryNvStore nv;
  nv.save("turnout.feedback_bits", 2);
  TurnoutCore core(driver, nv);
  Recorder rec;
  core.setObserver(&rec);
  core.tick(0);
  core.exportConfig();
  CHECK(rec.lastValue(EventKind::Config, "turnout.swap_command") == UINT32_MAX);
  CHECK(rec.lastValue(EventKind::Config, "turnout.swap_feedback") == 0);
}

int main() { return codeline::scenario::run(); }
