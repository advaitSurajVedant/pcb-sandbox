---
name: plan-replay-idea-on-stored-rows-and-designer-counts
description: Before recording a follow-up to an inconclusive test, replay it on the stored rows under the Referee's measure and print the designer's needless count per board with full key paths (E604 via ladder withdrawn)
metadata:
  type: feedback
---
Before recording a follow-up idea to an inconclusive job, replay it on that job's stored rows under the Referee's own measure, and print the designer's number beside ours for every voting board, with the full key path of each number.

**Why:** 12-09 the via ladder (dearest price first, step down on opens) was drafted after E604. Replay on E604's 16 rows: raw vias 221 -> 157 but needless again 1 board of 4, tiny8088 1219 s v 40 s. Designer needless counts showed price worked only where the gap was small (tiny 12 v 8) and missed the real gaps (srambo 40 v 10, P8000 26 v 2). Needless count is identical over v74 t1-t3 on srambo/tiny/Control (not shown for P8000: one run per price). Hard one-layer holds already failed (E142/E145 walled others in). Own slip the same step: wrote "designer uses more vias (Control 152 v 21)" from a key cut to its last part; via_plan/bundle_report/designer_vias (70 on tiny) is not designer_board/vias (47). Had to correct note, STATUS and directive plan.

**How to apply:** follow-up draft gets (1) replay table, (2) designer column from one named key, (3) run-band check from stored t1-t3, scoped to the boards it printed, before any why-new. If the replay repeats the old verdict, withdraw and move from a board-wide setting to a per-net read (draft: runs/lead/plan-1209-1340/). See [[plan-summary-measure-blind-per-net]], [[plan-lab-permission-partial]].
