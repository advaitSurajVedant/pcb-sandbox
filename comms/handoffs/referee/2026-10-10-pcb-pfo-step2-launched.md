task: pcb-pfo (score fr-keepout@v21 (f5d8428) under e5 against the v16 bar)   status: in progress, STEP 2 DONE,
  re-run job e5-v21-rr-20261010-044913 launched 04:49:13 and running; step 3 (the verdict) is next
cycle: 20261010-042904-c1 (47 tool calls)
did:
- Release check: eval/VERSION e5, last RELEASES line e5 716d345. Go.
- One bare `tools/gpu-run --status e5-v21-20261010-024836`: finished exit=0, "problems": [], "failed": 0.
- Window check BEFORE any v21 row. The job removes its worktree when every run passed (eval/jobs/aa_runs.py line 202),
  so runs/wt/e5-v21/... of the last handoff's command is gone (first call: FileNotFoundError, nothing read). The
  check ran on the job's copy, runs/eval/fr-keepout@v21-e5/dev-v2 (shutil.copytree keeps file times; lstat only):
  "check": "same", diffs [], 56 folders, closed, 19 window boards, order_ok. The stored list is untouched.
- Release worktree runs/wt/v21-pub (55827e7) for the pairing tool; removed again before the launch.
- Merge check: both champion summaries "unchanged", sha256-checked, equal to the bar files (168 rows / 56 boards,
  291 rows / 97 boards).
- Published the first-run rows (bar_pairing.py publish): scoreboard/baselines/fr-keepout@v21-e5-dev-v2.json and
  fr-keepout@v21-e5-dev-v1.json. 56 and 97 boards, T0 failures 0, T1 0, no censored row, no evaluator error row.
- Changed list (bar_pairing.py changed, --task pcb-pfo): runs/referee/e5-aa/v21-changed.json and the section in
  scoreboard/reports/2026-10-10-fr-keepout-v21-e5-draft.md. 15 of 153: dev-v2 14, dev-v1 1; reason a 11, b 7, c 0;
  all real; no borderline.
- Plan runs/referee/e5-aa/job6.json by runs/referee/e5-aa/make_rr_v21.py (writes once; job5.json and v20's files
  untouched): fr-keepout@v21-e5-rr dev-v2 14 boards, dev 1 board, then the window run fr-keepout@v21-e5-win dev-v2
  12 boards (19 window boards minus the 7 that are in the changed list). Dry run: "problems": [].
- Before the launch: bare status list (newest id e5-v21-20261010-024836, finished; none newer, none running);
  uptime 04:49:10 load average 0.83, 1.76, 2.16 (1-minute value under 3, so no line about the builder's batches).
- Launch, bare: job e5-v21-rr-20261010-044913, 04:49:13, pid 1243904, status "running".
- Readings at launch: uptime 04:49:15 load average 0.76, 1.73, 2.15; /proc/pressure/cpu right after it:
  some avg10=0.00 avg60=0.00 avg300=0.18 total=13292784186.
- bd note on pcb-pfo with all of the above.
results: NO verdict. First-run aggregates as the publish tool prints them (first run only, before the re-run; no
  decide(), no line_gain): dev-v2 mean T2 .9529 (bar .9302), clean rate .339; dev-v1 mean T2 .9988 (bar .9940),
  clean rate .990. The verdict is computed once, in step 3, from the re-run rule's "Use" values.
seen, not read into anything yet: 7 of the 14 changed dev-v2 boards are window boards (the window holds 19 of 56):
  OpenHardwareExG_Shield, SynthDrumTrigger, bypass_crossmix, cat-trainer, deskbot, esp-leipa, hm-mod-rpi-rtc.
  Their second row is the -rr row; the other 12 window boards get a -win row. The report's load section needs it.
not done, on purpose:
- No re-run row opened (none exists yet). No decide(), no line_gain, no report, no champions.json change.
- pcb-x07's notes were not read (needed only for a 1-minute load above 3). pcb-k9f and pcb-n03 left deferred.
- No eval/ or router/ edit.
open:
- Job e5-v21-rr-20261010-044913: 27 boards, worst case 27 x 300 s = 8100 s of routing (rr 4500, win 3600) plus
  scoring, so by about 07:15; likely 05:30 to 06:15 (v20's 13 boards took 19 min).
- verdict_rerun.py's CFG block still holds v20's ids; it has no load-window section, no -win rows and no v20-table
  yet (step 3 work: add them before the first re-run row is opened, definitions in the docstring first).
playbook votes (score-vs-multi-run-bar): bullet 3 +1 (merge recheck: "unchanged", equal to the bar file);
  bullet 4 +1 (publish, then changed, as written); bullet 5 +1 (plan with "boards", dry run, bare launch in one
  step with nothing committed). Missing in bullet 4/5: the first run's worktree is gone after the job, so
  --eval-root needs its own `git worktree add --detach runs/wt/<name> <release commit>` in this step too (bullet 6
  names it only for the verdict step).
files: runs/referee/e5-aa/make_rr_v21.py, job6.json, fr-keepout-v21-e5-rr.json, fr-keepout-v21-e5-win.json,
  v21-changed.json; scoreboard/baselines/fr-keepout@v21-e5-dev-v2.json, fr-keepout@v21-e5-dev-v1.json;
  scoreboard/reports/2026-10-10-fr-keepout-v21-e5-draft.md (changed-boards section added); this file.
commands that worked (each as one simple command):
  uv run python scoreboard/tools/load_window.py --run-dir "runs/eval/fr-keepout@v21-e5/dev-v2"
    --suite eval/suites/dev-v2.json --window 2026-10-10T03:15:00 2026-10-10T03:33:00
    --out runs/referee/e5-aa/v21-window.json --check
  git worktree add --detach runs/wt/v21-pub 55827e7c5a1ec6ad484924bf3d3d7446adfb963f
  uv run python scoreboard/tools/bar_pairing.py merge --suite-version dev-v2 --out-id "fr-keepout@v16-e5-bar"
    --bar scoreboard/baselines/fr-keepout-v16-e5-dev-v2.json --eval-root runs/wt/v21-pub      (and dev-v1)
  uv run python scoreboard/tools/bar_pairing.py publish --run "runs/eval/fr-keepout@v21-e5/dev-v2/summary.json"
    --draft scoreboard/reports/2026-10-10-fr-keepout-v21-e5-draft.md --eval-root runs/wt/v21-pub   (and /dev)
  uv run python scoreboard/tools/bar_pairing.py changed --item dev-v2 <bar dev-v2> <run dev-v2>
    --item dev-v1 <bar dev-v1> <run dev> --draft <draft> --out runs/referee/e5-aa/v21-changed.json
    --task pcb-pfo --eval-root runs/wt/v21-pub
  uv run python runs/referee/e5-aa/make_rr_v21.py
  uv run python eval/jobs/aa_runs.py runs/referee/e5-aa/job6.json --dry-run
  git worktree remove --force runs/wt/v21-pub
  tools/gpu-run e5-v21-rr uv run python eval/jobs/aa_runs.py runs/referee/e5-aa/job6.json        (bare)
  refused: a multi-line `uv run python -c "..."` (needs approval); use rg -n on the JSON files instead.
next (step 3 of pcb-pfo, the first referee step in which the re-run job has an exit code):
- Release check, then bare `tools/gpu-run --status e5-v21-rr-20261010-044913`, once. No exit code: open no row,
  bd note the time, bare uptime and the some line of /proc/pressure/cpu, end the step (no routing, no pcb-k9f).
- Exit code: FIRST bare `uptime` and bare `cat /proc/pressure/cpu` (rate against total=13292784186 at 04:49:15;
  calm .06 s per minute, above .18 the report says "CPU contention beside the re-run job, time not known").
- Then playbook bullets 6 to 8: release worktree, verdict_rerun.py CFG for v21 (ids fr-keepout@v21-e5, -rr,
  -final; jobs e5-v21-20261010-024836 and e5-v21-rr-20261010-044913; records job5-record.json, job6-record.json;
  error boards derived from the rows; READING a placeholder), the load-window section with the -win rows (never in
  the verdict or a merged summary), the v20 table, --check, the run, the report .md and .json, evaluated.txt.
- Rule A promote: write "promote, pending hidden test", create the hidden-test task, champions.json stays.
