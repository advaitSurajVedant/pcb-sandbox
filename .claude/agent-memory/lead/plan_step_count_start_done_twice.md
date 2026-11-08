---
name: plan-step-count-start-done-twice
description: lab.py may log a builder step twice (start + done notes), so a 3-step budget for no-job change + launch + read runs out early (E464 2/3 after s1)
metadata:
  type: feedback
---
A builder step can be logged twice in lab.py (a "start" note and a "done" note), so E464 showed steps 2/3 after only step 1.

**Why:** a screen needs no-job change, launch (separate step: gpu-run refuses a launcher edited the same step), and read: 3 real steps; with double logging the budget ran out before the read.

**How to apply:** at PLAN, check `lab.py exp show E<n>` steps list vs real steps; extend once right away with `lab.py exp budget E<n> --add 1 --why "..."` (not --budget N). When creating screen exps, budget 4. See [[plan-launcher-edit-one-step-before-launch]].
