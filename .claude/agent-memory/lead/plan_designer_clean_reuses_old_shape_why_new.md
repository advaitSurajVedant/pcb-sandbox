---
name: plan-designer-clean-reuses-old-shape-why-new
description: When a diagnose says the designer passes (E484 DESIGNER-CLEAN) and the new shape matches an older failed exp (E477 lock bus, crossers hop), why-new must say the old one ran on an illegal bus; step 1 gates corridor width + crosser room before any job
metadata:
  type: feedback
---
E484 (11-09) answered in 1 step: designer Aleste clock bus 0 hits on our checker; one layer, 0.9-1.27 mm pitch, vias only at the ends. The shape it suggests (bus on one layer, crossers change layer) is E477's shape, which lost (opens 50->95).

**Why:** E477's crosser cost was measured on an illegal bus (0.63 pitch, 128 self-hits), so it does not refute the shape; but repeating it without saying so looks like a rerun, and the crosser cost may be real.

**How to apply:** in --why-new name the older exp with the same shape and the fact that invalidates its result. Step 1 (no job) gates: corridor width per stretch on OUR path vs width needed, crossers with/without other-layer room, source of the bad parameter; designer copper only a reference row (E315 is the oracle). Gate the job on the FINAL board, same-job plain control. Chain the launch bead behind the running job's read bead and re-defer that read bead (bd ready showed it although "deferred"). See [[plan-locked-bus-cost-is-crosser-vias]], [[plan-layout-fails-measure-designer-same-checker]].
