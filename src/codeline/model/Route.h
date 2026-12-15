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
// kMaxSwitches switches and kMaxTrackCircuits track circuits, and a tail of at
// most kMaxTrackCircuits track circuits.
//
// Where this differs from the catalog's `Route` type (each is in the slice's
// report):
// - `locks` is not a field. The interlocking's equation asks NOT WLK of each
//   switch of the route, so a list of locks adds nothing.
// - `wait` and `ceiling` are given as what the signal is told of the route
//   (`shows`): the wait, and the two words that the mast shows for H and for
//   H with D, which carry the ceiling.
// - `approach` is here: the track circuit in rear of the mast, which the
//   interlocking's step 1 needs and the type does not name.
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

  RouteSection& over(Switch& sw, SwitchDirection end) {
    if (switch_count < kMaxSwitches) switches[switch_count++] = RouteSwitch{&sw, end};
    return *this;
  }
  RouteSection& on(TrackCircuit& tc) {
    if (track_circuit_count < kMaxTrackCircuits) track_circuits[track_circuit_count++] = &tc;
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
  TrackCircuit* approach = nullptr;  // the track in rear of the mast; none: not detected
  SignalRoute shows;                 // the wait, and what the mast shows for H and for H with D

  Signal* signal() const { return sections[0].signal; }
  SignalDemand direction() const { return sections[0].position; }

  RouteSection& section(Signal& signal, SignalDemand position) {
    RouteSection& s = sections[section_count < kMaxSections ? section_count++ : kMaxSections - 1];
    s.signal = &signal;
    s.position = position;
    return s;
  }
  Route& ahead(TrackCircuit& tc) {
    if (tail.track_circuit_count < RouteSection::kMaxTrackCircuits) tail.track_circuits[tail.track_circuit_count++] = &tc;
    return *this;
  }
};

// The state of a route. It is read off the terms of the signal, the switches
// and the track circuits; nothing stores it (Interlocking::stateOf).
enum class RouteState : uint8_t { Idle, Aligning, Cleared, Occupied, Releasing };

}  // namespace codeline::model
