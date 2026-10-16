# Referee handoff 2026-10-16 09:48 (cycle 20261016-093253-c1)

## Done
- pcb-0frl CLOSED: joint-search@v4 **SCREEN PASS** (rule a) on place-v2-rs under e9: 16 clean of 35 (9/6/1
  small/medium/large) vs placement-v4 r1 13 (9/3/1). Gained 3 medium: ThinkerShield, bee-light-measurement-matrix,
  fan_controller; lost 0; T0/T1 added none (NavigationThing's T1 failure on both sides); mean T2 .929382 vs .919047
  (+.010335). Files: scoreboard/reports/e9-screen-joint-search-v4(.md/.json, -table.md/.json); In short + Inputs added
  by hand. evaluated.txt += `joint-search@v4 f51787f`.
- pcb-2mk2 CLAIMED. aa_runs.py takes router suites only, so two place jobs back to back.
  r2 LAUNCHED 09:44:12: job e9-js4-confirm-r2-20261016-094412 (job commit e70ae52b, placer f51787f3, CPUs
  8-15,24-31, jobs 4; ends about 10:30). Plan runs/referee/pcb-2mk2/confirm.json (jobs[1] = r3's argv).
- Verdict tool NEW scoreboard/tools/e9_place_gain.py (e9_dev_gain.py is router-only): best = 1 run counted as every
  run; layout only over clean-on-both boards whose placed bytes differ in every cand run (lead ruling PLAN
  c20261015-221552). Frozen sha256 0e27311b; timeline + 4 controls in runs/referee/pcb-2mk2/freeze.json (rules
  written before r2's rows.jsonl existed; no r2 row read). Cfg runs/referee/pcb-2mk2/gain_cfg.json.
- Control fact: on the 13 boards clean on both sides, js-v4 r1's placed bytes EQUAL placement-v4's: way (b) has no
  boards there (the gain can only come by clean count).

## Next
1. Poll `tools/gpu-run --status e9-js4-confirm-r2-20261016-094412`; while it runs, poll only.
2. On exit 0: gate (e9_tree_rule.py HEAD ok; `git status --porcelain -- eval/ router/ scoreboard/tools` empty: the
   new e9_place_gain.py must be committed by then; r3 folder absent; no job without exit_code), then launch r3 bare:
   `tools/gpu-run e9-js4-confirm-r3 uv run python eval/jobs/place_release.py joint-search-v4-place-v2-rs-e9-r3 --source
   placer --manifest eval/suites/rs/place-v2-rs/place-v2-rs.json --jobs 4 --cpus 8-15,24-31 --commit f51787f3 --cmd
   "uv run python -m router.search.place_search INPUT.kicad_pcb FIXED.json OUT.kicad_pcb --budget-s 300 --v4"`;
   add r3's job id to gain_cfg.json "records" before its rows exist.
3. After r3 exit 0: the table command in gain_cfg.json's note (r3's ::<job commit>), then
   `uv run python scoreboard/tools/e9_place_gain.py runs/referee/pcb-2mk2/gain_cfg.json`; In short + Inputs by hand;
   close pcb-2mk2 with clean per run per band both sides, gained/lost, T0/T1, mean T2, layout, line_gain.

## Open
- A yes queues joint-search@v4 for November's hidden test (October 4 of 4 used); nothing promoted.
