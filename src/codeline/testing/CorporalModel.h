// CP Corporal built by hand from the objects of the Functional Data Model
// (codeline/model/), over stand-in appliances. It is what CorporalPlant.h is
// for the engine: until something computes a plant from the layout file, this
// file is where it is written down.
//
// Track (west to the left):
//   MT1 west -- 828EA> -- [827, locked] -- 827T1 -- 829T1 -- [829, points east] -- <830WAB -- 832T (single track east)
//   MT2 west -- 830EAB> -- 829T1 (reverse leg of 829)
//   Beet Loader -- <828WA (dwarf) -- 827 reverse
//
// Routes, as docs/DataModelObjects.md section 12 writes them:
//   830W  mast 830WAB, to the left. Section 1: 830 LEFT, 829 NORMAL, 829T1.
//         Section 2: 828 LEFT, 827 NORMAL, 827T1. Tail: H and D from
//         Christopher. Approach: 832T.
//   830W2 mast 830WAB, to the left. 830 LEFT, 829 REVERSE, 829T1. Tail: H and
//         D from Christopher, for main track 2. Approach: 832T.
//   830E  mast 830EAB, to the right. 830 RIGHT, 829 REVERSE, 829T1. Tail: the
//         single track 832T, which Corporal reads, and H and D from Sargent.
//   828E  mast 828EA, to the right. Section 1: 828 RIGHT, 827 NORMAL, 827T1.
//         Section 2: 830 RIGHT, 829 NORMAL, 829T1. Tail: as 830E.
//   828E2 mast 828EA, to the right. 828 RIGHT, 827 REVERSE, 827T1. Tail: the
//         beet loader, which is not detected: the end of signaled track.
// The H of Christopher passes one place, Christopher. That of Sargent passes
// three: the automatic block signals 831WA and 833WA, and Sargent.
// The eastward masts have no approach circuit here (it lies beyond Corporal),
// so their approach is never known vacant and their time always runs.
//
// Corporal's neighbours are not built: a scenario writes the H and D they
// give (given()). The start gives H without D to the west, as the Walkthrough
// has Christopher's signal at stop, and H with D to the east.
//
// The derail 827D follows switch 827, and says so: the two are a gang, with one
// demand, over the one track circuit 827T1. A route over 827 needs both.
//
// Left out of this plant, because the model does not have them yet: mast 828WA's move
// from the siding (it has no route), switch 1 beyond the derail, the maintainer call, and the code line.
//
// `Routes::WestOnly` builds the plant with the route 830W alone. That is the
// Background of the catalog's route features, which give one route.
//
// One tick: every appliance, then the interlocking, then every object, all
// with the same now_ms, as a field unit does.
#pragma once

#include <cstdint>
#include <optional>

#include "codeline/model/Interlocking.h"
#include "codeline/testing/EngineStandIns.h"

namespace codeline::testing {

struct CorporalModel {
  enum class Routes { All, WestOnly };

  static constexpr uint32_t kTickMs = 10;
  static constexpr uint32_t kDelayMs = model::kReportDelayMs;  // interlocking.report_delay
  static constexpr uint32_t kTimeMs = 2000;                    // signal.time of 828 and 830
  static constexpr uint32_t kLatencyMs = 30;                   // an appliance hears a command within the delay
  static constexpr uint32_t kTravelMs = 500;                   // point travel

  // Appliances.
  StandInSensor s829T1, s827T1, s832T;
  StandInTurnout t829, t827, t827D;
  StandInMast m830WAB, m830EAB, m828WA, m828EA;

  // Objects.
  model::TrackCircuit tc829T1{{"829T1", kDelayMs}, s829T1};
  model::TrackCircuit tc827T1{{"827T1", kDelayMs}, s827T1};
  model::TrackCircuit tc832T{{"832T", kDelayMs}, s832T};
  model::Switch sw829{{"829", model::Authorization::Dispatcher, model::Operation::Power, kDelayMs}, &t829};
  model::Switch sw827{{"827", model::Authorization::Locked, model::Operation::Power, kDelayMs}, &t827};
  model::Switch sw827D{{"827D", std::nullopt, model::Operation::Power, kDelayMs, "", "827"}, &t827D};
  model::Signal sig830{{"830", model::SignalKind::Absolute, kTimeMs, kDelayMs}};
  model::Signal sig828{{"828", model::SignalKind::Absolute, kTimeMs, kDelayMs}};
  model::Interlocking cp{{"Corporal", kDelayMs}};

  // What the interlocking and the signals call them.
  model::Signal::MastId mast830WAB, mast830EAB, mast828WA, mast828EA;
  model::Interlocking::SignalId id830, id828;
  model::Interlocking::SwitchId id829, id827, id827D;
  model::Interlocking::RouteId r830W = model::Interlocking::kNone;
  model::Interlocking::RouteId r830E = model::Interlocking::kNone;
  model::Interlocking::RouteId r828E = model::Interlocking::kNone;
  model::Interlocking::RouteId r830W2 = model::Interlocking::kNone;
  model::Interlocking::RouteId r828E2 = model::Interlocking::kNone;

  uint32_t now = 1000;

  explicit CorporalModel(Routes routes = Routes::All) {
    using model::Route;
    using model::SignalDemand;
    using model::SwitchDirection;

    for (StandInTurnout* t : {&t829, &t827, &t827D}) {
      t->setLatencyMs(kLatencyMs);
      t->setTravelMs(kTravelMs);
    }
    for (StandInMast* m : {&m830WAB, &m830EAB, &m828WA, &m828EA}) m->setLatencyMs(kLatencyMs);

    mast830WAB = sig830.addMast(SignalDemand::Left, m830WAB);
    mast830EAB = sig830.addMast(SignalDemand::Right, m830EAB);
    mast828WA = sig828.addMast(SignalDemand::Left, m828WA);
    mast828EA = sig828.addMast(SignalDemand::Right, m828EA);

    id830 = cp.add(sig830);
    id828 = cp.add(sig828);
    id829 = cp.add(sw829, &tc829T1);
    id827 = cp.add(sw827, &tc827T1);
    id827D = cp.add(sw827D, &tc827T1);

    Route west;
    west.name = "830W";
    west.mast = mast830WAB;
    west.section(sig830, SignalDemand::Left).over(sw829, SwitchDirection::Normal).on(tc829T1);
    west.section(sig828, SignalDemand::Left).over(sw827, SwitchDirection::Normal).on(tc827T1);
    west.inRear(tc832T);
    west.places = 1;
    r830W = cp.add(west);

    if (routes == Routes::All) {
      Route east;
      east.name = "830E";
      east.mast = mast830EAB;
      east.section(sig830, SignalDemand::Right).over(sw829, SwitchDirection::Reverse).on(tc829T1);
      east.ahead(tc832T);
      east.places = 3;
      r830E = cp.add(east);

      Route main1;
      main1.name = "828E";
      main1.mast = mast828EA;
      main1.section(sig828, SignalDemand::Right).over(sw827, SwitchDirection::Normal).on(tc827T1);
      main1.section(sig830, SignalDemand::Right).over(sw829, SwitchDirection::Normal).on(tc829T1);
      main1.ahead(tc832T);
      main1.places = 3;
      r828E = cp.add(main1);

      Route west2;
      west2.name = "830W2";
      west2.mast = mast830WAB;
      west2.section(sig830, SignalDemand::Left).over(sw829, SwitchDirection::Reverse).on(tc829T1);
      west2.inRear(tc832T);
      west2.places = 1;
      r830W2 = cp.add(west2);

      Route loader;
      loader.name = "828E2";
      loader.mast = mast828EA;
      loader.section(sig828, SignalDemand::Right).over(sw827, SwitchDirection::Reverse).on(tc827T1);
      loader.tail.kind = model::TailKind::Undetected;
      r828E2 = cp.add(loader);
    }

    given(r830W, true, false);  // Christopher: the track between is vacant, its signal is at stop
    given(r830W2, true, false);
    given(r830E, true, true);
    given(r828E, true, true);
  }

  // H and D that a neighbour gives for a route.
  void given(model::Interlocking::RouteId r, bool h, bool d) { cp.ahead(r, h, d); }

  void tick() {
    now += kTickMs;
    s829T1.tick(now);
    s827T1.tick(now);
    s832T.tick(now);
    t829.tick(now);
    t827.tick(now);
    t827D.tick(now);
    m830WAB.tick(now);
    m830EAB.tick(now);
    m828WA.tick(now);
    m828EA.tick(now);

    cp.tick();

    tc829T1.tick(now);
    tc827T1.tick(now);
    tc832T.tick(now);
    sw829.tick(now);
    sw827.tick(now);
    sw827D.tick(now);
    sig830.tick(now);
    sig828.tick(now);
  }
  void pass(uint32_t ms) {
    for (uint32_t t = 0; t < ms; t += kTickMs) tick();
  }

  // Power-on, and the time of the start: both signals are taken to have just dropped, and no
  // approach is known vacant, so the time runs once before anything is free.
  void start() { pass(kTimeMs + 4 * kDelayMs); }
};

}  // namespace codeline::testing
