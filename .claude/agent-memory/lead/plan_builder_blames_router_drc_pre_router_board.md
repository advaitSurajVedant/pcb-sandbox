---
name: plan-builder-blames-router-drc-pre-router-board
description: Builder blamed Freerouting copper for 164 mask bridges (E175, source "mixed"); one lead DRC of the saved pre-router plan board showed all 164 there before FR ran, so the planner makes them (E176). Also bd --deps blocks:X direction.
metadata:
  type: feedback
---

When a builder's replay attributes legalize deletions to "Freerouting copper" but its own source field reads "mixed",
run one DRC on the saved pre-router board (fr-work/board.kicad_pcb, mtime just before board.dsn, with its
.kicad_pro beside it) before planning a fix. E175: that DRC showed all 164 solder_mask_bridge (144 pad-track,
20 pad-via) already present: the via-free planner lays at clearance 0.15 while pads' mask opening is 0.254;
Freerouting gets the 0.264 floor (v40 --mask-clearance) and v40's own legalize deletes 0. Imported sessions carry the
planner's wires back, so the session looks like FR's copper.

**Why:** the builder's next-idea list (FR pad keepout, segment delete) would have attacked the wrong part.
**How to apply:** one kicad-cli DRC on the saved pre-stage board names the stage that makes the errors; copy board +
.kicad_pro to runs/lead/ first. Bash guard: no $VAR, put loops in a runs/lead script.

Also: `bd create ... --deps blocks:<A>` makes the NEW task block A (wrong way for "launch after s1"). Use
`bd dep add <later> <earlier>` and check `bd ready`.
