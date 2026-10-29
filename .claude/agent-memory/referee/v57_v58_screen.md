---
name: v57-v58-screen
description: pcb-s32m E208 v57 + E203 v58 screen launched 10-29 10:02; poll, first-board check, autopsy, verdicts
metadata:
  type: project
---

pcb-s32m claimed; job e14-v57-v58-r1-20261029-100251 (two_runs.py, plans runs/referee/pcb-s32m/plan-v57-r1.json @66a6bc35, plan-v58-r1.json @448eef99; runs fr-keepout@v57-e14-c1, @v58-e14-c1, 8 cpus each side by side).
NEXT: within 1 h open first finished small board in each (results.jsonl, real output); then autopsy both, compare v40 r1/r2 (pcb-yau8/cmp_e190.py as model), watch beast-phat/deskbot/flypi, report runtime_s per arm from pick.json for v58; verdicts E208 (GO: clean>=46, 3 boards clean, free-path opens on Aleste+P8000+ExG+120ch+PSLab <=35, shorts 0) and E203.
Lesson: tools/gpu-run must be alone in its Bash call (no cd/; prefix).
