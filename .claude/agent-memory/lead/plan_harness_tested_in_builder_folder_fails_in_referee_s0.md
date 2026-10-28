---
name: plan-harness-tested-in-builder-folder-fails-in-referee-s0
description: A version whose own pick scores under board rules passed the builder's read but every arm was "not scored" in the Referee's s0 folder (E182 v53, no input.designer.json) — spec the test in a Referee-like folder before registering
metadata:
  type: feedback
---

A registered version that scores its own candidates (run-both pick, key() under e9 rules) worked in the builder's
harness folder but failed in the Referee's run: the Referee's s0 folder holds only input.kicad_pcb/.kicad_dru/.kicad_pro;
the designer list (input.designer.json, input.rules, required, layout.json) lives in runs/suites/<suite>/<board>/.
Every board fell back to v40; the Referee's early check caught it (E182, 10-28 06:40Z) and the exp was over budget.

**Why:** the builder's read and smoke test used a folder that happened to carry the suite files, so the gap was
invisible until an 8 h scoring slot was spent starting the job.

**How to apply:** any version that reads board rules or designer data at run time: the register step's done-when
includes "run key()/the rules lookup in a folder laid out like the Referee's s0 (only the 3 input files)". Keep the
Referee's early check on "both arms scored" in score tasks. Over budget after one extension → stop and new exp
(--why-new: same idea, only the fix), budget 2. Related: [[plan-harness-workdir-no-board-rules]].

Same cycle: diagnose E188 found free-path opens "found then lost" (18/38 keepable alone on the final board) → fix exp
changes the unit (one connection per gate) and place (after all deleting stages), not the try count (E190).
