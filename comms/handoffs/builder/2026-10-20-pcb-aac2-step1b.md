# Handoff: pcb-aac2 step 1b (in progress)
Done (no job): router/fr_keepout/budget_fast.py is now argparse-strict (unknown arg -> exit 2) and has opt-in
`--fr-version 2.4.1|2.5.0` (sets PCB_FREEROUTING_VERSION). Tests in tests/test_budget_fast.py pass.
Smoke mppt-2420 at 120 s with 2.5.0: log names Freerouting v2.5.0; 10 opens, 6 errors (informational).
Left: launch runs/builder/pcb-aac2/LAUNCH.txt as ONE bare tools/gpu-run call (first check
`tools/gpu-run --status` shows no builder job), append the job id to notes, set deferred. Then step 3 table.
