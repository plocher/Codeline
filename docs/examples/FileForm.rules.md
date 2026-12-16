# The file form: the rules as of 2026-12-15

A draft for the owner to correct. It states what the design session settled, in order.
Each rule is provisional: at this point it seems correct. The worked example is
[`corporal.design.json`](corporal.design.json). Nothing here is in the overview or the
catalog yet.

A rule marked *(mine)* is a choice the session's assistant made and the owner has not
confirmed. This is the second draft, with the owner's corrections of the first.

## 1. The file

1. One JSON file records a design. It is written in a defined order, each object on its
   own line, so that a diff shows only what changed. Each list is declared ordered or
   not: `heads` (top to bottom) and `sections` are ordered, `masts` on an IRJ is not, and
   the writer sorts a list that is not. *(mine)*
2. The file has a version, a `layout` part, a `places` part and a `derived` part.
3. A file is valid when it has no errors of form. A missing piece or a mistake of logic
   is a finding. A timetable alone is a valid file, and so is one appliance alone.
4. Only what the designer stated is written. What is absent is the default, and the
   catalog states each default once. A place gives no defaults to what is nested in it.
   Operating state is never written. *(the second and third sentences are mine)*
5. `save()` derives, and writes the derived part: routes, packets and findings. No
   loader reads it. It carries a fingerprint of the stated part, and a mismatch means
   "save again". "Derived" is the word for anything worked out at design time.
6. The loader works as a compiler's front end does. It reads the file into the model in
   memory, and it reports every error of form and every warning that it meets, each
   with its place in the file. A key written twice is one of these.

## 2. Names and nesting

7. `places` nests by place, then kind, then name. The names are the keys. The path is
   the qualified name, so it is stated once.
8. A place takes the role that `CP Name` had on the KiCad symbols. Everything at a place
   belongs to it. An interlocking lists nothing, and its limits are derived from the
   masts of its absolute signals.
9. A reference is never parsed. A plain name refers to a thing of the declared kind at
   the same place. A reference that needs a kind, an end or another place is written as
   structure: `{"switch": "829", "end": "common"}`, `{"irj": "J3"}`,
   `{"at": "Christopher", "track": "MT1"}`. *(the object shape is mine; a list was
   ambiguous between an end and a place)*
9a. A reference to a thing that does not exist is a finding, of any kind of thing.
10. Things that belong to no place are under `layout`.
11. No tool parses a name. An object states its facts. The file holds each name as
    written text, never as a pattern to be evaluated. A rename is one operation of the
    model. What a rename means for systems already installed is a known matter of their
    lifecycle, and it is not part of the data model.
12. The naming scheme is a preference of the layout. On SPCoast a mast is
    `${signal}${direction}${heads}`. On Seth's CATS layout it is
    `${subdivision}.${signal}${direction}${heads}`. A design tool uses the pattern to
    suggest a name. It never puts a derived name over a name that the designer gave.

## 3. Track

13. The kinds of track object are a track, a switch, a derail, an IRJ and a bumper.
    Others are named in section 9.
14. **Connectivity.** The thing at the end of a track names the track. A track states no
    connections.
    - A switch end connects to a track, an IRJ, or an end of another switch.
    - A side of an IRJ connects to a track or an end of a switch.
    - Two IRJs always have a track between them.
15. Where a switch meets an IRJ or another switch, both records state the connection, and
    they must agree.
16. **Installation.** The thing that does not move states what is installed on it. An
    IRJ states its masts, its track circuit and its milepost. A switch and a track state
    theirs in the same way. The installed thing does not say where it is.
17. The two directions along a line are `left` and `right`: toward decreasing and toward
    increasing mileposts. These are the catalog's words. Every name and every displayed
    word stays the railroad's (`830WAB`, "westward").
18. A thing may state a milepost. Two things may state the same one. A view places things
    by milepost and orders equal ones by name, so a drawing is the same every time.
19. A derail is a switch to the railroad. Its reverse path runs through it, and its
    normal path connects to nothing. It is independent, or it `follows` a switch.
    *(a kind of its own, and the word `follows`, are mine)*
20. A switch may state its frog number and the speed of its diverging path. Both are
    optional, and where one is absent it is none: nothing is derived from the other. The
    two are related facts: a high-speed switch is long, and a sharp slow one fits in an
    alley.

## 4. Detection

21. A track circuit is a detector. A section is the track between insulated joints. A
    block is what the dispatcher sees: its sections' track circuits ORed together,
    reported as `XXXT`. There is no subsection.
22. The designer places blocks of track. A block has one section (the default) or more,
    named after the block.
23. Each section has one track circuit by default, named from its block: the block's
    name (`XXXT`), or with locally scoped names `01XXXT`, `02XXXT` where the block is cut.
24. A block that is cut, or whose section holds a switch, names one track object in each
    section: `"sections": [{"switch": "829"}]`. The extent runs out to the insulated joints.
25. Whether an IRJ cuts a block or ends one is derived from the block records. Dropping
    an IRJ onto a block is one operation of the model, and removing it is the inverse.
26. Dark track is written `"track circuits": []`. A design tool draws it differently. A
    track with a track circuit that no block claims is a finding.
27. A written list of track circuits is the whole set. *(mine)*
28. An optical detector at an IRJ is ORed into the block on each side. It holds the block
    behind a train occupied until the last car has passed, for cars that a current
    detector does not see.

## 5. Signals

29. A signal lever controls its masts. The number of masts is not limited.
30. A mast states its `direction` and its `heads`. An absolute mast states its `signal`.
    A signal that is named and does not exist is a finding. A design tool prevents it:
    placing an absolute mast places its signal, with the correct name.
30a. A permissive mast stands only in automatic block signal track, never in an
    interlocking. A mast is read by where it stands: one that states no signal and stands
    in an automatic block is permissive; one that states no signal and stands anywhere
    else is a finding, an absolute mast without its signal or a mast where none belongs.
31. The IRJ where a mast stands lists it. The signal lists nothing.

## 6. The line

32. A line holds its stations, each with its milepost on that line. That list is the
    bare timetable, and it is the simplest view of a layout. A station on two lines is
    listed under each.
33. A method of operation and a speed limit are bands on a line: a value from one point
    to another, for one track where the tracks differ.
34. A band states both of its limits; a limit that is left out is an error of form. A
    limit is one of three things:
    - a station (`{"station": "Corporal"}`). The number is written once, on the station,
      so correcting it disturbs no reference;
    - a milepost (`{"milepost": 78.3}`), where nothing marks the spot;
    - an end of the line's track (`{"end": "left"}`, `{"end": "right"}`), where the track
      stops and no station stands, as at the edge of the benchwork.

    Where the number of main tracks changes, the bands meet at a station: an
    interlocking of some sort, whose switches make the change. A band says nothing about
    the track inside the station at its limit. "Lick to Luchessa is `MT`, Luchessa to
    Corporal is `Double`" is complete, and what is inside Luchessa is neither. The
    level 1 view draws, inside that station, the routes that run from the main tracks on
    one side to the main tracks on the other, and no others. They are derived from the
    connections.

    On a line that runs in a loop, a band may name the same station at both limits, and
    it then covers the whole loop.
35. The main tracks of a line are stated as an overlay on it: bands, as a track chart
    states them. A band has its limits, its kind, and the lanes that are main track
    there, each with its name:

    ```json
    "mains": [
      {"from": {"station": "A"}, "to": {"station": "B"}, "is": "MT",
       "lanes": [{"lane": 0, "name": "MT"}]},
      {"from": {"station": "B"}, "to": {"station": "C"}, "is": "Double",
       "lanes": [{"lane": 0, "name": "Westbound Main"}, {"lane": 1, "name": "Eastbound Main"}]}
    ]
    ```

    The kinds: `MT`, a single main track used in both directions; `2MT`, two main tracks
    each signaled in both directions; `Double`, each track dedicated to one direction, so
    the signals against it can be left out and a move against it needs the dispatcher's
    special permission; `Staging`, no main track.
35a. A piece of track states no main track. A piece is main track where a band names
    its lane, and it takes the name from the band. The same lane number elsewhere on the
    line, outside the band, means nothing: a yard track may be in lane 1.
35c. A piece shows at level 1 where it is main track. Every piece shows at level 2.
35d. The names in a band are written text. How a railroad names its main tracks is its
    own scheme; the layout's properties state it, and only a design tool reads it, to
    suggest names when the level 1 track plan is drawn. A band lane with no name is a
    finding.
35b. Under CTC, main track outside an interlocking is usually ABS or APB.

## 7. Versions

36. When a tool meets a file of a newer version than it knows, it loads it, with the
    attributes and kinds that it does not know. It can read, simulate and work. It cannot
    save over that file, and it says only "I know about version X, this file is newer".
37. A tool reads every older version, and what it reads behaves as it did. *(mine; it
    follows from rule 38)*
38. From the first file outside this repository: an attribute is only added, with a
    default that reproduces the old behaviour; a meaning never changes; a rename keeps
    the old name as an alias. Until then a change is made in place, with every file.

## 8. Views and levels

39. A view is a rule over the file and saves nothing. A track's lane is the one fact
    stated for views: a signed number, negative above lane 0 and positive below it. The
    numbers are arbitrary. No lane has a meaning of its own, and a line may have many
    lanes on one side and none on the other; which lanes are main track is stated by the
    bands of rule 35.
40. The appliance is the seam between levels 1 and 2 (the railroad) and levels 3 and 4
    (the office, the field unit, the wiring). A design tool handles levels 3 and 4, and
    probably not on the pages that draw the track plan.

## 9. Not settled

- **A crossing** is settled: an object of its own, drawn as a diamond, in an
  interlocking or part of one. It has two independent tracks that conflict, each with
  two ends, and no position and no lever. *(mine: the kind is `crossing`, and it is
  written as an ordered list of its two tracks, each with a `left` and a `right` end by its own line's mileposts. A reference to an end
  states the track, 1 or 2, and the end.)*
- **Annotations** are settled as a starting point: a line holds annotations, each with
  a kind, a name and a position, which is one point (`at`) or an extent (`from`, `to`),
  written as a band's limits are. The kind is an open word and the form builds none in;
  a view draws the kinds it knows and a plain label for the rest. Anything more (the way
  a highway or a river crosses) belongs to the kind. An annotation connects to nothing
  and no logic reads it. A tunnel, a fixed bridge, an overpass, a river and a highway
  crossing are annotations. A grade crossing with flashers and gates that a field unit
  drives is an object with appliances; not built until a layout has one. So is a movable
  bridge. *(the last two sentences are mine)*
- **Luchessa: one place, two interlockings** is settled: no rule is needed. A
  place is not an interlocking. The limits are derived from the masts of the absolute
  signals, and the derivation may find more than one set of limits in one place. Today's
  layout file states Luchessa once, with one `CP Name` and three columns on the office.
- **Levels 3 and 4** are not in this form. It stops at the seam of rule 40 (owner,
  2026-12-15). The office, the code line, the field unit and the wiring get a pass of
  their own if they need one: a page for Corporal's field unit and office first, then
  the rules. Open there: an end that can take any kind of appliance, and whether the
  relationship record survives.
- **Changes to the documents that follow from these rules:** the catalog's
  `TRACK_CIRCUIT` is the block; the track relay reads every detector of its block; the
  overview's "place" and its passage on what a method of operation covers; AGENTS.md on
  reading a gang from names.
- **The build's bounds** (four masts to a signal) are capacities, not rules.
- **Eleven questions from the build's findings,** held since before this session.
