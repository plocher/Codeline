// The field unit drives every switch that has a motor; the office is only one
// source of the demand. These scenarios are about the others: the crew's lever
// at the switch (engine/SwitchLever.h), and what moves with a switch (a derail,
// the other end of a crossover: Switch.h).
//
// CP Corporal (codeline/testing/CorporalPlant.h): 827 is locked / power, with
// the crew's lever and electric lock 827; 827D is its derail.
#include <memory>

#include "codeline/testing/CorporalPlant.h"
#include "scenario.h"

using namespace codeline;
using namespace codeline::testing;
using engine::Authorization;
using engine::ControlResult;
using engine::FunctionClass;
using engine::Operation;
using engine::Position;
using engine::Word;

namespace {

ControlResult release827(CorporalPlant& p, bool on) {
  engine::ControlTransaction t = p.cp.newControls();
  if (on) t.assertFunction(FunctionClass::Lock, "827", Word::Release);
  return p.cp.apply(t);
}

// The crew holds lock 827: released by the office, and opened.
void crewHolds827(CorporalPlant& p) {
  p.boot();
  p.run(31000);  // startup time locking
  CHECK(release827(p, true) == ControlResult::Applied);
  p.run(500);
  CHECK(p.lock827.open(true));
  p.run(300);
  CHECK(p.el827.heldByCrew());
}

}  // namespace

SCENARIO("the crew's lever is no demand while the lock is closed, nor while it is released and not yet opened") {
  CorporalPlant p;
  p.boot();
  p.run(31000);
  p.lever827.throwTo(TurnoutState::Reverse);
  p.run(3000);
  CHECK(p.t827.commands() == 0 && p.t827D.commands() == 0 && p.sw827.provenAt(Position::Normal));
  CHECK(release827(p, true) == ControlResult::Applied);
  p.run(3000);
  CHECK(p.lock827.releaseLit() && p.t827.commands() == 0);  // released: the crew has not taken it
  CHECK(p.lock827.open(true));
  p.run(2000);
  CHECK(p.t827.commands() == 1 && p.t827D.commands() == 1);  // the lever was standing at REVERSE: now it is a demand
  CHECK(p.sw827.provenAt(Position::Reverse) && p.sw827D.provenAt(Position::Reverse));
}

SCENARIO("a lever with neither contact made, or both, or unhealthy, is no position: the points stay") {
  CorporalPlant p;
  crewHolds827(p);
  p.lever827.setContacts(false, false);
  p.run(2000);
  CHECK(p.t827.commands() == 0);
  p.lever827.setContacts(true, true);
  p.run(2000);
  CHECK(p.t827.commands() == 0);
  p.lever827.throwTo(TurnoutState::Reverse);
  p.lever827.setHealth(StandInHealth::Unavailable);
  p.run(2000);
  CHECK(p.t827.commands() == 0);
  p.lever827.setHealth(StandInHealth::Ok);
  p.run(3000);
  CHECK(p.sw827.provenAt(Position::Reverse));
}

SCENARIO("detector locking holds the crew's switch too: the lever asks, and the points follow once the circuit is clear") {
  CorporalPlant p;
  crewHolds827(p);
  p.s827T1.shunt(true);
  p.run(300);
  p.lever827.throwTo(TurnoutState::Reverse);
  p.run(3000);
  CHECK(p.t827.commands() == 0 && p.t827D.commands() == 0);
  CHECK(p.cp.takeNotes().empty());  // a standing lever is not a dropped demand, scan after scan
  p.s827T1.shunt(false);
  p.run(3000);
  CHECK(p.sw827.provenAt(Position::Reverse));
}

SCENARIO("a switch is proven only together with its derail: a derail that does not arrive keeps both lamps dark") {
  CorporalPlant p;
  crewHolds827(p);
  p.t827D.setJammed(true);
  p.lever827.throwTo(TurnoutState::Reverse);
  p.run(4000);
  CHECK(p.t827.state() == TurnoutState::Reverse && p.t827D.state() == TurnoutState::InTransit);
  CHECK(!p.sw827.provenAt(Position::Reverse) && !p.sw827.provenAt(Position::Normal));
  CHECK(!p.lever827.normalLit() && !p.lever827.reverseLit());
  p.t827D.setJammed(false);
  p.run(2000);
  CHECK(p.sw827.provenAt(Position::Reverse) && p.lever827.reverseLit());
}

SCENARIO("no control of the code line names a locked switch or a derail: such a frame is malformed") {
  CorporalPlant p;
  p.boot();
  p.run(31000);
  engine::ControlTransaction a = p.cp.newControls();
  a.assertFunction(FunctionClass::Switch, "827", Word::Reverse);
  CHECK(p.cp.apply(a) == ControlResult::Malformed);
  engine::ControlTransaction b = p.cp.newControls();
  b.assertFunction(FunctionClass::Switch, "827D", Word::Reverse);
  CHECK(p.cp.apply(b) == ControlResult::Malformed);
  p.run(2000);
  CHECK(p.t827.commands() == 0 && p.t827D.commands() == 0);
}

SCENARIO("a layout that restores: the crew closes the lock over a reversed switch and the field unit drives it normal, once; a stale lever is not followed") {
  CorporalPlant p;
  p.cp.setLockRestoresSwitch(true);
  crewHolds827(p);
  p.lever827.throwTo(TurnoutState::Reverse);
  p.run(2000);
  CHECK(p.sw827.provenAt(Position::Reverse));
  p.lock827.open(false);  // closed over the reversed switch, the lever left at REVERSE
  p.run(3000);
  CHECK(p.sw827.provenAt(Position::Normal) && p.sw827D.provenAt(Position::Normal));
  CHECK(p.t827.commands() == 2 && p.t827D.commands() == 2);
  CHECK(release827(p, false) == ControlResult::Applied);  // the office restores its lever, then releases again
  p.run(1500);
  CHECK(release827(p, true) == ControlResult::Applied);
  p.run(500);
  CHECK(p.lock827.open(true));
  p.run(3000);
  CHECK(p.t827.commands() == 2);  // the lever still stands at REVERSE: it says nothing
  p.lever827.throwTo(TurnoutState::Normal);
  p.run(300);
  p.lever827.throwTo(TurnoutState::Reverse);
  p.run(2000);
  CHECK(p.sw827.provenAt(Position::Reverse) && p.t827.commands() == 3);
}

SCENARIO("a layout that does not restore: a lock closed over a reversed switch leaves it there, and no route over it clears") {
  CorporalPlant p;
  crewHolds827(p);
  p.lever827.throwTo(TurnoutState::Reverse);
  p.run(2000);
  p.lock827.open(false);
  p.run(3000);
  CHECK(p.sw827.provenAt(Position::Reverse) && p.t827.commands() == 1);
}

SCENARIO("a restart never throws: a locked switch found reversed under a closed lock stays, also where the layout restores") {
  CorporalPlant p;
  p.cp.setLockRestoresSwitch(true);
  p.t827.handThrow(TurnoutState::Reverse);  // as found at power-on
  p.t827D.handThrow(TurnoutState::Reverse);
  p.boot();
  p.run(40000);
  CHECK(p.t827.commands() == 0 && p.t827D.commands() == 0 && p.sw827.provenAt(Position::Reverse));
}

namespace {

// A crossover 1 / 1A worked by the office, and an uncontrolled switch 3 worked from its lever.
struct Bench {
  StandInSensor s;
  StandInTurnout t1, t1A, t3;
  StandInSwitchLever lever3;
  engine::Plant cp{"BENCH"};
  engine::TrackCircuit& tc = cp.addTrackCircuit("T", s);
  engine::Switch& sw1 = cp.addSwitch("1", Authorization::Controlled, Operation::Power, t1, &tc);
  engine::Switch& sw1A = cp.addFollower("1A", sw1, t1A);
  engine::Switch& sw3 = cp.addSwitch("3", Authorization::Uncontrolled, Operation::Power, t3);
  uint32_t t = 1000;
  Bench() { cp.addSwitchLever(lever3, sw3); }
  void run(uint32_t ms) {
    for (const uint32_t end = t + ms; t < end;) {
      t += 100;
      s.tick(t), t1.tick(t), t1A.tick(t), t3.tick(t), lever3.tick(t), cp.tick(t);
    }
  }
  ControlResult code(Word w) {
    engine::ControlTransaction c = cp.newControls();
    c.assertFunction(FunctionClass::Switch, "1", w);
    return cp.apply(c);
  }
};

}  // namespace

SCENARIO("a crossover: one control moves both ends, the indication needs both, and either circuit locks both") {
  Bench b;
  b.run(1000);
  CHECK(b.code(Word::Reverse) == ControlResult::Applied);
  b.run(300);
  CHECK(b.t1.commands() == 1 && b.t1A.commands() == 1);
  CHECK(!b.cp.indications().is(FunctionClass::Switch, "1", Word::Normal));
  b.t1A.setJammed(true);
  b.run(3000);
  CHECK(!b.cp.indications().is(FunctionClass::Switch, "1", Word::Reverse));  // one end only
  b.t1A.setJammed(false);
  b.run(2000);
  CHECK(b.cp.indications().is(FunctionClass::Switch, "1", Word::Reverse));
  b.s.shunt(true);  // the OS circuit of one end
  b.run(300);
  CHECK(b.code(Word::Normal) == ControlResult::VitalIgnored);
  CHECK(!b.sw1A.WLR() && b.cp.lockedBy(b.sw1A) == "detector locking (T not proven clear)");
}

SCENARIO("points that leave the demand are a fault: the command is repeated three times, each after twice the wait, and then the points are given up") {
  Bench b;
  b.run(1000);
  CHECK(b.code(Word::Reverse) == ControlResult::Applied);
  b.run(3000);
  CHECK(b.cp.indications().is(FunctionClass::Switch, "1", Word::Reverse));
  CHECK(b.t1.commands() == 1 && b.t1A.commands() == 1);
  b.t1A.handThrow(TurnoutState::Normal);  // a follower leaves the end the gang was proven at
  b.run(200);
  CHECK(!b.cp.indications().is(FunctionClass::Switch, "1", Word::Reverse));  // the gang is indicated at neither end ...
  CHECK(!b.cp.indications().is(FunctionClass::Switch, "1", Word::Normal));
  CHECK(b.t1A.commands() == 2 && b.t1A.lastCommand() == TurnoutCommand::Reverse);  // ... and the follower is told REVERSE again
  CHECK(b.t1.commands() == 1);  // the leader, which stayed, is left alone
  b.run(3000);
  CHECK(b.cp.indications().is(FunctionClass::Switch, "1", Word::Reverse));
  CHECK(b.t1A.commands() == 2 && !b.sw1A.gaveUp());  // one repeat mended it

  b.t1.setJammed(true);  // the same for the leader, and for points that do not come back
  b.t1.handThrow(TurnoutState::Normal);
  b.run(200);
  CHECK(b.t1.commands() == 2);  // at once
  b.run(2100);
  CHECK(b.t1.commands() == 3);  // after the travel timeout (2 s)
  b.run(4100);
  CHECK(b.t1.commands() == 4 && !b.sw1.gaveUp());  // after twice that
  b.run(8100);
  CHECK(b.t1.commands() == 4 && b.sw1.gaveUp());  // and no more: a maintainer's matter
  b.run(60000);
  CHECK(b.t1.commands() == 4 && !b.cp.indications().is(FunctionClass::Switch, "1", Word::Reverse));
  b.t1.setJammed(false);  // mended: the next demand is a new start
  CHECK(b.code(Word::Normal) == ControlResult::Applied);
  b.run(3000);
  CHECK(b.cp.indications().is(FunctionClass::Switch, "1", Word::Normal) && !b.sw1.gaveUp());
}

SCENARIO("a command that never took is repeated the same way, and not at all while anything locks the points") {
  Bench b;
  b.run(1000);
  b.t1A.setJammed(true);
  CHECK(b.code(Word::Reverse) == ControlResult::Applied);
  b.run(1900);
  CHECK(b.t1A.commands() == 1);
  b.s.shunt(true);  // a train on the points: nothing is repeated
  b.run(20000);
  CHECK(b.t1A.commands() == 1 && !b.sw1A.gaveUp());
  b.s.shunt(false);
  b.run(500);
  CHECK(b.t1A.commands() == 2);
}

SCENARIO("an uncontrolled switch with a motor follows its crew's lever with no lock and no office") {
  Bench b;
  b.run(1000);
  b.lever3.throwTo(TurnoutState::Reverse);
  b.run(2000);
  CHECK(b.t3.commands() == 1 && b.sw3.provenAt(Position::Reverse) && b.lever3.reverseLit());
  engine::ControlTransaction c = b.cp.newControls();
  c.assertFunction(FunctionClass::Switch, "3", Word::Normal);
  CHECK(b.cp.apply(c) == ControlResult::Malformed);  // the dispatcher has no part
}

SCENARIO("refused at configuration: controlled points with no motor, a lever for a switch only the dispatcher works, a follower of a follower") {
  StandInTurnout t1, t2, t3;
  StandInSwitchLever lever;
  engine::Plant a{"A"};
  a.addSwitch("1", Authorization::Controlled, Operation::Manual, t1);
  CHECK(a.configurationRefused());
  engine::Plant b{"B"};
  b.addSwitchLever(lever, b.addSwitch("1", Authorization::Controlled, Operation::Power, t1));
  CHECK(b.configurationRefused());
  engine::Plant c{"C"};
  engine::Switch& m = c.addSwitch("1", Authorization::Locked, Operation::Power, t1);
  c.addFollower("1B", c.addFollower("1A", m, t2), t3);
  CHECK(c.configurationRefused());
}

int main() { return codeline::scenario::run(); }
