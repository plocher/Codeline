// Object:SIGNAL as the catalog states it (docs/DataModelObjects.md, section
// 11). One scenario here for each Gherkin scenario there that a signal alone
// can show, under the feature's name; a comment marks where a step had to be
// made exact. The masts are stand-in appliances behind the real IMast.
//
// The input terms (RC, TP, LAR, RAR, LD, RD) are written by the scenario
// with the signal's commands, as the interlocking would.
//
// Not here: the last two scenarios of "An automatic block signal" (a
// hand-thrown switch in the block). They need what an interlocking does for
// an automatic block signal, which is not built.
#include "codeline/model/Signal.h"
#include "codeline/testing/EngineStandIns.h"
#include "scenario.h"

using namespace codeline;
using codeline::model::Signal;
using codeline::model::SignalDemand;
using codeline::model::SignalKind;
using codeline::model::SignalProvisioning;
using codeline::model::SignalRoute;
using codeline::testing::StandInMast;

static constexpr uint32_t kTickMs = 10;
static constexpr uint32_t kDelayMs = model::kReportDelayMs;  // interlocking.report_delay
static constexpr uint32_t kTimeMs = 2000;                    // signal.time
static constexpr uint32_t kLatencyMs = 30;                   // a mast hears a command within the delay

// A signal with a mast for each direction, each with one route.
struct Bench {
  StandInMast m2LA, m2RA;
  Signal sig;
  Signal::MastId left_mast, right_mast;
  Signal::RouteId rL, rR;
  uint32_t now = 1000;

  explicit Bench(SignalKind kind = SignalKind::Absolute, uint32_t wait_ms = 0)
      : sig(SignalProvisioning{"2", kind, kTimeMs, kDelayMs}) {
    m2LA.setLatencyMs(kLatencyMs);
    m2RA.setLatencyMs(kLatencyMs);
    left_mast = sig.addMast(SignalDemand::Left, m2LA);
    rL = sig.addRoute(left_mast, SignalRoute{wait_ms, SignalIndication::Approach, SignalIndication::Clear});
    if (kind == SignalKind::Absolute) {
      right_mast = sig.addMast(SignalDemand::Right, m2RA);
      rR = sig.addRoute(right_mast);
    } else {
      right_mast = rR = Signal::kNone;  // an automatic block signal has masts for one direction
    }
  }

  void tick() {
    now += kTickMs;
    m2LA.tick(now);
    m2RA.tick(now);
    sig.tick(now);
  }
  void pass(uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) tick();
  }
};

// The Background of "A signal clears with two consents": every mast reports STOP, the OS
// section and both approaches are vacant. Both sticks are then up.
struct Ready : Bench {
  explicit Ready(uint32_t wait_ms = 0) : Bench(SignalKind::Absolute, wait_ms) {
    sig.osVacant();
    sig.approachVacantLeft();
    sig.approachVacantRight();
    pass(2 * kDelayMs);
  }
  // "Given mast 2LA shows APPROACH"
  void clearLeft() {
    sig.left();
    sig.allow(rL);
    pass(2 * kDelayMs);
  }
};

// ---- Feature: A signal about which nothing has been asked ----

SCENARIO("a signal about which nothing has been asked: it asks for stop, and every mast shows stop") {
  Bench b;
  b.pass(2 * kDelayMs);
  CHECK(b.sig.demanded() == SignalDemand::Stop);
  CHECK(b.m2LA.commands() == 1 && b.m2LA.lastCommand() == SignalIndication::Stop);
  CHECK(b.m2RA.commands() == 1 && b.m2RA.lastCommand() == SignalIndication::Stop);
  CHECK(b.sig.valid());
}

// ---- Feature: A signal that the dispatcher works ----

SCENARIO("a signal that the dispatcher works: a demand to the left holds every mast to the right at stop") {
  Ready b;
  b.sig.left();
  b.sig.allow(b.rL);
  b.sig.allow(b.rR);  // even with the consent to its route
  b.pass(2 * kDelayMs);
  CHECK(b.sig.demanded() == SignalDemand::Left);
  CHECK(b.sig.commanded(b.right_mast) == SignalIndication::Stop);
  CHECK(b.m2RA.lastCommand() == SignalIndication::Stop);
}

SCENARIO("a signal that the dispatcher works: a demand to the right holds every mast to the left at stop") {
  Ready b;
  b.sig.right();
  b.sig.allow(b.rL);
  b.sig.allow(b.rR);
  b.pass(2 * kDelayMs);
  CHECK(b.sig.demanded() == SignalDemand::Right);
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Stop);
  CHECK(b.m2LA.lastCommand() == SignalIndication::Stop);
}

SCENARIO("a signal that the dispatcher works: stop holds every mast at stop") {
  Ready b;
  b.clearLeft();
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Approach);
  b.sig.stop();
  b.tick();
  CHECK(b.sig.demanded() == SignalDemand::Stop);
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Stop);
  CHECK(b.sig.commanded(b.right_mast) == SignalIndication::Stop);
}

// ---- Feature: A signal clears with two consents ----

SCENARIO("a signal clears with two consents: the request alone does not clear the mast") {
  Ready b;
  b.sig.left();
  b.pass(2 * kDelayMs);
  CHECK(b.sig.direction() == SignalDemand::Stop);
  CHECK(b.sig.demanded() == SignalDemand::Left);  // and the signal holds what it was asked
}

SCENARIO("a signal clears with two consents: the consent alone does not clear the mast") {
  Ready b;
  b.sig.allow(b.rL);
  b.pass(2 * kDelayMs);
  CHECK(b.sig.direction() == SignalDemand::Stop);
}

SCENARIO("a signal clears with two consents: with both, the stick drops first and the mast clears a tick later") {
  Ready b;
  b.sig.left();
  b.sig.allow(b.rL);
  b.tick();
  CHECK(!b.sig.terms().LAS);
  CHECK(b.sig.direction() == SignalDemand::Stop);
  b.tick();
  CHECK(b.sig.direction() == SignalDemand::Left);
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Approach);
  b.pass(kLatencyMs);
  CHECK(b.m2LA.state().indication == SignalIndication::Approach);
}

SCENARIO("a signal clears with two consents: what is in front raises it to clear") {
  Ready b;
  b.clearLeft();
  b.sig.aheadProceedLeft();
  b.tick();
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Clear);
  CHECK(b.sig.routeTerms(b.rL).D);
}

SCENARIO("a signal clears with two consents: a train that takes the signal ends the request") {
  Ready b;
  b.clearLeft();
  b.sig.approachOccupiedLeft();  // the train came from the approach
  b.sig.osOccupied();
  b.sig.deny(b.rL);
  b.tick();
  CHECK(b.sig.demanded() == SignalDemand::Stop);
  CHECK(!b.sig.timing());
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Stop);
  b.pass(2 * kDelayMs);
  CHECK(b.sig.terms().LAS);  // released with no time: the train took the signal
  CHECK(!b.sig.timing());
}

SCENARIO("a signal clears with two consents: a consent withdrawn with no train ends the request") {
  Ready b;
  b.clearLeft();
  b.sig.deny(b.rL);
  b.tick();
  CHECK(b.sig.demanded() == SignalDemand::Stop);
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Stop);
}

SCENARIO("a signal clears with two consents: taken away with the approach vacant, it is released when the mast reports stop") {
  Ready b;
  b.clearLeft();
  b.sig.stop();
  b.tick();
  CHECK(!b.sig.terms().LAS);
  b.pass(kDelayMs);
  CHECK(b.m2LA.state().indication == SignalIndication::Stop);
  CHECK(b.sig.terms().LAS);
  CHECK(!b.sig.timing());
}

// The catalog has one tick between the request and stop(). A mast clears in two ticks, so after
// one the mast was never commanded to proceed and its proof of stop rightly stands. Two here.
// The mast is slow to turn its heads, and hears the command to stop late, so that it reports
// APPROACH after the signal was put to stop.
SCENARIO("a signal clears with two consents: a report of stop that is older than the command is not taken as proof") {
  Ready b;
  b.m2LA.setLatencyMs(kTickMs);
  b.m2LA.setConfirmMs(40);
  b.sig.left();
  b.sig.allow(b.rL);
  b.tick();
  b.tick();
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Approach);
  b.sig.stop();  // before mast 2LA has reported anything new
  b.tick();
  b.m2LA.setLatencyMs(80);  // the command to stop is on its way for that long
  CHECK(b.m2LA.state().indication == SignalIndication::Stop);  // the report from before it cleared
  CHECK(!b.sig.terms().LGP);
  CHECK(!b.sig.terms().LAS);
  b.pass(50);
  CHECK(b.m2LA.state().indication == SignalIndication::Approach);  // before the delay has passed
  b.pass(50);
  CHECK(!b.sig.terms().LGP);  // the delay has passed
  b.pass(50);
  CHECK(b.m2LA.state().indication == SignalIndication::Stop);
  CHECK(b.sig.terms().LGP);
}

SCENARIO("a signal clears with two consents: taken away with the approach occupied, the time runs") {
  Ready b;
  b.clearLeft();
  b.sig.approachOccupiedLeft();
  b.sig.stop();
  b.pass(kDelayMs + kLatencyMs);
  CHECK(b.m2LA.state().indication == SignalIndication::Stop);
  CHECK(b.sig.timing());
  CHECK(!b.sig.terms().LAS);
  b.pass(kTimeMs - 2 * kDelayMs);
  CHECK(b.sig.timing());  // not yet
  CHECK(!b.sig.terms().LAS);
  b.pass(3 * kDelayMs);
  CHECK(b.sig.terms().LAS);
  CHECK(!b.sig.timing());
}

SCENARIO("a signal clears with two consents: while the time runs, the other direction does not clear") {
  Ready b;
  b.clearLeft();
  b.sig.approachOccupiedLeft();
  b.sig.stop();
  b.pass(kDelayMs + kLatencyMs);
  CHECK(b.sig.timing());
  b.sig.right();
  b.sig.allow(b.rR);
  b.pass(2 * kDelayMs);
  CHECK(b.sig.direction() == SignalDemand::Stop);
  CHECK(b.sig.commanded(b.right_mast) == SignalIndication::Stop);
}

// "A signal that states none is a finding, and the time is never taken as zero" (signal.time).
SCENARIO("a signal whose time is not stated is never released by time: a train or a vacant approach releases it") {
  StandInMast mast;
  Signal sig({"2", SignalKind::Absolute});
  sig.addMast(SignalDemand::Left, mast);
  sig.osVacant();
  uint32_t now = 1000;
  const auto pass = [&](uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) {
      now += kTickMs;
      mast.tick(now);
      sig.tick(now);
    }
  };
  pass(60 * 60 * 1000);  // an hour from the start, with the approach occupied
  CHECK(sig.timing());
  CHECK(!sig.terms().TE);
  CHECK(!sig.terms().LAS);
  sig.approachVacantLeft();
  pass(2 * kTickMs);
  CHECK(sig.terms().LAS);
  CHECK(!sig.timing());
}

// ---- Feature: A signal onto track whose H another place gives ----

SCENARIO("a signal onto track whose H another place gives: the stick drops at once, and the mast clears only after the wait") {
  Ready b(2 * kDelayMs);
  b.sig.allow(b.rL);
  b.sig.left();
  b.tick();
  CHECK(!b.sig.terms().LAS);
  b.tick();
  CHECK(b.sig.direction() == SignalDemand::Stop);
  b.pass(2 * kDelayMs - 2 * kTickMs);
  CHECK(b.sig.direction() == SignalDemand::Stop);  // one tick short of the wait
  b.pass(2 * kTickMs);
  CHECK(b.sig.direction() == SignalDemand::Left);
}

// Two scenarios of the catalog. With the approach vacant no mast was commanded
// to proceed, so LGP stands, the stick comes back
// in step 2 of the tick of the deny(), and step 4 then finds the stick up and keeps the request.
// With the approach occupied the stick stays down, and step 4 ends the request.
SCENARIO("a signal onto track whose H another place gives: a consent that is withdrawn in the wait leaves no mast cleared, and ends the request only where the approach is occupied") {
  {
    Ready b(2 * kDelayMs);
    const uint32_t before = b.m2LA.commands();
    b.sig.allow(b.rL);
    b.sig.left();
    b.pass(kDelayMs);
    b.sig.deny(b.rL);  // before the wait has passed
    b.tick();
    CHECK(b.sig.terms().LAS);
    CHECK(b.sig.demanded() == SignalDemand::Left);  // the interlocking ends it
    b.pass(3 * kDelayMs);
    CHECK(b.m2LA.commands() == before);  // never commanded anything but the STOP of the start
    CHECK(b.sig.direction() == SignalDemand::Stop);
  }
  {
    Ready b(2 * kDelayMs);
    const uint32_t before = b.m2LA.commands();
    b.sig.allow(b.rL);
    b.sig.left();
    b.pass(kDelayMs);
    b.sig.approachOccupiedLeft();
    b.sig.deny(b.rL);
    b.tick();
    CHECK(b.sig.demanded() == SignalDemand::Stop);
    CHECK(!b.sig.terms().LAS);
    CHECK(b.sig.timing());  // the time runs, although no mast cleared
    b.pass(3 * kDelayMs);
    CHECK(b.m2LA.commands() == before);
  }
}

// ---- Feature: An automatic block signal ----
//
// The interlocking tells it: allow() while the block in front gives H and its own block is
// vacant, aheadProceed while the block in front gives D, and osOccupied() while its own block
// is occupied. The approach is vacant in these, so the stick is up without the time of the start.

struct Automatic : Bench {
  Automatic() : Bench(SignalKind::AutomaticBlock) {
    sig.osVacant();  // the track circuit of its block is vacant
    sig.approachVacantLeft();
    pass(2 * kDelayMs);
  }
};

SCENARIO("an automatic block signal: without H from the block in front, the mast shows stop") {
  Automatic b;
  b.sig.deny(b.rL);
  b.sig.aheadStopLeft();
  b.pass(2 * kDelayMs);
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Stop);
  CHECK(b.sig.demanded() == SignalDemand::Left);  // it has no lever: its request is held
}

SCENARIO("an automatic block signal: with H and without D, the route allows approach") {
  Automatic b;
  b.sig.allow(b.rL);
  b.sig.aheadStopLeft();
  b.pass(2 * kDelayMs);
  CHECK(b.sig.allows(b.rL) == SignalIndication::Approach);
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Approach);
}

SCENARIO("an automatic block signal: with H and D, the route allows clear") {
  Automatic b;
  b.sig.allow(b.rL);
  b.sig.aheadProceedLeft();
  b.pass(2 * kDelayMs);
  CHECK(b.sig.allows(b.rL) == SignalIndication::Clear);
}

SCENARIO("an automatic block signal: a train in its own block holds the mast at stop") {
  Automatic b;
  b.sig.allow(b.rL);
  b.sig.aheadProceedLeft();
  b.pass(2 * kDelayMs);
  b.sig.osOccupied();
  b.sig.deny(b.rL);
  b.tick();
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Stop);
  CHECK(b.sig.demanded() == SignalDemand::Left);  // step 4 does not apply: the request stands
  b.sig.osVacant();  // the train has left the block
  b.sig.allow(b.rL);
  b.pass(2 * kDelayMs);
  CHECK(b.sig.commanded(b.left_mast) == SignalIndication::Clear);  // and nobody asked again
}

// Stated by the catalog's text, with no Gherkin scenario there.
SCENARIO("an automatic block signal: a train that passes it from its approach picks the directional stick up, and one from the far end does not") {
  {
    Automatic b;
    b.sig.allow(b.rL);
    b.pass(2 * kDelayMs);
    b.sig.approachOccupiedLeft();  // the train is on the approach
    b.tick();
    b.sig.osOccupied();  // and enters the block, in the tick in which the mast still shows proceed
    b.sig.deny(b.rL);
    b.tick();
    CHECK(b.sig.terms().SR);
    b.sig.approachVacantLeft();
    b.pass(2 * kDelayMs);
    CHECK(b.sig.terms().SR);  // held while the train is in its block
    b.sig.osVacant();
    b.tick();
    CHECK(!b.sig.terms().SR);
  }
  {
    Automatic b;
    b.sig.allow(b.rL);
    b.pass(2 * kDelayMs);
    b.sig.osOccupied();  // a train enters the block, and the approach is vacant
    b.sig.deny(b.rL);
    b.pass(2 * kDelayMs);
    CHECK(!b.sig.terms().SR);
  }
}

SCENARIO("an automatic block signal is not fleeted") {
  Automatic b;
  b.sig.fleet();
  b.tick();
  CHECK(!b.sig.fleeting());
}

// ---- Stated by the catalog's text, with no Gherkin scenario there ----

SCENARIO("a signal with masts for one direction has the terms of that direction only") {
  StandInMast mast;
  Signal sig(SignalProvisioning{"4", SignalKind::Absolute, kTimeMs, kDelayMs});
  const Signal::MastId m = sig.addMast(SignalDemand::Right, mast);
  const Signal::RouteId r = sig.addRoute(m);
  sig.osVacant();
  sig.approachVacantRight();
  uint32_t now = 1000;
  auto pass = [&](uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) {
      now += kTickMs;
      mast.tick(now);
      sig.tick(now);
    }
  };
  pass(2 * kDelayMs);
  CHECK(sig.terms().RAS);
  CHECK(!sig.timing());  // no time runs for a direction that has no mast
  sig.right();
  sig.allow(r);
  pass(2 * kDelayMs);
  CHECK(sig.direction() == SignalDemand::Right);  // and its absent stick does not hold the mast
}

SCENARIO("a signal holds no more masts and routes than its bound, and says so") {
  StandInMast masts[Signal::kMaxMasts + 1];
  Signal sig(SignalProvisioning{});
  Signal::MastId last = Signal::kNone;
  for (uint8_t i = 0; i < Signal::kMaxMasts; ++i) last = sig.addMast(SignalDemand::Left, masts[i]);
  CHECK(last == Signal::kMaxMasts - 1);
  CHECK(sig.valid());
  for (uint8_t i = 0; i < Signal::kMaxRoutes; ++i) CHECK(sig.addRoute(0) == i);
  CHECK(sig.valid());
  CHECK(sig.addRoute(0) == Signal::kNone);
  CHECK(!sig.valid());
  CHECK(sig.addMast(SignalDemand::Left, masts[Signal::kMaxMasts]) == Signal::kNone);
}

int main() { return codeline::scenario::run(); }
