// Bit handles: one input bit or one output bit, as a driver sees it.
//
// A driver is written against the appliance's functional API. Where its
// machine is worked by bits, it is handed these, so the same driver runs on a
// pin of an I/O expander and on a bit of a C/MRI node.
//
// A handle speaks in ASSERTED and not asserted. The electrical sense of the
// wire (asserted-low is the norm on these layouts) is applied inside the
// handle and nowhere else: no driver and no core inverts.
#pragma once

#include <cstddef>
#include <cstdint>

namespace codeline::io {

enum class Sense : uint8_t { AssertedLow, AssertedHigh };

struct IBitIn {
  virtual ~IBitIn() = default;
  virtual bool read() const = 0;  // true = asserted
  // False while the thing the bit is on cannot be reached. A read then gives
  // the last value that was read while it could.
  virtual bool healthy() const { return true; }
};

struct IBitOut {
  virtual ~IBitOut() = default;
  virtual void write(bool asserted) = 0;
  // False while the thing the bit is on cannot be reached. A write is then lost.
  virtual bool healthy() const { return true; }
};

// The levels of a set of wires, in memory. `true` is the high level. A wire
// that nothing drives is high (a pull-up), which is "not asserted" for an
// asserted-low bit.
class BitImage {
public:
  static constexpr size_t kMaxBits = 128;

  bool level(size_t i) const { return i < kMaxBits ? level_[i] : true; }
  void setLevel(size_t i, bool high) {
    if (i < kMaxBits) level_[i] = high;
  }
  // Whether the chip or node that owns these wires answers its bus.
  bool answering() const { return answering_; }
  void setAnswering(bool on) { answering_ = on; }

  BitImage() {
    for (bool& l : level_) l = true;
  }

private:
  bool level_[kMaxBits];
  bool answering_ = true;
};

// One wire of a BitImage, as a handle. A NEAR handle goes through the chip or
// node: it is unhealthy, reads stale and loses writes while that does not
// answer. A FAR handle is the wire itself, for whatever is connected to the
// other end (a simulated machine, a scenario).
class WireBit final : public IBitIn, public IBitOut {
public:
  enum class Side : uint8_t { Near, Far };

  WireBit() = default;
  WireBit(BitImage& image, size_t index, Sense sense, Side side)
      : image_(&image), index_(index), sense_(sense), side_(side) {}

  bool connected() const { return image_ != nullptr && index_ < BitImage::kMaxBits; }
  Sense sense() const { return sense_; }

  bool read() const override {
    if (!connected()) return false;
    if (side_ == Side::Near && !image_->answering()) return last_;
    last_ = image_->level(index_) == (sense_ == Sense::AssertedHigh);
    return last_;
  }

  void write(bool asserted) override {
    if (!connected()) return;
    if (side_ == Side::Near && !image_->answering()) return;
    image_->setLevel(index_, asserted == (sense_ == Sense::AssertedHigh));
  }

  bool healthy() const override { return connected() && (side_ == Side::Far || image_->answering()); }

private:
  BitImage* image_ = nullptr;
  size_t index_ = 0;
  Sense sense_ = Sense::AssertedLow;
  Side side_ = Side::Near;
  mutable bool last_ = false;
};

}  // namespace codeline::io
