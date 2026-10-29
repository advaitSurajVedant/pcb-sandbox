---
name: plan-verdict-ends-exp-fixed-code-unregistered
description: Referee verdict closed E189 while the builder's fix (v55) was built but not registered, and the builder's own check was void under another job's load
metadata:
  type: feedback
---
A Referee verdict ends the experiment even mid-extension (E189 "broken" at step 3/4 while pcb-2do7 had the fix built, v55 unregistered).
The builder's check (b) failed only because plain v40 itself scored flypi unclean in the builder sandbox (load ~16 from the E194 job, FR 200 s vs 54 s to first result).

**Why:** a sandbox check run beside a builder job measures load, not the change; waiting for a clean builder slot would cost ~6 h (E194 holds it).
**How to apply:** open a new exp (budget 2: register, read) with --why-new naming only the verdict's fixes; spec "no sandbox rerun", put the version in the Referee's next job as an extra plan with its own 8 cpus, the same-job plain v40 run as load control, and pre-rule the check in the score task. Bash guard here also refuses `for d in ...; "$d"` and `$(...)`: write each command out. See [[plan-full-run-blocked-register-referee-scores]].
Repeated 10-29: E196 "broken" (v55 no output) while pcb-y1qp fixed it under E196 → E203 budget 2, retitle the fix task [E203], register --exp E203. The Referee had already launched E190 in its only slot, so the rescore task is deferred to that job's end (8 h). Before the Referee launches a long job, check whether a fix that the lead wants scored is a few hours from registration and could join that job as an extra plan. lab.py directive read needs --reading and --plan even just to add --exp.
