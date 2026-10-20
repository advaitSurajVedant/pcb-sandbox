# Handoff pcb-qfkv (builder, IN PROGRESS, Part A partial, informational)

Done
- router/place/pin_rows.py: apply_rows(placed, out, fixed) (courtyard boxes, retries offsets/slides, skips blocked
  groups) and apply_rows_sub (runs it in /usr/bin/python3, since uv python has no pcbnew).
- router/search/place_search.py: --pin-rows switch (off = unchanged), log["pin_rows"] per state, rowed file kept
  only if P0 passes.
- tests/test_pin_rows_apply.py + fixtures tests/data/pin_rows: switch tests and crowded-board test pass.

Finding
- apply_rows rowed 0 groups on every stored js-v5 r1 state-0 placement tried (Driverino 0/3, VariableGain 0/2,
  LiPo 0/2, Potentiometer 0/4, Thinker 0/2, Weather 0/2): packed layouts block the rows. Matches the early-park
  clause (rowed 0 on 2+ targets) if the job shows the same.

Left (next step)
- test_rows_on_free_board fails: in its helper, pcbnew.LoadBoard returns a SwigPyObject after b.Remove + Save.
  Build the free board another way (e.g. fresh process after saving).
- Write router/search/pinrows_fast.py (copy js7_fast.py, CMD + --pin-rows) and runs/builder/pin-rows-v1/LAUNCH.txt.
- Part B only if some board rows at least 1 group; otherwise report the park numbers to the lead.
- Scratch scripts: scripts/pr_try.py, pr_many.py, pr_dbg.py. Use /usr/bin/python3 for pcbnew.
