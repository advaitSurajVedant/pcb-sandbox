---
name: plan-learn-use-step-queued-after-main-bet-next-step
description: When a learning model passes held-out (E212 GO) but its use test runs inside the main bet's router, queue the use step after the main bet's next step, with a placeholder dep for the bead not yet made
metadata:
  type: feedback
---
E212 step 2 GO (layer AUC 0.835 vs rules 0.57/0.71) on 10-29; its step 3 (use in router/core plan) needs E213's follower lane first, and E210's fastloop (pcb-irtj) had already been passed over once.
Order chosen: E213 s3 → E210 s2 → E213 s4 → E212 s3 (keeps "main bet every other step", doesn't bump E210 again).

**Why:** a use test on the old core would be stale after the next core step; a side exp passed over twice is a known failure ([[plan-directive-subexp-p1-passed-over-dep-order]]).

**How to apply:** make the use bead now with dep on the queued side task; write in handoff+STATUS Next that the NEXT PLAN must create the main bet's next bead and `bd dep add <use-bead> <it>`, else the use step jumps the main bet.
