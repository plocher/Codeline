// One positioning actuator, as a driver sees it: a hobby servo on one channel
// of a servo board. The counterpart of a bit handle (Points.h) for a machine
// that is worked by a position and not by bits.
//
// A position is hundredths of a percent of the servo's safe travel (0..10000).
// The channel is told where the shaft should be now; the ramp from one
// position to another is the driver's. What the board is (a plain PWM chip, a
// board that also measures each servo's current) is a property of the channel
// the driver is given.
#pragma once

#include <cstdint>

namespace codeline::io {

struct IPositionChannel {
  virtual ~IPositionChannel() = default;
  // Drive the signal for this position.
  virtual void write(uint16_t position) = 0;
  // Stop the drive signal. The servo goes limp; its gear train holds the shaft.
  virtual void detach() = 0;
  // False while the board does not respond and its owner has given up trying.
  virtual bool healthy() const { return true; }
  // True for a channel on a proxy (a remote node), as IBitIn::viaProxy().
  virtual bool viaProxy() const { return false; }

  // Only a board that measures the servo's current knows the next two.
  virtual bool measuresCurrent() const { return false; }
  // The servo draws stall current: it is driven and cannot move.
  virtual bool jammed() const { return false; }
  // No servo draws any current on this channel: none is plugged in.
  virtual bool missing() const { return false; }
};

}  // namespace codeline::io
