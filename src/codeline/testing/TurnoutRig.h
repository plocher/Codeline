// Four ways to stand up the same turnout for functional scenarios
// (docs/bindings/Cpp.md section 5):
//   DirectRig:  TurnoutCore(SimulatedTurnoutDriver)
//   MqttRig:    MqttTurnoutProxy -> InMemoryMockBroker -> MqttTurnoutAdapter
//               -> TurnoutCore(SimulatedTurnoutDriver)
//   BitBankRig: TurnoutCore(BitTurnoutDriver) on the pins of an I/O expander
//               stand-in, with a simulated machine on the far side of the pins
//   CmriRig:    the same on the bits of a C/MRI node image
// A scenario talks to turnout() (an ITurnout), injects physics through
// driver(), and moves time only through tick(now_ms).
#pragma once

#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

#include "codeline/appliance/INvStore.h"
#include "codeline/appliance/TurnoutCore.h"
#include "codeline/drivers/BitTurnoutDriver.h"
#include "codeline/io/BitBank.h"
#include "codeline/io/CmriNode.h"
#include "codeline/mqtt/InMemoryMockBroker.h"
#include "codeline/mqtt/MqttTurnoutAdapter.h"
#include "codeline/mqtt/MqttTurnoutProxy.h"
#include "codeline/mqtt/TurnoutCodec.h"
#include "codeline/sim/SimulatedTurnoutDriver.h"
#include "codeline/sim/SimulatedTurnoutMachine.h"

namespace codeline::testing {

inline constexpr uint32_t kTravelMs = 2000;  // simulated point travel

// The physical side of a rig's turnout, whatever stands below the core: what a
// scenario does to the machine and what it observes at the driver port.
struct TurnoutPhysics {
  virtual ~TurnoutPhysics() = default;
  virtual void handThrow(SimPoints p) = 0;
  virtual void shortContacts() = 0;
  virtual void releaseContacts() = 0;
  virtual void jam(bool jammed) = 0;
  virtual SimPoints points() const = 0;
  virtual TurnoutCommand motor() const = 0;  // the last driveMotor() the core gave
  virtual uint32_t driveCount() const = 0;   // how many it gave
  virtual bool beacon() const = 0;
};

struct TurnoutRig {
  virtual ~TurnoutRig() = default;
  virtual ITurnout& turnout() = 0;
  virtual TurnoutPhysics& driver() = 0;
  virtual InMemoryNvStore& nv() = 0;
  virtual void tick(uint32_t now_ms) = 0;
  // A raw operational frame as a separate-flag binding would carry it. The
  // direct rig has no wire, so it runs the same codec before the call.
  virtual void sendRawCommand(std::string_view frame) = 0;
};

// TurnoutPhysics over the simulated driver.
class SimPhysics final : public TurnoutPhysics {
public:
  explicit SimPhysics(SimulatedTurnoutDriver& d) : d_(d) {}
  void handThrow(SimPoints p) override { d_.handThrow(p); }
  void shortContacts() override { d_.shortContacts(); }
  void releaseContacts() override { d_.releaseContacts(); }
  void jam(bool jammed) override { d_.jam(jammed); }
  SimPoints points() const override { return d_.points(); }
  TurnoutCommand motor() const override { return d_.motor(); }
  uint32_t driveCount() const override { return d_.driveCount(); }
  bool beacon() const override { return d_.beacon(); }

private:
  SimulatedTurnoutDriver& d_;
};

// TurnoutPhysics over a bit driver and the simulated machine behind its pins.
class BitPhysics final : public TurnoutPhysics {
public:
  BitPhysics(BitTurnoutDriver& d, SimulatedTurnoutMachine& m) : d_(d), m_(m) {}
  void handThrow(SimPoints p) override { m_.handThrow(p); }
  void shortContacts() override { m_.shortContacts(); }
  void releaseContacts() override { m_.releaseContacts(); }
  void jam(bool jammed) override { m_.jam(jammed); }
  SimPoints points() const override { return m_.points(); }
  TurnoutCommand motor() const override { return d_.commanded(); }
  uint32_t driveCount() const override { return d_.driveCount(); }
  bool beacon() const override { return d_.beacon(); }

private:
  BitTurnoutDriver& d_;
  SimulatedTurnoutMachine& m_;
};

class DirectRig final : public TurnoutRig {
public:
  DirectRig() { nv_.save("turnout.feedback_bits", 2); }  // the simulated machine supplies both contacts
  ITurnout& turnout() override { return core_; }
  TurnoutPhysics& driver() override { return physics_; }
  InMemoryNvStore& nv() override { return nv_; }
  void tick(uint32_t now_ms) override {
    core_.tick(now_ms);  // the core ticks its driver
  }
  void sendRawCommand(std::string_view frame) override {
    TurnoutCommand c;
    if (mqtt::decodeCommand(frame, c)) core_.setAlignment(c);
  }

private:
  SimulatedTurnoutDriver driver_{kTravelMs};
  SimPhysics physics_{driver_};
  InMemoryNvStore nv_;
  TurnoutCore core_{driver_, nv_};
};

// A two-output stall machine with both point contacts, on four bits. The four
// handles are given by the rig's source (an expander stand-in, a C/MRI node).
class BitRigBase : public TurnoutRig {
public:
  ITurnout& turnout() override { return core_; }
  TurnoutPhysics& driver() override { return physics_; }
  InMemoryNvStore& nv() override { return nv_; }
  void tick(uint32_t now_ms) override {
    machine_.tick(now_ms);
    core_.tick(now_ms);  // the core ticks its driver
  }
  void sendRawCommand(std::string_view frame) override {
    TurnoutCommand c;
    if (mqtt::decodeCommand(frame, c)) core_.setAlignment(c);
  }

  BitTurnoutDriver& bitDriver() { return bit_driver_; }
  SimulatedTurnoutMachine& machine() { return machine_; }
  TurnoutCore& core() { return core_; }

protected:
  BitRigBase(const BitTurnoutPins& pins, const SimulatedTurnoutMachine::Wires& wires)
      : bit_driver_(pins), machine_(SimulatedTurnoutMachine::Kind::Stall, wires, kTravelMs) {
    nv_.save("turnout.feedback_bits", 2);  // N and R are both bound
    nv_.save("turnout.motor_control", static_cast<uint32_t>(MotorControl::Constant));  // a stall motor, held
  }

private:
  BitTurnoutDriver bit_driver_;
  SimulatedTurnoutMachine machine_;
  BitPhysics physics_{bit_driver_, machine_};
  InMemoryNvStore nv_;
  TurnoutCore core_{bit_driver_, nv_};
};

// The source is a base, so that it exists before BitRigBase takes its handles.
struct BankHolder {
  io::BitBank bank;
};
class BitBankRig final : private BankHolder, public BitRigBase {
public:
  BitBankRig()
      : BitRigBase(BitTurnoutPins{&bank.pin(io::BitBank::B(5)), &bank.pin(io::BitBank::B(4)),
                                  &bank.pin(io::BitBank::B(6)), &bank.pin(io::BitBank::B(7)),
                                  &bank.pin(io::BitBank::A(0))},
                   SimulatedTurnoutMachine::Wires{&bank.wire(io::BitBank::B(5)), &bank.wire(io::BitBank::B(4)),
                                                  &bank.wire(io::BitBank::B(6)), &bank.wire(io::BitBank::B(7))}) {}
  io::BitBank& source() { return bank; }
};

struct NodeHolder {
  io::CmriNode node{3, 6};  // an SMINI: 24 inputs, 48 outputs
};
class CmriRig final : private NodeHolder, public BitRigBase {
public:
  CmriRig()
      : BitRigBase(BitTurnoutPins{&node.out(1), &node.out(2), &node.in(1), &node.in(2), &node.out(3)},
                   SimulatedTurnoutMachine::Wires{&node.probe(1), &node.probe(2), &node.feed(1), &node.feed(2)}) {}
  io::CmriNode& source() { return node; }
};

class MqttRig final : public TurnoutRig {
public:
  static constexpr const char* kChannel = "/layout/SPCoast/appliances";
  static constexpr const char* kId = "829";

  MqttRig() {
    nv_.save("turnout.feedback_bits", 2);  // the simulated machine supplies both contacts
    adapter_.connect();
    proxy_.connect("office");
  }

  ITurnout& turnout() override { return proxy_; }
  TurnoutPhysics& driver() override { return physics_; }
  InMemoryNvStore& nv() override { return nv_; }
  void tick(uint32_t now_ms) override {
    core_.tick(now_ms);  // the core ticks its driver
    adapter_.tick(now_ms);
    proxy_.tick(now_ms);
  }
  void sendRawCommand(std::string_view frame) override {
    office_.publish(topic("cmd"), frame, false);
  }

  // MQTT-only access for transport scenarios.
  mqtt::InMemoryMockBroker& broker() { return broker_; }
  mqtt::InMemoryMockBroker::Client& applianceClient() { return appliance_client_; }
  mqtt::InMemoryMockBroker::Client& officeClient() { return office_; }
  mqtt::MqttTurnoutAdapter& adapter() { return adapter_; }
  mqtt::MqttTurnoutProxy& proxy() { return proxy_; }
  TurnoutCore& core() { return core_; }
  std::string topic(std::string_view suffix) const {
    return std::string(adapter_.applianceTopic()) + "/" + std::string(suffix);
  }

private:
  mqtt::InMemoryMockBroker broker_;
  SimulatedTurnoutDriver driver_{kTravelMs};
  SimPhysics physics_{driver_};
  InMemoryNvStore nv_;
  TurnoutCore core_{driver_, nv_};
  mqtt::InMemoryMockBroker::Client appliance_client_{broker_};
  mqtt::InMemoryMockBroker::Client office_{broker_};
  mqtt::MqttTurnoutAdapter adapter_{appliance_client_, kChannel, kId, core_};
  mqtt::MqttTurnoutProxy proxy_{office_, adapter_.applianceTopic()};
};

// Records everything an ITurnout reports, with copies of transient data.
struct Recorder final : ITurnoutObserver {
  struct Event {
    EventKind kind;
    FaultType fault;
    std::string detail;
    AttrMap data;
  };
  std::vector<TurnoutState> states;
  std::vector<Event> events;
  std::string timeline;  // both, in arrival order: "NORMAL Config IN_TRANSIT Fault "

  void onStateChanged(TurnoutState s) override {
    states.push_back(s);
    timeline += std::string(nameOf(s)) + " ";
  }
  void onEvent(const ApplianceEvent& ev) override {
    Event e{ev.kind, ev.fault, std::string(ev.detail), AttrMap{}};
    if (ev.data) e.data = *ev.data;
    events.push_back(e);
    timeline += std::string(kEventKindNames[static_cast<uint8_t>(ev.kind)]) + " ";
  }

  void clear() {
    states.clear();
    events.clear();
    timeline.clear();
  }
  int count(EventKind k) const {
    int n = 0;
    for (const Event& e : events) n += e.kind == k;
    return n;
  }
  const Event* last(EventKind k) const {
    for (size_t i = events.size(); i-- > 0;) {
      if (events[i].kind == k) return &events[i];
    }
    return nullptr;
  }
  // Raw value of `path` in the most recent Config / Attributes event, or UINT32_MAX.
  uint32_t lastValue(EventKind k, std::string_view path) const {
    const Event* e = last(k);
    AttrValue v;
    return e && e->data.get(path, v) ? v.raw : UINT32_MAX;
  }
};

}  // namespace codeline::testing
