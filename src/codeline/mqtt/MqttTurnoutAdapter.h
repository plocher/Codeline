// Appliance:TURNOUT over MQTT, appliance side: wraps any ITurnout, takes its
// observer slot, decodes /cmd and encodes /state. Everything every appliance
// shares (topics, the will, /maint, the broadcast, reconnecting, dropping
// retained commands) is MqttAdapterBase.
#pragma once

#include <string_view>

#include "codeline/appliance/ITurnout.h"
#include "codeline/generated/TurnoutAppliance.h"
#include "codeline/mqtt/MqttAdapterBase.h"
#include "codeline/mqtt/TurnoutCodec.h"

namespace codeline::mqtt {

class MqttTurnoutAdapter final : public MqttAdapterBase, private ITurnoutObserver {
public:
  MqttTurnoutAdapter(IMqttClient& client, std::string_view channel, std::string_view id, ITurnout& turnout)
      : MqttAdapterBase(client, channel, kTurnoutRole, id, turnout, kTurnoutAttributeTable, true), turnout_(turnout) {
    turnout_.setObserver(this);
  }

private:
  ITurnout& turnout_;

  void onStateChanged(TurnoutState s) override { publishState(encodeState(s), true); }
  void onEvent(const ApplianceEvent& ev) override { publishEvent(ev); }
  void onCommand(std::string_view payload) override {
    TurnoutCommand c;
    if (decodeCommand(payload, c)) turnout_.setAlignment(c);  // NORMAL REVERSE is not a command: dropped here
  }
  void republishState() override { onStateChanged(turnout_.state()); }
};

}  // namespace codeline::mqtt
