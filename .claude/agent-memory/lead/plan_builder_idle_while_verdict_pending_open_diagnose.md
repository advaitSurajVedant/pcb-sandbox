---
name: plan-builder-idle-while-verdict-pending-open-diagnose
description: PLAN with cap full, main bet scoring, learn job running and no ready builder task → open a 1-step diagnose (not counted) on the cause the main bet's own test left; parse exp new's "created" line, not the first E<n>
metadata:
  type: feedback
---
When the 3 slots are full and every open experiment waits (main bet being scored, learn job running, time
version queued for the Referee), the builder step would idle. Open a diagnose experiment (budget 1, not counted in
the cap) on the cause the main bet's own test left behind, read-only from files that already exist (E128,
2026-10-26: E121 arm3 on 120-channel cut via opens 48→4 but free opens rose 18→29; diagnose = which stage drops them,
from the Referee's screen run dir + FR log + run.log, no gpu-run job).

**Why:** the follow-up of the main bet then starts from a named part the moment the verdict lands, instead of
spending the next builder step on diagnosis.

**How to apply:** pre-rule the reading in --check (class with ≥ half names the follow-up part). In a runs/lead
script, `lab.py exp new` output also lists similar past exps (E090 etc.): parse the "created"/new-id line, then
verify with `exp list` before trusting the id in a bd title. Related: [[plan-lead-script-never-rerun-side-effects]].
Also (E146, 10-26): `exp similar` with plain idea words missed past diagnoses of the same cause; `exp new`'s "related"
list then showed E128 (120ch, 0.62) and E093 (Aleste) already blamed Freerouting → word the similar query like the
target ("free-path opens <board> stage") and narrow the task to the boards no past diagnose covered (ExG).
