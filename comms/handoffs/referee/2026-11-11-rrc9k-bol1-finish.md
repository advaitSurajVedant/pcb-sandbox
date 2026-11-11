# Handoff: pcb-rrc9k (E450, block-one-layer-v1 screen) IN PROGRESS
- Job e14-bol1-r1 died exit 137; 51/56 boards in runs/wt/e14-bol1/runs/eval/block-one-layer@v1-e14-c1/dev-v2-rs2/results.jsonl, no record. Memory now fine (53 GB free).
- Missing 5: pwm-2420-lus, rotorcontrol_nanomount, srambo_1, tiny-8088_Computer, wavegen_waveform-generator.
- aa_runs.py cannot resume, so: runs/referee/pcb-rrc9k/plan5.json (mk5.py), run id block-one-layer@v1-e14-c1m, worktree runs/wt/e14-bol1m, router 9f2e41516, release 8bc4ec12. Dry-run passes.
- Edit: eval/jobs/aa_runs.py suite_boards falls back to eval/suites/rs/<suite>/<suite>.json (subset runs on rs suites failed "boards not in the suite"). Not committed; gpu-run refuses until the driver commits it.
- NEXT: bare `tools/gpu-run e14-bol1m-r1 uv run python eval/jobs/aa_runs.py runs/referee/pcb-rrc9k/plan5.json`; poll; merge the 5 rows with the 51 into one c1 run (dev-v2-rs2); autopsy; compare with v63 c1-c3 (cmp.py in runs/referee/pcb-3lrjp), report karabas-nano via/wires opens; verdict E450; evaluated.txt line; then pcb-dwv5u (v68).
