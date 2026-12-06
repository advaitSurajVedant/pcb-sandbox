---
name: v10-e2e-screen
description: pcb-ugt1n E575 v10 (v74 e2e) vs explicit v40 baseline on kept layouts; launched 12-05 21:05
metadata:
  type: project
---
Kept layouts = placer cmd runs/referee/pcb-ugt1n/keep.py (copies v5 e12 placed.kicad_pcb), --commit 6303c4b7f, pin specs data/e575_pin_v74.json / runs/referee/pcb-ugt1n/pin_v40.json (v9 meta pin, e14).
Job 1 ugt1n-v10-r1-20261205-210553 (run joint-search-v10-place-v2-rs2-e14-pin74-r1, jobs 2, cpus 8-11,24-27).
NEXT: when it ends, launch BARE (one referee job at a time; no pipes): same cmd with run id joint-search-v9keep-place-v2-rs2-e14-pin40-r1, --pin-spec runs/referee/pcb-ugt1n/pin_v40.json, same cpus/jobs. Then compare, autopsy, report, evaluated.txt line, E575 verdict.
