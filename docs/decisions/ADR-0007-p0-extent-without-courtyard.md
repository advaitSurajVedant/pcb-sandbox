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
