---
name: plan-job-slot-held-dry-foreground-capped
description: Learn-exp dry blocked behind the builder's one gpu-run slot (E167 dry vs E161 job to 10:40Z) → foreground pool of 3 with a per-board cap, project launch time from budget sums; write model code while launch waits
metadata:
  type: feedback
---

When a learn experiment's small dry waits on gpu-run's one-job-per-role slot held by the main bet's long job (E167 3-board dry, E161 job ~2.5 h left, cycles ~10 min apart), re-spec the dry as ONE foreground script (pool of N, Bash timeout 600000 ms) with an optional per-board time cap (420 s) recorded in each summary, and project the big launch from the sum of budget.for_input / parallel. Then queue the model + baseline code on the dry rows so the launch-day step only trains.

**Why:** waiting would idle the builder ~10 cycles; the dry checks the pipeline, so a cap that rarely binds (router stops on no progress) costs nothing. No scikit-learn in pyproject: specs say torch logistic/MLP, not gradient-boosted trees.

**How to apply:** any dry or data step under ~10 min of wall time when the slot is held; keep the launch task deferred to the job's end. See [[plan-job-slot-held-replay-stage-on-snapshots]].
