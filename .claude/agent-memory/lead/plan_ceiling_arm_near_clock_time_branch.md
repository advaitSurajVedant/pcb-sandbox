---
name: plan-ceiling-arm-near-clock-time-branch
description: A locked-copper ceiling arm can run to the clock (E520 dfr s0 35 opens at 97.5% budget v plain 22 at 81%) — pre-register a TIME-CONFOUNDED branch before the read
metadata:
  type: feedback
---
A ceiling/oracle arm with locked copper (E520 dfr on karabas) used 97.5% of the time budget while plain used 81%, and had +13 opens on seed 0. The read rule had only HEADROOM / NO-HEADROOM, and NO-HEADROOM triggered an RFC retiring the main bet.

**Why:** if the extra opens are free-class on clock-bound rows, locked copper slowed Freerouting; calling NO-HEADROOM would retire a direction on a time artefact (the E413 "cause moved, not shrank" pattern).

**How to apply:** at every PLAN with a job running, peek at its rows' frac_budget; if an arm is >= 0.95, append to the read bead: report frac_budget per row, TIME-flag rows >= 0.95, and if the arm's excess is mostly free-class on flagged rows, the call is TIME-CONFOUNDED and no direction-level RFC goes out. Don't call a gate early unless it is arithmetically unreachable ([[plan-gate-decided-before-job-ends]]).
