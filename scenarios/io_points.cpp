// Bit handles (codeline/io/Points.h) on the two stand-ins a bit driver is
// given: one I/O expander (BitBank) and one C/MRI node (CmriNode). Sense,
// health, and C/MRI bit numbering.
#include "codeline/io/BitBank.h"
#include "codeline/io/CmriNode.h"
#include "scenario.h"

using namespace codeline::io;

// ---- sense ----------------------------------------------------------------------

SCENARIO("an asserted-low bit is asserted when its wire is low, and a wire nothing drives is not asserted") {
  BitBank bank;
  WireBit& near = bank.pin(BitBank::B(5));
  WireBit& far = bank.wire(BitBank::B(5));
  CHECK(!near.read());
  CHECK(!far.read());
  near.write(true);
  CHECK(far.read());  // both ends agree on what asserted means
  near.write(false);
  CHECK(!far.read());
}

SCENARIO("sense is a property of the handle: an asserted-high bit on the same kind of wire") {
  BitBank bank;
  WireBit& near = bank.pin(3, Sense::AssertedHigh);
  WireBit& far = bank.wire(3, Sense::AssertedHigh);
  CHECK(far.read());  // an undriven wire is high, which this handle calls asserted
  near.write(false);
  CHECK(!far.read());
  near.write(true);
  CHECK(far.read());
}

SCENARIO("a pin has one sense: a second request with the other sense is refused") {
  BitBank bank;
  WireBit& first = bank.pin(2);
  CHECK(&bank.pin(2) == &first);  // the same handle again
  WireBit& other = bank.pin(2, Sense::AssertedHigh);
  CHECK(&other != &first);
  CHECK(!other.healthy());
  first.write(true);
  CHECK(bank.wire(2).read());  // the first handle is unchanged
}

SCENARIO("pins are independent, and A0..B7 are pins 0..15") {
  BitBank bank;
  CHECK(BitBank::A(0) == 0 && BitBank::A(7) == 7 && BitBank::B(0) == 8 && BitBank::B(7) == 15);
  bank.pin(BitBank::A(7)).write(true);
  for (size_t i = 0; i < BitBank::kPins; ++i) CHECK(bank.wire(i).read() == (i == BitBank::A(7)));
}

// ---- health -----------------------------------------------------------------------

SCENARIO("a chip that stops answering: its bits are unhealthy and read stale; a write reaches the pin when it answers again") {
  BitBank bank;
  WireBit& out = bank.pin(0);
  WireBit& in = bank.pin(1);
  bank.wire(1).write(true);
  CHECK(in.read());
  CHECK(out.healthy() && in.healthy());
  bank.setAnswering(false);
  CHECK(!out.healthy() && !in.healthy());
  bank.wire(1).write(false);
  CHECK(in.read());  // the last value read while the chip answered
  out.write(true);
  CHECK(!bank.wire(0).read());  // the write has not reached the pin
  CHECK(bank.wire(0).healthy());  // the far end is the wire itself
  bank.setAnswering(true);
  CHECK(bank.wire(0).read());  // the owner's image is put back on the pins
  CHECK(!in.read());
  CHECK(out.healthy());
}

SCENARIO("a pin that does not exist is never healthy and does nothing") {
  BitBank bank;
  WireBit& none = bank.pin(16);
  CHECK(!none.healthy());
  none.write(true);
  CHECK(!none.read());
}

// ---- C/MRI numbering ------------------------------------------------------------------

SCENARIO("C/MRI bits are numbered from 1: bit 1 is the least significant bit of byte 0") {
  CmriNode node(3, 6);
  CHECK(node.inputBits() == 24 && node.outputBits() == 48);
  CHECK(node.outputByte(0) == 0xFF);  // idle: nothing asserted
  node.out(1).write(true);  // OB.1, asserted-low: 0
  CHECK(node.outputByte(0) == 0xFE);
  node.out(8).write(true);
  CHECK(node.outputByte(0) == 0x7E);
  node.out(9).write(true);  // the first bit of byte 1
  CHECK(node.outputByte(1) == 0xFE);
  node.out(48).write(true);  // the last bit of the last byte
  CHECK(node.outputByte(5) == 0x7F);
  node.out(1).write(false);
  CHECK(node.outputByte(0) == 0x7F);
}

SCENARIO("C/MRI inputs read from the bytes the node last sent") {
  CmriNode node(3, 6);
  CHECK(!node.in(1).read() && !node.in(24).read());
  node.setInputByte(0, 0xFE);  // IB.1 = 0
  CHECK(node.in(1).read());
  CHECK(!node.in(2).read());
  node.setInputByte(2, 0x7F);  // IB.24 = 0
  CHECK(node.in(24).read());
  CHECK(node.inputByte(2) == 0x7F);
}

SCENARIO("the node's side of a bit sees what the host's side wrote, and the reverse") {
  CmriNode node(3, 6);
  node.out(5).write(true);
  CHECK(node.probe(5).read());
  node.feed(7).write(true);
  CHECK(node.in(7).read());
  CHECK(node.inputByte(0) == 0xBF);  // IB.7 = 0
}

SCENARIO("bit 0 and a bit past the node's size are not connected") {
  CmriNode node(3, 6);
  CHECK(!node.out(0).healthy());
  CHECK(!node.in(25).healthy());
  CHECK(!node.out(49).healthy());
  CHECK(node.out(48).healthy() && node.in(24).healthy());
}

SCENARIO("a node that does not answer its poll: the host's bits are unhealthy and stale") {
  CmriNode node(3, 6);
  node.setInputByte(0, 0xFE);
  WireBit& n = node.in(1);
  CHECK(n.read() && n.healthy());
  node.setAnswering(false);
  node.setInputByte(0, 0xFF);  // what the node would say, if it said anything
  CHECK(n.read());
  CHECK(!n.healthy() && !node.out(1).healthy());
  node.setAnswering(true);
  CHECK(!n.read());
}

int main() { return codeline::scenario::run(); }
