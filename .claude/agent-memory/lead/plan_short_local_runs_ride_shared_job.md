---
name: plan-short-local-runs-ride-shared-job
description: Short local runs can't rank opens against a full-budget champion (E432 400 s vs ~70x); with cap full, test at full budget as a diagnose arm added to the pending shared launcher (E433)
metadata:
  type: feedback
---
E432 checked a lower FR mask floor with 400 s local runs: DRC was readable (0 mask bridges), opens were not (63/94 vs v63 12 at ~70x time), and there was no 0.264 local control.
**Why:** opens scale with time; a short run with no same-length control answers nothing about opens.
**How to apply:** spec diagnose runs on opens at the full budget, or include a same-budget control arm. When the exp cap is full and a combined launcher is waiting for a slot, add the arm to it (no-job write P0, chain the launch bead after it with bd dep add) instead of opening a fix exp. Related: [[plan-slot-queue-combine-launchers]].
