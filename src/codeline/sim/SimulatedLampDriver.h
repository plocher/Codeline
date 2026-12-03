// In-memory lamp behind the ILampDriver port: the core lights it or puts it
// out. See docs/bindings/Cpp.md section 5.
#pragma once

#include <cstdint>

#include "codeline/appliance/ILamp.h"

namespace codeline {

class SimulatedLampDriver final : public ILampDriver {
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
  void driveLamp(bool on) override {
    lit_ = on;
    ++drive_count_;
  }
  void setIdentifyBeacon(bool on) override { beacon_ = on; }


  // ---- observation ----
  bool lit() const { return lit_; }
  uint32_t driveCount() const { return drive_count_; }
  bool beacon() const { return beacon_; }

private:
  bool lit_ = false;
  uint32_t drive_count_ = 0;
  bool beacon_ = false;
};

}  // namespace codeline
