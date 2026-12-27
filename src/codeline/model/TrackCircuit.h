// Object:TRACK_CIRCUIT (docs/DataModelObjects.md, section 10, and
// Cluster:TRACK_CIRCUIT): the piece of track on which one track relay detects
// a train. It says one thing: whether its track is occupied.
//
//   (* each tick *)
//   VAC(IN := the detection reports the track vacant, PT := interlocking.report_delay);
//   TR := VAC AND NOT SH;
//
//   track_circuit.occupied := NOT TR;
//
// Its part is its detection, one Appliance:SENSOR, read through ISensor.
// "The detection reports the track vacant" is: the appliance is proven usable
// (ApplianceHealth: online, not faulted, reachable) and its state is vacant.
// Before a first report, and while the report is lost, that is false, so the
// track reads occupied. A report that returns is believed once the appliance
// is known usable again.
//
// The object takes the sensor's one observer slot. Make it before the
// sensor's first tick, or the first report is never seen.
//
// track_circuit.name is a label: it is kept, and nothing refers to it.
#pragma once

#include <cstdint>

#include "codeline/appliance/ApplianceHealth.h"
#include "codeline/appliance/ISensor.h"
#include "codeline/model/Term.h"
#include "codeline/model/Timers.h"

namespace codeline::model {

// The provisioning attributes. One that is left out has its default.
struct TrackCircuitProvisioning {
  const char* id = "";                        // track_circuit.id; must outlive the object
  uint32_t report_delay_ms = kReportDelayMs;  // interlocking.report_delay, given to the object as its own
  const char* name = "";                      // track_circuit.name, a label; must outlive the object
};

class TrackCircuit {
public:
  struct Terms {
    Term SH;  // Input. The track is shunted.
    Term TR;  // Computed. The track relay: reported vacant for the report delay, and not shunted.
  };

  TrackCircuit(const TrackCircuitProvisioning& provisioning, ISensor& detection)
      : provisioning_(provisioning), detection_(detection) {
    detection_.setObserver(&link_);
  }

  TrackCircuit(const TrackCircuit&) = delete;
  TrackCircuit& operator=(const TrackCircuit&) = delete;

  const char* id() const { return provisioning_.id; }
  const char* name() const { return provisioning_.name; }

  // ---- commands that only the interlocking calls ----
  void shunt() { t_.SH = true; }
  void unshunt() { t_.SH = false; }

  // ---- each tick ----
  void tick(uint32_t now_ms) {
    if (link_.health.attributesDue(now_ms)) detection_.exportAttributes();
    const bool reports_vacant = link_.health.ok() && !detection_.state();

    const bool vac = VAC_(reports_vacant, provisioning_.report_delay_ms, now_ms);
    t_.TR = vac && !t_.SH;
  }

  // ---- the terms, and the logical attributes read from them ----
  const Terms& terms() const { return t_; }
  bool occupied() const { return !t_.TR; }

private:
  struct Link final : ISensorObserver {
    ApplianceHealth health;
    void onStateChanged(bool) override { health.onState(); }
    void onEvent(const ApplianceEvent& ev) override { health.onEvent(ev); }
  };

  TrackCircuitProvisioning provisioning_;
  ISensor& detection_;
  Link link_;
  Terms t_;
  TON VAC_;  // a timer, not a relay name
};

}  // namespace codeline::model
