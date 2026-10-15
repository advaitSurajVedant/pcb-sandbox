# Handoff: pcb-mrxc 2b-ii, part 2 (cycle 20261015-042205-c1), referee

All numbers informational until e9 is recorded.

## Done (in the order of REVIEW c20261015-040054)
a. eval/tests/test_rs_e9.py::test_designer_of also asserts connectivity.REQUIRED_SUFFIX and layout.LAYOUT_SUFFIX are in
   e2e.CARRY_EXTS.
   Also new (docs, exempt from pins): eval/PROTOCOL.md section 13, e9's rule in one page (suites, rule set, designer
   list and T3, zones, report limit, T2, layout numbers, teardrops, placement path with R14, checks, known limits).
b. eval/tests/test_p1_release.py: E9_FILES (12: metrics replaces e8's; connectivity, layout, refill, refill_pcbnew,
   rulesets + 6 tests new), E9_READER_FILES (6: e2e, place_suite, run_suite, test_w1_cases replace e8's reader pins;
   rs_cases, jobs/place_release new), RS_MANIFESTS + RS_OVERLAY + rs_problems (2 manifests by blob id, 546 overlay
   files by the manifest's sha256, RS_FILES 548). Blob ids from runs/referee/pcb-mrxc/s2bii/pins.py, run after the
   last code edit (pins.json). Green with test_designer_of (q log 20261015-042659-uv-4.log).
c. Full eval test run: tools/q log runs/logs/20261015-042707-uv-5.log, started 04:27:07. RESULT: FILL.
   Start vs newest eval/ mtime: runs/referee/pcb-mrxc/s2bii2/mtimes.py <log> -> mtimes.json. RESULT: FILL.
d. Request: comms/rfc/2026-10-15-e9-release.md ("In short" first; names only e8 and e9, so the review tool's
   release_in sets e9). FILL: filed or withheld.

## Next (step 3, after eval/VERSION reads e9)
1. Release commit = the commit that holds this step's eval/ (check `git log -1 -- eval/tests/test_p1_release.py`);
   RELEASES lines: e9, dev-v2-rs, place-v2-rs (<release commit> <approval commit> comms/rfc/2026-10-15-e9-release.md).
   Launch the six runs BEFORE the RELEASES edit (lesson e7 step 2).
2. Tree guard: an e9 form of scoreboard/tools/e8_tree_rule.py (pins eval/VERSION).
3. Six runs, one each: v21, v23, v25 on dev-v2-rs (score_release.py); grid, placement-v4, joint-search-v2 on
   place-v2-rs via eval/jobs/place_release.py with each candidate's registered --cmd at its commit (R14).
4. Tables per suite: clean per size band, mean T2, counted errors.
