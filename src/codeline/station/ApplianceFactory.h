// Builds what stands below an appliance from its declaration in the station
// file: the name of a driver, and the pins it is handed.
//
//   appliance turnout Corporal:829 driver=bit pins=M:Corporal/0x21/B5,N:Corporal/0x21/B6,R:Corporal/0x21/B7 nv=...
//
// Drivers known here, by name:
//   sim   the simulated driver of the appliance's kind. No pins. This is also
//         what an appliance with no declaration gets.
//   bit   BitTurnoutDriver (turnouts only). Pins: M (the one output: asserted
//         means REVERSE), N and R (the point contacts), each optional. No M: a
//         switch with no motor, thrown by hand and only read.
//   servo ServoTurnoutDriver (turnouts only). Pins: M (the servo's channel on
//         a servo board, required), N and R (the point contacts, on a chip
//         that gives bits, each optional: with none, the driver reports its
//         own ramp).
//
// This is a host: no chip is talked to. Each declared I/O chip is a BitBank in
// memory (each servo board a SimulatedServoBoard), the driver is handed the
// near side of its pins, and a simulated machine is put on the far side. On a processor the same declaration would
// hand the driver pins backed by the chip's library.
//
// What is refused, before anything starts, is only what can be seen on paper:
//   - a driver name that is not known for this kind of appliance
//   - a pin on a chip that is not declared; a bit on a chip that gives none
//     (a servo board); a servo on a chip that positions none, or on a
//     PCA9685 that is not declared of the servo driver flavor
//   - a pin the chip does not have
//   - a pin that another appliance, or the same one, already claims
//   - a pin key the driver does not know
//   - a provisioned setting the declared pins cannot honour: more feedback
//     bits than are bound; a drive mode with no output; one output PULSED with
//     no feedback bit (BitTurnoutDriver.h says why)
// Whether the hardware is really there cannot be known without talking to it:
// that is the appliance's CONFIG_ERROR, not a refusal here.
#pragma once

#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "codeline/appliance/INvStore.h"
#include "codeline/appliance/ITurnout.h"
#include "codeline/drivers/BitTurnoutDriver.h"
#include "codeline/drivers/ServoTurnoutDriver.h"
#include "codeline/generated/Enums.h"
#include "codeline/io/BitBank.h"
#include "codeline/sim/SimPoints.h"
#include "codeline/sim/SimulatedServoBoard.h"
#include "codeline/sim/SimulatedTurnoutDriver.h"
#include "codeline/sim/SimulatedTurnoutMachine.h"
#include "codeline/station/StationFile.h"

namespace codeline::station {

// The I/O chips of the processors this host stands in for.
class Hardware {
public:
  struct Pin {
    io::BitBank* bank = nullptr;
    size_t index = 0;
    io::Sense sense = io::Sense::AssertedLow;  // the level at which the wire is asserted
    io::WireBit& pin() const { return bank->pin(index, sense); }    // the driver's side
    io::WireBit& wire() const { return bank->wire(index, sense); }  // the machine's side
  };

  struct Servo {
    SimulatedServoBoard* board = nullptr;
    size_t index = 0;
  };

  // How many bits a chip of this kind gives; -1: not a kind this host knows.
  // A PCA9685 is known and gives none: its 16 channels position servos.
  static int bitsOf(const std::string& ic) {
    if (ic == "MCP23017" || ic == "MAX7313") return 16;
    if (ic == "GPIO") return 1;
    if (ic == "PCA9685") return 0;
    return -1;
  }

  bool declare(const ChipSpec& c, std::string& error) {
    const std::string name = c.processor + "/" + c.address;
    if (find(name) != nullptr) return error = "chip " + name + " is declared twice", false;
    if (bitsOf(c.ic) < 0) return error = "chip " + name + ": " + c.ic + " is not an IC this host knows", false;
    if (!c.flavor.empty() && c.ic != "PCA9685")
      return error = "chip " + name + ": a " + c.ic + " has no flavor (" + c.flavor + ")", false;
    chips_.push_back(std::make_unique<Chip>());  // in place: a bank's handles point into it
    chips_.back()->name = name;
    chips_.back()->ic = c.ic;
    chips_.back()->bits = bitsOf(c.ic);
    chips_.back()->flavor = c.flavor;
    return true;
  }

  // Claims "processor/chip/pin" for `who`, asserted at the level `sense`. A pin can be claimed once.
  bool claim(const std::string& ref, const std::string& who, io::Sense sense, Pin& out, std::string& error) {
    Chip* chip = nullptr;
    size_t index = 0;
    if (!claimOn(ref, who, false, chip, index, error)) return false;
    chip->sense[index] = sense;
    out = Pin{&chip->bank, index, sense};
    // STOPGAP pin.rest (tools/station_file.py): until its owner writes it, a pin rests not asserted, whatever
    // its sense. The in-memory chip rests high, which is asserted for an asserted-high pin.
    out.wire().write(false);
    return true;
  }

  // The same for a servo's channel on a servo board.
  bool claimServo(const std::string& ref, const std::string& who, Servo& out, std::string& error) {
    Chip* chip = nullptr;
    size_t index = 0;
    if (!claimOn(ref, who, true, chip, index, error)) return false;
    out = Servo{&chip->servos, index};
    return true;
  }

  // The servo board a channel is on, and the channel (a scenario's fault injection and observation).
  bool servo(const std::string& ref, Servo& out) {
    const size_t slash = ref.rfind('/');
    Chip* c = slash == std::string::npos ? nullptr : find(ref.substr(0, slash));
    const int index = c == nullptr ? -1 : indexOf(*c, ref.substr(slash + 1));
    if (index < 0 || c->ic != "PCA9685") return false;
    out = Servo{&c->servos, static_cast<size_t>(index)};
    return true;
  }

  // The wire of a claimed pin, as whatever is connected to it sees it: asserted or not.
  bool asserted(const std::string& ref) {
    const size_t slash = ref.rfind('/');
    Chip* c = slash == std::string::npos ? nullptr : find(ref.substr(0, slash));
    if (c == nullptr) return false;
    for (size_t i = 0; i < io::BitBank::kPins; ++i) {
      const std::string pin = std::string(1, i < 8 ? 'A' : 'B') + std::to_string(i % 8 + 1);
      if ((c->bits == 1 ? "D" : pin) == ref.substr(slash + 1) && !c->claimed[i].empty())
        return c->bank.wire(i, c->sense[i]).read();
    }
    return false;
  }

  // A chip stops or starts answering its bus (a scenario's fault injection).
  bool setAnswering(const std::string& chip, bool on) {
    Chip* c = find(chip);
    if (c == nullptr) return false;
    c->bank.setAnswering(on);
    return true;
  }

private:
  struct Chip {
    std::string name, ic, flavor;
    int bits = 0;
    io::BitBank bank;
    SimulatedServoBoard servos;  // a servo board's channels (a chip that gives no bits)
    std::string claimed[io::BitBank::kPins];
    io::Sense sense[io::BitBank::kPins] = {};  // of each claimed pin (asserted low until claimed otherwise)
  };
  static int indexOf(const Chip& chip, const std::string& pin) {
    if (chip.bits == 1) return pin == "D" ? 0 : -1;
    if (pin.size() == 2 && (pin[0] == 'A' || pin[0] == 'B') && pin[1] >= '1' && pin[1] <= '8')
      return (pin[0] == 'B' ? 8 : 0) + (pin[1] - '1');  // the layout file counts from 1
    return -1;
  }
  bool claimOn(const std::string& ref, const std::string& who, bool servo, Chip*& chip, size_t& index,
               std::string& error) {
    const size_t slash = ref.rfind('/');
    if (slash == std::string::npos || slash == 0 || slash + 1 == ref.size())
      return error = who + ": " + ref + " is not processor/chip/pin", false;
    const std::string pin = ref.substr(slash + 1);
    chip = find(ref.substr(0, slash));
    if (chip == nullptr) return error = who + ": " + ref + " is on a chip that is not declared", false;
    if (!servo && chip->bits == 0)
      return error = who + ": " + ref + " is on a " + chip->ic + ", which gives no bits", false;
    if (servo && chip->bits != 0)
      return error = who + ": " + ref + " is on a " + chip->ic + ", which positions no servo", false;
    // The same IC is on servo driver boards and on LED PWM boards. The model
    // is where this is checked; here it is the last backup.
    if (servo && chip->flavor != "servo")
      return error = who + ": " + ref + " is on a " + chip->ic + " that is " +
                     (chip->flavor.empty() ? "not declared a servo driver" : "an LED driver, not a servo driver"), false;
    const int i = indexOf(*chip, pin);
    if (i < 0) return error = who + ": a " + chip->ic + " has no pin " + pin + " (" + ref + ")", false;
    std::string& owner = chip->claimed[static_cast<size_t>(i)];
    if (!owner.empty()) return error = who + ": " + ref + " is already claimed by " + owner, false;
    owner = who;
    index = static_cast<size_t>(i);
    return true;
  }
  Chip* find(const std::string& name) {
    for (auto& c : chips_)
      if (c->name == name) return c.get();
    return nullptr;
  }
  std::vector<std::unique_ptr<Chip>> chips_;
};

// What a host holds below one turnout's core: the driver, and the simulated
// machine and points the driver works.
struct TurnoutBelow {
  virtual ~TurnoutBelow() = default;
  virtual ITurnoutDriver& driver() = 0;
  virtual void tickWorld(uint32_t /*now_ms*/) {}  // before the core's tick
  virtual void setMotorSupply(bool /*on*/) {}
  // One held output: such a machine stands at an end only because its output
  // says so. Found at an end at start, it was last commanded there.
  virtual bool heldOutput() const { return false; }
  virtual void handThrow(SimPoints p) = 0;
  virtual SimPoints points() const = 0;
};

class SimTurnoutBelow final : public TurnoutBelow {
public:
  explicit SimTurnoutBelow(uint32_t travel_ms) : driver_(travel_ms) {}
  ITurnoutDriver& driver() override { return driver_; }
  void handThrow(SimPoints p) override { driver_.handThrow(p); }
  SimPoints points() const override { return driver_.points(); }

private:
  SimulatedTurnoutDriver driver_;
};

class BitTurnoutBelow final : public TurnoutBelow {
public:
  BitTurnoutBelow(const BitTurnoutPins& pins, const SimulatedTurnoutMachine::Wires& wires, uint32_t travel_ms)
      : driver_(pins), machine_(SimulatedTurnoutMachine::Kind::Stall, wires, travel_ms) {
    machine_.setMotorSupply(false);  // the board brings it up when the processor is ready
  }
  ITurnoutDriver& driver() override { return driver_; }
  void tickWorld(uint32_t now_ms) override { machine_.tick(now_ms); }
  void setMotorSupply(bool on) override { machine_.setMotorSupply(on); }
  bool heldOutput() const override { return machine_.hasMotor(); }
  void handThrow(SimPoints p) override { machine_.handThrow(p); }
  SimPoints points() const override { return machine_.points(); }

private:
  BitTurnoutDriver driver_;
  SimulatedTurnoutMachine machine_;
};

// A servo on one channel of a simulated servo board, and the two point
// contacts its linkage works: each is made only while the shaft stands at
// that end's position.
class ServoTurnoutBelow final : public TurnoutBelow {
public:
  ServoTurnoutBelow(const ServoTurnoutPins& pins, Hardware::Servo servo, io::IBitOut* n, io::IBitOut* r,
                    uint16_t normal, uint16_t reverse)
      : driver_(pins), servo_(servo), n_(n), r_(r), normal_(normal), reverse_(reverse) {
    servo_.board->forceShaft(servo_.index, normal_);  // found at NORMAL, like every simulated machine
    contacts();
  }
  ITurnoutDriver& driver() override { return driver_; }
  void tickWorld(uint32_t /*now_ms*/) override { contacts(); }
  // By hand: the shaft is turned. A servo that is driven puts it back at its next step.
  void handThrow(SimPoints p) override {
    servo_.board->forceShaft(servo_.index, p == SimPoints::Normal    ? normal_
                                           : p == SimPoints::Reverse ? reverse_
                                                                     : static_cast<uint16_t>((normal_ + reverse_) / 2));
    contacts();
  }
  SimPoints points() const override {
    const uint16_t at = servo_.board->shaft(servo_.index);
    return at == normal_ ? SimPoints::Normal : at == reverse_ ? SimPoints::Reverse : SimPoints::Between;
  }

private:
  void contacts() {
    if (n_) n_->write(points() == SimPoints::Normal);
    if (r_) r_->write(points() == SimPoints::Reverse);
  }
  ServoTurnoutDriver driver_;
  Hardware::Servo servo_;
  io::IBitOut* n_;
  io::IBitOut* r_;
  uint16_t normal_, reverse_;
};

namespace detail {

inline uint32_t stored(const INvStore& nv, const char* path, uint32_t otherwise) {
  uint32_t v = 0;
  return nv.load(path, v) ? v : otherwise;
}

}  // namespace detail

// The turnout drivers, by name. `decl` null: no declaration, so `sim`. `nv`
// already holds what the declaration provisions. Null, with a reason: refused.
inline std::unique_ptr<TurnoutBelow> makeTurnoutBelow(const ApplianceSpec* decl, Hardware& hw, const INvStore& nv,
                                                      uint32_t travel_ms, std::string& error) {
  if (decl == nullptr) return std::make_unique<SimTurnoutBelow>(travel_ms);
  const std::string who = decl->role + " " + decl->id;
  if (decl->driver == "sim") {
    if (!decl->pins.empty()) return error = who + ": the sim driver takes no pins", nullptr;
    return std::make_unique<SimTurnoutBelow>(travel_ms);
  }
  const bool servo = decl->driver == "servo";
  if (decl->driver != "bit" && !servo)
    return error = who + ": no turnout driver is named " + decl->driver + " (known: sim, bit, servo)", nullptr;

  Hardware::Pin m, n, r;
  Hardware::Servo channel;
  for (const auto& [key, ref, sense] : decl->pins) {
    Hardware::Pin* to = key == "M" ? &m : key == "N" ? &n : key == "R" ? &r : nullptr;
    if (to == nullptr)
      return error = who + ": the " + decl->driver + " driver has no pin " + key + " (it has M, N and R)", nullptr;
    if (to->bank != nullptr || (servo && key == "M" && channel.board != nullptr))
      return error = who + ": pin " + key + " is bound twice", nullptr;
    if (servo && key == "M") {
      if (!hw.claimServo(ref, who + " " + key, channel, error)) return nullptr;
    } else if (!hw.claim(ref, who + " " + key, sense, *to, error)) {
      return nullptr;
    }
  }
  if (servo) {
    if (channel.board == nullptr) return error = who + ": the servo driver needs its servo's channel (M)", nullptr;
    const uint32_t bound = (n.bank != nullptr) + (r.bank != nullptr);
    const uint32_t bits = detail::stored(nv, "turnout.feedback_bits", 0);
    if (bound != 0 && bits > bound)  // with none bound the driver supplies both from its ramp
      return error = who + ": turnout.feedback_bits is " + std::to_string(bits) + ", and " + std::to_string(bound) +
                     " feedback pins are bound", nullptr;
    ServoTurnoutPins pins;
    pins.servo = &channel.board->channel(channel.index);
    if (n.bank) pins.n = &n.pin();
    if (r.bank) pins.r = &r.pin();
    return std::make_unique<ServoTurnoutBelow>(pins, channel, n.bank ? &n.wire() : nullptr,
                                               r.bank ? &r.wire() : nullptr,
                                               static_cast<uint16_t>(detail::stored(nv, "position.normal", 2500)),
                                               static_cast<uint16_t>(detail::stored(nv, "position.reverse", 7500)));
  }
  if (m.bank == nullptr && n.bank == nullptr && r.bank == nullptr)
    return error = who + ": the bit driver is bound to no pin", nullptr;

  // What is provisioned must be something these pins can do.
  const uint32_t bound = (n.bank != nullptr) + (r.bank != nullptr);
  const uint32_t bits = detail::stored(nv, "turnout.feedback_bits", 0);
  if (bits > bound)
    return error = who + ": turnout.feedback_bits is " + std::to_string(bits) + ", and " + std::to_string(bound) +
                   " feedback pins are bound", nullptr;
  const auto mode = static_cast<MotorControl>(detail::stored(nv, "turnout.motor_control", 0));
  if (mode != MotorControl::Unset && m.bank == nullptr)
    return error = who + ": turnout.motor_control is set, and no output pin (M) is bound", nullptr;
  if (mode == MotorControl::Pulsed && bound == 0)
    return error = who + ": one output cannot be PULSED with no feedback pin: each pulse changes the position, "
                         "so the driver must be able to read where the points are", nullptr;

  BitTurnoutPins pins;
  SimulatedTurnoutMachine::Wires wires;
  if (m.bank) pins.reverse = &m.pin(), wires.reverse = &m.wire();
  if (n.bank) pins.n = &n.pin(), wires.n = &n.wire();
  if (r.bank) pins.r = &r.pin(), wires.r = &r.wire();
  return std::make_unique<BitTurnoutBelow>(pins, wires, travel_ms);
}

// Every other kind has only its simulated driver so far.
inline bool onlySim(const ApplianceSpec* decl, std::string& error) {
  if (decl == nullptr || (decl->driver == "sim" && decl->pins.empty())) return true;
  error = decl->role + " " + decl->id + ": no " + decl->role + " driver is named " + decl->driver +
          (decl->driver == "sim" ? " with pins" : "") + " (known: sim, with no pins)";
  return false;
}

}  // namespace codeline::station
