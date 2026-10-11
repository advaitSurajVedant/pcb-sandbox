---
name: place-v1-p1-run
description: How a place-v1 run that counts under scorer p1 is launched, recorded and reported (first rows 2026-10-10, placement@v4, gate 2 PASS); timings, row fields and traps
metadata:
  type: project
---

The first rows under placement scorer p1 are placement@v4's (pcb-k9f, 2026-10-10): run id placement-v4-place-v1-p1,
gate 2 reading PASS (P0 34/34, T0 and T1 failures 0, mean T2 .99452, T2 = 1 on 27, clean 19/34 and 19 of the 23
boards with input_t3.n = 0). One run: no bar, no noise file, no line_gain. Report
scoreboard/reports/2026-10-10-placement-v4-place-v1-p1.{md,json}. See [[p1-scorer-release]], [[place-e2e-scorer]].

**Why:** the grid floor's A/A runs and the p1 reference run must use the same procedure and the same two values
(--jobs 4, --cpus 0-7,16-23), or the columns of the place-v1 table are not comparable.

**How to apply:**
- Procedure (scratch in runs/referee/placement-v4-p1/, nothing under eval/): `rec.py pre && place_suite ... --boards
  A,B,C,D; rec.py load "<label>"; rec.py post <run dir> after-batch-1`, 8 more batch calls, one call with no --boards
  (scored_now 0, whole-suite summary.json), `rec.py post <run dir> at-end`, `report.py`. rec.py pre exits 1 when the
  tree is not the p1 tree (status, diff names, VERSION, same_eval_tree, SCORER, pin and placer diffs, registered
  command), so routing cannot start. report.py has the run id and the report stem typed in: copy it for a new run.
- 34 boards in 9 foreground calls of 4 took 18 min of wall time (a call 1 to 4.5 min, far under the 10 min cap);
  router 1390 s in sum, placer 25 s. About 43 tool calls with the scripts written in the step; a repeat needs about 20.
- `tools/gpu-run --status` with no id only lists job ids: read the newest ones by id to see "finished".
- A `uv run python -c "..."` call is refused by the permission check: put the call in a script file
  ([[bash-permission-check]]).
- Rows are keyed by "board" (not "id"). The suite file's top-level "input_t3" is a text; the per-board count is
  boards[].input_t3.n (23 boards at 0). summary.json's "clean" counts over rows only.
- Below T2 = 1: routed_drc.json is the DRC of the board as the router returned it (the same call tiers makes), so
  open = min(lost, its unconnected_items), deleted = the rest. In this run all 7 boards' losses were open connections;
  5 of the 7 ended at 19 to 92 s of 300 (the router returns early with connections open), motor and 74Logic ran 258
  and 214 s with no reroute stage in router.log.
- "T3 = 0 on n" is not the clean count: a board with T3 0 and T2 below 1 is not clean (cat-trainer here).
- Capped DRC types on 7 boards, silk only (warnings): say it next to the gate reading.

**Under e7, a placer version (pcb-tfe9 step 1, 2026-10-11, placement@v5):** recorder
runs/referee/placement-v5-p1/rec.py (`check RUN` = the guard and the wave lists; `pre RUN N && place_suite ... >
wave-N.out 2>&1 ; rec.py post RUN N`; waves 1..9 in suite order, r1 and r2 = the re-run boards) and closing.py
(times, loads, sha256 of the placed boards; no tier). For the next version: copy both, change C, CMD, RR, the version.
- A place-v1 run CANNOT be a tools/gpu-run job: eval/place_suite.py has relative imports (no script form) and
  eval/jobs/aa_runs.py runs eval.run_suite only. An order "one job through gpu-run" for place-v1 = foreground waves
  by the playbook, said in the note as "for the lead to overrule" (pcb-u85u holds the choices). eval/jobs/cpu_wrap.py
  would start any command under gpu-run: never use it as an entry point, that rule is the human's.
- The e7 tree checks: diff fdd5eef..HEAD in eval/ = RELEASES only, same_eval_tree(fdd5eef, HEAD), SCORER p1 and
  metrics.EVALUATOR e7, rows carry "scorer" and "evaluator". The pin's tree is f5d8428's router + cce1b7c's eval
  (the frozen pin keeps e6's eval files): check it blob for blob, HEAD's router/fr_keepout differs since v22.
- Time: 34 boards in 9 calls took 18 min (router 1495 s), the 8-board re-run 3 min in ONE call (both waves chained);
  the whole step 46 tool calls in 25 messages with the recorder written in it (a repeat: about 25 calls). A
  launch-sized call cap (25) does not hold a run. Count the calls from the transcript before writing the number in a
  note: my first note said 26 and needed a correction line.
- Read the placed sha256 before any tier: placed differs from v4 on exactly the builder's 8 boards, and the re-run's
  placement equals run 1's (deterministic placer), so a re-run of a placer version varies the route only.

**Verdict of a placer version against the line's best (pcb-tfe9 step 2, 2026-10-11, closed):** placement-v5 against
placement-v4 = line_gain NO (rule 1 -.000677 against .005; rule 2: 1 newly clean, 2 lost; rule 3 nothing). Tool
`scoreboard/tools/gain_placement_v5_e7.py [--check]`, tests scoreboard/tests/test_gain_placement_v5_e7.py, recount
runs/referee/placement-v5-p1/verify.py. For the next version: copy the three, change CAND, RR, EDGE, STEM, SCRATCH.
- gain() of gain_place_p1.py takes a run with re-run rows on some boards only as `[run1, run1 with the re-run rows
  put in]`: the mean of a row with itself is the row, so the tested arithmetic runs unchanged; decide() then applies
  what the RULES add (a newly clean or up board counts only with two rows; a re-run board's fall is final).
- The bar side for a line's-best comparison is noise file `line_best` (runs with rows_sha256, boards.<id>.T2_spread,
  floors.line_best_placement_v4), not the baselines/ grid file.
- RULES first: write the head, `sha256sum` it into the scratch folder, and let the tool refuse another head. Take the
  time stamp from `date` in the same call: I typed a guessed minute and had to correct it and hash again.
- An edge fix can cost elsewhere: v5 cleared the 3 edge items but left 1 open connection on 2 boards that had no
  edge item (the placer moved parts there too). Always list every changed board, not only the targeted ones.
- 44 tool calls with tool, tests and recount written; a repeat with the copies should take about 20.
- Tests for scoreboard tools live in scoreboard/tests/ (eval/ is frozen by the release: no file may be added there).

**A/A runs (pcb-cld, from 2026-10-10 19:28):** the wave recorder is runs/referee/place-v1-p1-aa/rec.py (git-ignored, on
disk): `rec.py pre RUN N [go] && place_suite ... --boards <wave N> && rec.py post RUN N`, one Bash call per wave;
step.json holds item 0's date for the 55-minute rule; playbook draft run-place-suite-waves.
- A GRID run takes about 34 min, not 18: in most waves one board runs to about 260 s. A step holds one grid run plus
  about 6 waves. Plan steps from measured minutes per run, and say so to the lead when the bead's step count is tight.
- The grid finds no fit on 8 of 34 boards under p1 (placer status failed, P0 fail, T2 0): a result, never re-run.
- The line place_suite prints after a --boards call covers that call's boards only; wave 9 can be chained with the
  no --boards call (scored_now 0) and `post RUN summary` in one Bash call.
- place_suite runs a placer from a GIT ARCHIVE of --commit (eval.e2e.tree, runs/eval/_trees/<commit12>), not from HEAD.
  The builder edits router/place for the next version in the same cycle, so `git diff <commit> HEAD -- router/place` is
  a proxy: it stopped placement-v4 aa2 for nothing (step 2, HEAD 087d468). rec.py now stops only when the archive
  tree's router/place files do not hash to the commit's blobs, and writes the HEAD diff as a line. A stop check must
  test what the run executes; when I relax my own check, say it in the note as "for the lead to overrule".
- Step 2 held (55-minute rule): 3 grid waves + a whole grid run (33 min) + 7 placement-v4 waves (12 min). Each wave is
  typed out with its board list: the 34 ids in order are in the bd note of item 0 / the suite file.
- `diffs.py` (same folder) prints the run-to-run reading for the note (T2 differs, clean flips, P0 sets, loads, time of
  the last routing call). Reading after 3 grid runs: T2 differs on 6 of 34, clean flips 0, same 8 P0 fails, T1 above 0
  on Amiga-A1012 and RX5808 in every run; placement-v4 run 1 = aa2 on its first 28 boards.
- Load bursts not from the run do happen (1-minute load 16.4 for a few minutes at 20:15): ps is blind in the sandbox,
  so `rec.py reading` samples /proc/stat per core for 2 s (is the burst still on, and on the pinned cores?).

**A search scored as a placer (pcb-l40, 2026-10-11, joint-search@v2, closed):** tools in
runs/referee/joint-search-v2-p1/: `rec.py pre RUN <wave no. or comma list> && place_suite ... > wave-N.out 2>&1;
rec.py post RUN <same>` (explicit waves, 60-minute rule, load mark taken by itself with a 2 s per-core reading, checks
the archive tree of the search's commit), `rrlist.py` (re-run list from sha256 and status only), `report.py [--check]`.
- When a task fixes rules "before any T2 is read": send place_suite's stdout to a file (its summary line prints
  mean_T2) and let the recorder print status fields and seconds only; write the RULES section after wave 1.
- Time: 34 boards in 10 calls took 40 min (the search is the placer stage: motor 263 s + router 227 s = one call of
  8.2 min; 74Logic 7.3 min); the re-run of 8 changed boards 22 min in 3 calls. Both fitted in one step only because
  every wave started the moment the last ended: write nothing long before the last routing call is launched (text
  written in a message delays every call in it), and run the two longest boards last, the longest of all at the end.
- The search's returned state is the last JSON line of <board>/place/placer.log ("returned", "trials"), not a log.json.
- Result: gate 2 yes; line_gain yes against the grid bar; against placement-v4 B1 no (+.0033 < .005), B2 yes (3 newly
  clean), B3 no. The pick changed between run and re-run on 2 of 8 boards (74Logic, Biscay).
- Exploring with `$(...)` or `find -exec` is refused ([[bash-permission-check]]): two calls lost; write a small
  explore.py at once.

**line_gain from stored rows (pcb-66e, 2026-10-11, closed):** `python3 runs/referee/pin.py uv run python
scoreboard/tools/gain_place_p1.py [--check]` (3-run placer against the grid bar; gain() is pure and tested; the .md's
RULES section is written by hand first, the tool appends below the marker). About 30 tool calls with the tool written.
- placement-v4 against the grid: yes by rule 1 (+.272247) and rule 3 (11 boards); rule 2 fails on ONE lost board,
  kitspace_aquarius (pad 2 of RV1 0.445 mm from the edge, rule 0.5: a copper_edge_clearance error that P0 does not see
  because P0 checks courtyards only). Always name the lost boards with their DRC item, from p0_drc.json too.
- "Falls by more than the bound" needs an epsilon: 1.0 - 0.97 > 0.03 is True in floats.
- For another placer: CAND, STEM and the source of the published rows hashes at the tool's top.

**Publish (pcb-cld step 3, 2026-10-10 23:19, bead closed):** `uv run python scoreboard/tools/noise_place_p1.py --check`,
then without --check: writes scoreboard/noise/p1-place-v1.json, scoreboard/baselines/grid-p1-place-v1.json (bar = per
board the mean T2 of the grid's 3 runs) and scoreboard/reports/2026-10-10-place-v1-p1-noise.{md,json}. Arithmetic is
noise_e5.group_stats, run counts are eval.place_suite.summarize checked against each summary.json. For a new column or
champion: change the constants at its top.
- Floors: grid (champion pipeline) SE .001002, floor .005; placement-v4 (line's best, not the champion) SE .000245,
  floor .005. Grid 3-run mean T2 .722373 (P0 fails 8), placement-v4 .99462 (P0 fails 0). No verdict was asked.
- champions.json was left alone: my brief allows a change only on a promote decision and the grid is a floor, not a
  promoted placer. Said in the note as "for the lead to overrule": read the lead's answer before the first place-v1
  scoring task.
- Put the closing checks into the generator from the start (capped DRC types and their severity, longest router time
  against the budget, the board with most of the variance, marked waves): I found them missing only when I read the
  report (publish-noise-floor-and-bar bullet 10).
- A "T1 kinds from the DRC files" table needs the row's tiers.detail.shorts beside it: Amiga's T1 is netless_bridges
  (the scorer's count, no DRC item); RX5808's 6 grid shorts are pad to pad and already in p0_drc.json while P0 passes.
- The 1-minute average stays above 6 for about 4 min after a burst ends (55 at 23:01, 13.6 at 23:04 with 2 cores
  busy): a marked wave may have run on an idle machine, so put the reading beside the mark and name no cause.
- Step size: 11 waves and the publish took about 33 messages. Write the generator and its test in the same message as
  a wave call, and run --check as soon as the last row lands.
