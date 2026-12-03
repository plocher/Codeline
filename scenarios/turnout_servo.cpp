// Appliance:TURNOUT over the servo driver: the ramp between two saved
// positions, Cluster:POSITION (present only on a turnout with a positioning
// actuator), what happens after arrival, a restart, bench work, and what a
// board that measures current adds.
//
// Each bench is TurnoutCore over ServoTurnoutDriver on one channel of a
// simulated servo board. Time moves only through tick(now_ms).
#include <memory>

#include "codeline/drivers/ServoTurnoutDriver.h"
#include "codeline/io/BitBank.h"
#include "codeline/sim/SimulatedServoBoard.h"
#include "codeline/testing/TurnoutRig.h"
#include "scenario.h"

using namespace codeline;
using codeline::testing::Recorder;

namespace {

constexpr uint32_t kTravel = 2000;     // 25.00 % to 75.00 % at 25.00 % per second
constexpr uint32_t kWatchdog = 30000;  // turnout.watchdog_ms default
constexpr uint16_t kNormal = 2500, kReverse = 7500;
constexpr uint32_t kHold = static_cast<uint32_t>(IdlePower::Hold);
constexpr uint32_t kNeverCommanded = static_cast<uint32_t>(TurnoutCommand::Unchanged);

struct Bench {
  explicit Bench(SimulatedServoBoard& b, size_t ch = 0, io::IBitIn* n = nullptr, io::IBitIn* r = nullptr)
      : board(b), channel(ch) {
    pins.servo = &board.channel(ch);
    pins.n = n;
    pins.r = r;
    nv.save("turnout.feedback_bits", 2);  // both ends, from the ramp or from the bound bits
    start();
  }

  // (Re)creates the driver and the core over what survives power-off: the
  // board's servos and the stored values.
  void start() {
    core.reset();
    driver = std::make_unique<ServoTurnoutDriver>(pins);
    core = std::make_unique<TurnoutCore>(*driver, nv);
    core->setObserver(&rec);
  }
  void powerCycle(uint32_t now_ms) {
    board.channel(channel).detach();  // no signal while the processor is off
    start();
    rec.clear();
    tick(now_ms);
  }

  void tick(uint32_t now_ms) { core->tick(now_ms); }
  void run(uint32_t from, uint32_t to, uint32_t step = 10) {
    for (uint32_t t = from + step; t <= to; t += step) tick(t);
  }
  void boot() {
    tick(0);
    rec.clear();
  }
  TurnoutState state() const { return core->state(); }
  uint16_t shaft() const { return board.shaft(channel); }
  bool driven() const { return board.driven(channel); }
  uint32_t attribute(const char* path) {
    core->exportAttributes();
    return rec.lastValue(EventKind::Attributes, path);
  }
  uint32_t config(const char* path) {
    core->exportConfig();
    return rec.lastValue(EventKind::Config, path);
  }
  void set(const char* path, uint32_t raw) { core->setAttribute(path, SetOp::Assign, AttrValue::number(raw)); }

  SimulatedServoBoard& board;
  size_t channel;
  ServoTurnoutPins pins;
  InMemoryNvStore nv;
  std::unique_ptr<ServoTurnoutDriver> driver;
  std::unique_ptr<TurnoutCore> core;
  Recorder rec;
};

}  // namespace

// ---- what a servo turnout is ----------------------------------------------

SCENARIO("a servo turnout has Cluster:POSITION and no drive mode; a simulated turnout has neither") {
  SimulatedServoBoard board;
  Bench b(board);
  b.boot();
  CHECK(b.config("position.normal") == kNormal);
  CHECK(b.config("position.reverse") == kReverse);
  CHECK(b.config("position.speed") == 2500);
  CHECK(b.config("position.idle_power") == static_cast<uint32_t>(IdlePower::Detach));  // the default: released after arrival
  CHECK(b.config("turnout.motor_control") == UINT32_MAX);  // that question is for coils
  CHECK(b.config("turnout.pulse") == UINT32_MAX);
  CHECK(b.attribute("position.current") != UINT32_MAX);
  CHECK(b.attribute("turnout.motor") == 1);
  CHECK(b.attribute("turnout.feedback_supplied") == static_cast<uint32_t>(FeedbackSupplied::Both));  // from its ramp
  CHECK(b.rec.count(EventKind::Fault) == 0);  // nothing to be told: the default is the harmless one

  codeline::testing::DirectRig sim;
  Recorder rec;
  sim.turnout().setObserver(&rec);
  sim.tick(0);
  sim.turnout().exportConfig();
  CHECK(rec.lastValue(EventKind::Config, "position.normal") == UINT32_MAX);
  sim.turnout().exportAttributes();
  CHECK(rec.lastValue(EventKind::Attributes, "position.current") == UINT32_MAX);
}

SCENARIO("new from the factory a servo turnout is UNKNOWN and drives nothing") {
  SimulatedServoBoard board;
  Bench b(board);
  b.tick(0);
  CHECK(b.rec.timeline == "UNKNOWN Config ");
  CHECK(!b.driven());
  CHECK(board.writes(0) == 0);
  CHECK(b.attribute("turnout.last_commanded") == kNeverCommanded);
}

// ---- the ramp ---------------------------------------------------------------

SCENARIO("a throw ramps the shaft to the saved position, reports the end on arrival, and then releases the servo") {
  SimulatedServoBoard board;
  Bench b(board);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.tick(10);
  CHECK(b.state() == TurnoutState::InTransit);
  CHECK(b.driven());
  uint16_t last = 0;
  bool monotonic = true;
  for (uint32_t t = 20; t <= kTravel - 20; t += 10) {
    b.tick(t);
    monotonic &= b.shaft() >= last;
    last = b.shaft();
  }
  CHECK(monotonic);
  CHECK(last > kNormal && last < kReverse);  // on its way, not there
  CHECK(b.state() == TurnoutState::InTransit);
  b.run(kTravel - 20, kTravel + 20);
  CHECK(b.shaft() == kReverse);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(!b.driven());  // DETACH: no whine, no heat; the gear train holds
  b.run(kTravel + 20, kTravel + 2 * kWatchdog, 100);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.rec.count(EventKind::Fault) == 0);
  CHECK(b.attribute("position.current") == kReverse);
}

SCENARIO("the first move from an unknown position is never reported early: it is ramped as from the far end") {
  SimulatedServoBoard board;
  board.forceShaft(0, kReverse);  // the servo happens to be at REVERSE already; nobody knows
  Bench b(board);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel / 2);
  CHECK(b.state() == TurnoutState::InTransit);
  b.run(kTravel / 2, kTravel + 20);
  CHECK(b.state() == TurnoutState::Reverse);
}

SCENARIO("position.speed sets the ramp: twice the speed, half the time") {
  SimulatedServoBoard board;
  Bench b(board);
  b.nv.save("position.speed", 5000);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel / 2 - 20);
  CHECK(b.state() == TurnoutState::InTransit);
  b.run(kTravel / 2 - 20, kTravel / 2 + 20);
  CHECK(b.state() == TurnoutState::Reverse);
}

SCENARIO("position.idle_power HOLD keeps the servo driven after arrival") {
  SimulatedServoBoard board;
  Bench b(board);
  b.nv.save("position.idle_power", kHold);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel + 500);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.driven());
}

SCENARIO("a new command during the ramp turns it round from where it is") {
  SimulatedServoBoard board;
  Bench b(board);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel + 20);
  b.core->setAlignment(TurnoutCommand::Normal);
  b.run(kTravel + 20, kTravel + 20 + kTravel / 2);
  const uint16_t mid = b.shaft();
  CHECK(mid > kNormal && mid < kReverse);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(kTravel + 20 + kTravel / 2, kTravel + 20 + kTravel / 2 + 100);
  CHECK(b.shaft() > mid);  // from the middle, not from an end
  b.run(kTravel + 20 + kTravel / 2 + 100, 3 * kTravel);
  CHECK(b.state() == TurnoutState::Reverse);
}

// ---- restart: where it was left ---------------------------------------------

SCENARIO("a servo turnout left at REVERSE restarts at REVERSE, and a released servo is not driven again") {
  SimulatedServoBoard board;
  Bench b(board);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel + 20);
  const uint32_t writes = board.writes(0);
  b.powerCycle(kTravel + 100);
  CHECK(b.rec.timeline == "REVERSE Config ");  // the remembered end, at once
  CHECK(!b.driven());                          // DETACH: left limp, where it was left
  CHECK(board.writes(0) == writes);            // nothing was written: a restart moves nothing
  CHECK(b.shaft() == kReverse);
  b.core->setAlignment(TurnoutCommand::Normal);  // and the driver knows where it starts from
  b.run(kTravel + 100, kTravel + 100 + kTravel / 2);
  CHECK(b.shaft() > kNormal && b.shaft() < kReverse);
}

SCENARIO("with HOLD a servo turnout that restarts is driven again at the remembered end") {
  SimulatedServoBoard board;
  Bench b(board);
  b.nv.save("position.idle_power", kHold);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel + 20);
  b.powerCycle(kTravel + 100);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.driven());
  CHECK(b.shaft() == kReverse);
}

// ---- bench work: finding the two ends ---------------------------------------

SCENARIO("OFFLINE, position.current puts the shaft where the maintainer wants it, and a saved position is used from then on") {
  SimulatedServoBoard board;
  Bench b(board);
  b.boot();
  b.set("position.current", 4000);
  CHECK(board.writes(0) == 0);  // ONLINE: ignored
  b.core->offline();
  b.set("position.current", 4000);
  CHECK(b.shaft() == 4000);
  b.core->setAttribute("position.current", SetOp::Increment, AttrValue::number(100));  // nudge by 1.00 %
  CHECK(b.shaft() == 4100);
  b.core->setAttribute("position.current", SetOp::Decrement, AttrValue::number(50));
  CHECK(b.shaft() == 4050);
  b.tick(10);
  CHECK(b.state() == TurnoutState::Unknown);  // at neither saved end, and never commanded
  b.set("position.normal", 4050);             // written from what was observed
  CHECK(b.config("position.normal") == 4050);
  b.run(10, 2 * kWatchdog, 100);
  CHECK(b.rec.count(EventKind::Fault) == 0);  // bench work is not a fault
  b.core->online();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(2 * kWatchdog, 2 * kWatchdog + 2 * kTravel);
  CHECK(b.state() == TurnoutState::Reverse);
  b.core->setAlignment(TurnoutCommand::Normal);
  b.run(2 * kWatchdog + 2 * kTravel, 2 * kWatchdog + 4 * kTravel);
  CHECK(b.state() == TurnoutState::Normal);
  CHECK(b.shaft() == 4050);  // the saved position
}

SCENARIO("a nudge after a command leaves the turnout at neither end, without a fault, until it is commanded again") {
  SimulatedServoBoard board;
  Bench b(board);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel + 20);
  b.core->offline();
  b.set("position.current", 6000);
  b.run(kTravel + 20, kTravel + 2 * kWatchdog, 100);
  CHECK(b.state() == TurnoutState::Unknown);
  CHECK(b.rec.count(EventKind::Fault) == 0);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(kTravel + 2 * kWatchdog, kTravel + 2 * kWatchdog + kTravel);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.shaft() == kReverse);
}

// ---- a board that measures current ------------------------------------------

SCENARIO("on a board that measures current a jammed servo raises STALL once and is never reported as arrived") {
  SimulatedServoBoard board(true);
  Bench b(board);
  b.boot();
  board.jam(0, true);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel + 500);
  CHECK(b.rec.count(EventKind::Fault) == 1);
  CHECK(b.rec.last(EventKind::Fault)->fault == FaultType::Stall);
  CHECK(b.state() == TurnoutState::InTransit);  // the ramp has run out, the shaft has not moved
  b.core->offline();
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 1);  // still jammed
  board.jam(0, false);
  b.run(kTravel + 500, kTravel + 600);
  CHECK(b.state() == TurnoutState::Reverse);
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 0);
}

SCENARIO("on a plain board a jam cannot be seen: the ramp is all the driver knows") {
  SimulatedServoBoard board(false);
  Bench b(board);
  b.boot();
  board.jam(0, true);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel + 500);
  CHECK(b.state() == TurnoutState::Reverse);  // believed
  CHECK(b.shaft() != kReverse);               // and not true: only real point contacts would tell
  CHECK(b.rec.count(EventKind::Fault) == 0);
}

SCENARIO("with a point contact bound, the ramp is not believed: REVERSE is reported only when the contact says so") {
  SimulatedServoBoard board(false);
  io::BitBank bank;
  Bench b(board, 0, &bank.pin(0), &bank.pin(1));
  bank.wire(0).write(true);  // the Normal contact is closed
  b.tick(0);
  CHECK(b.state() == TurnoutState::Normal);
  CHECK(b.attribute("turnout.feedback_supplied") == static_cast<uint32_t>(FeedbackSupplied::Both));
  board.jam(0, true);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel + 500);
  CHECK(b.state() == TurnoutState::Normal);  // the contact speaks, and it says the points did not leave
  board.jam(0, false);
  bank.wire(0).write(false);
  bank.wire(1).write(true);
  b.tick(kTravel + 510);
  CHECK(b.state() == TurnoutState::Reverse);
}

SCENARIO("one jammed servo does not hold up another on the same board") {
  SimulatedServoBoard board(true);
  Bench a(board, 0), b(board, 1);
  a.boot();
  b.boot();
  board.jam(0, true);
  a.core->setAlignment(TurnoutCommand::Reverse);
  b.core->setAlignment(TurnoutCommand::Reverse);
  for (uint32_t t = 10; t <= kTravel + 100; t += 10) {
    a.tick(t);
    b.tick(t);
  }
  CHECK(a.state() == TurnoutState::InTransit);
  CHECK(a.rec.last(EventKind::Fault) && a.rec.last(EventKind::Fault)->fault == FaultType::Stall);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.rec.count(EventKind::Fault) == 0);
}

// ---- nothing answers --------------------------------------------------------

SCENARIO("an empty channel on a board that measures current: nothing has ever answered, CONFIG_ERROR") {
  SimulatedServoBoard board(true);
  board.unplug(0, true);
  Bench b(board);
  b.tick(0);
  CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::ConfigError);
  CHECK(b.state() == TurnoutState::Unknown);
}

SCENARIO("a servo unplugged while running: HW_ERROR, UNKNOWN, and a maintainer clears it once it is back") {
  SimulatedServoBoard board(true);
  Bench b(board);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kTravel + 20);
  b.rec.clear();
  board.unplug(0, true);
  b.tick(kTravel + 30);
  CHECK(b.rec.timeline == "Fault UNKNOWN ");
  CHECK(b.rec.last(EventKind::Fault)->fault == FaultType::HwError);
  board.unplug(0, false);
  b.tick(kTravel + 40);
  CHECK(b.state() == TurnoutState::Reverse);
  b.core->offline();
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 0);
}

SCENARIO("a servo board that stops answering: HW_ERROR on its own bus, a condition on a remote node") {
  {
    SimulatedServoBoard board;
    Bench b(board);
    b.boot();
    board.setAnswering(false);
    b.tick(10);
    CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::HwError);
    CHECK(b.attribute("maintenance.remote_io") == UINT32_MAX);
  }
  {
    SimulatedServoBoard board;
    board.setProxy(true);
    Bench b(board);
    b.boot();
    b.core->setAlignment(TurnoutCommand::Reverse);
    b.run(0, kTravel + 20);
    board.setAnswering(false);
    b.tick(kTravel + 30);
    CHECK(b.state() == TurnoutState::Unknown);
    CHECK(b.rec.count(EventKind::Fault) == 0);
    CHECK(b.attribute("maintenance.remote_io") == static_cast<uint32_t>(RemoteIo::NotResponding));
    b.core->setAlignment(TurnoutCommand::Normal);  // sent all the same
    b.run(kTravel + 30, 2 * kTravel + 100);
    CHECK(b.shaft() == kReverse);  // the board has not seen it
    board.setAnswering(true);  // a released servo has no position in the board's image: the driver makes the move again
    b.run(2 * kTravel + 100, 2 * kTravel + 200);
    CHECK(b.state() == TurnoutState::Unknown);  // on its way: nothing proves an end yet
    CHECK(b.driver->moving());
    b.run(2 * kTravel + 200, 3 * kTravel + 200);
    CHECK(b.shaft() == kNormal);
    CHECK(b.state() == TurnoutState::Normal);
    CHECK(b.rec.count(EventKind::Fault) == 0);
    CHECK(b.attribute("maintenance.remote_io") == static_cast<uint32_t>(RemoteIo::Ok));
  }
}

int main() { return codeline::scenario::run(); }
