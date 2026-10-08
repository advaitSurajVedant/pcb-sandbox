task: pcb-jko Make eval suite runs start under tools/gpu-run and verify the detached runner   status: partial (step 2 done; step 3 next)
cycle: 20261008-011633-c1
did:
- `bd ready --claim` picked P1 pcb-330. The plan order is null-smoke (pcb-jko) first, so I released pcb-330 and claimed pcb-jko.
- Launched bare: `tools/gpu-run null-smoke uv run python eval/run_suite.py runs/referee/null-gpurun.json smoke`
  -> job null-smoke-20261008-012000, pid 2692991, log runs/jobs/null-smoke-20261008-012000/out.log. The job id is noted on pcb-jko.
- registry/pending.txt now lists fr-keepout@v5 (router commit 814e00c). It is not in evaluated.txt yet, and the slot is
  busy, so v5-score was NOT launched. The exact launch command is noted on pcb-330.
- eval/ and scoreboard/ are untouched (the job reads the live tree).
next:
- Step 3 (pcb-jko): bare `tools/gpu-run --status null-smoke-20261008-012000`. Once it prints "finished exit=0", compare
  runs/eval/null-router-gpurun/smoke/summary.json per-board T0..T2 with runs/eval/null-router/smoke/summary.json and
  scoreboard/reports/2026-10-07-smoke-v1-baselines.md, then close pcb-jko with the job id, exit_code and match yes/no.
- Then pcb-330. Type this bare as its own call: `tools/gpu-run v5-score uv run python eval/jobs/score_release.py --spec
  router/candidates/fr-keepout.json --suite smoke --candidate-version 5 --router-commit 814e00c --stem
  2026-10-08-smoke-v1-fr-keepout-v5`. Note the id and end. A later session polls it and writes the report with --report-only.
results: none yet (the job is running).
