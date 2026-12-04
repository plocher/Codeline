// One station, simulated end to end, behind both interfaces:
//
//   office ──code line MQTT──▶ CodeLineField ─▶ engine::Plant
//                                                   │ ITurnout / ISensor / IMast / IControl / ILamp
//                                                   ▼
//                                        Mqtt*Proxy ──MQTT──▶ Mqtt*Adapter ─▶ *Core ─▶ driver
//
// Everything is built from a station file (StationFile.h); nothing about a
// particular station is written here. What stands below each core is built by
// the factory (ApplianceFactory.h) from the appliance's declaration: its
// simulated driver, or a real driver on the pins of in-memory I/O chips with a
// simulated machine behind them. Every MQTT client comes from a factory,
// so the same host runs over InMemoryMockBroker (scenarios, injected time) or
// over a real broker (MosquittoClient.h, wall-clock time; src/codeline_host.cpp).
//
// The physical world (a train shunting a track circuit, a crew moving a
// switch's lever, opening the lock or pressing its request button) arrives on
// a simulation channel, outside the appliance and code line channels:
//
//   {simulation}/sensor/{id}    SHUNT | (SHUNT)        a wheelset bridges / leaves the circuit
//   {simulation}/turnout/{id}   NORMAL | REVERSE       the crew's lever for this switch is put there;
//                                                      a turnout with no crew lever: the points are forced by hand
//   {simulation}/control/{id}   SW<k> | (SW<k>)        a contact is closed / opened
//                               BTN<k> | (BTN<k>)      a button is pressed / released
//   {simulation}/{role}/{id}    (POWER) | POWER        any appliance loses power (its /state reads
//                                                      UNAVAILABLE, as its will would say) / is powered again
//
// The field unit drives every switch that has a motor. A crew does not move the points of
// such a switch: it moves the lever on the fascia plate (a CONTROL, engine/SwitchLever.h), and the
// engine drives the turnout, and its derail with it, when the lever is a demand: for a locked
// switch, while the crew holds the lock. {simulation}/turnout/{id}/lever (retained, from the
// host) says where that lever stands. Forcing the points of a driven turnout by hand is what
// it would be on the ground: the turnout stands against its last command.
//
// An electric lock opens only while its release lamp is lit (the solenoid is energized): SW1
// does nothing otherwise. Closing it, (SW1), over a switch that is not normal is a layout's
// choice (HostConfig::lock_restores_switch):
//   refuse    nothing happens: the lock does not close over a reversed switch (a mechanical
//             tie this host simulates). The crew restores the switch, then locks it.
//   restore   the lock closes, and the field unit drives the switch to normal (Plant.h). The
//             crew's lever is left reversed, and says nothing until it is first put to NORMAL.
// {simulation}/control/{id}/closing (retained, from the host) says which choice is in force.
//
// A lamp (a maintainer call's) has no physical input: its simulation topic
// {simulation}/lamp/{id} takes (POWER) | POWER only.
//
// An appliance that two stations both read (a track circuit between them) is
// one appliance on the wire, so one host simulates it and every other host of
// the layout is told it is remote (HostConfig::remote): that host binds its
// engine to the appliance's topics and simulates nothing for it.
//
// {simulation} is the station file's simulation channel. The real host also
// serves {simulation}/clock there (pause, step and scale plant time, SimClock.h). Retained simulation
// messages are dropped, as commands are. HostConfig::initial applies the same
// payloads before power-on (the plant as found at start).
//
// The station's debug channel ({codeline}/{station}/debug and .../debug/plant,
// DebugChannel.h) says what the vital logic did and why. Informative only.
//
// tick(now_ms): drivers, cores and adapters, then the plant, then the code
// line (which publishes indications that changed), then the debug channel.
// Time enters only here. A host that wants plant time paused, stepped or
// scaled does it before calling tick (SimClock.h).
// The code line field connects and subscribes in the first tick, after the
// plant's first scan (which finalizes it): no control frame is read by a plant
// that has not started.
//
// shutdown(): the station's indications, its debug/plant snapshot and every
// appliance's /state read UNAVAILABLE, retained, as their wills would on an
// abrupt loss.
#pragma once

#include <cstdint>
#include <functional>
#include <memory>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "codeline/appliance/ControlCore.h"
#include "codeline/appliance/INvStore.h"
#include "codeline/appliance/LampCore.h"
#include "codeline/appliance/MastCore.h"
#include "codeline/appliance/SensorCore.h"
#include "codeline/appliance/TurnoutCore.h"
#include "codeline/core/Text.h"
#include "codeline/engine/Engine.h"
#include "codeline/generated/MqttTables.h"
#include "codeline/mqtt/IMqttClient.h"
#include "codeline/mqtt/MqttControl.h"
#include "codeline/mqtt/MqttLamp.h"
#include "codeline/mqtt/MqttMast.h"
#include "codeline/mqtt/MqttSensor.h"
#include "codeline/mqtt/MqttTurnoutAdapter.h"
#include "codeline/mqtt/MqttTurnoutProxy.h"
#include "codeline/sim/SimulatedControlDriver.h"
#include "codeline/sim/SimulatedLampDriver.h"
#include "codeline/sim/SimulatedMastDriver.h"
#include "codeline/sim/SimulatedSensorDriver.h"
#include "codeline/station/ApplianceFactory.h"
#include "codeline/station/CodeLineField.h"
#include "codeline/station/DebugChannel.h"
#include "codeline/station/StationFile.h"

namespace codeline::station {

struct HostConfig {
  uint32_t time_locking_ms = 0;     // 0: as the station file says
  std::string simulation_channel;  // empty: as the station file says
  // Simulated physics, not plant facts.
  uint32_t turnout_travel_ms = 1000;  // inside the 2 s travel supervision
  uint32_t head_move_ms = 300;
  // What closing an electric lock over a switch that is not normal does: false, nothing (the
  // lock does not close); true, the lock closes and the field unit drives the switch to normal,
  // leaving the crew's switch lever out of correspondence (see the header).
  bool lock_restores_switch = false;
  // Simulation payloads applied before power-on: {"turnout/829", "REVERSE"}.
  std::vector<std::pair<std::string, std::string>> initial;
  // Appliances another host simulates ("sensor/01T"): bound, not simulated here.
  std::vector<std::string> remote;
};

using ClientFactory = std::function<std::unique_ptr<mqtt::IMqttClient>(const std::string& client_id)>;

class StationHost final : private mqtt::IMqttHandler {
public:
  StationHost(const StationSpec& spec, HostConfig config, ClientFactory factory)
      : spec_(spec), config_(std::move(config)), factory_(std::move(factory)), plant_(spec.chart.station) {
    if (config_.simulation_channel.empty()) config_.simulation_channel = spec_.simulation_channel;
  }

  StationHost(const StationHost&) = delete;
  StationHost& operator=(const StationHost&) = delete;

  // Builds and connects everything. False (with a reason) if the station
  // file and the plant disagree; nothing should be ticked then.
  bool start(std::string& error) {
    if (!buildAppliances(error) || !buildPlant(error)) return false;
    if (plant_.configurationRefused()) return error = "the plant refused its configuration", false;
    field_client_ = factory_(spec_.chart.station + "-field");
    field_ = std::make_unique<CodeLineField>(*field_client_, spec_.chart, plant_, spec_.codeline_channel);
    if (!field_->verify(error)) return false;
    debug_client_ = factory_(spec_.chart.station + "-debug");
    debug_ = std::make_unique<DebugChannel>(*debug_client_, plant_, spec_.codeline_channel, spec_.chart.station);
    field_->onFrame([this](CodeLineField::Outcome o, const std::string& why) {
      debug_->controlFrame(o, why);
      debug_->refresh();  // a stored demand may have changed, between ticks or while paused
    });
    for (const std::string& r : config_.remote)
      if (!hasAppliance(r)) return error = "remote " + r + " is no appliance of station " + spec_.chart.station, false;
    for (const auto& [suffix, payload] : config_.initial) {
      if (isRemote(suffix))
        return error = "initial " + suffix + " " + payload + ": " + suffix +
                       " is remote (another host simulates it; give that host the initial)", false;
      if (!simulate(suffix, payload, true)) return error = "initial " + suffix + " " + payload + " is not understood", false;
    }
    for (auto& u : sensors_) connectUnit(*u);
    for (auto& u : turnouts_) connectUnit(*u);
    for (auto& u : controls_) connectUnit(*u);
    for (auto& u : masts_) connectUnit(*u);
    for (auto& u : lamps_) connectUnit(*u);
    sim_client_ = factory_(spec_.chart.station + "-simulation");
    sim_client_->connect(spec_.chart.station + "-simulation", nullptr);
    for (const std::string& t : simTopics()) sim_client_->subscribe(t, this);
    for (auto& u : turnouts_) sayLever(*u);
    for (auto& u : controls_)
      if (isLock(*u) && !u->remote())
        sim_client_->publish(config_.simulation_channel + "/" + u->suffix() + "/closing",
                             config_.lock_restores_switch ? "restore" : "refuse", true);
    return true;
  }

  void tick(uint32_t now_ms) {
    for (auto& u : sensors_) u->tick(now_ms);
    for (auto& u : turnouts_) u->tick(now_ms);
    for (auto& u : controls_) u->tick(now_ms);
    for (auto& u : masts_) u->tick(now_ms);
    for (auto& u : lamps_) u->tick(now_ms);
    plant_.tick(now_ms);
    if (!field_connected_) {  // after the plant's first scan (see above)
      field_->connect(spec_.chart.station + "-field");
      debug_->connect(spec_.chart.station + "-debug");
      field_connected_ = true;
    }
    field_->tick();
    debug_->tick(now_ms);
  }

  // The host stops, cleanly or because it lost something it needs: every
  // client still connected says UNAVAILABLE itself on its retained topic (what
  // its will says; a client that lost its connection had its will published by
  // the broker), then disconnects. The engine's clients go first, so the plant
  // never reads an appliance's goodbye.
  void shutdown() {
    if (field_) field_->shutdown();
    if (debug_) debug_->shutdown();
    for (auto& u : sensors_) u->engine_client->disconnect();
    for (auto& u : turnouts_) u->engine_client->disconnect();
    for (auto& u : controls_) u->engine_client->disconnect();
    for (auto& u : masts_) u->engine_client->disconnect();
    for (auto& u : lamps_) u->engine_client->disconnect();
    for (auto& u : sensors_) goodbye(*u);
    for (auto& u : turnouts_) goodbye(*u);
    for (auto& u : controls_) goodbye(*u);
    for (auto& u : masts_) goodbye(*u);
    for (auto& u : lamps_) goodbye(*u);
    if (sim_client_) sim_client_->disconnect();
  }

  engine::Plant& plant() { return plant_; }
  Hardware& hardware() { return hardware_; }  // the in-memory I/O chips, for fault injection
  CodeLineField& field() { return *field_; }
  DebugChannel& debug() { return *debug_; }

  // One simulation payload for "{role}/{id}"; false if not understood.
  // `as_found` (an `initial`): the plant as it stands at start, however it got there; the
  // lock's mechanical ties below bind only what a crew does afterwards.
  bool simulate(std::string_view suffix, std::string_view payload, bool as_found = false) {
    if (payload == "POWER" || payload == "(POWER)") return power(suffix, payload == "POWER");
    for (auto& u : sensors_) {
      if (suffix != u->suffix() || u->remote()) continue;
      if (payload == "SHUNT" || payload == "(SHUNT)") return u->driver.shunt(payload == "SHUNT"), true;
      return false;
    }
    for (auto& u : turnouts_) {
      if (suffix != u->suffix() || u->remote()) continue;
      if (payload != "NORMAL" && payload != "REVERSE") return false;
      const auto to = payload == "NORMAL" ? SimPoints::Normal : SimPoints::Reverse;
      ControlUnit* lever = leverOf(*u);
      if (lever != nullptr) setLever(*lever, to);
      // As found: the points stand there too. Afterwards a lever only asks, and the field
      // unit drives; with no lever the points are forced by hand.
      if (as_found || lever == nullptr) u->below->handThrow(to);
      // A machine on one held output found at an end was last commanded there, and its
      // appliance remembers that: it is what sets the output again at power-on.
      if (as_found && u->below->heldOutput())
        u->nv.save("turnout.last_commanded",
                   static_cast<uint32_t>(payload == "NORMAL" ? TurnoutCommand::Normal : TurnoutCommand::Reverse));
      if (!as_found) sayLever(*u);
      return true;
    }
    for (auto& u : controls_) {
      if (suffix != u->suffix() || u->remote()) continue;
      uint8_t k = 0;
      bool on = false;
      if (indexed(payload, "SW", k, on)) {
        // An electric lock opens only while its release is lit (the solenoid is energized),
        // and, where the layout refuses it, closes only over switches standing normal: the
        // crew restores the switch, then locks it. Understood, and nothing moves.
        if (k == 1 && !as_found && isLock(*u)) {
          if (on && !u->driver.lamp(1)) return true;
          if (!on && !config_.lock_restores_switch && !lockCanClose(*u)) return true;
        }
        u->driver.setSwitch(k, on);
        for (auto& t : turnouts_)
          if (leverOf(*t) == u.get()) sayLever(*t);  // a lever moved by its raw contacts
        return true;
      }
      if (indexed(payload, "BTN", k, on)) return u->driver.press(k, on), true;
      return false;
    }
    return false;
  }

private:
  template <class Driver, class Core, class Adapter, class Proxy>
  struct Unit {
    using AdapterType = Adapter;
    using ProxyType = Proxy;
    template <class... A>
    explicit Unit(std::string r, std::string i, A&&... args)
        : role(std::move(r)), id(std::move(i)), driver(std::forward<A>(args)...) {}
    std::string role, id;
    Driver driver;
    InMemoryNvStore nv;
    Core core{driver, nv};
    std::unique_ptr<mqtt::IMqttClient> appliance_client, engine_client;
    std::unique_ptr<Adapter> adapter;
    std::unique_ptr<Proxy> proxy;

    std::string suffix() const { return role + "/" + id; }
    bool remote() const { return adapter == nullptr; }  // another host simulates it
    void tick(uint32_t now_ms) {
      if (remote()) return;
      core.tick(now_ms);  // the core ticks its driver
      adapter->tick(now_ms);
    }
  };
  using SensorUnit = Unit<SimulatedSensorDriver, SensorCore, mqtt::MqttSensorAdapter, mqtt::MqttSensorProxy>;
  // A turnout: what stands below its core comes from the factory.
  struct TurnoutUnit {
    using AdapterType = mqtt::MqttTurnoutAdapter;
    using ProxyType = mqtt::MqttTurnoutProxy;
    TurnoutUnit(std::string r, std::string i, std::unique_ptr<TurnoutBelow> b, const InMemoryNvStore& provisioned)
        : role(std::move(r)), id(std::move(i)), below(std::move(b)), nv(provisioned) {}
    std::string role, id;
    std::unique_ptr<TurnoutBelow> below;
    InMemoryNvStore nv;
    TurnoutCore core{below->driver(), nv};
    std::unique_ptr<mqtt::IMqttClient> appliance_client, engine_client;
    std::unique_ptr<AdapterType> adapter;
    std::unique_ptr<ProxyType> proxy;

    bool supplied = false;

    std::string suffix() const { return role + "/" + id; }
    bool remote() const { return adapter == nullptr; }
    void tick(uint32_t now_ms) {
      if (remote()) return;
      below->tickWorld(now_ms);  // the machine behind the pins, then the core (which ticks its driver)
      core.tick(now_ms);
      // The board brings the motor supply up once the processor has written its outputs.
      if (!supplied) below->setMotorSupply(true), supplied = true;
      adapter->tick(now_ms);
    }
  };
  using ControlUnit = Unit<SimulatedControlDriver, ControlCore, mqtt::MqttControlAdapter, mqtt::MqttControlProxy>;
  using MastUnit = Unit<SimulatedMastDriver, MastCore, mqtt::MqttMastAdapter, mqtt::MqttMastProxy>;
  using LampUnit = Unit<SimulatedLampDriver, LampCore, mqtt::MqttLampAdapter, mqtt::MqttLampProxy>;

  const StationSpec& spec_;
  HostConfig config_;
  ClientFactory factory_;
  engine::Plant plant_;
  Hardware hardware_;
  std::vector<std::unique_ptr<SensorUnit>> sensors_;
  std::vector<std::unique_ptr<TurnoutUnit>> turnouts_;
  std::vector<std::unique_ptr<ControlUnit>> controls_;
  std::vector<std::unique_ptr<MastUnit>> masts_;
  std::vector<std::unique_ptr<LampUnit>> lamps_;
  std::unique_ptr<mqtt::IMqttClient> field_client_, sim_client_, debug_client_;
  std::unique_ptr<CodeLineField> field_;
  std::unique_ptr<DebugChannel> debug_;
  bool field_connected_ = false;

  // ---- appliances ----------------------------------------------------------------

  bool isRemote(std::string_view suffix) const {
    for (const std::string& r : config_.remote)
      if (r == suffix) return true;
    return false;
  }
  bool hasAppliance(std::string_view suffix) const {
    bool found = false;
    auto look = [&](const auto& units) {
      for (auto& u : units) found = found || suffix == u->suffix();
    };
    look(sensors_);
    look(turnouts_);
    look(controls_);
    look(masts_);
    look(lamps_);
    return found;
  }

  template <class U>
  void wire(U& u) {
    const std::string topic = spec_.appliance_channel + "/" + u.suffix();
    u.engine_client = factory_(spec_.chart.station + "-engine-" + u.role + "-" + u.id);
    u.proxy = std::make_unique<typename U::ProxyType>(*u.engine_client, topic);
    if (isRemote(u.suffix())) return;
    u.appliance_client = factory_(topic);
    u.adapter = std::make_unique<typename U::AdapterType>(*u.appliance_client, spec_.appliance_channel, u.id, u.core);
  }
  template <class U>
  void connectUnit(U& u) {
    if (!u.remote()) u.adapter->connect();
    u.proxy->connect(spec_.chart.station + "-engine-" + u.role + "-" + u.id);
  }
  // Power lost: the appliance's /state reads UNAVAILABLE, as its will would
  // say, and it is off the broker. Power back: it connects again and states
  // itself. Before start() (an `initial`), nothing is connected yet: refused.
  bool power(std::string_view suffix, bool on) {
    bool found = false;
    auto apply = [&](auto& units) {
      for (auto& u : units) {
        if (suffix != u->suffix() || !u->adapter) continue;
        found = true;
        if (!on) goodbye(*u);
        else if (!u->appliance_client->connected()) u->adapter->connect();
      }
    };
    apply(sensors_);
    apply(turnouts_);
    apply(controls_);
    apply(masts_);
    apply(lamps_);
    return found && sim_client_ != nullptr;
  }

  template <class U>
  static void goodbye(U& u) {
    if (u.remote() || !u.appliance_client->connected()) return;
    u.appliance_client->publish(std::string(u.adapter->applianceTopic()) + "/" + mqtt::kWillTopic, mqtt::kWillPayload,
                                mqtt::kWillRetained);
    u.appliance_client->disconnect();
  }

  static bool roleIs(const std::string& role, const char* expected, std::string& error, const std::string& what) {
    if (role == expected) return true;
    error = what + ": role " + role + ", but its appliance is a " + expected;
    return false;
  }

  // NV for a simulated core, before power-on: a number, or an enum name of the attribute.
  static bool applyNv(INvStore& nv, const AttributeTable& table, const std::vector<NvSetting>& settings,
                      std::string& error, const std::string& what) {
    for (const NvSetting& s : settings) {
      const AttributeInfo* a = table.find(s.path);
      uint32_t v = 0;
      bool ok = a != nullptr && parseUint(s.value, a->max_value, v) && v >= a->min_value;
      if (!ok && a != nullptr && a->enum_names != nullptr) {
        for (uint32_t i = a->min_value; i <= a->max_value && !ok; ++i)
          if (a->enum_names[i] != nullptr && s.value == a->enum_names[i]) ok = true, v = i;
      }
      if (!ok) return error = what + ": cannot store " + s.path + "=" + s.value, false;
      nv.save(s.path, v);
    }
    return true;
  }

  // Every declaration names an appliance of this station.
  bool declarationsUsed(std::string& error) const {
    for (const ApplianceSpec& a : spec_.appliances)
      if (!hasAppliance(a.role + "/" + a.id))
        return error = "appliance " + a.role + " " + a.id + " is declared, and the station has no such appliance", false;
    return true;
  }

  bool buildAppliances(std::string& error) {
    for (const ChipSpec& c : spec_.chips)
      if (!hardware_.declare(c, error)) return false;
    for (const CircuitSpec& c : spec_.circuits) {
      if (!onlySim(spec_.appliance(c.role, c.id), error)) return false;
      if (!roleIs(c.role, kSensorRole, error, "circuit " + c.name)) return false;
      sensors_.push_back(std::make_unique<SensorUnit>(c.role, c.id));
      wire(*sensors_.back());
    }
    for (const CircuitSpec& c : spec_.contacts) {
      if (!onlySim(spec_.appliance(c.role, c.id), error)) return false;
      if (!roleIs(c.role, kSensorRole, error, "contact " + c.name)) return false;
      sensors_.push_back(std::make_unique<SensorUnit>(c.role, c.id));
      wire(*sensors_.back());
    }
    for (const SwitchSpec& s : spec_.switches) {
      if (!roleIs(s.role, kTurnoutRole, error, "switch " + s.name)) return false;
      // An appliance another host simulates has nothing below it here.
      const ApplianceSpec* decl = isRemote(s.role + "/" + s.id) ? nullptr : spec_.appliance(s.role, s.id);
      InMemoryNvStore nv;
      if (decl == nullptr || decl->driver == "sim") {
        // The simulated machine supplies both point contacts, and a crew's hand throw shows only on them.
        nv.save("turnout.feedback_bits", 2);
      }
      if (decl != nullptr && !applyNv(nv, kTurnoutAttributeTable, decl->nv, error, "appliance " + s.role + " " + s.id))
        return false;
      std::unique_ptr<TurnoutBelow> below = makeTurnoutBelow(decl, hardware_, nv, config_.turnout_travel_ms, error);
      if (below == nullptr) return false;
      turnouts_.push_back(std::make_unique<TurnoutUnit>(s.role, s.id, std::move(below), nv));
      wire(*turnouts_.back());
    }
    for (const SwitchLeverSpec& l : spec_.switch_levers) {
      if (!onlySim(spec_.appliance(l.role, l.id), error)) return false;
      if (!roleIs(l.role, kControlRole, error, "switch lever " + l.sw)) return false;
      controls_.push_back(std::make_unique<ControlUnit>(l.role, l.id));
      wire(*controls_.back());
      if (!applyNv(controls_.back()->nv, kControlAttributeTable, l.nv, error, "switch lever " + l.sw)) return false;
      if (!controls_.back()->remote()) setLever(*controls_.back(), SimPoints::Normal);  // as the crew left it
    }
    for (const LockSpec& l : spec_.locks) {
      if (!onlySim(spec_.appliance(l.role, l.id), error)) return false;
      if (!roleIs(l.role, kControlRole, error, "lock " + l.name)) return false;
      controls_.push_back(std::make_unique<ControlUnit>(l.role, l.id));
      wire(*controls_.back());
      if (!applyNv(controls_.back()->nv, kControlAttributeTable, l.nv, error, "lock " + l.name)) return false;
    }
    for (const MastSpec& m : spec_.masts) {
      if (!onlySim(spec_.appliance(m.role, m.id), error)) return false;
      if (!roleIs(m.role, kSignalmastRole, error, "mast " + m.name)) return false;
      masts_.push_back(std::make_unique<MastUnit>(m.role, m.id, config_.head_move_ms));
      wire(*masts_.back());
      if (!applyNv(masts_.back()->nv, kSignalmastAttributeTable, m.nv, error, "mast " + m.name)) return false;
    }
    for (const CallSpec& c : spec_.calls) {
      if (c.role.empty()) continue;  // a call with no lamp
      if (!onlySim(spec_.appliance(c.role, c.id), error)) return false;
      if (!roleIs(c.role, kLampRole, error, "call " + c.name)) return false;
      lamps_.push_back(std::make_unique<LampUnit>(c.role, c.id));
      wire(*lamps_.back());
    }
    return declarationsUsed(error);
  }

  // ---- the plant ------------------------------------------------------------------

  template <class U>
  static U* unit(std::vector<std::unique_ptr<U>>& units, const std::string& role, const std::string& id) {
    for (auto& u : units)
      if (u->role == role && u->id == id) return u.get();
    return nullptr;
  }

  engine::TrackCircuit* circuit(const std::string& name, std::string& error, const std::string& what) {
    engine::TrackCircuit* tc = plant_.findTrackCircuit(name);
    if (tc == nullptr) error = what + ": no circuit " + name;
    return tc;
  }

  // Plant::addElectricLock takes an initializer_list; a station file gives a list.
  engine::ElectricLock* addLock(const LockSpec& l, IControl& c, const std::vector<engine::Switch*>& s) {
    switch (s.size()) {
      case 1: return &plant_.addElectricLock(l.name, c, {s[0]});
      case 2: return &plant_.addElectricLock(l.name, c, {s[0], s[1]});
      case 3: return &plant_.addElectricLock(l.name, c, {s[0], s[1], s[2]});
      case 4: return &plant_.addElectricLock(l.name, c, {s[0], s[1], s[2], s[3]});
      default: return nullptr;
    }
  }

  bool buildPlant(std::string& error) {
    for (const CircuitSpec& c : spec_.circuits) plant_.addTrackCircuit(c.name, *unit(sensors_, c.role, c.id)->proxy);
    for (const SwitchSpec& s : spec_.switches) {
      engine::TrackCircuit* os = nullptr;
      if (!s.os.empty() && (os = circuit(s.os, error, "switch " + s.name)) == nullptr) return false;
      ITurnout& t = *unit(turnouts_, s.role, s.id)->proxy;
      if (s.follows.empty()) {
        plant_.addSwitch(s.name, s.authorization, s.operation, t, os).setTravelTimeoutMs(s.travel_timeout_ms);
        continue;
      }
      engine::Switch* leader = plant_.findSwitch(s.follows);
      if (leader == nullptr || leader->follows() != nullptr)
        return error = "follower " + s.name + ": " + s.follows + " is no switch declared before it", false;
      plant_.addFollower(s.name, *leader, t, os).setTravelTimeoutMs(s.travel_timeout_ms);
    }
    for (const SwitchLeverSpec& l : spec_.switch_levers) {
      engine::Switch* sw = plant_.findSwitch(l.sw);
      if (sw == nullptr || sw->follows() != nullptr || !sw->driven() ||
          sw->authorization() == engine::Authorization::Controlled)
        return error = "switch lever " + l.sw + ": it is no switch a crew's lever can work (it needs a motor, and "
                       "an authorization other than controlled)", false;
      plant_.addSwitchLever(*unit(controls_, l.role, l.id)->proxy, *sw);
    }
    plant_.setLockRestoresSwitch(config_.lock_restores_switch);
    for (const LockSpec& l : spec_.locks) {
      std::vector<engine::Switch*> locked;
      for (const std::string& n : l.switches) {
        engine::Switch* sw = plant_.findSwitch(n);
        if (sw == nullptr || sw->authorization() != engine::Authorization::Locked)
          return error = "lock " + l.name + ": " + n + " is no locked switch of the plant", false;
        locked.push_back(sw);
      }
      if (addLock(l, *unit(controls_, l.role, l.id)->proxy, locked) == nullptr)
        return error = "lock " + l.name + ": more switches than this host can bind", false;
    }
    for (const LeverSpec& lv : spec_.levers)
      plant_.addSignalLever(lv.name).setTimeLockingMs(config_.time_locking_ms ? config_.time_locking_ms
                                                                              : lv.time_locking_ms);
    for (const MastSpec& m : spec_.masts) plant_.addMast(m.name, *unit(masts_, m.role, m.id)->proxy);
    for (const CallSpec& c : spec_.calls) {
      if (c.role.empty()) plant_.addMaintainerCall(c.name);
      else plant_.addMaintainerCall(c.name, *unit(lamps_, c.role, c.id)->proxy);
    }
    for (const CircuitSpec& c : spec_.contacts) plant_.addContact(c.name, *unit(sensors_, c.role, c.id)->proxy);
    for (const std::string& l : spec_.unbound_lamps) plant_.addUnboundLamp(l);
    for (const RouteSpec& rs : spec_.routes) {
      const std::string what = "route " + rs.name;
      engine::SignalMast* mast = plant_.findMast(rs.mast);
      if (mast == nullptr) return error = what + ": no mast " + rs.mast, false;
      SignalIndication ceiling = SignalIndication::Stop;
      for (SignalIndication p : rs.presents) ceiling = engine::mostPermissive(ceiling, p);
      for (SignalIndication c : rs.caps) ceiling = engine::leastPermissive(ceiling, c);
      // A route whose best indication its mast cannot present is no route: the
      // plant would line and lock it, and the mast would never show it.
      bool presentable = false;
      for (SignalIndication p : rs.presents) presentable = presentable || p == ceiling;
      if (!presentable) return error = what + ": its ceiling " + nameOf(ceiling) + " is no indication mast " +
                                       rs.mast + " presents", false;
      engine::Route& r = plant_.addRoute(rs.name);
      r.shows(*mast, ceiling);
      for (size_t i = 0; i < rs.levers.size(); ++i) {
        engine::SignalLever* lever = plant_.findLever(rs.levers[i].first);
        if (lever == nullptr) return error = what + ": no signal lever " + rs.levers[i].first, false;
        if (i == 0) r.governedBy(*lever, rs.levers[i].second);
        else r.alsoRequires(*lever, rs.levers[i].second);
      }
      for (const AlignSpec& a : rs.align) {
        engine::Switch* sw = plant_.findSwitch(a.sw);
        if (sw == nullptr) return error = what + ": no switch " + a.sw, false;
        engine::TrackCircuit* rel = nullptr;
        if (!a.releasing.empty() && (rel = circuit(a.releasing, error, what)) == nullptr) return false;
        r.aligns(*sw, a.pos, rel);
      }
      for (const std::string& c : rs.clears) {
        engine::TrackCircuit* tc = circuit(c, error, what);
        if (tc == nullptr) return false;
        r.clears({tc});
      }
      if (!rs.approach.empty()) {
        engine::TrackCircuit* tc = circuit(rs.approach, error, what);
        if (tc == nullptr) return false;
        r.approachLockedBy(*tc);
      }
    }
    return true;
  }

  // ---- the simulated physical world --------------------------------------------------

  bool isLock(const ControlUnit& c) const {
    for (const LockSpec& l : spec_.locks)
      if (l.role == c.role && l.id == c.id) return true;
    return false;
  }
  // The crew's lever, simulated by this host, for a switch it simulates; nullptr: none.
  ControlUnit* leverOf(const TurnoutUnit& t) const {
    if (t.remote()) return nullptr;
    for (const SwitchSpec& s : spec_.switches) {
      if (s.role != t.role || s.id != t.id) continue;
      for (const SwitchLeverSpec& l : spec_.switch_levers) {
        if (l.sw != s.name) continue;
        for (auto& c : controls_)
          if (c->role == l.role && c->id == l.id && !c->remote()) return c.get();
      }
    }
    return nullptr;
  }
  // SW1: the lever stands at NORMAL. SW2: at REVERSE.
  static void setLever(ControlUnit& lever, SimPoints to) {
    lever.driver.setSwitch(1, to == SimPoints::Normal);
    lever.driver.setSwitch(2, to == SimPoints::Reverse);
  }
  // {simulation}/turnout/{id}/lever, retained: where the crew's lever stands.
  void sayLever(const TurnoutUnit& t) {
    const ControlUnit* lever = leverOf(t);
    if (!sim_client_ || lever == nullptr) return;
    const uint32_t sw = lever->driver.readSwitches() & 3u;
    if (sw != 1u && sw != 2u) return;  // no position
    sim_client_->publish(config_.simulation_channel + "/" + t.suffix() + "/lever", sw == 1u ? "NORMAL" : "REVERSE",
                         true);
  }
  // The mechanical tie of a lock that refuses to close over a reversed switch: every switch
  // it locks that this host simulates has its points at normal.
  bool lockCanClose(const ControlUnit& c) const {
    for (const LockSpec& l : spec_.locks) {
      if (l.role != c.role || l.id != c.id) continue;
      for (const std::string& name : l.switches)
        for (const SwitchSpec& s : spec_.switches) {
          if (s.name != name) continue;
          for (auto& t : turnouts_)
            if (t->role == s.role && t->id == s.id && !t->remote() && t->below->points() != SimPoints::Normal) return false;
        }
    }
    return true;
  }

  std::vector<std::string> simTopics() const {
    std::vector<std::string> out;
    auto add = [&](const auto& units) {
      for (auto& u : units)
        if (!u->remote()) out.push_back(config_.simulation_channel + "/" + u->suffix());
    };
    add(sensors_);
    add(turnouts_);
    add(controls_);
    add(masts_);
    add(lamps_);
    return out;
  }

  // "SW1" -> (1, true), "(BTN1)" -> (1, false).
  static bool indexed(std::string_view s, std::string_view prefix, uint8_t& k, bool& on) {
    on = !(s.size() > 2 && s.front() == '(' && s.back() == ')');
    if (!on) s = s.substr(1, s.size() - 2);
    if (s.substr(0, prefix.size()) != prefix) return false;
    uint32_t v = 0;
    if (!parseUint(s.substr(prefix.size()), 32, v) || v == 0) return false;
    k = static_cast<uint8_t>(v);
    return true;
  }

  void onMessage(std::string_view topic, std::string_view payload, bool retained) override {
    if (retained) return;  // the physical world is never replayed
    const std::string_view root = config_.simulation_channel;
    if (topic.size() <= root.size() + 1 || topic.substr(0, root.size()) != root) return;
    simulate(topic.substr(root.size() + 1), payload);
  }
};

}  // namespace codeline::station
