# Handoff: pcb-mrxc 2b-ii, part 1 (cycle 20261015-040054-c1), referee

Stopped at about 68 calls (the plan's stop is 60; item 5 was not reached by call 50), so no request was filed.
All numbers below are informational.

## Done
1. R13: eval/jobs/run_script.py deleted (nothing referenced it).
2. Row fields: cap_rerun, cap_unknown, cap_counted added to run_suite.DETAIL_KEYS and e2e.DETAIL_KEYS, after
   zone_refill; eval/tests/test_w1_cases.py E9_KEYS updated. Three older detail keys
   (track_width_floor_mm, unconnected_partitioned, uuids_assigned; added 10-07 and 10-08) were never stored and stay out.
   New eval/tests/test_caps_e9.py: type_cap, capped_types, cap_split, complete_report (only adds, vsort order), vsort,
   complete_types refuses connectivity types; on the demo board with one short, a tiling gives KiCad's whole-board
   list (complete_types) and its whole-board errors (complete_capped). 9 pass with the keys test (4 s).
3. Release paths, one small board each (runs/referee/pcb-mrxc/s2bii/check_one.py, check_read.py):
   - router: eval.run_suite on dev-v2-rs, pcbench__mechkeys_lfk78-jtag, fr-keepout spec at HEAD: clean, rule_set
     true, required joins 10 of 10, layout present.
   - placement: score_release.py is router-only, and eval/place_suite.py can't be a gpu-run script (package
     imports). New eval/jobs/place_release.py: a fixed entry that runs only eval.place_suite with its own arguments
     (a placer's --cmd runs in a tree at its --commit, so committed code only). The lead should confirm it fits R13
     before step 3 uses it. On place-v2-rs, Photodiode_dethead, grid: P0 ok, T2 1.0, T3 8, not clean.
   - FOUND AND FIXED: e2e.CARRY_EXTS did not carry input.layout.json, so placement rows had no layout numbers.
     Added layout.LAYOUT_SUFFIX; on the rerun (runs/eval/referee-e9-check2) the layout field is there and every other
     number is identical.

## Next (2b-ii part 2, in order)
a. One test line: LAYOUT_SUFFIX and REQUIRED_SUFFIX are in e2e.CARRY_EXTS (beside the DESIGNER_SUFFIX assert in
   test_rs_e9.test_designer_of).
b. Pins in eval/tests/test_p1_release.py: rerun runs/referee/pcb-mrxc/s2bii/pins.py AFTER the last eval/ edit (its
   pins.json is stale for e2e.py). Add E9_FILES (metrics, rulesets, connectivity, layout, refill, refill_pcbnew, and
   tests test_rulesets/connectivity/layout/refill/rs_e9/caps_e9), E9_READER_FILES (run_suite, rs_cases,
   test_w1_cases, jobs/place_release; e2e and place_suite through test_the_hidden_test_path), and eval/suites/rs
   pinned like w1 (2 manifests by blob id, 546 overlay files by the manifests' sha256, 548 in all). The holdout files
   still match their e8 pins. The scoreboard HEAD guard (an e9 form of scoreboard/tools/e8_tree_rule.py) pins
   eval/VERSION too, so it is fixed at the record step.
c. One full eval test run (tools/q), green, after the last eval/ edit.
d. The e9 name request (skill write-rfc, "In short" first).
