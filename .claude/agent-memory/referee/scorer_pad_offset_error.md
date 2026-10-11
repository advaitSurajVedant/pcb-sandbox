---
name: scorer-pad-offset-error
description: the pad model with a drill offset = evaluator e7; what the content commit of an evaluator release must hold (the name constant, the p1 pin test, a canary by prep), how it was applied and checked in one capped step (pcb-t83, pcb-vzyj, pcb-xryb)
metadata:
  type: project
---

Up to e6 the scorer centred a pad's copper on the hole (geom.pads() never read `(drill ... (offset dx dy))`):
false eval_net_mismatch beside offset pads (prog-cc in v21's aa1-3; PWRmeter). The human accepted the request
"Pad model with drill offset" with its default A on 2026-10-11 and wrote eval/VERSION = e7. The CONTENT of e7 went
into the main tree in pcb-xryb (cycle 20261011-073602-c1): the release commit is the driver's commit of that step.
State after that step: eval/RELEASES has NO e7 line and no h1 line yet (step 2), nothing scored again, no bar.

**Why:** a release that is half made scores nothing, or scores under the wrong name; these are the parts that
were not on the order's list and had to be found.

**How to apply:**
- An evaluator release must set `metrics.EVALUATOR` (eval/metrics.py) to the new name in its content commit, even
  when the order's file list does not name it: publish.status compares eval/VERSION's first word with the run's
  evaluator field, so without it every new run reads "informational" and rows scored by the new code carry the old
  name. No tier reads the constant; say so in the handoff (it is the "evaluator name" change publish.py's docstring
  calls score-neutral). Once the human has written VERSION = eN, every stored e(N-1) run reads informational by
  VERSION alone, before any RELEASES lookup.
- eval/tests/test_p1_release.py now pins the 5 files e7 changed outside the placement set by git blob id (E7_FILES)
  and keeps the rest at e6's bytes. ANY later edit of those 5 or of another eval/ file fails it: the next evaluator
  release rewrites E7_FILES (compute ids after the edits; the test file itself is exempt). Its second test (the
  placement set has p1's bytes) passed untouched.
- A canary for a pad-model change needs no new board: a prep on an existing source (p_offset_pad: long side 0.4 mm
  shorter, offset 0.2 mm, so the new copper lies inside the old and the control stays clean), a defect ending
  0.1 mm inside the real copper, `expect_types`, and a test that monkeypatches Pad.centre to the hole to prove the
  canary is missed by the old model. make.py registers d_/p_/r_ functions by name: insert before the DEFECTS line.
- One-run apply script: runs/referee/e7-release/apply_edits.py (every anchor exact-once and computed before the
  first write; the pins after). Reach table against the main tree: reach_main.py there (loads
  pad-offset/reach.py as a module with HERE and WORK moved, compares with the request's table; 82 s, 25 of 25).
- Measured: eval/tests 292 passed on HEAD before, 298 after (180 s unpinned); prog-cc in aa1-3 reads T2 1.0,
  T3 0, deleted 0, clean with the main tree; no key moves on badge2016, the 7 PWRmeter p1 rows, 10 guard boards.
  Stored p1 rows hold detail.prune_rounds = null where a rescore gives 0 (storage, not scoring).
- The router imports eval.geom / eval.metrics from the tree it runs in (router/fr_keepout/keepout.py, legalize.py,
  fallback.py; router/search/loop.py calls metrics.own_checks): after a scorer change that touches geom or
  own_checks, plan FRESH runs of the boards it reaches; scoring stored boards again is not the same.
- The pin's tree (router f5d8428, eval cce1b7c) still says e6 inside; test_e2e reads VERSION there, not the main
  tree's. New place-v1 rows from the main tree say evaluator e7 beside scorer p1; scoreboard tools with a constant
  "e6" (noise_place_p1.py, gain_place_p1.py, rows_e6.py, noise_e6.py, tiers_rescore's default) need e7 twins.
- KiCad 9.0.8 reports a track ending inside another net's pad as clearance (+ track_dangling), not as a short.
- Permission check: a heredoc or `python -c` body with a brace next to a quote, and a multi-line `python -c` in
  a compound command, are refused: write the script with the Write tool. See [[bash-permission-check]].
- Waiting on a background tools/q run costs calls (its output file stays empty until each command ends; sleep
  is blocked): start the long run first, then do the foreground checks, and keep 6 calls for closing.
