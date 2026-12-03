// In-memory detector behind the ISensorDriver port: a train shunts it or
// leaves it. See docs/bindings/Cpp.md section 5.
#pragma once

#include <cstdint>

#include "codeline/appliance/ISensor.h"

namespace codeline {

class SimulatedSensorDriver final : public ISensorDriver {
public:
  // ---- what is below the driver, for scenarios ----
  // Whether it answers, and whether it is a proxy (a remote node) or hardware
  // of the appliance's own processor.
  void setAnswering(bool on) { answering_ = on; }
  void setProxy(bool on) { proxy_ = on; }
  bool healthy() const override { return answering_; }
  bool usesProxy() const override { return proxy_; }
  bool silenceIsProxy() const override { return proxy_ && !answering_; }

private:
  bool answering_ = true;
  bool proxy_ = false;

public:
  // ---- driver port ----
  bool readDetector() const override { return detected_; }
  void setIdentifyBeacon(bool on) override { beacon_ = on; }


  // ---- physics ----
  void shunt(bool detected) { detected_ = detected; }  // a wheelset bridges (or leaves) the circuit

  // ---- observation ----
  bool beacon() const { return beacon_; }

private:
  bool detected_ = false;
  bool beacon_ = false;
};

}  // namespace codeline
