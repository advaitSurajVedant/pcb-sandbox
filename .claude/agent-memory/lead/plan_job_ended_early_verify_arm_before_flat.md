---
name: plan_job_ended_early_verify_arm_before_flat
description: Job's own table says FLAT with near-identical arms (E579 v75 v v74) → verify the switch reached the arm (info.json) before stopping; FLAT on a side set ≠ the registered target
metadata:
  type: feedback
---
E579 job ended hours early and wrote its own table: FLAT, arms almost identical. Before ruling, one grep showed arms/*/info.json `fanout: true` (switch reached), so FLAT valid, not VOID.
But FLAT covered only the 6 near-clean e2e layouts; the registered target (dev PSLab/120ch/Aleste) was never scored (version add refused). Kept E579 open, dropped only the side idea (fanout as 2nd router).
**Why:** near-identical arms can mean the switch never applied; a lesson "no gain" on a side set would wrongly close the target.
**How to apply:** identical arms → grep the switch in arm info/logs first; stop an exp only on its registered target's numbers. Don't add a bd dep from a side bead onto a launch bead that stays open for the job's length ([[plan_side_bead_blocked_by_inprogress_launch]]); use priority order instead.
