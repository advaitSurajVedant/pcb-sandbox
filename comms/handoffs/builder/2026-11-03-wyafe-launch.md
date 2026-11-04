# Builder handoff (informational): pcb-wyafe (closed)
## Result
- Launched `tools/gpu-run e331 uv run python router/e331_job.py` -> job e331-20261103-232709 (started 23:27).
- At first check: running, heartbeat ok, log shows "grid runs=16 procs<=11 full={'PSLab': 2034, '120ch': 1494}"; runs/builder/e329/U exists (log.json, fr-work); runs/builder/e331/{grid,check} exist.
- Did not wait the planned 2 min; confirm both arms stay alive when polling.
- E329 step 3 and E331 step 2 logged with the job id.
## Next step
- Poll `tools/gpu-run --status e331-20261103-232709` (gpu-run must be the first word of its own Bash call).
- Due ~3 h: pcb-xx3iy (E329 vs T 125 / C 46 opens, 0 shorts, side-by-side >= 17000 mm) and pcb-fd4qp (E331 grid, picks.json, full runs vs PSLab <17, 120ch <12).
- Do not launch e329_run alone; the job carries it. Grid shorts are null (autopsy has none): score shorts separately.
