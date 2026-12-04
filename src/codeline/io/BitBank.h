// One I/O expander, in memory: 16 pins that hand out bit handles.
//
// It stands for a chip such as an MCP23017. There is no register code here: on
// hardware the same handles are backed by the expander library. A pin is used
// as an input or as an output by whoever takes its handle.
//
//   pin(i)    the field unit's side: through the chip (unhealthy and stale
//             while the chip does not answer; a write then waits in the
//             image and reaches the pin when the chip answers again)
//   wire(i)   the far end of the same wire: what is connected to the pin
//
// A pin has one sense on each side, set by the first request for its handle.
// A later request with the other sense is a wiring mistake and gets a handle
// that is never healthy.
#pragma once

#include <cstddef>

#include "codeline/io/Points.h"

namespace codeline::io {

class BitBank {
public:
  static constexpr size_t kPins = 16;

  // Port A is pins 0..7 and port B is pins 8..15, counted from 0 here. The layout
  // file counts from 1 (A1..A8, B1..B8); station/ApplianceFactory.h converts.
  static constexpr size_t A(size_t n) { return n; }
  static constexpr size_t B(size_t n) { return 8 + n; }

  WireBit& pin(size_t i, Sense sense = Sense::AssertedLow) {
    return handle(near_, i, sense, WireBit::Side::Near);
  }
  WireBit& wire(size_t i, Sense sense = Sense::AssertedLow) {
    return handle(far_, i, sense, WireBit::Side::Far);
  }

  // The chip stops or starts answering its bus.
  void setAnswering(bool on) { image_.setAnswering(on); }
  bool answering() const { return image_.answering(); }

private:
  WireBit& handle(WireBit* set, size_t i, Sense sense, WireBit::Side side) {
    if (i >= kPins) return unconnected_;
    if (!set[i].connected()) set[i] = WireBit(image_, i, sense, side);
    return set[i].sense() == sense ? set[i] : unconnected_;
  }

  BitImage image_;
  WireBit near_[kPins];
  WireBit far_[kPins];
  WireBit unconnected_;  // a pin that does not exist: never healthy
};

}  // namespace codeline::io
