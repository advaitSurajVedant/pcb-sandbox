---
name: plan-scorer-deleted-item-kind
description: PLAN check that names what the scorer deletes on one stored routed board, when the pin's record says complete and legal (kind not stored in the builder's rows)
metadata:
  type: feedback
---

When a row says "deleted N, pin complete and legal", name the kind at the PLAN before choosing the method step: three calls, no routing.

**Why:** PLAN c20261010-223413. PWRmeter under --ic-margin 4 looked like a placement loss; it was the scorer's own check eval_net_mismatch on 2 tracks that KiCad passes (pad with `(drill (offset ...))`, eval/geom.py reads no offset). Knowing that turned "margin sweep" into a Referee [measure] bead plus a tie rule in the search spec. See [[review-failed-registration-rule]], [[plan-method-step-after-diagnosis]].

**How to apply:**
- Copy the stored out.kicad_pcb and the input's .kicad_pro to runs/lead/<dir>/ under one basename.
- `uv run python -m eval.metrics <input.kicad_pcb> <copy>` prints detail.error_types: a name starting with eval_ is the scorer's own check, not KiCad's.
- `tools/kicad-cli pcb drc` with eval/drc.py's FLAGS on the copy: 0 errors there + an eval_ kind = a disagreement between scorer and KiCad. Own-check records (uuid, at, pad): a 15-line script under runs/lead calling metrics.own_checks (runs/lead/pwr-r3/own.py is a template; run with `uv run --project <repo> python <abs path>`).
- Then rg the pad's definition in the copy (`\(pad "N" \w+ rect` with -A7) and rg the suspect word in eval/geom.py.
- Count the reach before sizing the task: one jq over stored rows with `[.. | objects | select(has("error_types")) | .error_types.<kind> // 0] | add`.
- A scorer defect is the Referee's: one-step [measure] bead with no eval/ edit (released scorer), my facts marked "check it"; the release request is a later bead. The builder's spec gets one paragraph "what the search cannot see".
- Cost: this PLAN used about 2.3 of 4 USD before STATUS; write the specs by minute 30 and keep readbacks in the same call as the bd commands.
