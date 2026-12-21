# The Track Plan Method

How a view lays out a track plan from a design file. The file holds the railroad and no
drawing instruction ([Data Model](DataModel.md) 3.4); a view computes the plan, and two views
that follow this method draw the same plan from the same file.

[Data Model](DataModel.md) 3.4 states what a plan looks like: lanes, units, the 45 degree leg,
the straight main track route, sizes. This document states the order of work that reaches it.
`web/viewer.html` is the method as code, in the function `trackPlan`.

## 1. Terms

| Term | Meaning |
| :--- | :--- |
| thing | A switch, a derail, a joint (the `irj` record), a bumper or an edge: what the file states along the track. |
| end | One of a thing's ends: `common`, `normal` and `reverse` of a switch or a derail; `left` and `right` of a joint; the one end, `track`, of a bumper or an edge. The first end of a thing is `common`, `left` or `track`. |
| piece | The track between two ends, where one names the other. |
| lane | A level of the plan. Lane 0 is the lane of the seed. A lane number rises down the page. |
| column | A position across the plan, in units. One unit is the width of a 45 degree leg from one lane to the next. |
| turning end | The end of a switch that changes lane: `reverse`, or `normal` for a switch on a sloping lead (3.3). Only a switch has one. A derail is level track at all three ends. |
| leg | The part of a piece that changes lane, drawn at 45 degrees. |
| end's lane | The lane that an end reaches: the thing's lane, or for a turning end the lane at the far side of its leg. |
| flat | Said of a piece whose two ends reach one lane. |
| crossover | A piece whose two ends are both turning ends, of switches that stand in different lanes. |
| count | A whole number that each switch has, from 1 to 6. It is 1 until 3.6 raises it. |
| reach | The number of lanes that a switch's turning end crosses: its count times its size (3.2). |
| chain | The switches that the way to a thing left by their turning ends, from the first thing of its group. The last one is the switch that the thing's track left by. A piece has the chain of the thing it is listed from, and that thing too where the piece leaves it by its turning end. |
| seed | The thing that a line states as its `main track` ([File Form](FileForm.md) 3.2): the first line that states one, in the file's order. |
| pushed thing | A thing whose lane came over a crossover, or along track that turns nowhere from such a thing (3.4). |
| pushed piece | A cut piece (3.6), or a piece whose two things are both pushed. |
| the file's order | Places as the file lists them; in a place, switches, derails, joints, bumpers, edges; in each, as listed. |

## 2. Order of work

Steps 4 to 7 repeat until a round changes nothing, and for 600 rounds at the most.

| Step | Decides | From |
| :--- | :--- | :--- |
| 1. Sides | Which end of each thing faces left. | The connections, the order of the places on the line. |
| 2. Sizes | Which switches are drawn at half size. | The seed, each switch's authorization. |
| 3. Leads | Which switches stand on a sloping lead. | The connections and the hands. |
| 4. Lanes | The lane of each thing. | A walk from the seed, least cost first. |
| 5. Columns | The column of each thing. | The lanes, the order of the places, the room that each piece needs. |
| 6. Room | Which switch reaches further, and which main track is pushed. | The first fault found. |
| 7. Return | Where a pushed main track comes back. | The places that have a station's track. |
| 8. Economy | Which reach is taken back. | A trial of each. |
| 9. Legs | Where the leg of a cut piece stands. | The tracks beside it. |

## 3. The steps

### 3.1 Sides

**Where a place is on the line.** The first line of the first subdivision gives the order. A
place stands at the station of its `location`, or at the station of its own name, or between
two stations by its milepost. A place that has none of these has no position: it gives no
vote here and has no turn in 3.5.

**Groups.** Start at the seed with its first end on the left. A far end faces the end that
names it, so each thing reached takes its side from the thing before it. The things reached
are one group. Each further group starts at the first thing, in the file's order, that no
group has reached, with its first end on the left.

**Votes.** A group is turned over as a whole where the evidence says so. Each end that names
an end in another place votes: the place later on the line is on the right. A piece that both
ends name gives two votes. A joint gives one vote by its own left and right. A group with more
votes against than for is mirrored.

A thing reached with two different sides is track that turns around. The view reports it and
keeps the side first given.

### 3.2 Sizes

The seed is on main track, and so is every thing reached from it without passing the `reverse`
end of a switch. A switch is half size where it is off main track and its
`switch.authorization` is neither `DISPATCHER` nor `DUAL`. Every other thing is full size.

A half size switch reaches half a lane for each count, and the level track at it is half as
long ([Data Model](DataModel.md) 3.4).

### 3.3 Leads

A lead is track that slopes away from the main track with a switch at each lane it passes,
as a yard ladder does. A switch is on a lead where three things hold:

1. Its `common` end meets a turning end of a switch.
2. Its reverse leg goes the opposite way from the leg of that switch.
3. That switch is itself on a lead, or this switch's `reverse` end meets no `reverse` end of a
   switch.

On a lead the `normal` end goes on down the slope and the `reverse` end runs level as a track
of the yard. The test runs over all switches in the file's order, 8 times at the most, until
nothing changes.

### 3.4 Lanes

The walk of a group starts at its first thing and takes, each time, the waiting way of least
cost. The cost of a way is the sum of its steps. Ways of equal cost keep the order in which
they were found. A thing takes the lane of the first way taken to it.

| Step to the next thing | Cost | Lane of the next thing |
| :--- | :--- | :--- |
| Along track that turns at neither end | 0 | The same lane. |
| Out of a turning end | 1 | The lane that the leg reaches. |
| Into a turning end | 1 | The lane from which that leg reaches this one. |
| Out of a turning end and into a turning end | 100 | The lane that the first leg reaches. The thing is pushed. |

The costs make a track take its lane from its own switch before a crossover offers one, so a
crossover gives a lane only to track that has no other source. A thing reached at cost 0 from
a pushed thing is pushed too.

The seed's group starts in lane 0. Each further group starts 3 lanes below the lowest lane
that the groups before it use.

An end of a cut piece (3.6, 3.7) gives no step.

### 3.5 Columns

Order comes first, then room ([Data Model](DataModel.md) 3.4). Every column starts at 0 and
moves only to the right: a thing stands at the least column that every rule below allows.

**Along the track.** Where a right-facing end names a left-facing end, the second thing stands
to the right of the first by at least:

| Piece | Units |
| :--- | :--- |
| A cut piece | The difference of the two things' lanes, and level track. |
| Both ends turning, the legs meeting in one lane | The two reaches, and level track. |
| Both ends turning, otherwise | The difference of the two things' lanes, and 0.5 at the least. |
| A turning end and the `common` end of a switch on a lead | The reach. |
| Any other | The reaches of its turning ends, and level track. |

Level track is 2 units, or 1 where either thing is half size.

**Facing ends.** Two bumpers or edges in one lane face each other where the first has its
track on its left, the second has its track on its right, and the thing at the second's track
lies to the right of the thing at the first's track, along the track. The second stands to the
right of the first by the room of both and 1 unit. An edge's room is its stub and its name:
34 and 5.5 for each character of "to " and the name, over 26. A bumper's room is 6 over 26.

**Place by place**, in the order of the line, for each place that has a position and a thing:

1. The floor rises by 2 units for each station between this place and the place before it.
2. Each thing of the place stands at least at: the floor; 5 units past the rightmost thing of
   the place before it that is within 1.5 lanes of it; and 2 units short of the rightmost
   thing of every earlier place.
3. The along-the-track rules are applied until nothing moves.
4. Each thing with a right-facing end that names an end in another place stands at least as
   far right as every other thing of the place, except a thing that lies, along the track, to
   the left of another such thing.
5. The along-the-track rules are applied again.
6. The floor becomes 5 units past the rightmost thing of the place in lanes -1 to 1, and no
   less than it was.

### 3.6 Room

Each round lays the lanes and the columns, lists the pieces, then finds one fault, mends it,
and starts the next round.

**The pieces** are listed each from the thing that the walk reached first, and are ordered by
the later of their two things in the walk.

**Fit.** The misfit of a piece is the difference of its two ends' lanes; crossovers and cut
pieces have none. Where the sum of the misfits is above 0, each misfit piece in order, and
each switch of its two places in the file's order, is tried once: its count is raised by 1,
and the raise is kept if the sum is then less. The first raise kept ends the round. A count at
6 is not tried.

**Collision.** Two flat pieces collide where their columns overlap and either they are in one
lane, or a leg of one passes through the lane of the other. A thing whose lane differs from
its piece's lane has a leg as wide, on each side of it, as the difference; the leg passes
through a lane strictly between the two. The pairs are searched in the order of the pieces:
the later piece first, then the earlier one, and the first pair found is the fault.

**A track**, for what follows, is a piece with the track that runs on from each of its ends
through ends that do not turn, until it enters a switch by a turning end. Those two switches
are its tips. A track that ends at a bumper or an edge has no tip there.

Which of the two makes room:

1. The pushed piece, where one of the two is pushed.
2. The child, where a tip of one track is a thing of the other: the parent stays.
3. The track that goes around: the columns of its two tips hold those of the other's, with one
   at least outside.
4. Where none of these picks one, or the one picked has no chain: the later piece if it has a
   chain, or else the earlier.

Two sets of places are used: **local**, the places of the four things of the two pieces, and
**near**, those and every place that has track to one of them. The mover's **counter** is the
nearest switch of its chain, counting back from its last, that is in a near place and turns
the other way from the last.

**Push.** A through piece is one that is not cut and no crossover, turns at neither end, has
both things in one lane, has a thing in a local place, and has no switch of a near place in
its chain. A branch is a piece that is no crossover and has a switch of a local place in its
chain. Where one of the two is a through piece and the other a branch, the mover has no
counter, and both things of the through piece are in places that have a station's track
(3.7), the through piece is cut. The lanes are then laid again, so the switches on the cut
track take their lanes over their crossovers, beyond the station's tracks. If a thing is left
with no lane, the cut is undone and that piece is not tried again.

A cut piece is flat. Its lane is the lane of its pushed thing; where both things are pushed,
of the one in a place that has a station's track; and otherwise of the thing it is listed
from. Its leg (3.9) joins that lane to the lane of its other thing.

**Reach.** Otherwise, where the two are in one lane and the mover has a chain, the count of
the mover's counter, or of its chain's last switch where it has no counter, is raised by 1.
Where that count is at 6, the pair is left as it is, the place is reported as crowded, and the
search goes on.

### 3.7 Return

**A place has a station's track** where a piece that is not cut and no crossover, with neither
of its things pushed, has in its chain a switch of the place of either of its things. Both of
those places then have a station's track.

When a round finds no fault, the pushed main track is brought back. The first piece, in the
order of the pieces, that is not cut, turns at neither end, has both things pushed, and has
one thing in a place with a station's track and the other in a place without, is cut. Its
thing outside the station then takes a lane beside the other main track, and the piece is
drawn there with a leg to the station's lane (3.9). The rounds go on. If the cut leaves a
thing with no lane, it is undone. A piece is tried once.

### 3.8 Economy

A count that was raised early may no longer be needed once a main track is pushed. The
trouble of a plan is 100 times the sum of the misfits, and 1 for each pair that collides.
Each raised count is lowered by 1 on trial: each alone, in the order in which they were first
raised, and then each pair. The first trial whose trouble is no greater is kept, and the
trials start again; this repeats 20 times at the most. The cuts stay as they are.

### 3.9 Legs

A cut piece whose two things stand in different lanes has an inner thing, in the piece's lane,
and an outer thing. From the outer thing the piece runs level in the outer thing's lane, then
its leg, then level in its own lane to the inner thing.

The leg ends 1 unit before the first flat piece in its way, or 1 unit before the inner thing
where none is. In its way are the flat pieces that are not cut, overlap its columns, lie in a
lane from the outer thing's to the inner thing's but not the inner thing's own, and do not end
at the outer thing. The leg ends at least its own width and 1 unit past the outer thing, and
this comes first where the two differ.

The name of the track stands over the level part at the inner thing, three tenths of the way
along it from the leg.

## 4. What the view reports

| Report | When |
| :--- | :--- |
| The track turns around. | A thing is reached with two different sides (3.1). |
| A place is crowded. | A count has come to 6 and two tracks are still in one lane (3.6). |
| A switch states no hand. | Its `switch.hand` begins with neither `LH` nor `RH`. Its reverse leg is drawn below. |

## 5. Gaps

The method as it stands leaves these. [Issue 72](https://github.com/plocher/Codeline/issues/72)
holds the work.

- A collision where a leg passes through another track's lane is mended by a push only. Where
  no push applies, the two stay and the view reports nothing. The same holds where the mover
  has no chain.
- A further group counts only the lanes below its start, so it can lie over the group above.
- A switch off main track that states `LOCKED`, or no authorization, is half size.
- A cut that economy has made needless stays.
- The mover's counter is read from the mover's chain, which may be the through piece's own.
- A switch with hand `EQ` is reported as stating no hand.
- A step that reaches its limit of rounds or passes ends with no report.

## 6. Not built

- A main track that has no switch inside the station has no crossover to take a pushed lane
  from, and keeps its lane through the station's tracks.
- Track that turns around.
- Detection, signals and crossings.
- The timetable's plan at half size.
