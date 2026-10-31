# Builder handoff: pcb-pfoo (E284 step 4) and pcb-3xgx (E283 step 3), both closed
E284: job e284full-20261031-105242 RUNNING (9 arms: karabas/srambo/P8000 x off/all/gated, ETA ~1h, karabas budget 3714 s).
- Poll: `tools/gpu-run --status e284full-20261031-105242`; output runs/builder/e284/full/{summary.md,summary.json,<board>/<arm>/}.
- Flags checked via lanes.json (process list hidden by sandbox): srambo all 63 / gated 19 lanes; karabas all 41 / gated 24; P8000 none (no bundles, as expected).
- NEXT (step 5, the read): per arm KiCad unconnected, DRC, a3 weave (span/legs), kept share counted once per wire vs designer (autopsy bundles --designer), run time; apply the GO/STOP in `lab.py exp show E284`.
E283: STOP. Top-half coverage of designer kept mm: ceiling .779, model-mm .725, length .731, plain .637, model-share .662. Ceiling only +0.048 over length, so no ranker can reach +0.10. Files: runs/builder/e283/s2.{md,json}, scripts/e283_rank2.py. The learning bet on bundle ranking has no room left.
