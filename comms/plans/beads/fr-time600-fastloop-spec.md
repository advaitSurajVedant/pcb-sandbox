Line fr-time600 (router line for dev-v2 at 600 s a board; the owner's answer (a), 2026-10-20; ledger
comms/plans/methods.md). Window step 1-3 of 6. Informational: only Referee numbers count.

Goal: find what Router v34 (the provisional champion, its registered command with its 6 switches) does with 600 s
on the boards it leaves unclean at 300 s, so the line's first change (candidate fr-time600-v1) targets what is
still unclean at 600 s.

Inputs
- The 13 dev-v2 boards not clean in every v34 run (11 large, hm-mod-rpi-rtc, mearm-base) and the 6 large boards
  clean in all 3: scoreboard/reports/e9-dev-v34-confirm.md. Use the 13 plus 5 of the 6 clean large boards.
- v34's stored 300 s runs: runs/eval/fr-keepout@v34-e9-r1, -r2, -r3 (one folder per board: candidate.log,
  summary/rows); v34's command: the registry entry the confirm report names.
- Model script: router/fr_keepout/regions_fast.py (v34's command, 300 s fixed, each output scored by the e9 scorer
  into one JSONL row). eval/run_suite.py run_one(spec, case, seed, budget_s, root) takes the budget as a parameter.

Steps
1. Write the fast loop with a --budget-s option (default 300) and v34's command alone (no --fr-regions): a new
   router/fr_keepout/budget_fast.py or regions_fast.py extended. Test it with --budget-s 60 on one small board in
   one call (row written, scorer ran). The step ends; the driver commits it.
2. Launch it with tools/gpu-run as a bare command (nothing chained before or after it in the call), --budget-s 600,
   the 18 boards, at most 6 workers, pinned to CPUs 0-7,16-23 inside the script. Write the job id in the task notes
   (bd update <id> --append-notes "waits for job <id>") and leave the task in_progress. Poll in a later step.
3. When the job has ENDED: runs/builder/<this id>/table.md and table.json, per board: clean or not at 300 s (each of
   the 3 stored runs) and at 600 s; opens and errors; seconds per stage (from candidate.log); Freerouting's open
   count at the start, after each pass and at the end. Then split the boards still unclean at 600 s: time-bound
   (count still falling when Freerouting stopped), space-bound (flat over its last 2 passes), error-bound (all
   connected, DRC errors left). Name the largest cluster and ONE change for fr-time600-v1 that targets it, in the
   task notes. Run card in registry/runs/ (registry/SCHEMA.md).

Pre-set early park (the lead applies it at REVIEW): 0 of the 11 large boards clean at 600 s AND none time-bound at
its end. Clean boards at 600 s here are v34's (the release's), not a version's gain.
Done when: step 3's table, cluster and named change are written. Budget: 3 builder steps; the job about 40 min.
Do not register a candidate in this task.
