---
name: plan-gate-fires-off-decision-boards
description: Pre-route gate stop fired only on non-deciding boards (E595 7/36 on cb2/VGA, Nav/avr 18/18 clean) → release clean subset, don't fix placer first
metadata:
  type: feedback
---
When a pre-route gate's stop rule fires but every failing layout sits on boards that don't decide the question, release the clean subset as NO VOTE (if the strategy names that rule) instead of fixing the repair first.
**Why:** E595 (12-07): fixing the placer's repair before the rerun would make the arm's placer differ from the pipeline's again, the E593 confound in reverse. Fix decided later from an offline contact count by kind (fixed-part netless pad, copper v edge), outside the main-bet exp.
**How to apply:** in the launch bead name the excluded layouts, the expected row count, a hash check that routed inputs = gated files, a 2-layout dry run in one process; rewrite the referee bead's description (not notes) with the NO VOTE list and "arm under 3 routed = no count". Related: [[plan-diag-launcher-command-not-pipeline]].
