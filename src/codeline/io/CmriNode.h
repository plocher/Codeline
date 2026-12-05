// One C/MRI node, as the host holds it: the IB[] input bytes last received
// and the OB[] output bytes to send. A node is plain remote I/O.
//
// Bits are numbered from 1, as the layout file writes them (IB.1, OB.1).
// Bit 1 is the least significant bit of byte 0. That conversion lives in this
// file and nowhere else.
//
// There is no polling here. Whoever exchanges bytes with the real node (or a
// scenario playing the node) uses the byte accessors and says whether the
// node answered its last poll.
//
//   in(bit)    the host's view of an input bit, as last received
//   out(bit)   an output bit the host sets
//   feed(bit)  the node's side of an input bit: what the node will report
//   probe(bit) the node's side of an output bit: what the node was told
//
// A host proves a remote input only as far as "the node answered the poll":
// a node may hold a stale value of its own and still answer.
#pragma once

#include <cstddef>
#include <cstdint>

#include "codeline/io/Points.h"

namespace codeline::io {

class CmriNode {
public:
  static constexpr size_t kMaxBytes = BitImage::kMaxBits / 8;

  CmriNode(size_t input_bytes, size_t output_bytes)
      : input_bits_(8 * (input_bytes < kMaxBytes ? input_bytes : kMaxBytes)),
        output_bits_(8 * (output_bytes < kMaxBytes ? output_bytes : kMaxBytes)) {
    ib_.setProxy(true);  // a node stands in for the hardware
    ob_.setProxy(true);
    ob_.setReleasable(false);  // an output bit of a node is always 0 or 1
  }

  size_t inputBits() const { return input_bits_; }
  size_t outputBits() const { return output_bits_; }

  // Sense says which bit value means asserted: AssertedLow is 0. Every bit
  // starts at 1, the idle value of an asserted-low wire, so nothing is asserted
  // before the first write or the first poll.
  WireBit& in(size_t bit, Sense sense = Sense::AssertedLow) {
    return handle(ib_, in_, bit, input_bits_, sense, WireBit::Side::Near);
  }
  WireBit& out(size_t bit, Sense sense = Sense::AssertedLow) {
    return handle(ob_, out_, bit, output_bits_, sense, WireBit::Side::Near);
  }
  WireBit& feed(size_t bit, Sense sense = Sense::AssertedLow) {
    return handle(ib_, feed_, bit, input_bits_, sense, WireBit::Side::Far);
  }
  WireBit& probe(size_t bit, Sense sense = Sense::AssertedLow) {
    return handle(ob_, probe_, bit, output_bits_, sense, WireBit::Side::Far);
  }

  // ---- the byte image, for whoever exchanges it with the node ----

  uint8_t outputByte(size_t i) const { return byteOf(ob_, i); }
  uint8_t inputByte(size_t i) const { return byteOf(ib_, i); }
  void setInputByte(size_t i, uint8_t value) {
    for (size_t b = 0; b < 8; ++b) ib_.setLevel(8 * i + b, (value >> b) & 1u);
  }

  // The node answered, or did not answer, its last poll.
  void setAnswering(bool on) {
    ib_.setAnswering(on);
    ob_.setAnswering(on);
  }
  bool answering() const { return ib_.answering(); }

private:
  static uint8_t byteOf(const BitImage& image, size_t i) {
    uint8_t v = 0;
    for (size_t b = 0; b < 8; ++b) v = static_cast<uint8_t>(v | (image.level(8 * i + b) ? 1u << b : 0u));
    return v;
  }

  WireBit& handle(BitImage& image, WireBit* set, size_t bit, size_t count, Sense sense, WireBit::Side side) {
    if (bit < 1 || bit > count) return unconnected_;  // bits are numbered from 1
    // A bit has one sense on each side, set by the first request for its handle.
    if (!set[bit - 1].connected()) set[bit - 1] = WireBit(image, bit - 1, sense, side);
    return set[bit - 1].sense() == sense ? set[bit - 1] : unconnected_;
  }

  size_t input_bits_;
  size_t output_bits_;
  BitImage ib_;
  BitImage ob_;
  WireBit in_[BitImage::kMaxBits];
  WireBit out_[BitImage::kMaxBits];
  WireBit feed_[BitImage::kMaxBits];
  WireBit probe_[BitImage::kMaxBits];
  WireBit unconnected_;  // a bit the node does not have: never healthy
};

}  // namespace codeline::io
