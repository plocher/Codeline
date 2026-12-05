// Appliance:TURNOUT over the bit driver: what turnout.feedback_bits means,
// what the driver states about itself, the transit watchdog, held and pulsed
// drive, a monitored hand-thrown switch, and a source that stops answering.
//
// Each bench is TurnoutCore over BitTurnoutDriver on an I/O expander stand-in,
// with a simulated machine on the far side of the pins. Time moves only
// through tick(now_ms). The same driver on a C/MRI node image is at the end.
#include <memory>

#include "codeline/testing/TurnoutRig.h"
#include "scenario.h"

using namespace codeline;
using codeline::io::BitBank;
using codeline::testing::Recorder;
using Kind = SimulatedTurnoutMachine::Kind;
using Points = SimPoints;

namespace {

constexpr uint32_t kTravel = 2000;     // the machine's point travel
constexpr uint32_t kFaked = 1000;      // turnout.sim_transit_ms default
constexpr uint32_t kWatchdog = 30000;  // turnout.watchdog_ms default

constexpr size_t kRev = BitBank::B(5), kNorm = BitBank::B(4), kN = BitBank::B(6), kR = BitBank::B(7);

struct Bench {
  // outputs: 0 (no motor), 1 (the M bit) or 2 (one per direction).
  // machine_r false: the R contact's wire is broken; the driver still has the bit.
  // drive: what turnout.motor_control is provisioned with (UNSET: left at the factory setting).
  Bench(int outputs, bool n, bool r, Kind kind, uint32_t bits, bool machine_r = true,
        MotorControl drive = MotorControl::Constant) {
    BitTurnoutPins pins;
    SimulatedTurnoutMachine::Wires wires;
    if (outputs >= 1) pins.reverse = &bank.pin(kRev), wires.reverse = &bank.wire(kRev);
    if (outputs == 2) pins.normal = &bank.pin(kNorm), wires.normal = &bank.wire(kNorm);
    if (n) pins.n = &bank.pin(kN);
    if (r) pins.r = &bank.pin(kR);
    wires.n = &bank.wire(kN);
    if (machine_r) wires.r = &bank.wire(kR);
    machine = std::make_unique<SimulatedTurnoutMachine>(kind, wires, kTravel);
    pins_ = pins;
    driver = std::make_unique<BitTurnoutDriver>(pins);
    nv.save("turnout.feedback_bits", bits);
    // Held drive is something a person writes down: the factory setting is UNSET.
    if (outputs > 0 && drive != MotorControl::Unset) nv.save("turnout.motor_control", static_cast<uint32_t>(drive));
    core = std::make_unique<TurnoutCore>(*driver, nv);
    core->setObserver(&rec);
  }

  void tick(uint32_t now_ms) {
    machine->tick(now_ms);
    core->tick(now_ms);
  }
  // Ticks every `step` ms from the tick after `from` up to and including `to`.
  void run(uint32_t from, uint32_t to, uint32_t step = 10) {
    for (uint32_t t = from + step; t <= to; t += step) tick(t);
  }
  void boot() {
    tick(0);
    rec.clear();
  }
  // The field unit loses power at `off_ms` and its code runs again `gap_ms`
  // later. Its output pins are not asserted in between, as hardware powers
  // up; the machine and its points live on. What was stored (nv) survives.
  void powerCycle(uint32_t off_ms, uint32_t gap_ms) {
    if (pins_.reverse) pins_.reverse->write(false);
    if (pins_.normal) pins_.normal->write(false);
    core.reset();
    driver.reset();
    for (uint32_t t = off_ms; t <= off_ms + gap_ms; t += 10) machine->tick(t);
    driver = std::make_unique<BitTurnoutDriver>(pins_);
    core = std::make_unique<TurnoutCore>(*driver, nv);
    core->setObserver(&rec);
    rec.clear();
    tick(off_ms + gap_ms);
  }
  TurnoutState state() const { return core->state(); }
  bool drivesReverse() { return bank.wire(kRev).read(); }
  bool drivesNormal() { return bank.wire(kNorm).read(); }
  uint32_t attribute(const char* path) {
    core->exportAttributes();
    return rec.lastValue(EventKind::Attributes, path);
  }
  uint32_t config(const char* path) {
    core->exportConfig();
    return rec.lastValue(EventKind::Config, path);
  }
  void set(const char* path, AttrValue v) { core->setAttribute(path, SetOp::Assign, v); }

  BitBank bank;
  BitTurnoutPins pins_;
  std::unique_ptr<SimulatedTurnoutMachine> machine;
  std::unique_ptr<BitTurnoutDriver> driver;
  InMemoryNvStore nv;
  std::unique_ptr<TurnoutCore> core;
  Recorder rec;
};

}  // namespace

// ---- what the driver states about itself --------------------------------

SCENARIO("a turnout shows whether it has a motor and which feedback bits its driver supplies") {
  Bench both(1, true, true, Kind::Stall, 2);
  both.boot();
  CHECK(both.attribute("turnout.motor") == 1);
  CHECK(both.attribute("turnout.feedback_supplied") == static_cast<uint32_t>(FeedbackSupplied::Both));

  Bench reverse_only(1, false, true, Kind::Stall, 1);
  reverse_only.boot();
  CHECK(reverse_only.attribute("turnout.feedback_supplied") == static_cast<uint32_t>(FeedbackSupplied::Reverse));

  Bench none(1, false, false, Kind::Stall, 0);
  none.boot();
  CHECK(none.attribute("turnout.feedback_supplied") == static_cast<uint32_t>(FeedbackSupplied::None));
}

SCENARIO("the driver's facts are read-only") {
  Bench b(1, true, true, Kind::Stall, 2);
  b.boot();
  b.core->offline();
  b.rec.clear();
  b.set("turnout.motor", AttrValue::boolean(false));
  b.set("turnout.feedback_supplied", AttrValue::enumerator(FeedbackSupplied::None));
  CHECK(b.rec.events.empty());
  CHECK(b.attribute("turnout.motor") == 1);
}

// ---- feedback_bits: how much the core fakes -------------------------------

SCENARIO("0 bits: the core fakes both ends, and nothing is known before the first command") {
  Bench b(1, false, false, Kind::Stall, 0);
  b.tick(0);
  CHECK(b.rec.timeline == "UNKNOWN Config ");  // never told, and nothing to read
  b.rec.clear();
  b.core->setAlignment(TurnoutCommand::Reverse);
  CHECK(b.drivesReverse());  // one output: asserted means REVERSE
  b.run(0, kFaked - 10);
  CHECK(b.state() == TurnoutState::InTransit);
  b.tick(kFaked);
  CHECK(b.state() == TurnoutState::Reverse);  // faked: the points are still moving
  CHECK(b.machine->points() == Points::Between);
  b.core->setAlignment(TurnoutCommand::Normal);
  CHECK(!b.drivesReverse());
  b.run(kFaked, 2 * kFaked);
  CHECK(b.state() == TurnoutState::Normal);
}

SCENARIO("0 bits: there is nothing to watch, so a dead machine raises no fault") {
  Bench b(1, false, false, Kind::Stall, 0);
  b.boot();
  b.machine->jam(true);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kWatchdog, 100);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.rec.count(EventKind::Fault) == 0);
}

SCENARIO("1 bit at the Normal end: NORMAL is the bit, REVERSE is faked") {
  Bench b(1, true, false, Kind::Stall, 1);
  b.tick(0);
  CHECK(b.rec.timeline == "NORMAL Config ");
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.tick(10);
  CHECK(b.state() == TurnoutState::InTransit);  // the Normal contact opened
  b.run(10, kFaked - 10);
  CHECK(b.state() == TurnoutState::InTransit);
  b.tick(kFaked);
  CHECK(b.state() == TurnoutState::Reverse);  // faked
  b.run(kFaked, kTravel);
  b.core->setAlignment(TurnoutCommand::Normal);
  b.run(kTravel, 2 * kTravel - 10);
  CHECK(b.state() == TurnoutState::InTransit);  // not faked: it waits for the contact
  b.tick(2 * kTravel);
  CHECK(b.state() == TurnoutState::Normal);
}

SCENARIO("1 bit at the Reverse end: REVERSE is the bit, NORMAL is faked") {
  Bench b(1, false, true, Kind::Stall, 1);
  b.tick(0);
  // The Reverse bit is not asserted, and nothing has been faked yet.
  CHECK(b.rec.timeline == "UNKNOWN Config ");
  b.core->setAlignment(TurnoutCommand::Normal);
  b.run(0, kFaked);
  CHECK(b.state() == TurnoutState::Normal);  // faked
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(kFaked, kFaked + kTravel - 10);
  CHECK(b.state() == TurnoutState::InTransit);
  b.tick(kFaked + kTravel);
  CHECK(b.state() == TurnoutState::Reverse);  // the contact closed
}

SCENARIO("1 bit at the Reverse end never reports NORMAL while the points leave NORMAL") {
  Bench b(1, false, true, Kind::Stall, 1);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Normal);
  b.run(0, kFaked);
  b.rec.clear();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(kFaked, kFaked + kTravel);
  // IN_TRANSIT for the whole travel, then REVERSE. An inverted Reverse contact
  // used as a Normal bit would have said NORMAL all the way.
  CHECK(b.rec.timeline == "IN_TRANSIT REVERSE ");
  b.rec.clear();
  b.core->setAlignment(TurnoutCommand::Normal);
  b.tick(kFaked + kTravel + 10);
  CHECK(b.state() == TurnoutState::InTransit);  // the Reverse contact opened: not NORMAL yet
  b.run(kFaked + kTravel + 10, 2 * kFaked + kTravel);
  CHECK(b.rec.timeline == "IN_TRANSIT NORMAL ");
}

SCENARIO("with both bits supplied, 1 bit uses the Normal bit") {
  Bench b(1, true, true, Kind::Stall, 1);
  b.boot();
  CHECK(b.state() == TurnoutState::Normal);
  b.machine->handThrow(Points::Reverse);
  b.tick(10);
  // The Reverse bit is asserted, but the setting takes one bit and that is Normal.
  CHECK(b.state() == TurnoutState::InTransit);
}

SCENARIO("a setting that asks for more bits than the driver supplies is refused at restart") {
  Bench b(1, true, false, Kind::Stall, 2);  // one bit bound, two asked for
  b.tick(0);
  CHECK(b.rec.timeline == "Fault UNKNOWN Config ");
  CHECK(b.rec.last(EventKind::Fault)->fault == FaultType::ConfigError);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  CHECK(b.state() == TurnoutState::Unknown);  // nothing is proven while misconfigured, and nothing is said to move
  b.core->offline();
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 1);  // the setting is still wrong
  b.set("turnout.feedback_bits", AttrValue::number(1));
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 0);
  b.rec.clear();
  b.core->online();
  CHECK(b.rec.count(EventKind::Fault) == 0);
  b.core->setAlignment(TurnoutCommand::Normal);
  b.run(2 * kTravel, 4 * kTravel);
  CHECK(b.state() == TurnoutState::Normal);
}

// ---- the transit watchdog -------------------------------------------------

SCENARIO("a jammed machine is IN_TRANSIT for watchdog_ms, then UNKNOWN with FEEDBACK_INCOMPLETE raised once") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.machine->jam(true);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kWatchdog - 100, 100);
  CHECK(b.rec.count(EventKind::Fault) == 0);
  CHECK(b.state() == TurnoutState::InTransit);
  b.rec.clear();
  b.tick(kWatchdog);
  CHECK(b.rec.timeline == "UNKNOWN Fault ");  // "moving" is no longer believed
  CHECK(b.rec.last(EventKind::Fault)->fault == FaultType::FeedbackIncomplete);  // N opened, R never closed
  b.run(kWatchdog, 2 * kWatchdog, 100);
  CHECK(b.rec.count(EventKind::Fault) == 1);  // once per episode
  CHECK(b.state() == TurnoutState::Unknown);
  CHECK(b.attribute("maintenance.faulted") == 1);
}

SCENARIO("a feedback fault is cleared only once the points have arrived") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.machine->jam(true);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kWatchdog, 100);
  b.core->offline();
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 1);  // still not arrived
  b.machine->jam(false);
  b.tick(kWatchdog + 100);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.attribute("maintenance.faulted") == 1);  // a fault is a maintainer's to clear
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 0);
}

SCENARIO("a new command starts a new watchdog episode") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.machine->jam(true);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kWatchdog, 100);
  CHECK(b.rec.count(EventKind::Fault) == 1);
  b.core->setAlignment(TurnoutCommand::Normal);  // back off the obstruction: accepted while faulted
  b.run(kWatchdog, 2 * kWatchdog - 100, 100);
  CHECK(b.rec.count(EventKind::Fault) == 1);
  b.tick(2 * kWatchdog);
  CHECK(b.rec.count(EventKind::Fault) == 2);
  CHECK(b.attribute("maintenance.fault_count") == 1);  // counted once: it was already faulted
}

SCENARIO("a throw that arrives in time raises nothing, however long the turnout then rests") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 3 * kWatchdog, 100);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.rec.count(EventKind::Fault) == 0);
}

SCENARIO("a feedback bit that never follows raises FEEDBACK_INCOMPLETE although the points moved") {
  Bench b(2, true, true, Kind::Stall, 2, /*machine_r=*/false);  // the R contact's wire is broken
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kWatchdog - 100, 100);
  CHECK(b.machine->points() == Points::Reverse);
  CHECK(b.state() == TurnoutState::InTransit);
  CHECK(b.rec.count(EventKind::Fault) == 0);
  b.tick(kWatchdog);
  CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::FeedbackIncomplete);
  CHECK(b.state() == TurnoutState::Unknown);  // neither contact speaks
}

SCENARIO("a machine that never leaves its end keeps reporting that end, with FEEDBACK_UNCHANGED") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.machine->forceContacts(true, false);  // a dead machine: the Normal contact stays closed
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, kWatchdog, 100);
  CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::FeedbackUnchanged);
  CHECK(b.state() == TurnoutState::Normal);  // a contact that speaks wins: NORMAL is proven
  b.run(kWatchdog, 2 * kWatchdog, 100);
  CHECK(b.state() == TurnoutState::Normal);
  CHECK(b.rec.count(EventKind::Fault) == 1);
}

SCENARIO("points that leave their end and come back to it: the command did not work, FEEDBACK_INCOMPLETE") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.machine->jam(true);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.tick(10);
  CHECK(b.state() == TurnoutState::InTransit);  // the Normal contact opened: the points were seen to move
  b.machine->handThrow(Points::Normal);         // and they came back
  b.tick(20);
  CHECK(b.state() == TurnoutState::Normal);  // the state says what the contacts say
  CHECK(b.rec.count(EventKind::Fault) == 0);  // the watchdog still runs: the command is not done
  b.run(20, kWatchdog + 20, 100);
  CHECK(b.rec.count(EventKind::Fault) == 1);
  CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::FeedbackIncomplete);  // not UNCHANGED: it did change
  CHECK(b.state() == TurnoutState::Normal);
}

SCENARIO("arrival ends the command's episode: points that then leave the end are a new matter, FEEDBACK_UNCOMMANDED") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  CHECK(b.state() == TurnoutState::Reverse);  // the command is done, and its watchdog with it
  b.machine->forceContacts(false, false);     // the Reverse contact opens again (bounce, backlash, ballast)
  b.rec.clear();
  b.tick(2 * kTravel + 10);
  CHECK(b.state() == TurnoutState::InTransit);
  b.run(2 * kTravel + 10, 2 * kTravel + kWatchdog - 100, 100);
  CHECK(b.rec.count(EventKind::Fault) == 0);  // a contact may chatter, a held motor may push the points back
  b.run(2 * kTravel + kWatchdog - 100, 2 * kTravel + kWatchdog + 200, 100);
  CHECK(b.state() == TurnoutState::Unknown);
  // A machine with a motor is moved only by a command: this is linkage, contact or wiring.
  CHECK(b.rec.count(EventKind::Fault) == 1);
  CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::FeedbackUncommanded);
  b.run(2 * kTravel + kWatchdog + 200, 2 * kTravel + 3 * kWatchdog, 100);
  CHECK(b.rec.count(EventKind::Fault) == 1);  // once
  b.core->offline();
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 1);  // the contact is still open
  b.machine->releaseContacts();
  b.tick(2 * kTravel + 3 * kWatchdog + 100);
  CHECK(b.state() == TurnoutState::Reverse);
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 0);
}

SCENARIO("a contact that opens with no command out and closes again within the watchdog time raises nothing") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  b.machine->forceContacts(false, false);
  b.run(2 * kTravel, 2 * kTravel + kWatchdog / 2, 100);
  CHECK(b.state() == TurnoutState::InTransit);
  b.machine->releaseContacts();
  b.run(2 * kTravel + kWatchdog / 2, 2 * kTravel + 3 * kWatchdog, 100);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.rec.count(EventKind::Fault) == 0);
}

SCENARIO("a motor turnout found at the other end with no command out raises FEEDBACK_UNCOMMANDED and reports that end") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  b.machine->forceContacts(true, false);  // the feedback now says NORMAL; nobody asked for it
  b.run(2 * kTravel, 2 * kTravel + kWatchdog + 200, 100);
  CHECK(b.state() == TurnoutState::Normal);  // the truth, as the contacts tell it
  CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::FeedbackUncommanded);
}

SCENARIO("a motor turnout never commanded has nothing to compare with: no FEEDBACK_UNCOMMANDED") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();  // found at NORMAL: reported, but that is not a command
  CHECK(b.state() == TurnoutState::Normal);
  b.machine->handThrow(Points::Between);
  b.run(0, 2 * kWatchdog, 100);
  CHECK(b.state() == TurnoutState::Unknown);
  CHECK(b.rec.count(EventKind::Fault) == 0);
  b.core->online();  // nor does a restart make one
  b.run(2 * kWatchdog, 4 * kWatchdog, 100);
  CHECK(b.rec.count(EventKind::Fault) == 0);
  CHECK(b.attribute("turnout.last_commanded") == static_cast<uint32_t>(TurnoutCommand::Unchanged));
}

SCENARIO("at start, with neither contact closed and no command out, the state is UNKNOWN") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.machine->handThrow(Points::Between);
  b.tick(0);
  CHECK(b.rec.timeline == "UNKNOWN Config ");
  b.core->setAlignment(TurnoutCommand::Normal);
  b.tick(10);
  CHECK(b.state() == TurnoutState::InTransit);  // a command is out
  b.run(10, 2 * kTravel);
  CHECK(b.state() == TurnoutState::Normal);
}

SCENARIO("1 bit: the watchdog watches the supplied bit, also when the faked end is commanded") {
  Bench b(1, true, false, Kind::Stall, 1);
  b.boot();
  b.machine->forceContacts(true, false);  // a dead machine: the Normal bit stays asserted
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.tick(10);
  b.run(10, kWatchdog - 100, 100);
  CHECK(b.state() == TurnoutState::Normal);
  CHECK(b.rec.count(EventKind::Fault) == 0);
  b.tick(kWatchdog);
  CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::FeedbackUnchanged);
  CHECK(b.state() == TurnoutState::Normal);  // still what the bit says
}

SCENARIO("watchdog_ms is a maintainer setting") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  CHECK(b.config("turnout.watchdog_ms") == kWatchdog);
  b.core->offline();
  b.set("turnout.watchdog_ms", AttrValue::number(5000));
  b.core->online();
  b.machine->jam(true);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 4900, 100);
  CHECK(b.rec.count(EventKind::Fault) == 0);
  b.tick(5000);
  CHECK(b.rec.count(EventKind::Fault) == 1);
}

// ---- a monitored hand-thrown switch ---------------------------------------

SCENARIO("a hand-thrown switch left between its ends is IN_TRANSIT for watchdog_ms, then UNKNOWN") {
  Bench b(0, true, true, Kind::Coil, 2);
  b.boot();
  b.machine->handThrow(Points::Between);
  b.run(0, kWatchdog, 100);
  CHECK(b.state() == TurnoutState::InTransit);
  b.run(kWatchdog, kWatchdog + 200, 100);
  CHECK(b.state() == TurnoutState::Unknown);
  CHECK(b.rec.count(EventKind::Fault) == 0);  // no command was out: the appliance judges nothing
  b.machine->handThrow(Points::Reverse);
  b.tick(kWatchdog + 300);
  CHECK(b.state() == TurnoutState::Reverse);
}

SCENARIO("1 bit, no motor: a hand-thrown switch with one contact reports the far end sim_transit_ms after the contact opens") {
  Bench b(0, true, false, Kind::Coil, 1);  // only the N contact
  b.boot();
  CHECK(b.state() == TurnoutState::Normal);
  b.machine->handThrow(Points::Reverse);
  b.tick(10);
  CHECK(b.state() == TurnoutState::InTransit);  // the contact opened
  b.run(10, kFaked);
  CHECK(b.state() == TurnoutState::InTransit);
  b.run(kFaked, kFaked + 20);
  CHECK(b.state() == TurnoutState::Reverse);  // faked: with one contact, "not NORMAL" is all that can be known
  b.run(kFaked + 20, 2 * kWatchdog, 100);
  CHECK(b.state() == TurnoutState::Reverse);  // and it stays: no watchdog, no fault
  CHECK(b.rec.count(EventKind::Fault) == 0);
  b.machine->handThrow(Points::Normal);
  b.tick(2 * kWatchdog + 10);
  CHECK(b.state() == TurnoutState::Normal);  // the real contact needs no delay
  b.machine->handThrow(Points::Reverse);
  b.run(2 * kWatchdog + 10, 2 * kWatchdog + 2 * kFaked);
  b.core->online();
  CHECK(b.state() == TurnoutState::Reverse);  // at a restart: at once
}

SCENARIO("a turnout with no motor follows its contacts and accepts no command") {
  Bench b(0, true, true, Kind::Coil, 2);  // no outputs: nothing ever drives the machine
  b.boot();
  CHECK(b.state() == TurnoutState::Normal);
  CHECK(b.attribute("turnout.motor") == 0);
  b.core->setAlignment(TurnoutCommand::Reverse);
  CHECK(b.driver->driveCount() == 0);
  b.run(0, 2 * kWatchdog, 100);
  CHECK(b.state() == TurnoutState::Normal);
  CHECK(b.rec.count(EventKind::Fault) == 0);  // never commanded, so never watched
  b.machine->handThrow(Points::Between);
  b.tick(2 * kWatchdog + 10);
  CHECK(b.state() == TurnoutState::InTransit);  // the points left an end: a crew is throwing them
  b.machine->handThrow(Points::Reverse);
  b.tick(2 * kWatchdog + 20);
  CHECK(b.state() == TurnoutState::Reverse);
  b.core->offline();
  b.core->cycle(2, 100);
  CHECK(b.driver->driveCount() == 0);
}

// ---- restart: a turnout starts where it was left ---------------------------------

SCENARIO("one held output left at REVERSE comes back at REVERSE after a power cycle") {
  Bench b(1, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  CHECK(b.state() == TurnoutState::Reverse);
  b.powerCycle(2 * kTravel, 100);  // 100 ms with the pin not asserted: the motor starts toward NORMAL
  CHECK(b.drivesReverse());        // the first thing the restarted turnout does: the bit is set again
  CHECK(b.driver->driveCount() == 0);  // and that is not a command
  bool reached_normal = false;
  for (uint32_t t = 2 * kTravel + 110; t <= 4 * kTravel + 100; t += 10) {
    b.tick(t);
    reached_normal |= b.machine->points() == Points::Normal;
  }
  CHECK(!reached_normal);
  CHECK(b.machine->points() == Points::Reverse);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.rec.count(EventKind::Fault) == 0);
}

SCENARIO("one held output left at REVERSE is never released by OFFLINE and ONLINE") {
  Bench b(1, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  b.core->offline();
  CHECK(b.drivesReverse());
  b.core->online();
  CHECK(b.drivesReverse());
  b.run(2 * kTravel, 4 * kTravel);
  CHECK(b.machine->points() == Points::Reverse);
  CHECK(b.state() == TurnoutState::Reverse);
}

SCENARIO("0 bits: a turnout left at REVERSE reports REVERSE after a power cycle, and holds it") {
  Bench b(1, false, false, Kind::Stall, 0);
  b.boot();
  CHECK(b.state() == TurnoutState::Unknown);  // new from the factory: nothing is known
  CHECK(!b.drivesReverse());
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  CHECK(b.state() == TurnoutState::Reverse);
  b.powerCycle(2 * kTravel, 100);
  CHECK(b.rec.timeline == "REVERSE Config ");  // no better proven than any faked position, and no worse
  CHECK(b.drivesReverse());
  b.run(2 * kTravel + 100, 4 * kTravel + 100);
  CHECK(b.machine->points() == Points::Reverse);
}

SCENARIO("two outputs: a power cycle drives nothing, and the points stay where they were left") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  b.powerCycle(2 * kTravel, 100);
  CHECK(!b.drivesReverse() && !b.drivesNormal());
  b.run(2 * kTravel + 100, 4 * kTravel + 100);
  CHECK(b.machine->points() == Points::Reverse);
  CHECK(b.state() == TurnoutState::Reverse);
}

SCENARIO("one pulsed output: a power cycle sends no pulse, and the next command still knows where the points are") {
  Bench b(1, false, true, Kind::Toggle, 1, true, MotorControl::Pulsed);  // a latching relay; only the R bit
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  CHECK(b.state() == TurnoutState::Reverse);
  b.core->setAlignment(TurnoutCommand::Normal);
  b.run(2 * kTravel, 4 * kTravel);
  CHECK(b.state() == TurnoutState::Normal);  // the faked end: the R bit is silent
  b.powerCycle(4 * kTravel, 100);
  CHECK(!b.drivesReverse() && !b.driver->pulsing());
  CHECK(b.state() == TurnoutState::Normal);  // remembered, for the faked end
  b.core->setAlignment(TurnoutCommand::Normal);  // already there: a pulse would throw it
  b.run(4 * kTravel + 100, 6 * kTravel);
  CHECK(b.machine->points() == Points::Normal);
}

SCENARIO("the remembered end wins at start: a one-output machine that ran to NORMAL during a long start is driven back") {
  Bench b(1, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  CHECK(b.attribute("turnout.last_commanded") == static_cast<uint32_t>(TurnoutCommand::Reverse));
  // A board that drives the motor while the processor is not ready, for as
  // long as the points take to travel: against the guidance, but it happens.
  b.powerCycle(2 * kTravel, 2 * kTravel);
  CHECK(b.machine->points() == Points::Normal);
  CHECK(b.state() == TurnoutState::Normal);  // reported as the contacts read
  CHECK(b.drivesReverse());                  // and the output is set for the remembered end
  CHECK(b.driver->driveCount() == 0);        // which is not a command
  b.run(4 * kTravel, 6 * kTravel + 100);
  CHECK(b.machine->points() == Points::Reverse);
  CHECK(b.state() == TurnoutState::Reverse);  // back where it was left
  CHECK(b.attribute("turnout.last_commanded") == static_cast<uint32_t>(TurnoutCommand::Reverse));
  b.run(6 * kTravel + 100, 6 * kTravel + 2 * kWatchdog, 100);
  CHECK(b.rec.count(EventKind::Fault) == 0);  // back within the watchdog time
}

SCENARIO("two outputs: points found at the other end at start are reported, not moved, and FEEDBACK_UNCOMMANDED follows") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  b.powerCycle(2 * kTravel, 100);
  b.machine->handThrow(Points::Normal);  // moved while nothing was driving them
  b.tick(2 * kTravel + 110);
  CHECK(b.state() == TurnoutState::Normal);
  CHECK(!b.drivesReverse() && !b.drivesNormal());  // a restart commands nothing
  b.run(2 * kTravel + 110, 2 * kTravel + kWatchdog + 300, 100);
  CHECK(b.machine->points() == Points::Normal);
  CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::FeedbackUncommanded);
  b.core->setAlignment(TurnoutCommand::Normal);  // a command settles it
  b.run(2 * kTravel + kWatchdog + 300, 2 * kTravel + kWatchdog + 600, 100);
  b.core->offline();
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 0);
}

SCENARIO("an expander that restarts loses its outputs: the owner of the pins puts its image back when it answers") {
  Bench b(1, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  b.bank.setAnswering(false);
  b.bank.wire(kRev).write(false);  // the chip came up with its outputs at their power-on level
  b.run(2 * kTravel, 2 * kTravel + 100);
  CHECK(!b.drivesReverse());
  b.bank.setAnswering(true);  // as a C/MRI host does with every frame, and chip code does on recovery
  b.tick(2 * kTravel + 110);
  CHECK(b.drivesReverse());
  CHECK(b.driver->driveCount() == 1);  // the appliance took no part: only the one command, long ago
  b.run(2 * kTravel + 110, 4 * kTravel + 200);
  CHECK(b.machine->points() == Points::Reverse);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.rec.count(EventKind::Fault) == 1);  // the chip's silence itself: HW_ERROR
}

SCENARIO("a command to hardware that cannot be reached is sent all the same, and takes effect when it answers") {
  Bench b(1, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  b.bank.setAnswering(false);
  b.tick(2 * kTravel + 10);
  b.core->setAlignment(TurnoutCommand::Normal);
  CHECK(b.driver->driveCount() == 2);  // sent: the appliance does its part
  CHECK(b.drivesReverse());            // but the chip does not answer, so the pin has not changed
  CHECK(b.attribute("turnout.last_commanded") == static_cast<uint32_t>(TurnoutCommand::Normal));
  // The outage lasts far longer than the watchdog time. The watchdog was cancelled: it would only add confusion.
  b.run(2 * kTravel + 10, 2 * kTravel + 3 * kWatchdog, 100);
  CHECK(b.state() == TurnoutState::Unknown);
  CHECK(b.machine->points() == Points::Reverse);
  CHECK(b.rec.count(EventKind::Fault) == 1);  // only the chip's own HW_ERROR
  b.bank.setAnswering(true);  // the image, as last written, goes to the pins
  b.tick(2 * kTravel + 3 * kWatchdog + 10);
  CHECK(!b.drivesReverse());
  b.run(2 * kTravel + 3 * kWatchdog + 10, 4 * kTravel + 3 * kWatchdog + 100);
  CHECK(b.machine->points() == Points::Normal);
  CHECK(b.state() == TurnoutState::Normal);
  CHECK(b.rec.count(EventKind::Fault) == 1);  // the move after the return raised nothing
}

SCENARIO("after an outage the standing rule judges: a motor not at its last commanded end is FEEDBACK_UNCOMMANDED") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.bank.setAnswering(false);
  b.tick(10);
  b.machine->forceContacts(true, false);  // a dead machine
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(10, 2 * kWatchdog, 100);
  CHECK(b.rec.count(EventKind::Fault) == 1);  // the chip's HW_ERROR, and nothing from a watchdog
  b.bank.setAnswering(true);
  b.run(2 * kWatchdog, 3 * kWatchdog - 200, 100);
  CHECK(b.state() == TurnoutState::Normal);   // reported again as soon as it answers
  CHECK(b.rec.count(EventKind::Fault) == 1);  // a full watchdog time from the return
  b.run(3 * kWatchdog - 200, 3 * kWatchdog + 300, 100);
  CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::FeedbackUncommanded);
}

SCENARIO("the remembered end is state, not configuration: it is not in EXPORT CONFIG and cannot be written") {
  Bench b(1, true, true, Kind::Stall, 2);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  CHECK(b.config("turnout.last_commanded") == UINT32_MAX);
  b.core->offline();
  b.set("turnout.last_commanded", AttrValue::number(0));
  CHECK(b.attribute("turnout.last_commanded") == static_cast<uint32_t>(TurnoutCommand::Reverse));
}

// ---- held and pulsed drive -------------------------------------------------

SCENARIO("two outputs, held: one output per direction, both released on a restart") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  CHECK(!b.drivesReverse() && !b.drivesNormal());
  b.core->setAlignment(TurnoutCommand::Reverse);
  CHECK(b.drivesReverse() && !b.drivesNormal());
  b.run(0, kTravel);
  CHECK(b.state() == TurnoutState::Reverse);
  CHECK(b.drivesReverse());  // held after arrival, as a stall motor is
  b.core->setAlignment(TurnoutCommand::Normal);
  CHECK(!b.drivesReverse() && b.drivesNormal());
  b.core->online();
  CHECK(!b.drivesReverse() && !b.drivesNormal());
}

SCENARIO("two outputs, pulsed: the commanded output is asserted for the pulse length only") {
  Bench b(2, true, true, Kind::Coil, 2);
  b.boot();
  b.core->offline();
  b.set("turnout.motor_control", AttrValue::enumerator(MotorControl::Pulsed));
  b.core->online();
  b.tick(100);
  b.core->setAlignment(TurnoutCommand::Reverse);
  CHECK(b.drivesReverse() && !b.drivesNormal());
  b.run(100, 240);
  CHECK(b.drivesReverse());  // NORMAL pulse: 150 ms
  b.tick(250);
  CHECK(!b.drivesReverse() && !b.drivesNormal());
  b.run(250, 100 + kTravel);
  CHECK(b.state() == TurnoutState::Reverse);  // the coil threw the points although the pulse ended
  CHECK(!b.drivesReverse());
}

SCENARIO("the pulse length is SHORT 50 ms, NORMAL 150 ms or LONG 300 ms") {
  struct Case {
    PulseLength length;
    uint32_t ms;
  };
  for (const Case& c : {Case{PulseLength::Short, 50}, Case{PulseLength::Normal, 150}, Case{PulseLength::Long, 300}}) {
    Bench b(2, true, true, Kind::Coil, 2);
    b.boot();
    b.core->offline();
    b.set("turnout.motor_control", AttrValue::enumerator(MotorControl::Pulsed));
    b.set("turnout.pulse", AttrValue::enumerator(c.length));
    b.core->online();
    b.tick(1000);
    b.core->setAlignment(TurnoutCommand::Reverse);
    b.run(1000, 1000 + c.ms - 10);
    CHECK(b.drivesReverse());
    b.tick(1000 + c.ms);
    CHECK(!b.drivesReverse());
  }
}

SCENARIO("a pulsed output is not left asserted across a restart") {
  Bench b(2, true, true, Kind::Coil, 2);
  b.boot();
  b.core->offline();
  b.set("turnout.motor_control", AttrValue::enumerator(MotorControl::Pulsed));
  b.set("turnout.pulse", AttrValue::enumerator(PulseLength::Long));
  b.core->online();
  b.tick(100);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.tick(110);
  CHECK(b.drivesReverse());
  b.core->online();  // a restart in the middle of the pulse
  CHECK(!b.drivesReverse() && !b.drivesNormal());
  b.run(110, 1000);
  CHECK(!b.drivesReverse() && !b.drivesNormal());
}

SCENARIO("one output, pulsed: each pulse changes the position, so the driver pulses only when needed") {
  Bench b(1, true, false, Kind::Toggle, 1);  // a latching relay, with a Normal feedback bit
  b.boot();
  b.core->offline();
  b.set("turnout.motor_control", AttrValue::enumerator(MotorControl::Pulsed));
  b.core->online();
  b.tick(100);
  b.core->setAlignment(TurnoutCommand::Reverse);
  CHECK(b.drivesReverse());  // the points are at NORMAL: pulse
  b.run(100, 100 + kTravel);
  CHECK(!b.drivesReverse());
  CHECK(b.machine->points() == Points::Reverse);
  CHECK(b.state() == TurnoutState::Reverse);
  b.core->setAlignment(TurnoutCommand::Reverse);  // already there: a pulse would send them back
  CHECK(!b.drivesReverse());
  b.run(100 + kTravel, 100 + 2 * kTravel);
  CHECK(b.machine->points() == Points::Reverse);
  b.core->setAlignment(TurnoutCommand::Normal);
  CHECK(b.drivesReverse());
  b.run(100 + 2 * kTravel, 100 + 3 * kTravel);
  CHECK(b.machine->points() == Points::Normal);
  CHECK(b.state() == TurnoutState::Normal);
}

SCENARIO("one output, pulsed: a feedback bit corrects the driver's memory") {
  Bench b(1, true, false, Kind::Toggle, 1);
  b.boot();
  b.core->offline();
  b.set("turnout.motor_control", AttrValue::enumerator(MotorControl::Pulsed));
  b.core->online();
  b.tick(100);
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(100, 100 + kTravel);
  CHECK(b.machine->points() == Points::Reverse);
  b.machine->handThrow(Points::Normal);  // the relay was flipped by hand: the driver believes REVERSE
  b.tick(100 + kTravel + 10);
  b.core->setAlignment(TurnoutCommand::Reverse);
  CHECK(b.drivesReverse());  // the Normal bit says NORMAL, so it pulses
  b.run(100 + kTravel + 10, 100 + 2 * kTravel + 10);
  CHECK(b.machine->points() == Points::Reverse);
}

SCENARIO("motor_control is UNSET from the factory: nothing is driven until someone writes a mode") {
  Bench b(1, true, true, Kind::Stall, 2, true, MotorControl::Unset);
  b.tick(0);
  CHECK(b.rec.timeline == "Fault NORMAL Config ");  // the feedback still speaks
  CHECK(b.rec.last(EventKind::Fault)->fault == FaultType::ConfigError);
  CHECK(b.config("turnout.motor_control") == static_cast<uint32_t>(MotorControl::Unset));
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 2 * kTravel);
  CHECK(!b.drivesReverse());
  CHECK(b.driver->driveCount() == 0);
  CHECK(b.state() == TurnoutState::Normal);
  b.core->offline();
  b.core->cycle(1, 100);
  CHECK(b.driver->driveCount() == 0);
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 1);  // still not set
  b.set("turnout.motor_control", AttrValue::enumerator(MotorControl::Constant));
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 0);
  b.rec.clear();
  b.core->online();
  CHECK(b.rec.count(EventKind::Fault) == 0);
  b.core->setAlignment(TurnoutCommand::Reverse);
  CHECK(b.drivesReverse());
  b.run(2 * kTravel, 4 * kTravel);
  CHECK(b.state() == TurnoutState::Reverse);
}

SCENARIO("one output with no feedback bit cannot be PULSED, and is never held in its place") {
  Bench b(1, false, false, Kind::Toggle, 0, true, MotorControl::Pulsed);
  b.tick(0);
  CHECK(b.rec.timeline == "Fault UNKNOWN Config ");
  CHECK(b.rec.last(EventKind::Fault)->fault == FaultType::ConfigError);
  CHECK(b.config("turnout.pulse") == UINT32_MAX);  // it cannot pulse, so it has no pulse length
  b.core->setAlignment(TurnoutCommand::Reverse);
  for (uint32_t t = 10; t <= 1000; t += 10) {
    b.tick(t);
    CHECK(!b.drivesReverse());  // not pulsed, and above all not held
  }
  CHECK(b.state() == TurnoutState::Unknown);
}

// To stop driving, one held output is NOT DRIVEN, the third state of an
// output. An I/O chip can do that. A C/MRI node's output bit is always 0 or 1,
// so the node ignores it and the bit stays as it was last written.
SCENARIO("a mode change stops driving one held output where the device can, and leaves it where it cannot") {
  Bench chip(1, false, false, Kind::Stall, 0);
  chip.boot();
  chip.core->setAlignment(TurnoutCommand::Reverse);
  CHECK(chip.drivesReverse());
  chip.core->offline();
  chip.set("turnout.motor_control", AttrValue::enumerator(MotorControl::Unset));
  CHECK(!chip.drivesReverse());  // the pin is no longer driven

  io::CmriNode node(3, 6);
  BitTurnoutPins pins;
  pins.reverse = &node.out(1);
  BitTurnoutDriver driver(pins);
  InMemoryNvStore nv;
  nv.save("turnout.motor_control", static_cast<uint32_t>(MotorControl::Constant));
  TurnoutCore core(driver, nv);
  core.tick(0);
  core.setAlignment(TurnoutCommand::Reverse);
  CHECK((node.outputByte(0) & 1u) == 0u);  // asserted: REVERSE
  core.offline();
  core.setAttribute("turnout.motor_control", SetOp::Assign, AttrValue::enumerator(MotorControl::Unset));
  CHECK((node.outputByte(0) & 1u) == 0u);  // the node cannot stop driving a bit: it stays
  core.setAlignment(TurnoutCommand::Normal);
  CHECK((node.outputByte(0) & 1u) == 0u);  // and UNSET sends no command
}

SCENARIO("writing a mode the turnout cannot do drops a held output at once") {
  Bench b(1, false, false, Kind::Stall, 0);
  b.boot();
  b.core->setAlignment(TurnoutCommand::Reverse);
  CHECK(b.drivesReverse());
  b.core->offline();
  b.set("turnout.motor_control", AttrValue::enumerator(MotorControl::Pulsed));
  CHECK(!b.drivesReverse());
  b.core->setAlignment(TurnoutCommand::Reverse);
  b.run(0, 1000);
  CHECK(!b.drivesReverse());
  b.set("turnout.motor_control", AttrValue::enumerator(MotorControl::Unset));
  b.core->setAlignment(TurnoutCommand::Reverse);
  CHECK(!b.drivesReverse());
}

SCENARIO("motor_control exists where there is an output, pulse where the driver can pulse") {
  Bench held_only(1, false, false, Kind::Stall, 0);  // one output and no feedback bit
  held_only.boot();
  CHECK(held_only.config("turnout.motor_control") == static_cast<uint32_t>(MotorControl::Constant));
  CHECK(held_only.config("turnout.pulse") == UINT32_MAX);

  Bench can(2, false, false, Kind::Coil, 0);
  can.boot();
  CHECK(can.config("turnout.motor_control") == static_cast<uint32_t>(MotorControl::Constant));
  CHECK(can.config("turnout.pulse") == static_cast<uint32_t>(PulseLength::Normal));

  Bench no_motor(0, true, true, Kind::Coil, 2);
  no_motor.boot();
  CHECK(no_motor.config("turnout.motor_control") == UINT32_MAX);
  CHECK(no_motor.config("turnout.pulse") == UINT32_MAX);
  CHECK(no_motor.rec.count(EventKind::Fault) == 0);  // nothing to drive, so nothing to set
}

// ---- a source that stops answering ------------------------------------------

// Something below the driver does not respond. Never responded: a provisioning
// fault. Hardware of this processor that responded and stopped: a hardware
// fault. A proxy (a remote node) that responded and stopped: a condition.

SCENARIO("an I/O chip that responded and then stops: HW_ERROR once, UNKNOWN, and a maintainer clears it after it answers") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.boot();
  b.bank.setAnswering(false);
  b.tick(100);
  CHECK(b.rec.timeline == "Fault UNKNOWN ");
  CHECK(b.rec.last(EventKind::Fault)->fault == FaultType::HwError);
  b.machine->handThrow(Points::Reverse);
  b.run(100, 2 * kWatchdog, 100);
  CHECK(b.rec.count(EventKind::Fault) == 1);  // once, and the watchdog adds nothing
  CHECK(b.state() == TurnoutState::Unknown);  // a stale contact proves nothing
  b.core->offline();
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 1);  // still silent
  b.bank.setAnswering(true);
  b.tick(2 * kWatchdog + 100);
  CHECK(b.state() == TurnoutState::Reverse);
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 0);
}

SCENARIO("an I/O chip that has never responded is a provisioning fault: CONFIG_ERROR") {
  Bench b(2, true, true, Kind::Stall, 2);
  b.bank.setAnswering(false);
  b.tick(0);
  CHECK(b.rec.last(EventKind::Fault) && b.rec.last(EventKind::Fault)->fault == FaultType::ConfigError);
  CHECK(b.state() == TurnoutState::Unknown);
  b.run(0, 2 * kWatchdog, 100);
  CHECK(b.rec.count(EventKind::Fault) == 1);
  b.bank.setAnswering(true);  // the address is corrected, or the chip plugged in
  b.tick(2 * kWatchdog + 100);
  CHECK(b.state() == TurnoutState::Normal);
  b.core->offline();
  b.core->clearFault();
  CHECK(b.attribute("maintenance.faulted") == 0);
}

SCENARIO("a C/MRI node that responded and then goes off for maintenance: a condition, with no fault and nothing to clear") {
  codeline::testing::CmriRig rig;
  Recorder rec;
  rig.turnout().setObserver(&rec);
  rig.tick(0);
  rec.clear();
  rig.source().setAnswering(false);
  rig.tick(100);
  CHECK(rec.timeline == "Attributes UNKNOWN ");  // announced, so a maintainer and the field unit see why
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.remote_io") == static_cast<uint32_t>(RemoteIo::NotResponding));
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.faulted") == 0);
  // The host cannot tell what the points do while the node is silent.
  rig.driver().handThrow(Points::Reverse);
  for (uint32_t t = 200; t <= 2 * kWatchdog; t += 100) rig.tick(t);
  CHECK(rig.turnout().state() == TurnoutState::Unknown);
  CHECK(rec.count(EventKind::Fault) == 0);
  rig.source().setAnswering(true);
  rig.tick(2 * kWatchdog + 100);
  CHECK(rig.turnout().state() == TurnoutState::Reverse);
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.remote_io") == static_cast<uint32_t>(RemoteIo::Ok));
  CHECK(rec.count(EventKind::Fault) == 0);
}

SCENARIO("maintenance.remote_io exists only on a turnout that works through a remote node") {
  Bench local(2, true, true, Kind::Stall, 2);
  local.boot();
  CHECK(local.attribute("maintenance.remote_io") == UINT32_MAX);
  codeline::testing::CmriRig rig;
  Recorder rec;
  rig.turnout().setObserver(&rec);
  rig.tick(0);
  rig.turnout().exportAttributes();
  CHECK(rec.lastValue(EventKind::Attributes, "maintenance.remote_io") == static_cast<uint32_t>(RemoteIo::Ok));
}

SCENARIO("a C/MRI node that has never responded is a provisioning fault: CONFIG_ERROR") {
  codeline::testing::CmriRig rig;
  Recorder rec;
  rig.turnout().setObserver(&rec);
  rig.source().setAnswering(false);  // a wrong node id looks like this
  rig.tick(0);
  CHECK(rec.last(EventKind::Fault) && rec.last(EventKind::Fault)->fault == FaultType::ConfigError);
  CHECK(rig.turnout().state() == TurnoutState::Unknown);
}

// ---- the same driver on a C/MRI node ------------------------------------------

SCENARIO("on a C/MRI node the M bit is one output bit: asserted means REVERSE") {
  io::CmriNode node(3, 6);
  BitTurnoutPins pins;
  pins.reverse = &node.out(1);  // OB.1, asserted-low: asserted is 0
  BitTurnoutDriver driver(pins);
  InMemoryNvStore nv;
  nv.save("turnout.motor_control", static_cast<uint32_t>(MotorControl::Constant));
  TurnoutCore core(driver, nv);
  core.tick(0);
  CHECK((node.outputByte(0) & 1u) == 1u);  // idle: not asserted, NORMAL
  core.setAlignment(TurnoutCommand::Reverse);
  CHECK((node.outputByte(0) & 1u) == 0u);
  core.setAlignment(TurnoutCommand::Normal);
  CHECK((node.outputByte(0) & 1u) == 1u);
  CHECK(node.outputByte(0) == 0xFF);  // no other bit of the byte was touched
}

SCENARIO("a remote node that runs its own machine looks like any other bit turnout") {
  // The node reports N and R on IB.1 and IB.2; the scenario plays the node.
  io::CmriNode node(3, 6);
  BitTurnoutPins pins;
  pins.reverse = &node.out(1);
  pins.n = &node.in(1);
  pins.r = &node.in(2);
  BitTurnoutDriver driver(pins);
  InMemoryNvStore nv;
  nv.save("turnout.feedback_bits", 2);
  nv.save("turnout.motor_control", static_cast<uint32_t>(MotorControl::Constant));
  TurnoutCore core(driver, nv);
  node.setInputByte(0, 0xFE);  // IB.1 = 0: N asserted
  core.tick(0);
  CHECK(core.state() == TurnoutState::Normal);
  core.setAlignment(TurnoutCommand::Reverse);
  node.setInputByte(0, 0xFF);  // the node's servo left NORMAL
  core.tick(100);
  CHECK(core.state() == TurnoutState::InTransit);
  node.setInputByte(0, 0xFD);  // IB.2 = 0: R asserted
  core.tick(900);
  CHECK(core.state() == TurnoutState::Reverse);
}

int main() { return codeline::scenario::run(); }
