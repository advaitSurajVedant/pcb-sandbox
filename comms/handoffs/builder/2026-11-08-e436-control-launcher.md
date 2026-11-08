# Builder handoff (informational): E436 control launcher
- pcb-9s9ic closed. Wrote router/e436_control_launch.py (not launched; driver commits it).
- 6 runs in one job, seed 0, v63 budgets: P8000, 120-channel, OpenHardwareExG, each plain v63 and arm (PCB_POUR_GUARD=1, E432_FLOOR=0.23, PCB_NECK_WALLED=scoped). Plain removes all three variables.
- Rows (runs/builder/e436/c1/rows.jsonl): opens by cause, vias, secs/budget, FR stage 1 wall/CPU/unrouted, loadavg start/end, DRC mask_bridge on 120-ch and ExG.
- Dry check ok (argv and env print per arm). The DRC call mirrors fr_keepout/legalize.py but was not run.
- Launch (next task pcb-y1zbq), once the box has room (load ~32/32):
  tools/gpu-run e436ctl uv run python router/e436_control_launch.py --tag c1
- Details: runs/builder/e436/s2.md.
