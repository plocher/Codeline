[![Codeline](images/codeline-logo.svg)](../README.md)
[Studio](Studio.md) · [Codeline](Codeline.md) · [Smart Appliances](SmartAppliances.md)  
↳ **▸ Data Model (top level)**
---

# The Data Model: Top Level

This page states the top level of Codeline's data model, as the owner and Claude agreed
it in discussion on 2026-12-07. It is one page on purpose. Nothing below this level is
decided, and section 9 lists what has not been discussed.

A line marked *(mine)* is Claude's interpretation and is not yet the owner's word.

The first version of this document (commit `6dafae7`) is replaced. It began from
appliances and from the layout file, and both starting points were wrong.

## 1. What "Data Model" Means

The model is a set of objects, as one would draw them on a whiteboard. It is not a file.
A file representation comes second, when the model is complete.

Each object is described as a Smart Appliance is described, after Matter and ZigBee:

- its **attributes**, which are its state;
- its **commands**, which change its attributes;
- its **events**, which tell others that an attribute changed.

An object supports one or more functional patterns (clusters), as a light bulb is an
on/off device, a level device and a colour device at once.

An object owns its logic. A value that follows from other values is an attribute that
only the object writes. There is no separate "derive" step and no library beside the
objects.

Not every object is a Smart Appliance. The track, an interlocking and an office unit
are objects of the same form.

## 2. The Thin Line Is the Backbone

The thin line is the layout as the control operator sees it: the main lines and branch
lines, with the sidings the dispatcher controls. A layout begins here, and everything
else is added to it or in relation to it.

The thin line has these objects *(mine, the names)*:

- A **line**: a main or a branch.
- A **location**: a place name on a line (San Jose, Gilroy). It is often the name of a
  building or of a railroad presence there.
- A **span**: the part of a line between two locations.

A **regime** is the rulebook authority in force: CTC, DTC, track warrant control,
current of traffic, and others. A regime belongs to a span. Every track in that span,
single or double, takes it.

![Regimes as spans of the thin line](datamodel/regimes.svg)

Therefore a track has a position along its line, and the tracks side by side at one
position are known to be so. This is why the geometry of a track drawing has meaning,
and connectivity alone is not sufficient: a sign at one place along the drawing speaks
for every track at that place. *(mine)* The position along the line belongs to the
model. The sheet, the page and the spacing belong to a view.

A track that is not on the thin line, such as an industry track under rule 6.28, must
be able to carry its own rulebook designation. How it does so is not decided.

In DTC or track warrant territory there can be automatic block signals. They give
safety, not authority. The rulebook's operating limits there do not show directly in
the track diagram.

## 3. Control Points and Interlockings

- A **control point** is one point where absolute signals control traffic.
- An **interlocking** is one or more related control points. One control point alone,
  such as Sargent, is an interlocking.
- Control points and interlockings take names from locations, so that crews and the
  dispatcher can say exactly where an instruction takes force. The place Gilroy gives
  "Gilroy North" and "Gilroy South".

The limits of an interlocking are set by its home signals: the absolute masts that
protect the routes into and through its trackwork. Nobody states the limits. In the
simplest case they are the three signals around one switch in automatic block
territory.

![Interlocking limits set by home signals](datamodel/interlocking.svg)

Any switch on a main line under CTC has signals, even where only a crew works the
switch.

A regime and an interlocking are different kinds of extent. A regime is on the thin
line, between locations, and covers all tracks side by side. An interlocking is on the
full track diagram, between home signals, track by track.

## 4. A Railroad Object: the Switch

A switch answers three questions. A crew can always work it.

| Question | In the model | Behind it on a layout |
| :--- | :--- | :--- |
| Can it be worked from a distance? | It has a motor. | A turnout motor. Without one, the crew moves the points by hand, as on the prototype. |
| Is it safe? | It is locked, and its points are proven. | A fascia switch plays the lock: a request to unlock, or a statement that the crew has unlocked. Point feedback is used where it exists. |
| Is it occupied? | An optional relationship to a track circuit. | A detector. |

On a layout a fascia switch into the field unit lets the local crew use the same motor.

Where the points cannot be fully proven, the layout still operates. The shortfall is a
maintenance matter.

The words `dispatcher`, `locked`, `dual` and `crew` are mapped onto these answers. The
mapping is not yet written.

The Switch is the model's object. The Smart Appliance that implements it must meet that
contract.

## 5. The Contract, and the Wiring Below It

The logical model ends at the Smart Appliance contract. It assumes that every appliance
answers as a Smart Appliance.

Below the contract is the **wiring**: for each appliance, optionally, how the contract
is met in one place (processor pins and I2C devices, a C/MRI node, JMRI, or nothing
where the appliance speaks MQTT itself).

The logical model needs only what is above the contract. A layout made only of Smart
Appliances on MQTT is complete with no wiring. So is the simulated layout, and that is
the proof that the logical model is complete.

KiCad and Studio hold both layers today and mix them. The present layout file has both
in it. They must be separated.

## 6. Views and Controllers

The objects and their relationships are the model. Seen as model, view and controller:

- A **view** reads attributes and listens for events: a track plan, a machine face, a
  model board, a chart, a wiring list.
- A **controller** turns an action into a command: the dispatcher's lever and CODE
  button, a crew's lever, the designer's work in Studio.

A CTC machine is both at once, as the light bulb is several devices at once. It is a
machine with lamps and levers, and it is the office unit where the office logic is.

## 7. Relationships

A relationship is a line between two objects. It has a kind, and it can be followed
from either end where both ends need it. A relationship that has attributes or
behaviour of its own is an object. *(mine)* The joint between two pieces of track is
such an object.

Most of the model's logic comes from relationships, so the blocks that hold that logic
are objects themselves.

## 8. How a Layout Grows

![The model grows from the thin line](datamodel/layers.svg)

- **A.** The thin line alone: the backbone, with switches where the owner wants
  stations, industries and branches, and the first location names.
- **B.** Regimes on the thin line.
- **C.** Detail: signals, switches, passing sidings, industry spurs, animation,
  lighting.
- **D.** All of A to C is above the contract and can be simulated as it stands.
- **E.** Wiring, proxies, field units and firmware follow from the above.

An import of an existing layout (CATS, the SPCoast drawings) runs the other way. Those
sources have no thin line, so the importer had to find one from the connections of a
drawing. That is one reason the present file mixes so much.

- Finding the thin line is the importer's problem. The model is designed for the
  forward direction.
- Where the importer cannot find it, it asks a person.

## 9. Not Yet Discussed

- The KiCad Railroad symbols as evidence for the kinds of object. They are one input,
  not a requirement, and changes to them are pending.
- The signal and its masts, the track circuit, and the other railroad objects.
- The office unit's objects, the code line and the field unit in this form.
- The mapping of the four `Authorization` words onto the switch's three questions.
- How a track off the thin line carries its rulebook designation.
- Whether an object's given values can change during its life, or the object is built
  again. *(mine)* On a field unit it is built once.
- The file representation. A snapshot of state is out of scope.
