# Handoff pcb-q9b90 step 2 (c1), task still in progress
- Wrote router/e599_pick_check.py (pick-mode launcher). Dry run OK on ThinkerShield (20 s search and route budgets), scratch output removed.
- Pick mode = place_search.search(pair, copper_contact, v4, wide, trial v21, 300 s) = record argv + --copper-contact. v74 routes only the returned layout.
- Searches: 3 on WeatherSpot, Driverino, rgb-strip; 1 on Thinker, bee-light, fan_controller. Each distinct sha is routed: 1 run if equal to record, else 3.
- Rows: runs/e599/pick_check.jsonl (search rows with variant, sha, same_sha; route rows with opens, shorts, drc, route_s, causes). Resumable.
- Job e599-20261208-072401 still running (13 rows at 08:13). Not touched.
- Next: when e599 has ended, launch `tools/gpu-run e599-pick uv run python router/e599_pick_check.py` (bare, no pipes), poll in a later step. Est. about 1 h.
- Then E579 (pcb-7qpz8): router/e579_e2e_launch.py, one job.
- Caveat: dry run was routed while e599 was running, so its 75 opens (20 s budget) mean nothing.
