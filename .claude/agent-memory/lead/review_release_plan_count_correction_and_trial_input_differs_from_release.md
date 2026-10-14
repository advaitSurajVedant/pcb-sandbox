---
name: review-release-plan-count-correction-and-trial-input-differs-from-release
description: REVIEW of a release plan (rulings, a corrected count, points P1..P8 left for me) beside a builder class table whose trial input differed from what the release will write
metadata:
  type: feedback
---

When a class table fixes a consequence (here: TARGET-EITHER orders a router fix), check not only the recount and the
word but whether the trial's INPUT files equal what the accepted release will write, and read the code line that turns
that input into the measured quantity.

**Why:** REVIEW c20261013-140321 (pcb-n0h7 step 1, pcb-dffb). The words stood by their rules, but the preview's rule
files had kept the old board minimum while the accepted text writes it; the pin's grid fallback draws the Default
class's width floored by that minimum, so 15 of 39 target nets vanish by the release itself and the stage share would
fall under its threshold (.945 to .887). The fix's trial would otherwise have been ordered on the wrong input.

**How to apply:**
- Read the trial's input files directly (json of the 9 .kicad_pro: one key) and compare with the plan's table column:
  it doubles as a second source for the Referee's column.
- Project from stored pieces with one stated rule; label it "projection, not routed"; the fixed word still stands.
  Say what the next trial must do differently (route on the release's form of the file; read both open letters; add a
  side for closed connections when a wider track can cost completion).
- A corrected count that had gone to the human: its own [human] line, "No answer needed", saying what it changes in
  the decision (here nothing: the cost bound held because nothing is carried over).
- A point "X stays unless you say otherwise before step N" (the pin): do not rule early; keep it open with its key
  (the PLAN that orders the placement floors) and say which steps do not wait (the dev floors).
- A plan's pass condition that reads the pin's OUTPUT fails for a known router defect: point it at the router's input.
- A question the Referee passes through me about the hidden folder: one [human] line, options A/B/C, "I cannot pick,
  I may not look", a default and what happens when the default is wrong (error before routing).
- Mechanics: Bash here refuses heredocs ("Parser skipped input") and `sed -i` or `echo $?` inside compound commands:
  write scripts with the Write tool under runs/lead/<review>/ and run `python3 file.py`. look.py (line number, length,
  first N chars; or chosen lines in full) + one apply.py with startswith asserts did STATUS, ledger and record in one
  run; superseded Risks lines go verbatim into the record to stay under 60 lines. About $2.4 of 4.
- Related: [[review-frozen-tools-points-to-overrule]], [[review-release-request]].

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [REVIEW of a release plan (corrected count, points P1..P8) beside a class table whose trial input differs from the release's](review_release_plan_count_correction_and_trial_input_differs_from_release.md)
