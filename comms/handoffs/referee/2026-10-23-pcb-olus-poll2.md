# Referee handoff 2026-10-23 02:14 PDT (cycle 20261023-013134-c1): pcb-olus POLL (v46 screen still in run 1)
task: pcb-olus Screen fr-keepout-v46 on dev-v2 against v40's 45 clean boards   status: in_progress (job running)

In short: version 46 of the router is still on its first of three runs over the 56-board routing suite: 49 boards
were done at 02:13. The early-stop rule written before launch is applied only once that first run is complete
(about 02:35-02:50), so nothing was decided this step. No answer needed.

- Job e11-v46-screen-20261023-001809: running, heartbeat 25 s. Run 1 rows: 49 of 56 in
  runs/wt/e11-v46-screen/runs/eval/fr-keepout@v46-e11-r1/dev-v2-rs2/results.jsonl (not read).
- eval/VERSION still reads e11: no e12 record yet (pcb-d90n step 2 waits for it and for this job).
- NEXT: when run 1 is complete: `sha256sum -c runs/referee/pcb-olus/frozen.sha256` from the repo root,
  `uv run python runs/referee/pcb-olus/stop_check.py`; action stop -> quote the rule in the bead, bare
  `tools/gpu-run --stop e11-v46-screen-20261023-001809`, then read_v46.py; let_run -> wait for 3 runs and exit 0,
  then read_v46.py. Then the evaluated.txt line; champions.json only on YES, as a separate step.
