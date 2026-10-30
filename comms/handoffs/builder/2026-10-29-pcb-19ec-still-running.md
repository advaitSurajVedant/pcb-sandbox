# pcb-19ec (E222): replay job still running, nothing changed this step
- Job e222-aleste-old-20261029-191916 still running (about 20 min total). No TIMES yet.
- Code is router/fr_keepout/pour.py (power_pour loop, lines 90-119) + pour_pcbnew.py. Sequential accept depends on the
  current board, so batching all nets changes results: measure TIMES first (pcbnew_layers/pcbnew_zone/refill/drc), then
  cut the dominant part (e.g. one pcbnew call for all layers lists; skip DRC when refill adds nothing).
- Next: poll tools/gpu-run --status <id>, read runs/builder/e222/aleste-old/info.json pour.TIMES, then implement.
