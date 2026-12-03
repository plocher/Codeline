// What every driver port has in common: the part of a driver that
// MaintenanceCore uses, whatever the appliance.
#pragma once

#include <cstdint>

namespace codeline {

struct IDriver {
  virtual ~IDriver() = default;
  virtual void setIdentifyBeacon(bool on) = 0;
  // Time for what happens below the seam: a ramp, a pulse, a poll. The core
  // calls it at the start of each of its own ticks.
  virtual void tick(uint32_t /*now_ms*/) {}
  // False while something below does not respond and its owner has given up
  // trying (retries used up; a node declared offline): an I/O chip, a remote
  // node, a missing servo. A layer below reports this only when it has given
  // up, not while it is still trying for the first time.
  virtual bool healthy() const { return true; }
  // True if this driver works through a proxy: a remote node that stands in
  // for the hardware (a C/MRI node).
  virtual bool usesProxy() const { return false; }
  // While healthy() is false: true if all that is silent is the proxy, false
  // if hardware of the appliance's own processor is silent.
  virtual bool silenceIsProxy() const { return false; }
};

}  // namespace codeline
