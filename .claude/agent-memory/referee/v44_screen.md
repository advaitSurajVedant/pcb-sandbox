---
name: v44-screen
description: pcb-gw0s v44 (v40 + --dangling-keep-connected) 3-run screen on dev-v2-rs2 under e11 — launched 10-22 19:59, stop check + reader frozen; NEXT poll after run 1 (~22:15)
metadata:
  type: project
---
LAUNCHED 2026-10-22 19:59 (cycle 20261022-193955-c1): job e11-v44-screen-20261022-195944, aa_runs.py
runs/referee/pcb-gw0s/plan.json (e11 worktree 88a24b80, router fbb4e808, CPUs 8-15,24-31, ~2.2 h a run).
Bar = v40's 3 e11 runs: the SAME 45 boards clean in each (no flippers), bar mean .982514; Horticulture unclean in all 3.

Frozen (frozen.sha256), all self-tested on stored v40 rows before any v44 row:
- stop_check.py: needs runs/eval/fr-keepout@v44-e11-r1 (aa_runs copies a run to the main tree only when done; record.json
  is written after each run). action stop -> bare `tools/gpu-run --stop e11-v44-screen-20261022-195944`.
- read_v44.py: stopped mode (no from run 1) or full mode (frozen gain_e11.decide with an e11 bar via a cfg dict).

**Why a new reader:** gain_e11.py's own main() checks the bar as e10 rows (v37); decide() itself is bar-agnostic, so
call decide directly with an e11-identity wrapper instead of copying the tool.
**How to apply:** for a next screen against an e11 bar, copy this pair (stop_check + read) and change constants only.
Related: [[rebar-v37]], [[pin40-move]] (its step 2 still waits for the e12 record and the measuring cap).
