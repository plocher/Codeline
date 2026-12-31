// The primitives of the Functional Data Model (docs/DataModelObjects.md,
// section 1): a term, and the two timers a term's equation may use.
#include "codeline/model/Term.h"
#include "codeline/model/Timers.h"
#include "scenario.h"

using codeline::model::Term;
using codeline::model::TOF;
using codeline::model::TON;

SCENARIO("a term starts unasserted, and reads true in an equation once it is asserted") {
  Term a, b;
  CHECK(!a.asserted());
  CHECK(!a);
  a = true;
  CHECK(a.asserted());
  CHECK(a && !b);
  b = a && !b;
  CHECK(b.asserted());
  a = false;
  CHECK(!a.asserted());
}

SCENARIO("a slow pick-up asserts only after its condition has held for the whole time") {
  TON t;
  CHECK(!t(false, 100, 1000));
  CHECK(!t(true, 100, 1010));   // the time starts here
  CHECK(!t(true, 100, 1109));
  CHECK(t(true, 100, 1110));
  CHECK(t(true, 100, 5000));
}

SCENARIO("a slow pick-up drops at once, and its time starts again") {
  TON t;
  t(true, 100, 1000);
  CHECK(t(true, 100, 1100));
  CHECK(!t(false, 100, 1101));
  CHECK(!t(true, 100, 1102));
  CHECK(!t(true, 100, 1201));
  CHECK(t(true, 100, 1202));
}

SCENARIO("a slow pick-up whose condition ends within the time never asserts") {
  TON t;
  CHECK(!t(true, 100, 1000));
  CHECK(!t(true, 100, 1090));
  CHECK(!t(false, 100, 1095));
  CHECK(!t(true, 100, 1100));  // 100 ms after the first, but the condition did not hold
  CHECK(!t(true, 100, 1199));
  CHECK(t(true, 100, 1200));
}

SCENARIO("a slow release asserts at once, and stays asserted for the time after its condition has ended") {
  TOF t;
  CHECK(!t(false, 100, 1000));
  CHECK(t(true, 100, 1010));
  CHECK(t(true, 100, 3000));
  CHECK(t(false, 100, 3010));  // the time starts here
  CHECK(t(false, 100, 3109));
  CHECK(!t(false, 100, 3110));
  CHECK(!t(false, 100, 9000));
}

SCENARIO("a slow release whose condition returns within the time starts the time again") {
  TOF t;
  t(true, 100, 1000);
  CHECK(t(false, 100, 1010));
  CHECK(t(true, 100, 1060));
  CHECK(t(false, 100, 1070));
  CHECK(t(false, 100, 1110));  // 100 ms after the first end: still asserted
  CHECK(t(false, 100, 1169));
  CHECK(!t(false, 100, 1170));
}

// One timer, evaluated every millisecond and evaluated every 40 ms: the same
// answer at every instant that both evaluate.
SCENARIO("a timer is a duration and not a count of ticks") {
  TON fast, slow;
  TOF fast_release, slow_release;
  for (uint32_t now = 1000; now <= 1400; ++now) {
    const bool in = now < 1200;  // the condition stands for 200 ms, then ends
    const bool q = fast(in, 100, now);
    const bool r = fast_release(in, 100, now);
    if ((now - 1000) % 40 == 0) {
      CHECK(slow(in, 100, now) == q);
      CHECK(slow_release(in, 100, now) == r);
    }
  }
}

SCENARIO("a timer is correct across the rollover of now_ms") {
  TON t;
  CHECK(!t(true, 100, 0xFFFFFFE0u));
  CHECK(!t(true, 100, 0x00000010u));  // 48 ms later
  CHECK(t(true, 100, 0x00000044u));   // 100 ms later
  TOF r;
  r(true, 100, 0xFFFFFF00u);
  CHECK(r(false, 100, 0xFFFFFFE0u));
  CHECK(r(false, 100, 0x00000010u));
  CHECK(!r(false, 100, 0x00000044u));
}

SCENARIO("a timer that has run out is not run again by a condition that outlasts the clock") {
  TON t;
  t(true, 100, 1000);
  CHECK(t(true, 100, 1100));
  CHECK(t(true, 100, 1050));  // now_ms has gone once around and stands just after the start
  TOF r;
  r(true, 100, 1000);
  r(false, 100, 1010);
  CHECK(!r(false, 100, 1110));
  CHECK(!r(false, 100, 1050));  // the same
}

int main() { return codeline::scenario::run(); }
