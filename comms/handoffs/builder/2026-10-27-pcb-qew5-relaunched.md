# pcb-qew5: E161 relaunch started (step 5 of 6)
Launched `tools/gpu-run e161b uv run python router/e161b_launch.py --jobs runs/builder/e161/jobs4.json 4`
-> job e161b-20261027-030803, started 10:08Z, 4 at once (PSLab, 120-channel, both ways).
Alive check: child logs under runs/e143/e161b-e161/ were growing, no early exits.
Task pcb-qew5 closed. Not done: v40_errtypes.json (optional).
Next: pcb-sn0j (the read, step 6, last of the budget) is deferred to 10:53Z. Poll
`tools/gpu-run --status e161b-20261027-030803`; the job takes about 40 min.
GO bar: at most 46 (PSLab) and 45 (120-channel) open, fewer than v40 at double time,
0 shorts, no more rule errors than the plain router; DRC counted under the board's own rules.
