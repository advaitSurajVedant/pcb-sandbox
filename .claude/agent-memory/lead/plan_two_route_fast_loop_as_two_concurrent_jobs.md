---
name: plan-two-route-fast-loop-as-two-concurrent-jobs
description: PLAN: a builder fast loop that needs 2 routes via gpu-run — launch both at once at half --jobs if the script writes per run; saves a launch step and a poll
metadata:
  type: feedback
---
When a builder's fast loop needs two ON routes as gpu-run jobs (background routes die with a step), check the
script's output paths (rg for `/ a.run`, open(, write). If each run writes only under OUT/RUN, order both jobs
launched in the same step, each at half the --jobs, so the total load (boards x routers at once) equals the scored
run's; start the 2nd only after the 1st's out.log is past any shared warm-up (same tree warmed twice may clash).
Never a 3rd job on the same CPU set.

**Why:** PLAN c20261016-100242 (js5_fast.py, pcb-k29a): sequential r1 then r2 cost an extra launch step plus a poll
step and ~10 more minutes; the load-matching rule (16 routers on 16 CPUs) still holds with 2 x --jobs 2.

REVIEW c20261016-100242: the builder ignored that note and launched r1 alone at --jobs 3 (its own step-1 handoff
said so); a bead note appended after the builder's own plan loses to it. Put the two launch lines in the bead's
description/PART order AND in STATUS Next, saying they replace the builder's earlier Next.

**How to apply:** in the bead note give both commands, the stagger check and "set the task open" (interim B); the
next step reads both. Related: [[plan-driver-wait-idles-inprogress-builder-and-base-on-pending-verdict]].
