---
name: plan-slot-held-no-routing-step-first
description: Builder quits on an in_progress bead that waits on a job (3 turns) - make the no-routing bead in_progress, waiting bead open. When a spec bundles a no-routing check with a routing run while the role's gpu-run slot is held, the run never happens (E295 s2) - order the no-routing split first, the run in the step after the slot frees
metadata:
  type: feedback
---

E295 s2 spec bundled a toy test + fix + one srambo run while E292's builder job held the builder slot (one job per role, no queue; background runs blocked by the no_bg_runs hook; foreground limit 10 min < srambo 752 s). The run did not happen, and the start + result notes burned the budget (3/3).

**Why:** gpu-run allows one job per role; a second exits 75; nothing queues. A run planned "in background" is not possible.

**How to apply:** at PLAN, check `tools/gpu-run --status <id>` for the role's job. If held, spec a no-routing step (split where the failure happens, fix behind a flag, launcher prepped) and put the run in the step after the job's end time. Extend the budget once by the steps the slot costs. A no-routing part written on a SECOND bead is skipped (E297 Part A, 10-31 17:17: the builder resumed only in_progress pcb-mcgx, launched, stopped) → an ordered list in the waiting bead's notes failed too (17:20: builder saw its in_progress bead's job running, quit in 3 turns, 11 s). Fix (17:25): set the job-waiting bead back to open and put the no-routing bead in_progress (P0) with the ordered list (1 no-routing, 2 poll/read the other bead, 3 launch). Check the last builder step's turns in registry/tokens.jsonl: 3 turns = it quit on a wait. The fix worked half (17:24: rerun done, but the launcher switch p0 -> best in the same Part A was skipped; the handoff did not say so) → at PLAN, rg the file a spec part changes (launcher kinds, picks.json), don't trust "Part A done". 17:27: builder quit again (2 turns, task null) because its own handoff said 'poll; when done read', though the job had written its final board (routed-last 17:29) → when the output files are final, say so in the bead: 'read from <dir> even if --status lags'. Related: [[plan-slot-held-chain-two-jobs]], [[plan-exp-step-note-burns-budget]].
