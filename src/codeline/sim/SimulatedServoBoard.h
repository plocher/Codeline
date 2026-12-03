// A servo board, in memory: 16 channels that hand out position channels
// (codeline/io/PositionChannel.h), and the servos plugged into them.
//
// It stands for two kinds of board. A plain one (a PWM chip such as a
// PCA9685) only drives. One that measures each servo's current (a PMIC board)
// can also tell a jammed servo and an empty channel. There is no register
// code here.
//
// A simulated servo's shaft goes at once to the position its channel is
// given: the ramp is the driver's, and a servo follows a slow ramp closely.
// A jammed shaft stays where it is. A detached servo keeps its shaft.
#pragma once

#include <cstddef>
#include <cstdint>

#include "codeline/io/PositionChannel.h"

namespace codeline {

class SimulatedServoBoard {
public:
  static constexpr size_t kChannels = 16;

  explicit SimulatedServoBoard(bool measures_current = false) : measures_current_(measures_current) {
    for (size_t i = 0; i < kChannels; ++i) channels_[i].board = this;
  }

  io::IPositionChannel& channel(size_t i) { return channels_[i < kChannels ? i : 0]; }

  // ---- the board ----
  void setAnswering(bool on) {
    answering_ = on;
    if (on) {
      for (Channel& c : channels_) c.apply();  // the owner's image goes back to the outputs
    }
  }
  void setProxy(bool on) { proxy_ = on; }

  // ---- the servos ----
  void jam(size_t i, bool jammed) {
    channels_[i].stuck = jammed;
    channels_[i].apply();
  }
  void unplug(size_t i, bool unplugged) { channels_[i].unplugged = unplugged; }
  void forceShaft(size_t i, uint16_t position) { channels_[i].shaft = position; }  // moved by hand while limp

  // ---- observation ----
  uint16_t shaft(size_t i) const { return channels_[i].shaft; }  // where the servo's shaft is
  bool driven(size_t i) const { return channels_[i].out_driven; }  // a drive signal is on the pin
  uint32_t writes(size_t i) const { return channels_[i].writes; }

private:
  struct Channel final : io::IPositionChannel {
    SimulatedServoBoard* board = nullptr;
    // The owner's image, and what is on the pin.
    bool want_driven = false;
    uint16_t want = 0;
    bool out_driven = false;
    uint16_t out = 0;
    uint16_t shaft = 5000;  // a servo is found wherever it was left
    bool stuck = false;  // the shaft cannot move
    bool unplugged = false;
    uint32_t writes = 0;

    void write(uint16_t position) override {
      want_driven = true;
      want = position;
      ++writes;
      apply();
    }
    void detach() override {
      want_driven = false;
      apply();
    }
    void apply() {
      if (!board->answering_) return;  // waits in the image until the board answers
      out_driven = want_driven;
      out = want;
      if (out_driven && !stuck && !unplugged) shaft = out;
    }
    bool healthy() const override { return board->answering_; }
    bool viaProxy() const override { return board->proxy_; }
    bool measuresCurrent() const override { return board->measures_current_; }
    bool stalled() const { return out_driven && stuck && shaft != out; }
    bool jammed() const override { return board->measures_current_ && !unplugged && stalled(); }
    bool missing() const override { return board->measures_current_ && unplugged; }
  };

  bool measures_current_;
  bool answering_ = true;
  bool proxy_ = false;
  Channel channels_[kChannels];
};

}  // namespace codeline
