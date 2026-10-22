---
name: review-env-only-lever-needs-router-option-before-job
description: REVIEW c20261020-173127-c1 - a lever set only by an env var (PCB_FREEROUTING_VERSION) can't reach a gpu-run job; spec a router/ option committed one step before the launch
metadata:
  type: feedback
---

A lever that only an environment variable turns on (Freerouting 2.5.0 via PCB_FREEROUTING_VERSION) cannot reach a
tools/gpu-run job: the sandbox refuses `VAR=x cmd` and `env VAR=x cmd`, gpu-run inherits the caller's env, and it only
starts committed router/ or eval/ scripts (the builder's scripts/ wrapper works in the foreground only).
**Why:** pcb-aac2 was specced "launch in the form pcb-b90l names"; b90l's form was a scripts/ wrapper, so the job
needed one more builder step (an opt-in --fr-version option in router/fr_keepout/budget_fast.py, then launch).
**How to apply:** when a spec's job depends on an env var or a scripts/ wrapper, put "add an opt-in option to the
router/ script + foreground check" in the step BEFORE the launch, and say whether the edit is safe while another job
imports that file (else a new router/ file). Related: [[plan-check-launch-path-and-submit-rule-matches-program]].
Same trap, other input (REVIEW c20261021-182505-c1): pcb-ldt0's step 5 said "feed same_part groups to --bundle-order /
--fr-bundle-first", but those switches build groups only from predict_groups on the input board (bundles.py docstring;
nothing reads data/grouping/pred/). Before speccing "feed X to switch Y", rg where Y gets its input; a missing source =
a code step before the job's launch step.
3rd case (REVIEW c20261021-193102-c1): I specced ldt0 step 8 as "build the --group-source switch AND launch its job" in
one step; gpu-run refused (exit 65: runs code committed at the step's start), so the launch took a whole extra protected
step (8 of 8). Any new router/ code a job needs = its own step; the launch is the NEXT step (a bare call, then defer).
