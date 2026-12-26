// The two timers that a term's equation may use (catalog, section 1):
//
//   slow pick-up  TON  asserted only after its condition has held for the
//                      whole time; drops at once
//   slow release  TOF  asserted at once, and stays asserted for the time
//                      after its condition has ended
//
// Each is a duration on now_ms and never a count of ticks: Q is the same
// whatever the rate of the tick, as far as a tick can see (a timer is
// evaluated once in each tick, so it holds for at least one).
//
// Both are the IEC 61131-3 function blocks, called as one: Q := T(IN, PT).
// PT is given at each call because it is provisioning of the object that
// holds the timer, not state of the timer. Both start with Q false.
//
// Arithmetic is modulo 2^32, so a timer is correct across the rollover of
// now_ms. Once a timer has run out it reads its start no more, so a condition
// that stands for longer than 2^32 ms (49 days) does not run it again.
#pragma once

#include <cstdint>

namespace codeline::model {

// interlocking.report_delay, the layout's one report delay: its default
// (Cluster:INTERLOCKING). An object is given the value as its own
// provisioning; none reads an interlocking.
inline constexpr uint32_t kReportDelayMs = 100;

// Slow pick-up.
class TON {
public:
  bool operator()(bool in, uint32_t pt_ms, uint32_t now_ms) {
    if (!in) {
      timing_ = false;
      q_ = false;
      return false;
    }
    if (!timing_) {
      timing_ = true;
      since_ms_ = now_ms;
    }
    if (!q_ && now_ms - since_ms_ >= pt_ms) q_ = true;
    return q_;
  }
  bool q() const { return q_; }

private:
  bool timing_ = false;  // IN stood at the last evaluation
  bool q_ = false;
  uint32_t since_ms_ = 0;  // the evaluation at which IN was first seen
};

// Slow release.
class TOF {
public:
  bool operator()(bool in, uint32_t pt_ms, uint32_t now_ms) {
    if (in) {
      held_ = true;
      q_ = true;
      return true;
    }
    if (held_) {
      held_ = false;
      since_ms_ = now_ms;
    }
    if (q_ && now_ms - since_ms_ >= pt_ms) q_ = false;
    return q_;
  }
  bool q() const { return q_; }

private:
  bool held_ = false;  // IN stood at the last evaluation
  bool q_ = false;
  uint32_t since_ms_ = 0;  // the evaluation at which IN was first seen ended
};

}  // namespace codeline::model
