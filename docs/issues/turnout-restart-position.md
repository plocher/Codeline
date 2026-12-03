# Draft issue for the Codeline repository

Status: draft, not filed. Built on 2026-12-03 (appliance side) and proven by scenario
(field unit side); kept as the record of the rule and of what is still open. The
current text of the rule is in `docs/clusters/README.Clusters.md`, "Restart".

**Title:** A turnout must restart in its last commanded position

**Owner's rule (2026-12-03).** A switch remembers its last commanded state and restarts
in that state. Otherwise turnouts throw under trains and cause derailments.

**What happened before this was built.**

- At restart (power-on, and on `ONLINE` after `OFFLINE`) `TurnoutCore` cancels any motion
  and tells the driver to stop driving. `maintenance.post` is `false` for a turnout, so
  nothing is exercised. The core then reads the feedback and reports it.
- The last command is not stored. It is lost at power-off.
- With two outputs, "stop driving" de-asserts both, and the points stay where they are.
  That is safe.
- With one held output (a Tortoise behind one bit, a relay), a bit has only two values.
  "Not asserted" is the NORMAL drive. So a machine that was at REVERSE is driven to
  NORMAL:
  at power-on, because the pin powers up not asserted, before any code runs, and nothing
  set it again. This is the throw under a train. (An earlier draft said the same happened
  at every restart. That was wrong: on `ONLINE` the driver leaves one held output as it
  is.)
- With `feedback_bits` = `0` the turnout reports `UNKNOWN` from start until its first
  command. The engine adopts a position only when one is proven, and sends nothing by
  itself. So such a turnout stays `UNKNOWN`, and its switch is out of correspondence,
  until the dispatcher throws it.

**What the rule asks for.**

1. The appliance stores the last commanded position (NORMAL or REVERSE) so that it
   survives power-off.
2. At restart, a machine with a held output is driven to the stored position, not to
   "not asserted". A machine with pulsed or two-output drive is not driven at all: its
   points did not move while it was off.
3. With `0` bits, the stored position is also what the turnout reports at start. It is
   no better proven than any other faked position, and no worse.
4. A turnout with no stored position (new from the factory, or after a configuration
   reset) drives nothing and reports `UNKNOWN`, as it does today.

**What was built.** `turnout.last_commanded` (NV state); the remembered end decides the
outputs at start and the feedback is only reported (a first version let the feedback win
and correct the memory; that special case was removed); the remembered end stands in for
faked bits; outputs are set again when unreachable hardware returns; the driver port `resume(end)`,
by which a one-output held driver sets its bit and a one-output pulsed driver learns
where the points are. Two-output machines are not driven at start. The field unit needed
no change: `scenarios/engine_review.cpp` shows a train standing on 829 reversed through
a restart, with a coded NORMAL refused by the field unit and never sent to the turnout.

**Open points.** (The first, second and fourth are decided as built; the others remain.)

- Where it is stored. It is state, not configuration: it must not appear in `EXPORT
  CONFIG`, and an imported configuration must not change it. The attribute model has
  `NV config` and volatile attributes today, and nothing between.
- Flash wear. One write per command. A part with 100 000 write cycles lasts a long time
  on a model railroad, but the write should happen only when the position changes.
- The power-on gap. Between power-on and the driver's first write, a one-output pin is
  not asserted. A stall motor takes seconds to travel, so a gap of milliseconds moves the
  points very little, and the stored position then pulls them back. A slow-booting
  processor makes the gap longer. A machine that cannot tolerate this needs two outputs
  or a latching relay. That is a wiring rule for `BuildingAppliances.md`.
- With feedback, the stored position and the contacts can disagree at start (someone
  threw the points by hand while the power was off). The contacts win for the reported
  state. Whether the held output then follows the contacts or the stored command is to
  be decided: following the stored command moves the points, following the contacts
  does not.
- A remote node (C/MRI) holds its own outputs while the host restarts. The host's first
  output frame must carry the stored positions, not zeros.
- The engine side: after a restart the engine re-admits a switch from its `/state` and
  forgets its own demand. With rule 3 a 0-bit turnout is re-admitted where it was left.

**Scenarios wanted.** A one-output held turnout left at REVERSE, power-cycled, is at
REVERSE afterwards and its output was not released for longer than the stated gap. The
same through `OFFLINE` and `ONLINE`. A 0-bit turnout reports its stored position at
start. A factory-new turnout drives nothing.
