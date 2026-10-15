# The group-routing plan (approved by the owner on 2026-10-15)

What the owner saw on the Boards page, why it happens, and how the router line should plan its routing. program.md
holds the rules; this is the method.

## What the owner saw

- Where wires run in parallel, change direction and run in parallel again, ours leave gaps between them; over a board
  the gaps add up to wasted space and boards that are harder to finish clean.
- Our vias sit all over the board. A designer changes layer for a whole group at once, in one block of vias.
- A designer bundles wires: a group that has to cross a section of the board crosses it together, in parallel, at the
  minimum spacing, then splits up and goes wherever each wire goes.
- The designer's board showed "connections not routed": that was the dashboard's own estimate (it missed copper pours
  in older KiCad files). The router's job is exactly the connections the designer made, no more and no less.

## Why ours looks like that

- Freerouting routes one connection at a time, in its own order, and never knows that five wires go the same way.
- Its pull-tight optimizer shortens each wire on its own; nothing pulls neighbours together.
- Each wire picks its own corners. Parallel wires turning together need concentric corners: with 45-degree corners,
  each lane outward needs a corner about 0.83 times the pitch longer (2 x pitch x tan 22.5 degrees), or the spacing
  changes around the turn.
- Some router options raise the gaps above the rule set's minimum (the mask-clearance option of v22 and later, edge
  keep-outs), and the grid fallback snaps wires to its own grid, which leaves gaps that aren't a whole lane wide.

## The planner, step by step

1. Connections: the designer's required connections (program.md, Goal contract), as pin pairs.
2. Groups: two connections belong together when their start pins are close (within a few pitches) and their end pins
   are close, or when their straight lines run side by side (within a few pitches, directions within about 20
   degrees) along most of the shorter one. Join them transitively; split a group whose pin order can't be kept on one
   layer into ordered sub-groups.
3. Corridors: a coarse grid (cells of about 4 lane pitches) with a capacity per cell side and layer (free width
   divided by the lane pitch). Route each group as one wide wire, n lanes wide, with A*: cost = length + vias +
   congestion; between groups, rip up and route again with growing costs on the overused cells (negotiated
   congestion, as in PathFinder).
4. Via blocks: where a corridor changes layer, place its n vias in one staggered block across the corridor, rows at
   the via pitch (via diameter plus gap), in 2 or 3 columns, so the block is no wider than the corridor.
5. Order: by the corridor's tightest passage (least spare room first), then group size (largest first), then length.
6. Lanes: lane k of n is the corridor's center line shifted by (k - (n - 1) / 2) x pitch. Corners stay concentric;
   fan in from the pins in pin order and fan out at the far end. When the order flips between the ends, swap the lanes
   at a via block.
7. The rest: the lanes go to Freerouting as fixed wires in its session, and it routes the remaining connections.
8. Pull-tight: on each layer, wires of different nets that run in parallel with a gap wider than the minimum but
   narrower than another wire get pushed toward their inner neighbour, keeping which side of everything each wire
   passes; then the scorer's own DRC.
9. The finisher's repair loop and teardrops (docs/PCB_CLEAN_BOARDS_PLAN.md).

## The layout numbers (definitions)

- c = the board's minimum copper gap (its rule set).
- Wires side by side: the share of wire length that runs next to another net's wire on the same layer, parallel
  within about 3 degrees, with a gap of at most 1.25 x c.
- Wasted gaps: for such parallel neighbours with a gap between 1.25 x c and (width + 2 x c), the sum of
  (gap - c) x the length they run side by side, in mm².
- Via spots: vias within 1.5 mm (or 3 via diameters) of each other count as one spot.
- Area per connection: the sum of length x (width + c) over all wire pieces, divided by the required connections.
- The Boards page shows all four for both pictures; the designer's board is measured with the version's c.

## The grouping model (later)

- Data: the designers' routed boards. Labels, found automatically: two connections are grouped when the designer's
  wires for them run side by side (gap up to 1.25 x c) for 3 mm or more; via clusters as above; order inside a group
  by nesting (the inner wire first).
- Use: predict groups and their order for a new board; the planner draws them. It counts only if clean boards or the
  layout numbers improve.
