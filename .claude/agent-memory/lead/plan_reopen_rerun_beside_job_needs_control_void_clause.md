---
name: plan-reopen-rerun-beside-job-needs-control-void-clause
description: PLAN rule for a parked line's stored-state rerun check that runs beside another line's job — the control setting must reproduce the live runs or the read is void
metadata:
  type: feedback
---

A parked line's reopen check that reruns later router stages from a stored state (no job) runs beside the active line's own job: write a VOID clause (the control setting, e.g. the champion's command, clean in fewer than 2 of 3 = harness/load does not reproduce the live runs; no ruling), pin it off the job's CPUs, and give it the builder step AFTER the launch (never the launch step).

**Why:** pcb-f1t0 (10-22): v38 vs v37 on Horticulture differ by one fallback connection; stage deadlines are time-based, so CPU load from the tidy-small job could make both settings lose and fake a "switch" verdict. Also read the Referee's per-stage json first (runs/referee/<task>/horti_line.json): v38's reroute changed nothing and ended at 128 s vs 223-286 s, a sharper lead than the budget alone.

**How to apply:** spec three pre-ruled reads (void / switch / spread) and name the next version's build for each; if every outcome yields the same build, say the read only sets the flipper rule. Also pre-rule the VOID outcome's next step (the dependent build's WHEN said "wait for the lead's note", costing a REVIEW ruling): f1t0 came back VOID with BOTH settings flipping (1/3, 2/3) -> REVIEW ruled spread (pool every v37-code run of that board: 4 of 5 unclean), build proceeds, screen names the board a flipper only if the new switch is inert there. See [[review-park-on-one-board-loss-split-spread-from-stored-upstream]], [[plan-defer-launching-task-so-no-job-step-runs-beside]].
