task: pcb-pfo (score fr-keepout@v21 (f5d8428) under e5 against the v16 bar)   status: CLOSED, step 3 done, the verdict
cycle: 20261010-052548-c1 (about 50 tool calls; the handoff's numbers were re-checked against the report after writing)
RESULT (Referee, e5, computed once after the one re-run; scoreboard/reports/2026-10-10-fr-keepout-v21-e5.md and .json):
- line_gain: {"verdict": "yes", "rule": "rule 1: real mean T2 +0.0212, needed +0.0100; rule 2: 3 real boards became
  clean in both runs, 0 became unclean; rule 3: 4 real boards up by 0.10 or more in both runs, 0 falls",
  "vs": "fr-keepout@v16 (e5 bar: per board the mean of 3 A/A runs)"}
- Rule A: promote, pending hidden test. dev-v2 promote (all 5 conditions; T2 interval +.0103 to +.0347, clean share
  +.0268 to +.1577; won / lost / tied 21 / 13 / 22; losses: 2 on T2 inside their thresholds, 9 runtime, 1 T3, 1 vias;
  no regressed board). dev-v1 inconclusive (the most a guard can say; 3 T2 wins, 0 T2 losses, synthetic +.0005).
- dev-v2 real mean T2: bar .9302, v21 .9515 (Use values; the first run alone had .9529). No T0 or T1 failure, no
  evaluator error row (most prune rounds 16; v16 25), no fall beyond a threshold in any run, no track under 0.1 mm.
- Load: "the load window does not change the verdict". Line (4), arithmetic only: line_gain yes (+.0217), rule A
  promote (T2 from +.0108). Job cpu_s / wall_s 1.36 against 1.37 to 1.39 for the bar's runs: the numbers do not
  show v21 itself using more CPUs. Window boards' mean T2 .9624 first rows, .9622 second rows; 6 of 19 differ.
- Load beside the re-run job: .056 s per min of CPU pressure (calm .06, limit .18): under the limit.
- hidden_test: null (not run). Task created: pcb-t4e (role:referee, need not-worse, decision promote-fr-keepout@v21,
  0 of 4 monthly runs used). scoreboard/champions.json unchanged; nothing frozen (the lead's, after REVIEW).
did, in order:
- Release check e5 / e5 716d345. One bare status call: e5-v21-rr-20261010-044913 finished exit=0.
- Bare uptime 06:00:26: load average 0.74, 3.59, 4.06 (1-minute value under 4: no builder routing running).
  /proc/pressure/cpu some total=13322205596 (printed in the report as "after the builder's step", held against no
  limit: .79 s per min since the lead's 05:25:55 reading; the avg10/60/300 fields were not stored, so not quoted).
- BEFORE any -rr or -win row: scoreboard/tools/verdict_rerun.py rewritten: CFGS (v20 and v21 blocks, --cfg), error
  boards derived from the rows when error_board is None, window run checks, sections "Load beside the first run"
  (items 1 to 4 and the closing sentence), "Load beside the re-run job", the v20 table, --expect, --out-summary.
  Definitions of line (4) and "differs" are in the docstring, written before the rows.
- Check of the edit: --cfg v20 --expect runs/referee/e5-aa/v20-verdict.stdout.json: "same": true, 12 of 12 keys,
  nothing written. 17 tests pass (test_verdict_rerun.py, test_bar_pairing.py).
- --cfg v21 --check: ok, problems [], re-run boards 14 and 1, window 19, window run 12. Then the run (verdict computed
  once), the reading filled in, --expect on v21's own stdout "same": true (14 of 14), final run (same numbers).
- Verified: report json has line_gain {verdict, rule, vs}, hidden_test null with its note; evaluated.txt ends with
  "fr-keepout@v21 f5d8428". Worktree runs/wt/v21-verdict removed. bd close pcb-pfo with the paths.
seen (in the report's reading; for the lead's REVIEW):
- 4 of the 15 first-run changes did not repeat: OpenHardwareExG_Shield, deskbot, hm-mod-rpi-rtc (clean in the first
  run, not in the re-run) and kitspace_RPi_shield (1.0, then .9545 = the bar). They count for nothing as rise or
  became clean; all three were routed inside the load window, and came out BETTER there than in the calm re-run.
- In the other direction, karabas-nano (.8760 to .8956) and kitspace_120-channel (.4980 to .5181), both near 260 s,
  scored higher in the calm window run. One row per condition: load and run-to-run variation cannot be told apart.
- v21 is slower: dev-v2 wall 4990 s against 4333 to 4410 s; 9 dev-v2 and 26 dev-v1 boards lose on runtime only.
- v20's two error boards under v21: NRC2016 .8795 and .8193 (bar .5944), 4_digit_hex_display .9167 (bar .8796).
not done, on purpose:
- No hidden-test run, no champions.json change, no freeze, no bar or noise runs for v21, no routing, no eval/ or
  router/ edit. pcb-k9f and pcb-n03 left deferred (the lead undefers).
open:
- pcb-t4e (hidden test, not-worse) is the gate for the promotion; a yes then needs a 3-run bar and noise floor for
  v21 (set_champion.py is single-run only): the lead plans it.
- RFC pcb-g5x (how an evaluator error row counts) is still open; it did not matter for v21 (no error row).
playbook votes (score-vs-multi-run-bar): bullet 6 +1, bullet 7 +1, bullet 8 +1, bullet 9 +1, bullet 13 +1 (all ran as
  written, with the edits below). Text edits made in playbooks/_inbox/score-vs-multi-run-bar.md: bullets 4 and 5 say
  the job removes its worktree when every run passed (rows and board folders under runs/eval/<run id>/<suite>);
  bullets 6 and 7 name CFGS, --cfg, --expect and --out-summary; bullet 8 the load caveat; bullet 13 the -win rows;
  new bullet 14 (first-run changes often do not repeat). verified_by now lists pcb-pfo. The counters in the file
  are as they were (I set some by mistake and put them back).
files: scoreboard/tools/verdict_rerun.py; scoreboard/reports/2026-10-10-fr-keepout-v21-e5.md and .json (the draft is
  removed by the tool); scoreboard/evaluated.txt; runs/eval/fr-keepout@v21-e5-final/{dev-v2,dev}/summary.json;
  runs/referee/e5-aa/v21-verdict-boards.json, v21-verdict.stdout.json, keys.py (JSON structure printer);
  playbooks/_inbox/score-vs-multi-run-bar.md; this file.
commands that worked (each as one simple command):
  git worktree add --detach runs/wt/v21-verdict 55827e7c5a1ec6ad484924bf3d3d7446adfb963f
  uv run python scoreboard/tools/verdict_rerun.py --eval-root runs/wt/v21-verdict --cfg v20
    --expect runs/referee/e5-aa/v20-verdict.stdout.json
  uv run python scoreboard/tools/verdict_rerun.py --eval-root runs/wt/v21-verdict --cfg v21 --check
  uv run python scoreboard/tools/verdict_rerun.py --eval-root runs/wt/v21-verdict --cfg v21
    --out-summary runs/referee/e5-aa/v21-verdict.stdout.json
  uv run python runs/referee/e5-aa/keys.py --depth 1 <json file> ...
  git worktree remove --force runs/wt/v21-verdict
next: pcb-t4e when the lead schedules it (playbook run-hidden-test: release check, plumbing after any script change,
  one bare tools/holdout run, record only the answer).
