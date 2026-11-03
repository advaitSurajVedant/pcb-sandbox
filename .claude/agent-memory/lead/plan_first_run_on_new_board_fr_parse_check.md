---
name: plan-first-run-on-new-board-fr-parse-check
description: A pipeline's first run on a new board died in Freerouting's DSN read (E313 P8000, 26 s): stand-in padstacks hard-coded F.Cu while the board's DSN names layers Front/Back
metadata:
  type: feedback
---
A launch bead that took 3 PLANs to get onto the slot (E313 L on P8000) died in 26 s because Freerouting could not parse the DSN: router/fr_keepout/lane_ribbon.py wrote stand-in pads on "F.Cu"/"B.Cu", and P8000's DSN calls its layers Front/Back. Earlier attempts never reached Freerouting (lane-lay clock cap), so the bug was invisible.

**Why:** a dry run that stops before Freerouting cannot see a file-format bug; the cost is a whole launch cycle plus the slot.

**How to apply:** when a pipeline reaches a stage for the first time on a board, the prep bead's done-when includes "tools/freerouting parses the DSN (no 'not found in layer structure' in its log)". At PLAN, a job row with exit != 0 and route_s under a minute = plumbing, read freerouting.log first, extend the exp +2 (fix, relaunch), don't count it as a result. Related: [[plan-test-never-ran-plumbing-extend-bisect]], [[plan-rerun-same-dir-stale-run-json]].
