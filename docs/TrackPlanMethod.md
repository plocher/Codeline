# The Track Plan Method

How a view lays out a track plan from a design file, in the form of the [Layout File](FileForm.md). The file holds the railroad and no
drawing instruction ([Data Model](DataModel.md) 3.4); a view computes the plan, and two views
that follow this method draw the same plan from the same file.

[Data Model](DataModel.md) 3.4 states what a plan looks like: lanes, units, the 45 degree leg,
the straight main track route, sizes. This document states the order of work that reaches it.
`web/viewer.html` is the method as code, in the function `trackPlan`.

## 1. Terms

| Term | Meaning |
| :--- | :--- |
| thing | A switch, a derail, a joint (an `irj` or a `joint`) or an edge: what stands on the track. |
| end | One of a thing's ends: `common`, `normal` and `reverse` of a switch or a derail; `left` and `right` of a joint; the one end, `track`, of an edge. The first end of a thing is `common`, `left` or `track`. |
| piece | The track between two ends of things: the sections from the one to the other, or none where the two ends name each other. |
| lane | A level of the plan. Lane 0 is the lane of the seed. A lane number rises down the page. |
| column | A position across the plan, in units. One unit is the width of a 45 degree leg from one lane to the next. |
| turning end | The end of a switch that changes lane: `reverse`, or `normal` for a switch on a sloping lead (3.3). Only a switch has one. A derail is level track at all three ends. |
| leg | The part of a piece that changes lane, drawn at 45 degrees: one unit across for each lane that it crosses. Where the columns leave it less room it is steeper, down to one unit across in all. It is never flatter: room beyond its width is level track. |
| end's lane | The lane that an end reaches: the thing's lane, or for a turning end the lane at the far side of its leg. |
| flat | Said of a piece whose two ends reach one lane. |
| crossover | A piece whose two ends are both turning ends, of switches that stand in different lanes. An insulated joint with no mast between the two reverse ends is part of the leg: the plan draws the leg as one line and the joint is not drawn. |
| count | A whole number that each switch has, from 1 to 6. It is 1 until 3.6 raises it. |
| reach | The number of lanes that a switch's turning end crosses: its count times its size (3.2). |
| chain | The switches that the way to a thing left by their turning ends, from the first thing of its group. The last one is the switch that the thing's track left by. A piece has the chain of the thing it is listed from, and that thing too where the piece leaves it by its turning end. |
| line | The first line of the first subdivision, in the file's order. |
| position | Where a place is along the line, counted in stations from left to right (3.1). |
| seed | The thing where the plan starts (3.1). |
| pushed thing | A thing whose lane came over a crossover, or along track that turns nowhere from such a thing (3.4). |
| pushed piece | A cut piece (3.6), or a piece whose two things are both pushed. |
| bumper | An edge whose `leads to` is `null`. |
| label | What an edge says of the track beyond it: "to " and the name of the subdivision that it leads to, or that subdivision's ID where it has no name; the edge's own `name` where it states no `leads to`; nothing at a bumper. |
| the file's order | Places as the file lists them; in a place, switches, derails, insulated joints, other joints, edges; in each, as listed. |

## 2. Order of work

Steps 4 to 7 repeat until a round changes nothing, and for 600 rounds at the most.

| Step | Decides | From |
| :--- | :--- | :--- |
| 1. Sides | Which end of each thing faces left. | The connections, the order of the places on the line. |
| 2. Sizes | Which switches are drawn at half size. | Each switch's authorization and its tags. |
| 3. Leads | Which switches stand on a sloping lead. | The connections and the hands. |
| 4. Lanes | The lane of each thing. | A walk from the seed, least cost first. |
| 5. Columns | The column of each thing. | The lanes, the order of the places, the room that each piece needs. |
| 6. Room | Which switch reaches further, and which main track is pushed. | The first fault found. |
| 7. Return | Where a pushed main track comes back. | The places that have a station's track. |
| 8. Economy | Which reach is taken back. | A trial of each. |
| 9. Legs | Where the leg of a cut piece stands. | The tracks beside it. |

## 3. The steps

### 3.1 Sides

**The pieces.** From an end of a thing the view follows the connections through each section to the next
thing. A connection holds where each of its two ends names the other
([Layout File](FileForm.md#43-records-that-must-agree) 4.3). Where they disagree, both ends are open, and an open end makes no piece.

**Where a place is on the line.** The locations of the line are in their order, from left to right, or from right
to left where the line states `"distances rise to": "left"`. The stations have the positions 0, 1, 2 and so on. Every other
location has a position between those of the stations beside it:

| The location is | Its position |
| :--- | :--- |
| Between two stations, and all three state a distance | By its distance from the two. The distance across an equation is that of the line, without the step in the count. |
| Between two stations otherwise | Evenly with the other locations between the two, in their order. |
| Before the first station | Evenly between -1 and 0, in their order. |
| Past the last station | Evenly between the last station and one more, in their order. |

A place has the position of its `location`, or else of the station that has its ID, where exactly one line has one. A thing is
at the position of its place, also where it refers to a location of its own. A place that has no location on the line has no
position: it gives no vote here and has no turn in 3.5.

**The seed** is the first of these that names a thing:

1. The limits of its `mains` bands that are switches, in the order of their positions: first those of a band that lists one main track, then the others.
2. The limits of its `mains` bands that are edges, in the same order.
3. The first thing, in the file's order, that carries the tag `main track`, and where none does, the first thing.

A limit at a location names no thing. On the Coast the seed is switch 599 at Coyote, where the two main tracks become one.

**Groups.** Start at the seed with its first end on the left. A far end faces the end that
names it, so each thing reached takes its side from the thing before it. The things reached
are one group. Each further group starts at the first thing, in the file's order, that no
group has reached, with its first end on the left.

**Votes.** A group is turned over as a whole where the evidence says so. A piece between two places of different positions
gives two votes: the place later on the line is on the right. A joint gives one vote by its own left and right. A group with more
votes against than for is mirrored.

Track turns around where two joints have one track on the same side of both: the east leg of a wye, which
leaves one joint to the left and reaches the other from the left. The view takes such a piece out of the walk for sides,
lanes and columns, and draws it last as a dogleg: out from each end the way that both face, with a 45 degree corner
at each. Its later end, the one that the lane walk reaches around the turn, stands a lane or more beyond its earlier end;
the switch by which only the later end's track left its track reaches a lane further until it does (3.6).
A thing reached with two different sides in any other way is taken the same, by the piece where the walk meets it.

### 3.2 Sizes

A switch is on main track where it carries the tag `main track`. A switch is half size where it is off main track and its
`switch.authorization` is neither `DISPATCHER` nor `DUAL`. Every other thing is full size.

A half size switch reaches half a lane for each count, and the level track at it is half as
long ([Data Model](DataModel.md) 3.4).

### 3.3 Leads

A lead is track that slopes away from the main track with a switch at each lane it passes,
as a yard ladder does. A switch is on a lead where three things hold:

1. Its `common` end meets a turning end of a switch, with plain track between them or an
   insulated joint, where the signals of the interlocking stand.
2. Its reverse leg goes the opposite way from the leg of that switch.
3. That switch is itself on a lead, or this switch's `reverse` end meets no `reverse` end of a
   switch.

On a lead the `normal` end goes on down the slope and the `reverse` end runs level as a track
of the yard. A track that runs level from a lead to the `reverse` end of a switch on another
track has a lane of its own; "a crossover is short" (3.5) leaves a switch on a lead where it is. The test runs over all switches in the file's order, 8 times at the most, until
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

**Facing ends.** Two edges in one lane face each other where the first has its
track on its left, the second has its track on its right, and the thing at the second's track
lies to the right of the thing at the first's track, along the track. The second stands to the
right of the first by the room of both and 1 unit. An edge's room is its arrow and its label:
34 and 5.5 for each character of the label, over 26. A bumper's room is 6 over 26.

**Joints at one switch.** Where the `normal` end and the `reverse` end of a switch each meet a joint, with no section
between, the two joints stand in one column, the further right of the two. Their masts govern the same points.

**Place by place**, in the order of the line, for each place that has a position and a thing:

1. The floor rises by 2 units for each station whose position lies between those of this place and of the place before it.
2. Each thing of the place stands at least at: the floor; 5 units past the rightmost thing of
   the place before it that is within 1.5 lanes of it; and 2 units short of the rightmost
   thing of every earlier place; and 2 units past the rightmost switch, derail and bumper of
   every earlier place, which its outline reaches around.
3. The along-the-track rules are applied until nothing moves.
4. Each thing with a right-facing end that names an end in another place stands at least as
   far right as every other thing of the place, except a thing that lies, along the track, to
   the left of another such thing, and except the joint that stands in one column with it and
   every thing that lies to the right of that joint.
5. The along-the-track rules are applied again.
6. The floor becomes 5 units past the rightmost thing of the place in lanes -1 to 1, and no
   less than it was.

**Automatic signals stand evenly.** A joint of plain track has a section on each side of it. The joints of plain track
between two other things stand at equal distances between them, in the order of the track, whichever place holds each.
Such a joint does not move the box of its place or the station over it, where the place has another thing.

**A lead is short.** After every place has its columns, a half-size switch whose `common` end is reached from another
place stands by what that end meets, at the along-the-track distance and no further. It is the one rule that moves a
thing to the left. The track beyond its points has the length: a siding between two such switches is drawn long, and
the leads into it short.

**A crossover is short.** Then a switch whose `reverse` end, on its right, meets the `reverse` end of a switch of its
place in another lane stands by that switch: a unit to its left for each lane between them, and no further right
than what its other right-facing ends meet allows.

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
are its tips. A track that ends at an edge has no tip there.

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
of its things pushed and neither of them an edge where the track ends, has in its chain a
switch of the place of either of its things. Both of those places then have a station's
track. A stub that ends at a bumper is no station's track.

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

The end of the leg is a column of the plan. On the machine, where the columns are stretched
to stand each switch over its lever, the end of the leg moves with the things around it.

The name of the track stands over the level part at the inner thing, three tenths of the way
along it from the leg.

### 3.10 Names, edges, platforms and bands

**An edge** is drawn where it stands: a bumper as a post across the track, and any other as an arrow away from the track, with its label.

**The name of a section** stands over the piece that the section is in.

**The name of a main track** of a `mains` band stands on the pieces with a section that carries its ID ([Layout File](FileForm.md#34-a-band) 3.4), once on each run of
them. Two such pieces are of one run where they meet at a switch, a derail or a joint, and where pieces with no section join them. The run is found from the
ID alone: the limits of the band and the positions of the pieces play no part, so a run that reaches past its band has one name like any other. The name is on the
leftmost piece of the run that is level, and where none is, on the leftmost piece with a section that carries the ID. A main track with no name, or whose ID no section
carries, has none on the plan. A main track that two bands list is one, and has one name. Where the two bands give it two, each name holds in the places from the
limits of its band, and a run ends where the name changes. On the Coast the names Main 1 and Main 2 stand at Shark, past Luchessa and past Logan, and Main 3 at Shark.

**A platform** stands under the piece of the section that it serves, and under the upper one of two. A platform of one section that states the side `left`, looking toward rising distance, stands over it. The platforms of one station stand in line:
at the station's place on the axis, or as near to it as the level part of every one of their pieces allows.

**The axis.** A place stands at the middle of its things, and a station at its position between the places beside it: between the last thing of the
one and the first thing of the other. Two stations with no place stand at least 30 apart. Places that share a location have each its name over the middle of its own things. A station with a platform has its name over the platform. A station
before the first place or past the last stands 2 units from the next. A point ([Layout File](FileForm.md#44-locations-and-points) 4.4) that names a thing of
the plan is where that thing is drawn, and any other point is at its position on the axis.

**The bands** lie under the axis, from the leftmost thing of the line's track to the rightmost, and at least from the first station or place to the last: the method of operation, then the speed limit for passenger trains and for freight
trains. A limit of a band of method is at the position of its place or its station. Where no band of method holds, the method is that of the subdivision. A line that
states no speed band for a kind of train has the limit of its track class there.

**The band at a position** is the one that begins there or before and ends past it. So where two bands meet, the one that begins there holds,
whether they meet at a switch, an edge or a location. At the last station or place of the line, where no band goes on, it is the one that
ends there.

**The timetable** has a row for each station and for each place that is at no station, and draws one line down the page for each main track that the band
at the position lists. An empty list gives no line, and where no band states the main tracks there is one. The column of distances is set right, and a distance is printed in tenths or in hundredths, as the file states it, with the points one under the other. The row of a station gives the number of main tracks and the method of operation at its position. In the row of a
place and in the last row both columns are blank. Every row draws the lines of the band at its position, and the lines above it are those of the row before. A slanted
line joins each line that begins or ends to the nearest of those that go on, and the line that begins or ends stops at the slant. The slant meets the line that goes on at the middle of the row, where the dot of the place's switches is. The lines of the first row begin at its middle, or at its top where the row has a crossover. The page reads down the line, so a main track that is lower in the plan stands further left: the lane of a main track is that of the sections that carry its ID. The trunk of a band stands in the first column, and the band's other tracks beside it. The switches define the track. Where two bands meet at a switch and share no ID, one main track goes on through the switch: in each band it is the track on the switch's normal leg, found from the switch past joints and through the normal route of each switch on the way, at the first section that carries the ID of one of the band's tracks; a band of one main track has that one. The main tracks that such switches make one are the trunk of the line, and an ID that two bands list is one track. The trunk of a band is its track on the trunk of the line, so that track is one straight line down the page while its name changes from band to band. A line with no such switch, or a band with no one track on the trunk of the line, has for its trunk a track that the band shares with another band, or else the track that lies nearest in the plan to a track of the band that begins where this one ends or ends where it begins. A band with a track that no section carries has its tracks in the order of its list, to the right. In the first row, a band of more than one main track that begins at a switch has the slanted line, and one that begins
at an edge or a location starts with all its lines. A band that ends at the position of the first row, and begins there or before it at an edge, has a row of its own above the first: the row has the name of the edge, the band's lines side by side and the band's count of main tracks. The lines join at the first row. A band that ends at an edge at the position of the last row has such a row below the last, with the name of the edge and its lines. A main track with a current of traffic has an arrowhead on its line where its band begins and where it ends, at the foot of the first row of the band and of the row before its last: it points down the page for trains that run to the right, and up for trains that run to the left. A crossover between two main tracks is a slant from one line to the other in the row of its place, and two crossovers of one place are one below the other in the order of the line. The column of tracks has the names of the main tracks of each band in
the row where the band begins, as the band lists them, whether or not a section carries their IDs. That order is the list's, and says nothing of which track is upper.

## 4. What the view reports

| Report | When |
| :--- | :--- |
| No room for the track that turns around. | A count has come to 6 and the two ends of a dogleg are still in one lane (3.1). |
| A place is crowded. | A count has come to 6 and two tracks are still in one lane (3.6). |
| A section is not drawn. | It is in no piece: an end of it meets a crossing, or names a thing that does not name it back. |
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
- The lanes follow the order in which a place lists its switches. At Alameda the same switches in another order put
  Track 1 across Track 3.

## 6. Not built

- A main track that has no switch inside the station has no crossover to take a pushed lane
  from, and keeps its lane through the station's tracks.
- A reversing loop: track that turns around and comes back to the switch that it left.
- Track that is not finished, beyond this: the open end of a section is drawn as a small dashed circle where the section stops, and the section is drawn up to it. The open end of a switch, a derail or a joint has no mark.
- Aspects and crossings. Detection is a style of the line: in a design that states a track circuit on a section, a piece that a current-sensing track circuit covers is a solid line and any other a hollow one. A current-sensing track circuit has its ID under the level part of the first piece that it covers, seven tenths of the way along it, or beside the name of its switch where it covers no section. An optical one is a small diamond on its joint, with its ID above the joint to the right. The default OS section of a switch that states none has no mark. On the board of the machine these marks are left out, and each block has a lamp in its track, as the dispatcher sees it: a red one on the points for a block that covers a switch, an OS section, and a yellow one in the middle of the level part of the first piece that any other block covers. The blocks of the plain track between two things share one lamp, at the middle of theirs.
- The current of traffic, built on the track plan: a main track with one has an arrowhead on the level part of each of its pieces, pointing the way that trains run. The board has none.
- The board of the machine, beyond this: the page draws it at 64 to the inch. The things between two levers stand evenly between their columns, in their order. Two edges of one place that face each other in one lane and lead to the same thing have one dotted line between them, with the name once under its middle, on the plan and on the board. A crossover leg is a 45 degree leg here too: the end that has no lever stands one lane's width from the end that has the lever, and between two ends that each have a lever the leg stands midway, with level track to each. Where a thing stands between those two ends in the lane of either, the leg stands midway in the room that such things leave: the level track of a lane passes nothing of that lane. A joint of plain track with no mast but a permissive one, and a permissive mast, are not drawn. In a design that states a track circuit on a section, a place with no lever, signal or track circuit is one dotted line between the things that its track meets, with its name over it; where a joint that is not drawn stands at each end of the line, the line and the track on each side of it have equal lengths between the two things drawn beyond them. Over plain track that runs from one place to another, the traffic indication stands in the row of the mileposts: two lamps between arrows. The lamps and the traffic indication show no state; an office that serves no lamp for a block still has one drawn. A mast is drawn at its joint, on the right of the engineer that it faces: above the track where it faces left and below where it faces right. It lies along the track with its foot at the joint and a circle for each head toward where the train goes, hollow for a `PERMISSIVE` mast and filled for any other, with its ID beside it. The masts of one joint on one side stand in rows, in the order of the joint's list.
- The columns of the machine follow the pattern of a US&S machine. From the top of a column: the toggle of a maintainer call; the two lamps of the switch and its lever on a plate with the number, the word `SWITCH` or `LOCK` and a letter at each side; the three lamps of the signal and its lever on a plate with the word `SIGNAL`; the CODE button of the station; and the lamp of the maintainer call. A column is one control point of the machine: at most one switch, one signal and one maintainer call. The columns of one interlocking stand side by side, in the order of the plan: a place is one interlocking, and the plan draws place after place. A station with several columns has one CODE button, in the column of its last switch lever, or of its last lever where it has none but lock levers. A signal lever stands in the column of the switch whose name is one less than its own ([File Form](FileForm.md) 3.14), and one with no such column takes the first column of its place that has no signal lever. A maintainer call takes the first column of its place that has none. The levers and lamps show no state.
- A place has a dotted outline around its track. The outline of an interlocking reaches to the joints where its controlled masts stand; that of any other place reaches a little past its own things. The board of a machine has no outlines. An outline holds the lanes of its place's own things, and of no other track. Where the place has a switch, a derail or a bumper beyond those joints, the outline steps out around them, in their lanes. The name and the distance of every place stand over the track, those of a place at no station beside those of the stations. What a place holds is in the panel of the place when it is selected.
- A house stands beside the milepost of its place, under the station's name, with the lamp of each maintainer call that stands at it inside.
- Lines other than the first. Their track is drawn, in the order of the connections, and their stations and bands are not.
- The timetable's plan at half size.
