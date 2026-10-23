---
name: bundle-core-kit
description: pcb-yca1 bundle-core screens: v1 CLOSED 10-23 08:05 (stopped after r1 by rule (a), line_gain no); v2 screen LAUNCHED 08:06 (e11-bc2-screen-20261023-080644); NEXT stop check after v2 r1
metadata:
  type: project
---
Kit in runs/referee/pcb-yca1/ (make_plan, stop_check, read_core, req_list, m2_baseline; frozen.sha256; FIXES.md).
v1 (a43e6a07): job e11-bc1-screen-20261023-044108, r1 took 04:41-~07:50 (3 h+); stopped 08:05 by rule (a), 4 bar
boards lost; r1 clean 42 (25/10/7) vs 45; share .600; report scoreboard/reports/e11-screen-dev-v2-bundle-core-v1.*;
evaluated.txt "bundle-core@v1 a43e6a0 no". v1 state files archived in v1/.
v2 (00ad2c8f): job e11-bc2-screen-20261023-080644 launched 08:06 PDT, gate clean (no waiver). r1 expected ~11:30-12:00.
Poll 08:38: running, r1 not landed. Lead PLAN 10-23 08:11: v3 pending at v2's read = screen v3 next, pcb-d90n after;
builder step 12 (2661b2a9) registered nothing, so v3 may never come.

**Why:** the kit's state files (cfg.json, plan.json, job.txt, record.json, stop_check.json) are write-once at FIXED
paths, so reusing the kit for version N+1 needs v<N>'s state moved to v<N>/ first (tools untouched, FIXES.md entry).
After the move, rewrite frozen.sha256 = tool lines + the new version's state lines.
**How to apply:** poll step: from the root `sha256sum -c runs/referee/pcb-yca1/frozen.sha256`, one gpu-run --status;
once runs/eval/bundle-core@v2-e11-r1/dev-v2-rs2 exists: stop_check.py, bare `tools/gpu-run --stop <job>` on stop,
read_core.py + req_list.py, evaluated.txt "<id> <7-char sha> <verdict>", bead note via --append-notes. The lead wants
v2's r1 read (M2 table) even when the stop rule stops it. No M1/M2 word from the Referee. Kit is e11 only: an e12
main tree = record e12 first, then a NEW kit. Rows hold no net names.
Related: [[v46-screen]], [[pin40-move]].
