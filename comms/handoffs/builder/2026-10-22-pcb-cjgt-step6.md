# Handoff: pcb-cjgt (tidy-small-v1) step 6, builder, 2026-10-22
Status: IN PROGRESS (step 7 next). All numbers are the builder's, informational.

## Done
- Scored the ON run (33 boards) with scripts/tidy_small_score.py (needs `uv run python`).
- SUBMIT RULE as written FAILS, nothing registered:
  - (a) 4_digit_hex_display and the Horticulture control are unclean ON. The switch skipped both (pads>120), so this is run-to-run spread.
  - (b) only 1 of 8 targets (nanomount, 2->0 vias) kept the second pass. 4 targets were never tried (gate counted designer-own errors). ServoPCB 5 vs 4 is first-pass noise.
  - (d) controls log only "skipped pads>120".
- Gate fixed in router/fr_keepout/__main__.py (_via2_ok, _via2_keep): first pass qualifies on (open, short) = (0,0); second kept if (0,0), errors <= first, fewer vias. tests/test_via2.py passes.
- Report: runs/builder/tidy-small-v1/step4/table.md, ESPLux_Board and kitspace_PIS renders (ON = first pass, both were skipped).
- Scripts: scripts/tidy_v1_table.py, scripts/tidy_v1_renders.py.

## Next (step 7)
- Once the driver has committed router/learn/tidy_v1_job2.py (11 skipped boards + 2 controls, out dir step7/on), launch it bare and alone:
  `tools/gpu-run tidy-v1-fix python3 router/learn/tidy_v1_job2.py`.
- Confirm `tools/gpu-run --status`, append the job id to the bd notes, then `bd update pcb-cjgt --status deferred`.
- Step 8: read the job. Reuse step4 rows for the 15 boards the gate did not change. Apply the SUBMIT RULE to all 26 small boards. Read the park clause there.
