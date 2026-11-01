---
name: v8-screen
description: pcb-he3i launched 10-31 18:47 (job e14-js8-r1-20261031-184741); joint-search-v8 on place-v2-rs2; NEXT first-board check, poll, autopsy, verdict E297
metadata:
  type: project
---

Run id joint-search-v8-place-v2-rs2-e14-pin40-r1, commit bac1fc72, --pin-spec runs/referee/pcb-d90n/pin_v40.json, cmd learned_pick --budget-s 300 --k 3, via eval/jobs/place_release.py.
gpu-run needs dangerouslyDisableSandbox (a bare call is refused otherwise). Baseline js5 = e12 run joint-search-v5-place-v2-rs2-e12-pin40-r1 (19/35 clean); v8 runs under e14, so say that release differs.
NEXT: first-board check (error rows, learned_pick failure -> builder bug bead), poll, autopsy on runs/eval/<run>/place-v2-rs2, verdict E297 (+ model card already filled by builder).
