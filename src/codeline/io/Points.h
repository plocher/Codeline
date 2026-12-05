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
  // False while the thing the bit is on does not respond, and its owner has
  // given up trying (retries used up; a node declared offline). A read then
  // gives the last value that was read while it did.
  virtual bool healthy() const { return true; }
  // True for a bit on a proxy: a remote node that stands in for the hardware
  // (a C/MRI node). False for a bit on hardware of the appliance's own
  // processor (a pin, an I/O chip on its bus).
  virtual bool viaProxy() const { return false; }
};

struct IBitOut {
  virtual ~IBitOut() = default;
  virtual void write(bool asserted) = 0;
  // The third state of an output: not driven at all. Some devices can do it
  // (a pin made an input, an output disabled, its power removed) and some
  // cannot; one that cannot ignores this and stays as it was last written.
  // The next write() drives the output again.
  virtual void release() {}
  // False while the thing the bit is on cannot be reached. A write then goes
  // to the owner's image of its outputs and reaches the pin when the thing
  // answers again: whoever owns the pins restores them (a C/MRI host sends
  // its whole output image in every frame; chip code writes its image back
  // when the chip returns).
  virtual bool healthy() const { return true; }
  virtual bool viaProxy() const { return false; }  // as IBitIn::viaProxy()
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
  // Whether the chip or node that owns these wires answers its bus. When it
  // answers again, every output its owner has written is put on its wire.
  bool answering() const { return answering_; }
  void setAnswering(bool on) {
    if (on && !answering_) {
      for (size_t i = 0; i < kMaxBits; ++i) {
        if (written_[i]) level_[i] = image_[i];
      }
    }
    answering_ = on;
  }

  // Whether these wires belong to a proxy (a remote node) and not to a chip.
  bool proxy() const { return proxy_; }
  void setProxy(bool on) { proxy_ = on; }

  // The owner writes an output. It is kept in the owner's image, and is on
  // the wire only while the chip or node answers.
  void writeOutput(size_t i, bool high) {
    if (i >= kMaxBits) return;
    written_[i] = true;
    image_[i] = high;
    if (answering_) level_[i] = high;
  }

  // The owner stops driving an output, where the chip or node can: the wire
  // goes to its undriven level and the owner's image forgets the output.
  void releaseOutput(size_t i) {
    if (i >= kMaxBits || !releasable_) return;
    written_[i] = false;
    image_[i] = true;
    if (answering_) level_[i] = true;
  }
  // Whether the owner can stop driving an output at all (a C/MRI node's
  // output bit is always one value or the other).
  void setReleasable(bool on) { releasable_ = on; }

  BitImage() {
    for (bool& l : level_) l = true;
    for (bool& l : image_) l = true;
    for (bool& w : written_) w = false;
  }

private:
  bool level_[kMaxBits];    // the wires
  bool image_[kMaxBits];    // the owner's image of its outputs
  bool written_[kMaxBits];  // which of them the owner has ever written
  bool answering_ = true;
  bool proxy_ = false;
  bool releasable_ = true;
};

// One wire of a BitImage, as a handle. A NEAR handle goes through the chip or
// node: while that does not answer it is unhealthy, reads stale, and its
// writes wait in the owner's image until it answers again. A FAR handle is the wire itself, for whatever is connected to the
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
    const bool high = asserted == (sense_ == Sense::AssertedHigh);
    if (side_ == Side::Near) image_->writeOutput(index_, high);
    else image_->setLevel(index_, high);
  }

  void release() override {
    if (connected() && side_ == Side::Near) image_->releaseOutput(index_);
  }

  bool healthy() const override { return connected() && (side_ == Side::Far || image_->answering()); }
  bool viaProxy() const override { return connected() && image_->proxy(); }

private:
  BitImage* image_ = nullptr;
  size_t index_ = 0;
  Sense sense_ = Sense::AssertedLow;
  Side side_ = Side::Near;
  mutable bool last_ = false;
};

}  // namespace codeline::io
