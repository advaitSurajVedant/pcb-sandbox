---
name: plan-stage-snapshots-start-after-fr
description: PCB_STAGES snapshots all come after Freerouting; the board handed to FR has no copper, trunks live only in fr-work/p2-0.dsn — a stage diagnose can't split plan loss from FR loss
metadata:
  type: feedback
---
A "which stage loses it" diagnose on PCB_STAGES snapshots cannot separate plan from Freerouting: stage 01 is already post-FR, and the planned trunks exist only in fr-work/p2-0.dsn (E454: 0 mm lost after FR in both arms, stop rule unappliable).

**Why:** E454 spent its one step and its "lost at plan" stop rule could not be applied.

**How to apply:** for plan-vs-FR questions, spec the measure on p2-0.dsn (or the stored plan; E438 read "stored v62 plans") from the start, scored with the same autopsy bundles measure (E455). Check E438's lesson first: chain_trunk already never laid 928 mm on karabas in v62.
