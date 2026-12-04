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
// The servo driver is not known here yet: nothing in the layout that the
// field unit commands is worked by one.
//
// This is a host: no chip is talked to. Each declared I/O chip is a BitBank in
// memory, the driver is handed the near side of its pins, and a simulated
// machine is put on the far side. On a processor the same declaration would
// hand the driver pins backed by the chip's library.
//
// What is refused, before anything starts, is only what can be seen on paper:
//   - a driver name that is not known for this kind of appliance
//   - a pin on a chip that is not declared, or that gives no bits (a PWM chip)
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
#include "codeline/generated/Enums.h"
#include "codeline/io/BitBank.h"
#include "codeline/sim/SimPoints.h"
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
  };

  // How many bits a chip of this kind gives; -1: not a kind this host knows.
  // A PCA9685 is known and gives none: its channels are PWM, not bits.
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
    chips_.push_back(std::make_unique<Chip>());  // in place: a bank's handles point into it
    chips_.back()->name = name;
    chips_.back()->ic = c.ic;
    chips_.back()->bits = bitsOf(c.ic);
    return true;
  }

  // Claims "processor/chip/pin" for `who`. A pin can be claimed once.
  bool claim(const std::string& ref, const std::string& who, Pin& out, std::string& error) {
    const size_t slash = ref.rfind('/');
    if (slash == std::string::npos || slash == 0 || slash + 1 == ref.size())
      return error = who + ": " + ref + " is not processor/chip/pin", false;
    const std::string pin = ref.substr(slash + 1);
    Chip* chip = find(ref.substr(0, slash));
    if (chip == nullptr) return error = who + ": " + ref + " is on a chip that is not declared", false;
    if (chip->bits == 0) return error = who + ": " + ref + " is on a " + chip->ic + ", which gives no bits", false;
    int index = -1;
    if (chip->bits == 1) {
      if (pin == "D") index = 0;
    } else if (pin.size() == 2 && (pin[0] == 'A' || pin[0] == 'B') && pin[1] >= '1' && pin[1] <= '8') {
      index = (pin[0] == 'B' ? 8 : 0) + (pin[1] - '1');  // the layout file counts from 1
    }
    if (index < 0) return error = who + ": a " + chip->ic + " has no pin " + pin + " (" + ref + ")", false;
    std::string& owner = chip->claimed[static_cast<size_t>(index)];
    if (!owner.empty()) return error = who + ": " + ref + " is already claimed by " + owner, false;
    owner = who;
    out = Pin{&chip->bank, static_cast<size_t>(index)};
    return true;
  }

  // The wire of a claimed pin, as whatever is connected to it sees it: asserted or not.
  bool asserted(const std::string& ref) {
    const size_t slash = ref.rfind('/');
    Chip* c = slash == std::string::npos ? nullptr : find(ref.substr(0, slash));
    if (c == nullptr) return false;
    for (size_t i = 0; i < io::BitBank::kPins; ++i) {
      const std::string pin = std::string(1, i < 8 ? 'A' : 'B') + std::to_string(i % 8 + 1);
      if ((c->bits == 1 ? "D" : pin) == ref.substr(slash + 1) && !c->claimed[i].empty()) return c->bank.wire(i).read();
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
    std::string name, ic;
    int bits = 0;
    io::BitBank bank;
    std::string claimed[io::BitBank::kPins];
  };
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
  if (decl->driver != "bit")
    return error = who + ": no turnout driver is named " + decl->driver + " (known: sim, bit)", nullptr;

  Hardware::Pin m, n, r;
  for (const auto& [key, ref] : decl->pins) {
    Hardware::Pin* to = key == "M" ? &m : key == "N" ? &n : key == "R" ? &r : nullptr;
    if (to == nullptr) return error = who + ": the bit driver has no pin " + key + " (it has M, N and R)", nullptr;
    if (to->bank != nullptr) return error = who + ": pin " + key + " is bound twice", nullptr;
    if (!hw.claim(ref, who + " " + key, *to, error)) return nullptr;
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
  if (m.bank) pins.reverse = &m.bank->pin(m.index), wires.reverse = &m.bank->wire(m.index);
  if (n.bank) pins.n = &n.bank->pin(n.index), wires.n = &n.bank->wire(n.index);
  if (r.bank) pins.r = &r.bank->pin(r.index), wires.r = &r.bank->wire(r.index);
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
