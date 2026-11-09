---
name: plan-two-dryfit-fails-run-skipped-control
description: Two end-shape dry fits failed (E467 s1 4/26, s2 6/26) while the "designer copper on our lanes" control was skipped both times → diagnose that control (E468) before a third shape
metadata:
  type: feedback
---
When two version dry-fits fail widely and both skipped the control row the spec named, stop the exp and open a
1-2 step diagnose that runs that control with a base rate (designer-on-ours vs designer-on-designer) before any new shape.
**Why:** E467 (karabas ribbon ends) failed twice; nobody knew if lanes (positions/lay order) or the end shape was wrong,
so a third fixed pattern would just repeat (core 10 in a row without gain).
**How to apply:** In bead specs write the stop rule as a call (LANES / END SHAPE / MIXED with thresholds) so the next
PLAN picks the version lever directly. Related: [[plan-proximity-count-needs-base-rate]].
