# Handoff pcb-0748s (E608 pose check, c1, 2026-12-09)
- scripts/e608_pose_check.py -> runs/e608/pose_check.md (moved() v record_layout(), sha column kept).
- Now: SAME 1 (DasBlinkinput), MOVED 0, PENDING 20. Placing is lazy (one pick dir so far), so the stop rule (MOVED >= 3) cannot fire yet. Job not stopped.
- Rerun `uv run python scripts/e608_pose_check.py` each step; any MOVED >= 3 -> stop job, write runs/e608/argv_diff.md.
- ETA: 2 of 105 plan rows done by 14:53; no stable rate; keep ~03:00 12-10.
- Not done: pcb-vacjs (E607 P1), pcb-dq8lt (E609). pcb-0748s left in progress.
- Own numbers informational.
