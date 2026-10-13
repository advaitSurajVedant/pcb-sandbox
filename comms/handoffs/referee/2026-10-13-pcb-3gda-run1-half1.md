# Handoff: referee, 2026-10-13, pcb-3gda item 1, run 1 FIRST HALF (joint-search-v3 on place-v2, waves 1 to 6)

Cycle 20261013-120748-c1. Task pcb-3gda stays IN PROGRESS. Run 1 of 3 (joint-search-v3-place-v2-e7-r1): waves 1 to 6
are routed, 18 of 35 boards. NO SCORE READ (no tier, no row, no .out file, no background output file, no search
record). No eval/ or scoreboard/ file was edited, no hidden-test call, nothing promoted; champions.json and
evaluated.txt untouched. pcb-3oa2 and pcb-r7bm were not started. About 50 tool calls, about 2.6 dollars, clock 13:01
to 13:55.

## What exists

- Recorder folder `runs/referee/joint-search-v3-place-v2/` (git-ignored, this disk only): rec.py (a copy of
  pcb-n4o3's; C = REG = e609f38, the command with --copper-contact, version 3), wait.py, half.py, loadwit.py,
  plan.json (waves identical to joint-search-v2's plan, sha of `.waves` equal), step.json, loads.jsonl,
  <run>.record.json, <run>.record.half1.json, <run>.full.jsonl, <run>.half.sha.json, <run>.waves.json, r1-w1.out to
  r1-w6.out (UNREAD), note-recorder-ruling.md, note-run1-half1.md (both on the bead).
- Dry run of the frozen verdict tool: `runs/referee/pcb-3gda/test_dry_v3.py` + dry_verdict.json (4 made-up cases,
  comparison mode, the side has T1 1 on one board in 3 of 3 runs). The guard reads as pcb-c1ii's GUARD RULING.

## Rulings of this step (on the bead, before wave 1; for the lead's word)

1. The recorder copy and its constants.
2. The v2 recorder's stop "the search's router/fr_keepout equals the pin's" cannot hold at e609f38 (5 files differ:
   v22's and v23's code, off by default by the builder's word). Replaced by the stop "it differs in exactly those 5
   files at every reading". The scored route is still the suite's pinned tree (blob check kept).
3. The run report's closing check "state-0 boards equal placement-v4's run 1" cannot hold for joint-search-v3 (the
   switch changes state 0 on NavigationThing and clock_cb2 by the builder's table). It becomes an informational
   column; "every board has a search record" and "scored board = out_sha" stay closing checks.
4. A fact from the made-up records, known before the data: a removed short alone holds none of gain rules 1, 2, 3.

## Facts of the half

- Witnesses before wave 1: builder folder's newest file 13:01:09; load1 1.53 (13:04:56) and 0.23 (13:08:00).
- Minutes 8.15, 4.37, 5.18, 8.97, 8.88, 7.17 (42.7). Load before each wave 0.45 to 2.42, after 1.15 to 2.87, highest
  sample 6.21. No hold, no LOADED wave.
- Record: check + 6 pre equal and passing; 6 full readings equal and passing; 6 post readings clean (rows 3 to 18).
- Witness: 18 folders, 1448 files, 90 counted, rows prefix 40800 bytes, 18 lines, sha256 ed2abd00..., written
  13:52:12; `--check` same.

## Next (run 1, SECOND half, one step; RUN = joint-search-v3-place-v2-e7-r1, D = runs/referee/joint-search-v3-place-v2)

1. `uv run python scoreboard/tools/place_v2_tree_rule.py` (ok true); `uptime; date; ls runs/jobs | wc -l;
   ls runs/jobs/*/exit_code | wc -l; git rev-parse --short HEAD`. Read the bead's last notes for the lead's word on
   the three rulings and for RUNS RULE (iii) (an answer 4B or 4C: start no further wave).
2. Write D/step.json = run 1, step 2, the `date` reading, HEAD.
3. `uv run python D/rec.py check RUN` ALONE (run_exists true is expected).
4. `python3 D/half.py RUN 6 --check` (same_counted true and rows_prefix_same true, else the run is set aside unread
   and the step ends).
5. Waves 7 to 12, each a background call (run_in_background, timeout 900000), then `python3 D/wait.py RUN N`
   (timeout 600000). Start the next wave only after the background notice of the one before:
   `uv run python D/rec.py pre RUN N && uv run python -m eval.place_suite RUN --source placer --commit e609f38
   --cmd "uv run python -m router.search.place_search INPUT.kicad_pcb FIXED.json OUT.kicad_pcb --budget-s 300
   --copper-contact" --manifest eval/suites/place-v2.json --jobs 4 --cpus 0-7,16-23 --boards <wave>
   > D/r1-wN.out 2>&1 && uv run python D/rec.py post RUN N && uv run python D/rec.py full RUN after-N`. Lists:
   7 avr_frs_shield_avr_frs,bee-light-measurement-matrix_bee-light-measurement-matrix,bobc_matrix_clock
   8 bypass_crossmix_bypass_crossmix,clock_cb2,fan_controller_fan_controller
   9 filament_extruder_extruder,iCE40-IO_ICE40-IO_Rev_A,kitspace_120-channel-test-board
   10 kitspace_Driverino-Shield,kitspace_Potentiometer_mount_16LED,kitspace_USB-C-Screen-Adapter-LDR6023SS
   11 newer-motor-controllers_stm32f407riser,phone_rtty_interface_phone_rtty_rev_b,rgb-strip-controller__autosave-rgb-strip
   12 shutter_Shutter_V4,wavegen_wavegen-alt
6. BESIDE the waves (calls between a launch and its wait), before any row is read: the report wrapper. A NEW file
   (for instance scoreboard/tools/place_v2_search_v3_run.py) that loads scoreboard/tools/place_v2_search_run.py
   unchanged and passes its own cfg (version joint-search-v3, commit e609f38, bead pcb-3gda, rec = D, runs, split
   {1: 6}); the state-0 comparison goes out of the closing checks into an informational block (ruling 3). Try it on
   made-up records first (the test file's report() helper) and read checks_failed there, not on the real run.
7. IN ONE CALL, foreground, about 10 s: the wave command without --boards `> D/r1-summary.out 2>&1 && uv run python
   D/rec.py post RUN summary && uv run python D/rec.py waves RUN`.
8. The wrapper for run 1, then `--check`, `tools/q uv run pytest -q scoreboard/tests -rs`. Note on the bead: the
   run-level numbers and the count of rows with T0 false or T1 above 0 (a count, no board name: the lead's point b).
   Runs are not compared with each other or with joint-search-v2 before run 3's report and the hashed rules.

## Traps

- Unread and to stay unread until the wrapper is built: every r1-wN.out, the background calls' output files,
  rows.jsonl, the search's log "value".
- A failed check is recorded as failed (note + handoff) and ends the step: no tool edit, no investigation.
- The load witness of this step (two readings 3 minutes apart) was the lead's order for this step only; the
  recorder's own start limit (6) and LOADED rule (above 20) are what the later steps use.
- `bd note <id> --file F` appends (the notes before it were kept: checked by length and by the note heads).
- Waiting without sleep: `python3 D/loadwit.py HH:MM:SS` waits up to 5 minutes and prints the load.
- pcb-3oa2 (the ruling on stored rows of the boards whose rule file stays) is the lead's first choice for free
  calls; e7's release step 2 (834 stored pairs rescored without a route) and "the router imports eval" are the two
  precedents that pull in opposite directions: read both before answering.
