// A simulated switch machine on the far side of a turnout's pins: it watches
// the output bits a driver writes and moves the feedback bits a driver reads.
// For scenarios that put a real bit driver (BitTurnoutDriver) under test.
//
// Three kinds of machine:
//   Stall   moves while it is driven (a Tortoise, an MTB motor, a relay and
//           motor). One input: asserted drives to REVERSE, not asserted drives
//           to NORMAL, so it is always driven. Two inputs: one per direction;
//           with neither or both asserted it is not driven and stops.
//   Coil    two inputs. A pulse on one throws the points to that end; they
//           arrive after the travel time whether or not the pulse has ended.
//   Toggle  one input. Each pulse sends the points to the other end.
//
// A machine with no input at all has no motor: a switch thrown by hand. Only
// handThrow() moves its points.
//
// The motor supply can be switched (setMotorSupply). While it is off nothing
// drives the points, whatever the inputs say. A board that brings the supply
// up only when its processor is ready is one of the ways to keep a machine on
// one held output still between power-on and the first output write
// (docs/BuildingAppliances.md, "Outputs at Power-On").
//
// Time comes from tick(now_ms), called before the core's tick. An input
// change seen at a tick is taken to have happened at the tick before it, as a
// command given between two ticks does.
#pragma once

#include <cstdint>

#include "codeline/core/TickClock.h"
#include "codeline/io/Points.h"
#include "codeline/sim/SimPoints.h"

namespace codeline {

class SimulatedTurnoutMachine {
public:
  enum class Kind : uint8_t { Stall, Coil, Toggle };
  using Points = SimPoints;

  struct Wires {
    io::IBitIn* reverse = nullptr;  // the far end of the driver's `reverse` output
    io::IBitIn* normal = nullptr;   // the far end of the driver's `normal` output, if it has one
    io::IBitOut* n = nullptr;       // the far end of the driver's N input, if it has one
    io::IBitOut* r = nullptr;       // the far end of the driver's R input, if it has one
  };

  SimulatedTurnoutMachine(Kind kind, const Wires& wires, uint32_t travel_ms = 2000, Points start = Points::Normal)
      : kind_(kind), wires_(wires), travel_ms_(travel_ms), points_(start) {
    writeContacts();
  }

  void tick(uint32_t now_ms) {
    // Still at the previous tick's time: an input change starts its travel from there.
    readInputs();
    clock_.advanceTo(now_ms);
    if (travelling_ && !jammed_ && travel_timer_ >= travel_ms_) {
      points_ = target_;
      travelling_ = false;
    }
    writeContacts();
  }

  // ---- fault injection & manual action ----

  void handThrow(Points p) {
    points_ = p;
    travelling_ = false;
    writeContacts();
  }
  void forceContacts(bool normal, bool reverse) {
    forced_ = true;
    forced_n_ = normal;
    forced_r_ = reverse;
    writeContacts();
  }
  void shortContacts() { forceContacts(true, true); }
  void releaseContacts() {
    forced_ = false;
    writeContacts();
  }
  void jam(bool jammed) { jammed_ = jammed; }  // moving points stop between the ends
  void setMotorSupply(bool on) { supply_ = on; }
  bool hasMotor() const { return wires_.reverse != nullptr; }

  Points points() const { return points_; }

private:
  enum class Drive : uint8_t { None, Normal, Reverse };

  static Points endFor(Drive d) { return d == Drive::Normal ? Points::Normal : Points::Reverse; }

  void throwTo(Points end) {
    if (points_ == end) {
      travelling_ = false;
      return;
    }
    target_ = end;
    points_ = Points::Between;  // the contact opens as soon as the points leave
    travelling_ = true;
    travel_timer_ = 0;
  }

  void readInputs() {
    if (!hasMotor()) return;  // thrown by hand only
    if (!supply_) {           // no motor supply: not driven, and the points stay
      if (drive_ != Drive::None) travelling_ = false;
      drive_ = Drive::None;
      last_rev_ = last_norm_ = false;
      return;
    }
    const bool rev = wires_.reverse != nullptr && wires_.reverse->read();
    const bool norm = wires_.normal != nullptr && wires_.normal->read();
    switch (kind_) {
      case Kind::Stall: {
        Drive d;
        if (wires_.normal == nullptr) {
          d = rev ? Drive::Reverse : Drive::Normal;  // one bit: always driven, from power-on
        } else {
          d = rev == norm ? Drive::None : rev ? Drive::Reverse : Drive::Normal;
        }
        if (d == drive_) break;
        drive_ = d;
        if (d == Drive::None) {
          travelling_ = false;  // not driven: the points stay where they are
        } else {
          throwTo(endFor(d));
        }
        break;
      }
      case Kind::Coil:
        if (rev && !last_rev_ && !norm) throwTo(Points::Reverse);
        if (norm && !last_norm_ && !rev) throwTo(Points::Normal);
        break;
      case Kind::Toggle:
        if (rev && !last_rev_) {
          const Points from = travelling_ ? target_ : points_;
          throwTo(from == Points::Reverse ? Points::Normal : Points::Reverse);
        }
        break;
    }
    last_rev_ = rev;
    last_norm_ = norm;
  }

  void writeContacts() {
    const bool n = forced_ ? forced_n_ : points_ == Points::Normal;
    const bool r = forced_ ? forced_r_ : points_ == Points::Reverse;
    if (wires_.n) wires_.n->write(n);
    if (wires_.r) wires_.r->write(r);
  }

  Kind kind_;
  Wires wires_;
  TickClock clock_;
  ElapsedMillis travel_timer_{clock_};  // read only while travelling_
  uint32_t travel_ms_;
  Points points_;
  Points target_ = Points::Normal;
  bool travelling_ = false;
  bool jammed_ = false;
  bool supply_ = true;
  bool forced_ = false;
  bool forced_n_ = false;
  bool forced_r_ = false;
  Drive drive_ = Drive::None;
  bool last_rev_ = false;
  bool last_norm_ = false;
};

}  // namespace codeline
