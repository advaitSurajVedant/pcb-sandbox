# Handoff pcb-bcvs core step 12 (builder), task closed
Result: "no lever", no bundle-core-v3. All numbers informational.
- Part 1 (runs/builder/bundle-core/step12/handoff_loss.md): on NRC2016 and 4_digit_hex the open nets are handed-off nets with zero copper; Freerouting left them open (not a later clean-up stage; not time-capped). Dominant cause B.
- Part 2: yield pass built (router/bundle_core/yielding.py, score_cli.py, `--yield` opt-in, default off; tests/test_bundle_core_yield.py green). On NRC2016 it fired but opens stayed 4 and errors rose 7 -> 46, not kept. 4_digit_hex came out clean in 58 s without it (run-to-run variance; the core itself varies: NRC2016 made 30/32/30, opens 3/9/4).
- Only 2 of 5 gate calls run (the lost boards); v3 not registered. v2 stays the registered version; its Referee screen (word about 11:30-12:00) decides M2/park.
- Lesson: the core's python is the system one (no shapely): anything using eval.* goes through `uv run` subprocess.
Files: scripts/bcvs12_netcopper.py, bcvs12_patch.py.
