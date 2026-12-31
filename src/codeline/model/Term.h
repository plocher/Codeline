// The Functional Data Model as code: docs/DataModelObjects.md, the catalog, is
// the specification, and each object here is one entry of it. This directory
// stands beside codeline/engine/, which it replaces later; nothing here reads
// the engine and the engine reads nothing here.
//
// The rules every object of this directory keeps (catalog, section 1):
// - Its operating state is its terms, and nothing else.
// - A command writes terms, takes no arguments and returns nothing. Whoever
//   called it reads the terms after the next tick.
// - tick(now_ms) evaluates the object's equations once, in the order the
//   catalog writes them. Time enters only there, as now_ms, in milliseconds.
//   That is the whole of "the tick": a field unit gives every object it holds
//   the same now_ms (Object:FIELD_UNIT), and there is no type for it.
// - It reads itself and its own parts (a switch its turnout, a track circuit
//   its detection). It never reads another object or the interlocking.
// - One definition serves a design tool and a field unit (R5): no heap, no
//   exceptions, no clock but now_ms.
//
// A term is one relay of the AREMA and AAR circuits, under the relay's name
// without the final "R". It is ASSERTED or UNASSERTED and starts UNASSERTED.
// In an equation an asserted term reads true, so the C++ of an equation reads
// as its Structured Text does:
//
//   NWC := NASK AND the turnout reports NORMAL;      (catalog)
//   NWC = NASK(NWS, pt, now) && reports_normal;      (here)
#pragma once

namespace codeline::model {

class Term {
public:
  constexpr Term() = default;

  constexpr bool asserted() const { return asserted_; }
  constexpr explicit operator bool() const { return asserted_; }

  // TERM := an expression of the equation.
  Term& operator=(bool value) {
    asserted_ = value;
    return *this;
  }

private:
  bool asserted_ = false;
};

}  // namespace codeline::model
