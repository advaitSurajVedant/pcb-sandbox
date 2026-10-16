# Referee handoff 2026-10-16 06:16 (cycle 20261016-053629-c1)

## Done
- pcb-p9r8 (stays in progress, lead ruling): v34 screen word **SCREEN PASS** vs v30's 3 runs (deciding cfg
  runs/referee/pcb-p9r8/screen_cfg_v30.json): v34 r1 clean 44 (25/13/6) vs 37 clean in every v30 run (22/9/6);
  gained 7 (never clean on v30: 4_digit_hex_display, NRC2016_usb_sio, srambo_1 (medium), mearm-base (small); 2 of 3 on
  v30: ThinkerShield, cat-trainer, deskbot); lost 0 (wavegen clean); T0/T1 added 0; mean T2 +.019375; hm-mod-rpi-rtc
  open 1. Beside vs v25 (informational): PASS 44 vs 35.
  Reports: scoreboard/reports/e9-dev-v34-screen-vs-v30.md/.json (deciding; In short + Inputs by hand),
  e9-dev-v34-screen.md/.json (vs v25, informational, header says so), e9-dev-v34-screen-table.md/.json (8 runs, ok).
- `fr-keepout@v34 3d4a87c` appended to scoreboard/evaluated.txt.
- v34 confirm LAUNCHED 06:08: job e9-v34-confirm-20261016-060843 (r2, r3 as one job; plan
  runs/referee/pcb-p9r8/confirm.json from make_confirm.py plan; gate ok rev 147094a; dry run problems []; CPUs
  8-15,24-31; load ~10 at launch from outside work; ~160 min, ends ~08:50).
- Verdict cfg runs/referee/pcb-p9r8/gain_cfg.json (frozen tool scoreboard/tools/e9_dev_gain.py; best v30 r1-r3,
  best_mean_T2 .961033; screen = e9-dev-v34-screen-vs-v30.json) written BEFORE the launch.
- pcb-0frl (joint-search@v4 registered at f51787f3) PREPARED, not launched, not claimed: runs/referee/pcb-0frl/screen.json.

## Next
1. Poll `tools/gpu-run --status e9-v34-confirm-20261016-060843`. While running: poll only.
2. On exit 0: `uv run python scoreboard/tools/e9_tables.py dev-v2-rs scoreboard/reports/e9-dev-v34-confirm-table`
   + six run paths written out: runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs, ...v34-e9-r2..., ...v34-e9-r3...,
   runs/eval/fr-keepout@v30-e9-r1/dev-v2-rs, ...r2..., ...r3... (no brace expansion).
3. `uv run python scoreboard/tools/e9_dev_gain.py runs/referee/pcb-p9r8/gain_cfg.json` -> e9-dev-v34-confirm.md/.json;
   add In short + Inputs by hand (wall/CPU/load from confirm-record.json); note "hidden test due November" (October's 4
   used). bd close pcb-p9r8 with the verdict (line_gain yes/no, rule, vs fr-keepout@v30).
4. Then pcb-0frl: gate (e9_tree_rule.py on HEAD, eval/ router/ scoreboard/tools clean, run folder absent) and launch
   bare per the note inside runs/referee/pcb-0frl/screen.json; claim it first.

## Open
- Hidden test: October 4 of 4 used; no promotion before November.
