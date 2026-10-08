task: pcb-jko Make eval suite runs start under tools/gpu-run and verify the detached runner   status: partial (step 1 done; step 2 still waiting on the slot)
cycle: 20261008-010844-c1
did:
- bd ready -l role:referee --claim --json returned []. pcb-jko is still in_progress, and pcb-330 is blocked.
- Ran the bare standalone poll `tools/gpu-run --status v5-smoke-20261008-010445` twice (around 01:13). Both times
  it printed "running pid=2670899", out.log was still empty, and there was no "finished exit=N". Following the PLAN,
  I did NOT launch null-smoke.
- Pending check: compared on the first field, registry/pending.txt (fr-keepout@v4) is all in
  scoreboard/evaluated.txt, so there is nothing to evaluate.
- Added a note to the bead. eval/ and scoreboard/ are untouched.
next:
- Poll with the bare call: tools/gpu-run --status v5-smoke-20261008-010445
- When it prints "finished exit=N", type exactly this as the first call (no cd, no tools/q, no chaining):
  tools/gpu-run null-smoke uv run python eval/run_suite.py runs/referee/null-gpurun.json smoke
  Note the job id on pcb-jko and end the session. Step 3 runs in a later session.
- If you get exit 75 again, the slot is still busy: note it and end.
results: none (no run).
