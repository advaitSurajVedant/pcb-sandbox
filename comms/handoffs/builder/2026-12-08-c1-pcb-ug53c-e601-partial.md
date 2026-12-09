# Handoff pcb-ug53c (in progress, deferred) (c1)
- E601 step 2 done, offline. Own numbers, informational.
- Wrote scripts/e601_table.py: builds runs/e601/table.md from runs/e601/rows.jsonl.
  - Partial run: `python3 scripts/e601_table.py` (header PARTIAL, N rows).
  - Final run: `python3 scripts/e601_table.py --final <exit code>` (drops PARTIAL, states exit code).
- Partial table, 30 rows at 20:00: Driverino clean in 3 of 3 whole runs (all kept on icm4).
  No GAIN/NO-GAIN word: the Referee words it.
- "Order match" rule in the script assumes a lower trial value is better. Not checked against router code.
- Job e601-20261208-162236 still running, ETA ~22:30. Check with bare `tools/gpu-run --status e601-20261208-162236`.
- Bead deferred to 2026-12-09T06:45Z. E601 is at step 2 of 3.
- Next (step 3): after the job ends and the E604 launch (pcb-h93uo), run the script with --final, state the exit code, close the bead.
