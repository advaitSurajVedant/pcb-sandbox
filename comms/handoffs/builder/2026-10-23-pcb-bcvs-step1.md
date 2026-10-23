# Handoff pcb-bcvs core step 1 (builder)
Done: router/bundle_core/ (model, ribbons, corridor, draw, write, core, __main__) on top of the fr_keepout grid/groups/lanes; tests/test_bundle_core_model.py (5 pass); scripts/bundle_core_step1.py runs core + DRC per board. Table: runs/builder/bundle-core/step1/table.md. 10 small/medium boards: 0 new DRC errors on core copper (informational).
Found: stacked footprints (two nets on one pad centre) caused a short; now skipped (left to Freerouting). Coverage is tiny (1-7 conns/board): `dropped_stub` (pad-to-lane stubs illegal) dominates, ribbons are drawn only where both ends are on one layer.
Next (task pcb-bcvs stays in progress, step 2): via blocks, move order (1c), hand-off to Freerouting with core wires fixed, end-to-end `python -m router.bundle_core in out budget seed`. Raising stub success is the main lever for coverage.
Note: scripts need /usr/bin/python3 (pcbnew).
