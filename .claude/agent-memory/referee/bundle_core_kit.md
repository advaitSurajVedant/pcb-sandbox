---
name: bundle-core-kit
description: pcb-yca1 bundle-core screens CLOSED 10-23 11:57: v1 NO (42 clean), v2 NO (35 clean, stopped after r1 by (a)+(b)); no v3; reuse = move v2 state to v2/ first
metadata:
  type: project
---
Kit in runs/referee/pcb-yca1/ (make_plan, stop_check, read_core, req_list, m2_baseline, v1_v2_m2; frozen.sha256; FIXES.md).
v1 (a43e6a07): stopped 08:05 by rule (a); r1 clean 42 (25/10/7) vs 45; share .600. State archived in v1/.
v2 (00ad2c8f): job e11-bc2-screen-20261023-080644, r1 took 08:06-11:42; stopped 11:54 by (a) 10 lost + (b) 0 gained;
r1 clean 35 (25/8/2); share .714; M2 below v40 min 1/17, large clean 2 vs 8; vs v1 on large: fewer 3, more 11.
evaluated.txt "bundle-core@v2 00ad2c8 no". Bead closed (lead PLAN c20261023-114219-c1: no v3 exists).

**Why:** the kit's state files (cfg.json, plan.json, job.txt, record.json, stop_check.json) are write-once at FIXED
paths, so reusing the kit for version N+1 needs v<N>'s state moved to v<N>/ first (tools untouched, FIXES.md entry).
After the move, rewrite frozen.sha256 = tool lines + the new version's state lines.
**How to apply:** a v3 registered = reopen pcb-yca1, move v2 state to v2/, `make_plan.py plan 3 <sha>`, gate, launch.
Read step: frozen check, stop_check.py, bare `tools/gpu-run --stop <job>`, read_core.py + req_list.py, evaluated line,
--append-notes. A frozen read with mode stopped needs the job's status to read "stopped" first. No M1/M2 word from
the Referee. Kit is e11 only: an e12 main tree = record e12 first, then a NEW kit. Rows hold no net names.
Related: [[v46-screen]], [[pin40-move]].
