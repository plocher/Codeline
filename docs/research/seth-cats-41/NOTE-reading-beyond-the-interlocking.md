# Note: a field unit should read what lies beyond its own interlocking

For the project implementation and planning session. Written 2026-12-04 by the CATS
research session, at the owner's request. This session changed nothing outside
`docs/research/seth-cats-41/`.

## The blind spot

Codeline still assumes that a field unit knows only its own interlocking's appliances.
That assumption comes from before Smart Appliances, and Smart Appliances remove the
reason for it.

## Where it came from (owner's account)

Between Corporal and Sargent the ABS blocks are wired two to Corporal and one to Sargent.
For ABS or APB to work, the two field processors had to talk to each other: Sargent needs
Corporal's H/D for eastward trains, and Corporal needs Sargent's for westward ones. Which
processor a track circuit was wired to therefore decided who knew about it, and anything
across the boundary needed a special arrangement.

## What changed

A smart track circuit, or one proxied on a C/MRI host, publishes its state as a topic on
the broker. Any field unit that needs that state can read it, with no special knowledge of
the other field unit. The same holds for a neighbour's signal mast.

The owner's words: "I don't know how far this rethink of old assumptions has sunk in."

## Where the old assumption still shows

Found by reading; not exhaustive.

- `tools/station_file.py`, route records: the approach circuit is stated only "when this
  interlocking has it" (header, and the code near line 613 that keeps an approach circuit
  only if it is among the interlocking's own circuits).
- `tools/station_file.py`, stopgap `next`: "No route says which signal is next beyond its
  exit, nor gives a way to read it (the next westward signal is at Christopher, outside
  this file). Every route reads its next signal as not proven proceed (the DR term), so it
  shows no better than APPROACH."
- `docs/Codeline.md` (approach and time locking) mentions an "inter-plant approach fact"
  in passing. I found no place that says how such a fact is obtained.
- `AGENTS.md` §5, "Plant": "everything associated with its processor". The owner
  clarified this on 2026-12-04; see below.

The stopgap is honest about the limit. What is missing is the statement that reading the
neighbour's appliances from the broker is the way to remove it.

## The rule agreed with the owner, 2026-12-04

- **Ownership is logical, not electrical.** Each appliance is associated with the control
  point that owns it. The control point maps to a field unit, which says only where the
  logic runs (the code line side and the local fascia). Where a proxy fronts an appliance,
  the tie is to the field unit logic that uses its data, not to where the remote device
  handles the electrons.
- **A sensor may have many readers.** A track circuit between two control points needs no
  single owner in order to be read.
- **A commanded appliance has exactly one commander.** That covers switch motors and
  signal masts.

## What it would change (my reading, for the planning session to judge)

- A station file could name appliances outside its interlocking that its logic reads: the
  approach circuit beyond a signal joint, and the next signal beyond a route's exit. The
  stopgap `next` then has a way to go away, and routes can show better than Approach.
- ABS and APB between control points need no field-unit-to-field-unit protocol. Each mast's
  logic reads the track circuits and the next mast it depends on.
- The vital rule still applies to what is read from a neighbour: trust `/state`, and treat
  an unhealthy or silent appliance as its restrictive state. A broker outage must stay
  benign (plocher/Codeline issue 1).
- The wording of "Plant" in `AGENTS.md` and `docs/Codeline.md` may need the owner's
  clarification above, so that "associated with its processor" is not read as wiring.

## Why it came up here

Seth's CATS/JMRI layout groups its C/MRI nodes by where the wiring was convenient, not by
control point, and its track circuits between control points carry no control point in
their names. An importer cannot say which field unit "owns" them. Under the rule above it
does not have to. Details: `D3-cats-in-a-codeline-world.md` §5.3.

## Not done

No issue was filed and no file outside this folder was touched. Whether this becomes an
issue, a Roadmap §6 item or a doc change is for the planning session and the owner.
