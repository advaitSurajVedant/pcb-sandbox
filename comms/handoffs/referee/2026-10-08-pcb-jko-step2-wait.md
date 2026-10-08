task: pcb-jko Make eval suite runs start under tools/gpu-run and verify the detached runner   status: partial (step 1 done; step 2 blocked on slot)
did:
- Cycle 20261008-010220-c1: bd ready -l role:referee returned [] (pcb-jko is already in_progress; pcb-330 is blocked).
- Step 2 launch, typed bare as planned:
  tools/gpu-run null-smoke uv run python eval/run_suite.py runs/referee/null-gpurun.json smoke
  -> exit 75 "1 job(s) already running". The slot holder is the builder's v5-smoke-20261008-010445 (pid 2670899,
  router/run_smoke.py router/candidates/fr-keepout.json smoke --skip-gate). At 01:05 it was running and out.log was
  still empty.
- Added the job id and the exit 75 to the pcb-jko notes. Nothing was launched, and eval/ is untouched.
- Pending check: every id in registry/pending.txt is in scoreboard/evaluated.txt, compared on the first field
  (fr-keepout@v4 60a3d61 was scored in pcb-boa). Nothing to evaluate. pcb-330 waits for fr-keepout@v5.
results: none (no run).
files: this handoff only. runs/referee/null-gpurun.json is still present (untracked, id null-router-gpurun).
next: step 2 again (next session). First run tools/gpu-run --status v5-smoke-20261008-010445. Once it has an
  exit_code, launch with the same bare command as the first call, put the new job id on pcb-jko and end the session.
  Step 3 (a later session) is unchanged; see comms/handoffs/referee/2026-10-08-pcb-jko.md.
  Keep slot order in mind: the builder's coldfire+video reps come after null-smoke.
