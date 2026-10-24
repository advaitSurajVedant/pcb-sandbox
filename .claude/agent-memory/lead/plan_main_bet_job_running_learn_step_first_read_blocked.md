---
name: plan-main-bet-job-running-learn-step-first-read-blocked
description: PLAN when the main bet's deciding job is still running and it is over budget - extend once, pre-rule the read, block the read task behind the other bet's ready task
metadata:
  type: feedback
---
When the main bet is over budget and its deciding job (route17b) still runs for ~45 min: extend once (+2, `lab.py exp budget E<n> --add N --why`), spec the read step with a pre-ruled REGISTER/STOP bar, and make it `bd dep add <read> <other-bet task>` so the other bet's ready task goes first. Pre-create the Referee screen task blocked-by the read AND any job that holds the slot.

**Why:** E074 10-24: the read can't happen until the job ends; a builder claiming it early wastes a step. `bd create --deps blocks:X` made X wait on the new task (wrong way, again) - use `blocked-by:` or `bd dep add <new> <X>`.

**How to apply:** pre-rule "solid gain" = clean where the champion is unclean in ALL stored runs (a known flipper like Horticulture does not count). Also: the first job's laid-copper vs opens pattern (dense boards lose most) is E059's lesson again - check it in the read.
