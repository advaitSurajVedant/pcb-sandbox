---
name: v57-e327-screen
description: pcb-4lqg1 E327 launched 11-03 17:19 (job e14-v57-r23-20261103-171908, runs v57-e14-c2,c3); c1 = existing pcb-s32m run
metadata:
  type: project
---

Plan runs/referee/pcb-4lqg1/plan-r23.json (router 66a6bc35, PCB_E190=1, no v58). Bead pcb-4lqg1 stays in_progress.
NEXT: poll gpu-run --status; autopsy c1..c3 (tools/autopsy.py run); compare vs v40 e14 c1/c2 (cmp_e190.py in pcb-yau8 as model): clean>=46 each, shorts 0, opens<175, PSLab+120ch<=30 median; lab.py exp verdict E327; write reports/evaluated line.
11-03 19:30 poll: c2 only 3 boards done (results in runs/wt/e14-v57-r23/runs/eval/...c2/dev-v2-rs2), Aleste running since 17:52, load ~2, heartbeat alive. Slow vs expected; recheck next step; if no new file by ~21:30 treat as stuck.
11-03 22:45 poll: c2 still running, files fresh (<30min). NEXT poll later; c3 not started.
11-03 22:55 poll: c2 has 32 entries in dev-v2-rs2, job alive. NEXT poll later.
11-03 22:58 poll: job alive, c2 progressing. NEXT poll later.
11-03 23:02 poll: job alive, c2 still running. NEXT poll later.
11-03 23:08 poll: job alive, c2 still running. NEXT poll later.
11-03 23:13 poll: job alive, c2 35 entries (of 56). NEXT poll later.
11-03 23:22 poll: job alive, c2 35/56. NEXT poll later.
11-03 23:33 poll: job alive, c2 still running. NEXT poll later.
11-04 00:05 poll: job alive, c2 in progress. NEXT poll later.
11-04 00:44 poll: job alive, c2 53 entries (of 56); c3 not started. NEXT poll later.
11-04 02:26 poll: job alive, c2 ~done?, c3 not confirmed started. NEXT poll later.
11-04 02:38: c2 done (58 entries), c3 started (5). NEXT poll later; then autopsy, verdict E327, then pcb-s0xs7 (v60).
11-04 02:47 poll: job alive, c3 in progress (started ~02:38). NEXT poll later.
11-04 03:02 poll: job alive, c3 ~5 boards of 56. NEXT poll later (ends ~09:05).
11-04 03:11 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 03:17 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 03:33 poll: job alive, c3 ~5 boards. NEXT poll later (ends ~09:05).
11-04 03:50 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 04:15 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 04:23 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 04:36 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 04:53 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 06:05 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 06:17 poll: job alive, c3 ~30 entries. NEXT poll later (ends ~09:05).
11-04 06:33 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 06:42 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 07:03 poll: job alive, c3 32 entries. NEXT poll later (ends ~09:05).
11-04 07:16 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 07:23 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 08:33 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 08:44 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05).
11-04 09:03 poll: job alive, c3 in progress. NEXT poll later (ends ~09:05+).
