# ADR-0007: P0 extent of a part without a courtyard (lead reading, 2026-10-09; the human confirms it at the release)
Source: referee report scoreboard/reports/2026-10-09-place-p0-calibration.md (pcb-n03 step 1c, informational),
which asked the lead for the reading. Rule text: docs/PCB_END_TO_END.md section 3 (lines 66-87), "a part without a
courtyard counts by its pads' bounding box". The text names no frame and gives no rule for a part without pads.
Status: a reading for the draft scorer eval/placement.py, which is in no evaluator release yet. It is not a change
to the contract. The release request for the placement scorer must list it, so the human can confirm or change it.

- Pad box frame: the pads' bounding box is taken in the part's own frame (the footprint at rotation 0) and moves
  and rotates with the part. Why: a part's extent must not depend on its angle. The board-frame box of a part at 45
  degrees is about twice its own box (31.3 against 14.2 mm2) and rejects 2 human references that KiCad passes
  (HIDIRT-for-STM32F103C8T6-DevBoard addon, motor-3xdrv8833-hw_ver1); 0 of their 9 pairs overlap in the own frame.
  The looser reading stays safe: copper that really collides still fails T1 or T3 on the routed board.
- No courtyard and no pads: the footprint has no extent in P0 (pair, outside and keep-out checks). Section 3 names
  only the courtyard and the pad box, and section 4 item 3 fixes every footprint without pads (logos, graphics),
  so a placer never moves one. This removes the whole-footprint fallback (eval/placement.py lines 249-250), which
  alone rejected 4 KiCad-clean references (a logo, an enclosure drawing, a heat-sink drawing).
- Not changed: the pad-box rule as written still rejects 16 human references that KiCad passes (2 of them by under
  0.15 mm2). That is the rule, not a scorer bug; the release request reports the count for the human.
- Numbers to carry into the release request (139 references): current draft 55 pass; with both readings 61 expected,
  to be measured in pcb-n03 step 1b, each with a fixture (a logo under a free part passes; two parts at 45 degrees
  side by side pass and the same two overlapping fail).

## Amendment 1 (2026-10-09, REVIEW c20261009-183703): measured in step 1b, reading kept
Report section "Step 1b" (informational, draft scorer): 59 of 139 pass, not 61 (5 fail -> pass, 1 pass -> fail).
- Kept: the own-frame pad box as written above. eval/placement.py does not change for this.
- Corrected: the own-frame box is not looser on every board. With round pads on a part at 45 degrees its corners
  reach outside the box merged from the pads in the board frame. So Photodiode_dethead now fails (0.034 mm2) and
  the HIDIRT addon still fails (a new pair, 0.062 mm2). "0 of 9 pairs" above covered only the pairs that failed
  by the board-frame box. The pad-box rule now rejects 18 KiCad-clean references, not 16.
- Not taken: the own-frame box cut to the board-frame box (61 pass, +6 and -0; runs/referee/p0cal/whatif_1b.py).
  Why not: the extent depends on the angle again, the shape is no longer a box as section 3 says, and its only
  support is that it gives the count we expected. It loosens P0 beyond the text, which is the human's choice: the
  release request lists it as an option with both counts (59 and 61) and the two boards.
- No effect on the suite: neither board is in place-v1, and its 36 references pass under both readings.
- Fixture to add: a part with round pads at 45 degrees fails against a neighbour that sits in the corner of its
  own-frame box and outside its board-frame box.
- For a placer: a part without courtyard at an angle that is not a multiple of 90 degrees takes the oriented
  rectangle. The box merged from its pads in the board frame misses the corners.
