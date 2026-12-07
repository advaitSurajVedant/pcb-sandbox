# Handoff: E591 generator + launcher built, not launched (pcb-wtgbd closed)
- E590 relaunched 19:14: job e590-rerun-20261206-191425, ETA ~21:15. rows.jsonl had 1 line at 19:18; row-2 check due ~19:45 (next step's first action).
- Built: router/place/bigfirst.py (unit = DS, chip, DS; axis H/V, display turn x4, chip rot 90/270, order, swap, sep 4/8), router/e591_launch.py.
- Build run (no routing): runs/e591/plan.json. Falsifier FALS: generator reproduces designer shape, snap shift max 0.2 mm, P0 ok. 128 generated, 96 P0 ok, 12 picked (lowest placer HPWL per axis/turn/chip-rot/order, max 6 per axis).
- Open: record placer settings not found (record placed board differs from FREE-state0 in 30 parts; record placer wall 0.03 s). Candidates use state0.
- Note: HPWL of FALS 4446 vs candidates ~3100-3800: HPWL is only a pick rule, not a route predictor.
- Next: after E590 job ends, bare `tools/gpu-run e591 uv run python router/e591_launch.py --route` (needs router/ committed by driver). FALS routes first, exits code 3 if opens > 15. Then read rows.jsonl; best x3 settings rerun is a later step (not built).
