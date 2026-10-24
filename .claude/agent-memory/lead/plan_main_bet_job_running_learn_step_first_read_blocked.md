---
name: plan-main-bet-job-running-learn-step-first-read-blocked
description: PLAN when the main bet's deciding job is still running and it is over budget - extend once, pre-rule the read, block the read task behind the other bet's ready task
metadata:
  type: feedback
---
When the main bet is over budget and its deciding job (route17b) still runs for ~45 min: extend once (+2, `lab.py exp budget E<n> --add N --why`), spec the read step with a pre-ruled REGISTER/STOP bar, and make it `bd dep add <read> <other-bet task>` so the other bet's ready task goes first. Pre-create the Referee screen task blocked-by the read AND any job that holds the slot.

**Why:** E074 10-24: the read can't happen until the job ends; a builder claiming it early wastes a step. `bd create --deps blocks:X` made X wait on the new task (wrong way, again) - use `blocked-by:` or `bd dep add <new> <X>`.

**How to apply:** pre-rule "solid gain" = clean where the champion is unclean in ALL stored runs (a known flipper like Horticulture does not count). Also: the first job's laid-copper vs opens pattern (dense boards lose most) is E059's lesson again - check it in the read.

Repeat 10-24 c124336: the learn bet's next work was a GPU job. gpu-run (tools/gpu-run lines 134-141) starts only
router/|eval/ scripts committed at the step's base, with no router/ or eval/ changes since, so: code step (CPU smoke),
then a launch task whose FIRST call is the launch and whose rest is the bet's next code (hook), then the main bet's
read blocked-by the launch task. Specs say "ONE lab.py exp step note per step" (one step had logged 2 of 6).

Repeat 10-24 c125606: two reads queued behind two jobs. Order the reads by which job ends FIRST (estimate from
epochs x s/epoch or boards done x min/board), not by main/learn rank: swap with `bd dep remove A B; bd dep add B A`
and raise the first one's priority (bd ready orders by it). Give the first read a useful STEP 0a (the next PART's
prep, e.g. extract the 17 boards) before its status check, so a still-running job doesn't waste the step.

Repeat 10-24 c130018: the second read may still find its job running. Pre-create the other bet's NEXT task (gated
STEP 0 on its pending check, P1, blocked-by the first read) and --append-notes on the second read: "job still running
-> do <that task> this same step". Keep extensions for when a check has decided (E076 waited for (a) before +3).
