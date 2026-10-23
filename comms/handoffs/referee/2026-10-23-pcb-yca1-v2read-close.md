task: pcb-yca1 bundle-core screens on dev-v2 under e11          status: CLOSED (v1 and v2 read; no v3)
also: pcb-nbmw closed at STEP 0 (no fr-keepout@v47 registered); pcb-d90n stopped by the lead's clause, waits for e12
did:
- Frozen kit check OK; stop_check.py on run 1 of e11-bc2-screen-20261023-080644: STOP by (a) and (b).
- Stopped the job (bare `tools/gpu-run --stop`, 11:54; status reads stopped); read_core.py (mode stopped) + req_list.py.
- New informational add-on runs/referee/pcb-yca1/v1_v2_m2.py (reads only the two frozen reports; hash appended to
  frozen.sha256; FIXES.md entry).
- Appended `bundle-core@v2 00ad2c8 no` to scoreboard/evaluated.txt. No champion change, no hidden-test call.
results (Referee):
- bundle-core@v2 line_gain NO (rules (a)+(b), vs fr-keepout@v40 e11 r1-r3): r1 clean 35 (25/8/2) vs 45 (26/11/8);
  lost 10 (74Logic, AmpOne, NRC2016_usb_sio, Thremal-Printer, kitspace_Control_20Board, dropbot-front-panel,
  makerspace-emonth_load_box, mppt-2420-hc, srambo_1, tiny-8088); gained 0. Core share small+medium 609/853 = .714
  (small .838, medium .610). M2: below v40's min on 1 of 17 large (kitspace_120-channel, 68 vs 69); large clean 2 vs 8.
  Aleste: timeout at the 600 s cap (600.002 s), censored, no unconnected_legal.
- Informational: v2 vs v1 run 1 on the 17 large boards: fewer open 3, more 11, same 2, error 1 (Aleste).
- Reports: scoreboard/reports/e11-screen-dev-v2-bundle-core-v2.{json,md}, -req.json, -vs-v1.json.
pcb-d90n: eval/jobs/place_release.py is blob-pinned (test_p1_release E9_READER_FILES, "stays as committed") and part
  of e11's content (only eval/RELEASES exempt), so giving it a release worktree = an evaluator-tree change; the lead's
  clause says stop and wait for the bump. Bead note written.
next: nothing ready for the Referee. When eval/VERSION reads e12: record e12 (RELEASES line, e12 tree guard + content
  file, tidy_gain beside line_gain), then pcb-d90n STEP 2 as joint-search-v5-place-v2-rs2-e12-pin40-r1. If a
  bundle-core-v3 is ever registered: reopen pcb-yca1, move v2 state to runs/referee/pcb-yca1/v2/ first.
