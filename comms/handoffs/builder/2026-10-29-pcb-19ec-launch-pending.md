# pcb-19ec (E222 step 1): profiling code in place, replay job not launched yet (task left in progress)
- Why not launched: tools/gpu-run only runs code as committed, and I may not commit; background runs are blocked. The driver commits this step, so the job can start next step.
- Added (uncommitted until driver): per-call timers in router/fr_keepout/pour.py (`pour.TIMES`: pcbnew layers/zone calls, refill, drc, each [count, seconds]; no behavior change) and router/e222_replay.py (replays only power_pour from a pre-pour snapshot, writes info.json with timing).
- Aleste snapshot to replay: runs/e143/v40x2/pcbench__Aleste-520EX_aleste/stages/09-retry.kicad_pcb (pour was 868 s there; input.kicad_pcb beside it).
- Next step, first command, run alone (no `cd`, no prefix):
  tools/gpu-run e222-aleste-old uv run python router/e222_replay.py runs/e143/v40x2/pcbench__Aleste-520EX_aleste/stages/09-retry.kicad_pcb runs/e143/v40x2/pcbench__Aleste-520EX_aleste/input.kicad_pcb runs/builder/e222/aleste-old
  Poll with tools/gpu-run --status <id>. Also pick 2 other dev-v2 boards with pours (runs/**/stages/09-retry + 10-pour pairs).
- Suspected cost (to confirm from TIMES): each trial = pcbnew load+save of a 2.7 MB board + full refill + full DRC, tried per open net per layer, one after another. Fix candidates: try all nets in one batch then drop the failing ones (as stitch.py does), and skip layers by cheap checks. Same pours required (zone count, filled area within 1%).
- Step counted: E222 step 1 of 2 used (note recorded).
