// The crew's lever for one switch, on the fascia plate at the switch: one
// Appliance:CONTROL with two contacts and two lamps.
//   SW1      the lever stands at NORMAL   (NWS)
//   SW2      the lever stands at REVERSE  (RWS)
//   LAMP1    the switch is proven NORMAL  (NWK)
//   LAMP2    the switch is proven REVERSE (RWK)
//
// The lever asks; the field unit drives. The plant reads where the lever
// stands every scan and decides whether that is a demand (Plant.h, evaluate
// step 6): for a locked switch only while the crew holds its electric lock,
// for an uncontrolled one whenever nothing locks the points. The lever is a
// level, not a stroke: points that could not follow it (a train on the OS
// circuit) follow it as soon as they may.
//
// Exactly one contact made is a position. Neither, both, a frame of another
// size, or an unhealthy appliance is no position: the points stay.
//
// Stale: the field unit moved the points without the lever (a closing lock
// restored the switch to normal). The lever then says nothing until it has
// been seen at NORMAL once, so the points do not jump back to REVERSE at the
// next unlock.
//
// The lamps repeat the switch's own proof (and so its followers' with it).
#pragma once

#include <cstdint>
#include <string>
#include <string_view>

#include "codeline/appliance/IControl.h"
#include "codeline/engine/ApplianceLink.h"
#include "codeline/engine/Switch.h"
#include "codeline/engine/Types.h"

namespace codeline::engine {

class SwitchLever {
public:
  // `bind` false: a detached lever that never observes the CONTROL (a
  // configuration the plant refused).
  SwitchLever(std::string_view name, IControl& control, Switch& sw, bool bind = true)
      : name_(name), control_(control), link_(control, bind), switch_(sw) {}

  SwitchLever(const SwitchLever&) = delete;
  SwitchLever& operator=(const SwitchLever&) = delete;

  const std::string& name() const { return name_; }
  Switch& switchOf() const { return switch_; }

  // Where the lever stands: Normal, Reverse, or Unknown (no position).
  Position wanted() const { return wanted_; }
  bool stale() const { return stale_; }
  bool healthy() const { return healthy_; }
  Health applianceHealth() const { return link_.health.health(); }  // informative

  void sample(uint32_t now_ms) {
    const bool healthy = admit(link_.health, control_, now_ms);
    if (healthy && !healthy_) resend_ = true;  // (re-)admission: state the lamps again
    healthy_ = healthy;
    const BitVector sw = control_.state();
    wanted_ = Position::Unknown;
    if (healthy && sw.count == 2 && sw.get(1) != sw.get(2)) wanted_ = sw.get(1) ? Position::Normal : Position::Reverse;
    if (wanted_ == Position::Normal) stale_ = false;
  }

  // The points were moved without it.
  void markStale() {
    if (wanted_ != Position::Normal) stale_ = true;
  }

  void drive() {
    if (!healthy_) return;
    BitVector lamps;
    lamps.count = 2;
    lamps.set(1, switch_.provenAt(Position::Normal));
    lamps.set(2, switch_.provenAt(Position::Reverse));
    if (!resend_ && lamps == sent_) return;
    control_.setLamps(lamps);
    sent_ = lamps;
    resend_ = false;
  }

private:
  std::string name_;
  IControl& control_;
  ControlLink link_;
  Switch& switch_;
  bool healthy_ = false;
  bool resend_ = false;
  bool stale_ = false;
  Position wanted_ = Position::Unknown;
  BitVector sent_;
};

}  // namespace codeline::engine
