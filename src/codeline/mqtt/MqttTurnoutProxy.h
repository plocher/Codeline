// Appliance:TURNOUT over MQTT, caller side: an ITurnout whose commands become
// frames on {appliance}/cmd and whose state comes from {appliance}/state.
// Everything every appliance shares (topics, /maint, /event, link loss and the
// hold, reconnecting) is MqttProxyBase.
//
// state() is the last /state frame that decoded cleanly. The fallback is
// UNKNOWN: a turnout that cannot be seen proves no position.
#pragma once

#include <string_view>

#include "codeline/appliance/ITurnout.h"
#include "codeline/generated/TurnoutAppliance.h"
#include "codeline/mqtt/MqttProxyBase.h"
#include "codeline/mqtt/TurnoutCodec.h"

namespace codeline::mqtt {

class MqttTurnoutProxy final : public MqttProxyBase<ITurnout> {
public:
  // appliance_topic is "{channel}/turnout/{id}".
  MqttTurnoutProxy(IMqttClient& client, std::string_view appliance_topic)
      : MqttProxyBase(client, appliance_topic, kTurnoutAttributeTable, kTurnoutEvents) {}

  void setAlignment(TurnoutCommand cmd) override { sendCommand(encodeCommand(cmd), true); }
  TurnoutState state() const override { return state_; }
  void setObserver(ITurnoutObserver* o) override { observer_ = o; }

private:
  ITurnoutObserver* observer_ = nullptr;
  TurnoutState state_ = TurnoutState::Unknown;

  // Every /state frame is reported, even if unchanged, so observers see the
  // same timeline as a local core (which re-announces state on restart).
  void report(TurnoutState s) {
    state_ = s;
    if (observer_) observer_->onStateChanged(s);
  }
  // A frame that does not decode proves nothing about the points.
  bool reportStateFrame(std::string_view payload) override {
    TurnoutState s = TurnoutState::Unknown;
    if (!decodeState(payload, s)) return false;
    report(s);
    return true;
  }
  void fallBack() override { report(TurnoutState::Unknown); }
  void deliverEvent(const ApplianceEvent& ev) override {
    if (observer_) observer_->onEvent(ev);
  }
};

}  // namespace codeline::mqtt
