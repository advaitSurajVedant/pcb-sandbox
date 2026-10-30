---
name: v57-v58-screen
description: pcb-s32m E208 v57 + E203 v58 screen launched 10-29 10:02; poll, first-board check, autopsy, verdicts
metadata:
  type: project
---

pcb-s32m claimed; job e14-v57-v58-r1-20261029-100251 (two_runs.py, plans runs/referee/pcb-s32m/plan-v57-r1.json @66a6bc35, plan-v58-r1.json @448eef99; runs fr-keepout@v57-e14-c1, @v58-e14-c1, 8 cpus each side by side).
NEXT: within 1 h open first finished small board in each (results.jsonl, real output); then autopsy both, compare v40 r1/r2 (pcb-yau8/cmp_e190.py as model), watch beast-phat/deskbot/flypi, report runtime_s per arm from pick.json for v58; verdicts E208 (GO: clean>=46, 3 boards clean, free-path opens on Aleste+P8000+ExG+120ch+PSLab <=35, shorts 0) and E203.
Lesson: tools/gpu-run must be alone in its Bash call (no cd/; prefix).
10-29 11:50 check: job running, boards finishing (results.jsonl in runs/wt/e14-v57-r1/runs/eval/..., not runs/eval); v56 job was stopped by referee 09:47 (v58 arms replaced it?). NEXT poll; autopsy+verdicts when done.
10-29 12:10 check: job running, 3/46 boards each arm; nothing to do until done. NEXT poll.
10-29 12:58 check: job running, nothing to do. NEXT poll.
10-29 13:03 check: job running. NEXT poll.
10-29 13:08 check: job running. NEXT poll.
10-29 13:15 check: job running. NEXT poll.
10-29 13:52 check: job running. NEXT poll.
10-29 14:15 check: job running. NEXT poll.
10-29 14:25 check: job running. NEXT poll.
10-29 14:38 check: job running. NEXT poll.
10-29 14:54 check: job running. NEXT poll.
10-29 15:14 check: job running. NEXT poll.
10-29 15:25 check: job running. NEXT poll.
10-29 15:33 check: job running. NEXT poll.
10-29 16:33 check: job running. NEXT poll.
10-29 16:48 check: job running. NEXT poll.
10-29 16:53 check: job running. NEXT poll.
10-29 17:10 check: job running. NEXT poll.
10-29 17:25 check: job running. NEXT poll.
10-29 17:32 check: job running. NEXT poll.
10-29 17:58 check: job running. NEXT poll.
10-29 18:41 check: v57 arm DONE (record-v57-r1.json), v58 at 51/56 boards. NEXT autopsy v57 now, v58 when done, verdicts.
10-29 18:50 E208 v57 verdict FILED no-gain (46=46, free 40>35). v58 at 51/56 still running. NEXT autopsy v58 (runs/referee/pcb-s32m/cmp_v57.py <run>), verdict E203, close pcb-s32m.
