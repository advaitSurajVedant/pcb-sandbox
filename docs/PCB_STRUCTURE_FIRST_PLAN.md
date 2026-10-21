# Structure first (approved 2026-10-21)

## Why
Scoring how hard a half-finished board is to finish (which missing wires still have a path, how many wires would have to
move) is slow and fiddly. Designers avoid the problem instead of measuring it: they route wires that travel together as
one bundle, side by side at the minimum gap, with their vias in one block. That leaves few, large open spaces, and when
something has to make room, the whole bundle moves as one piece; one adjustment instead of five. So we score the layout
the way a designer would look at it, and we make the router, its repairs and the grouping model aim for that layout.

## The structure score
Per board, each number as a ratio to the designer's own board:
- Open spaces: separate usable regions left per copper layer (fewer is better). Two wires side by side leave 2 spaces
  (one on each side); the same two wires with a gap between them leave 3. It is the number of regions, not their area.
- Wires side by side: share of wire length next to another net's wire at up to 1.25 times the minimum gap.
- Wasted gaps: slivers wider than the minimum gap but too narrow for another wire.
- Via spots: vias within 1.5 mm of each other count as one spot.
- Bundle breaks: wires of one group that split, cross or swap lanes before their far end.
All five are plain geometry, a few seconds a board, and they work on unfinished boards too.

## Where it is used
- Ranking: clean boards first; then the structure score, for finished and unfinished boards.
- The router: groups first, as bundles; when making room (rip-up, push, repair), move a whole bundle before single wires.
- The grouping model: its groups are judged by the structure score of the boards they produce, so it gets feedback on
  every board without finishing it.

## The check
On runs already stored: do boards with better structure scores end up clean more often after the finishing pass? If
yes, the score is confirmed; if no, the weights change, not the idea.
