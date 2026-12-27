// Object:ROUTE (docs/DataModelObjects.md, section 12): the signal-protected
// track from one signal mast to the next, as data. A route is a named type,
// not an object: it has no commands and no terms of its own. Its terms RC, H
// and D are held by the signal of its mast, and the interlocking evaluates
// its equation (Interlocking.h, step 3).
//
// A route is a list of sections, in order, and a tail. The catalog computes
// it from the track; nothing computes it here, and a plant writes its routes
// by hand (codeline/testing/CorporalModel.h).
//
// No heap: a route holds at most kMaxSections sections, each with at most
// kMaxSwitches switches and kMaxTrackCircuits track circuits, a tail of at
// most kMaxTrackCircuits track circuits, and as many of its approach. A route
// that is given more is not complete(), and an interlocking refuses it.
//
// Where this differs from the catalog's `Route` type:
// - `locks` is not a field. The interlocking's equation asks NOT WLK of each
//   switch of the route, so a list of locks adds nothing.
// - `wait` is given as what it is computed from: `places`, the number of
//   places that the H in front passes. The interlocking makes the wait of it
//   when the route is added.
// - `ceiling` is given as the two words that the mast shows for H and for H
//   with D (`shows`).
#pragma once

#include <cstdint>

#include "codeline/model/Signal.h"
#include "codeline/model/Switch.h"
#include "codeline/model/TrackCircuit.h"

namespace codeline::model {

struct RouteSwitch {
  Switch* sw = nullptr;
  SwitchDirection end = SwitchDirection::Normal;  // the end the route needs
};

// One signal on the way, with the position the route needs of it, the
// switches it governs with the end the route needs of each, and its track
// circuits in the order a train meets them.
struct RouteSection {
  static constexpr uint8_t kMaxSwitches = 3;
  static constexpr uint8_t kMaxTrackCircuits = 2;

  Signal* signal = nullptr;
  SignalDemand position = SignalDemand::Left;
  RouteSwitch switches[kMaxSwitches];
  uint8_t switch_count = 0;
  TrackCircuit* track_circuits[kMaxTrackCircuits] = {nullptr, nullptr};
  uint8_t track_circuit_count = 0;
  bool complete = true;  // everything it was given is in it

  RouteSection& over(Switch& sw, SwitchDirection end) {
    if (switch_count < kMaxSwitches) switches[switch_count++] = RouteSwitch{&sw, end};
    else complete = false;
    return *this;
  }
  RouteSection& on(TrackCircuit& tc) {
    if (track_circuit_count < kMaxTrackCircuits) track_circuits[track_circuit_count++] = &tc;
    else complete = false;
    return *this;
  }
};

// What is in front of the route, which gives it H and D.
enum class TailKind : uint8_t {
  // Another place gives H and D. Until a binding carries them, whoever holds the interlocking
  // writes them (Interlocking::ahead). Not given until written.
  Given,
  // Undetected track: H is given by rule, and D is not given.
  Undetected,
};

struct RouteTail {
  TailKind kind = TailKind::Given;
  // The track circuits of the block in front that the route's own interlocking reads: each is a
  // term of H.
  TrackCircuit* track_circuits[RouteSection::kMaxTrackCircuits] = {nullptr, nullptr};
  uint8_t track_circuit_count = 0;
};

struct Route {
  static constexpr uint8_t kMaxSections = 3;

  const char* name = "";              // for a reader; nothing is read out of it
  Signal::MastId mast = 0;            // the mast it starts at, of the signal of its first section
  RouteSection sections[kMaxSections];  // the first is that of the mast's own signal
  uint8_t section_count = 0;
  RouteTail tail;
  // The track circuits in rear of the mast from which a train can have seen the indication. None:
  // that track is not detected, and the approach is never known vacant.
  TrackCircuit* approach[RouteSection::kMaxTrackCircuits] = {nullptr, nullptr};
  uint8_t approach_count = 0;
  // The places that the H in front passes on its way here: one for each automatic block signal that
  // faces the mast, and one for the far interlocking. 0: no other place gives it.
  uint8_t places = 0;
  SignalRoute shows;  // what the mast shows for H and for H with D; the interlocking writes its wait

  Signal* signal() const { return sections[0].signal; }
  SignalDemand direction() const { return sections[0].position; }

  bool complete() const {
    for (uint8_t s = 0; s < section_count; ++s) {
      if (!sections[s].complete) return false;
    }
    return complete_ && section_count > 0;
  }

  RouteSection& section(Signal& signal, SignalDemand position) {
    if (section_count == kMaxSections) complete_ = false;
    RouteSection& s = sections[section_count < kMaxSections ? section_count++ : kMaxSections - 1];
    s.signal = &signal;
    s.position = position;
    return s;
  }
  Route& ahead(TrackCircuit& tc) {
    if (tail.track_circuit_count < RouteSection::kMaxTrackCircuits) tail.track_circuits[tail.track_circuit_count++] = &tc;
    else complete_ = false;
    return *this;
  }
  Route& inRear(TrackCircuit& tc) {
    if (approach_count < RouteSection::kMaxTrackCircuits) approach[approach_count++] = &tc;
    else complete_ = false;
    return *this;
  }

private:
  bool complete_ = true;  // its sections, its tail and its approach are all in it
};

// The state of a route. It is read off the terms of the signal, the switches
// and the track circuits; nothing stores it (Interlocking::stateOf).
enum class RouteState : uint8_t { Idle, Aligning, Cleared, Occupied, Releasing };

}  // namespace codeline::model
