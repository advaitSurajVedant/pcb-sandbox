---
name: v37-screen
description: pcb-9f4t CLOSED 10-22: fr-keepout@v37 line_gain YES on dev-v2-rs2 e10 (43 vs 42 clean every run, +Horticulture large); confirm tool gain_e10.py (cfg-driven, 3 runs vs a 1-run bar)
metadata:
  type: project
---
10-22 c002729: r3 ENDED exit 0. line_gain YES vs fr-keepout@v34-e10-r1: +1 large (Horticulture_Light_EQ) in every run,
43 vs 42, lost 0, T0/T1 0, dT2 -0.000844; per run 44/44/44 (wavegen, hm-mod-rpi-rtc flip). Report
scoreboard/reports/e10-confirm-dev-v2-v37.{md,json}. Champion write + pin move = pcb-l0hq (not done in the verdict step).
CONFIRM TOOL: scoreboard/tools/gain_e10.py CFG (fields: suite, bar, bar_name, bar_rows_sha256, cand [3], cand_name,
new_switches, screen, e9, records, out). Control = bar vs itself x3 with new_switches [] and screen selftest/self.json.
A next e10 confirm = a new cfg. Layout lives at tiers.detail.layout.version.<k> (not detail.layout.<k>).
v38 (pcb-zbd6) now screens against v37's 3 runs, not v34's run 1 (noted on the bead).
Lesson: an owner's VERSION bump turns every "main tree = old release" clause red; check old tally tools right away
(e10_tables._e11_live amendment, 10-22).
Lesson: a whole-file equality check on a one-version-at-a-time file fires on every new registration; check the pinned entry.

SCREEN LAUNCH RECIPE (worked first try): copy the bar run's make_plan (runs/referee/pcb-u6kj/e10_v34/make_plan.py) and keep
its release commit, CPUs, suite and cpu_wrap prefix. Set router_commit = the builder's commit that REGISTERED the version.
Assert that the new command = the bar's command + only the new switch. Gate: later router/ edits stay off the path
(aa_runs pins router/ to the plan's commit). Then `aa_runs.py --dry-run` and a bare tools/gpu-run. Rows land live in
runs/wt/<name>/runs/eval/...; copied to runs/eval/<id>/<suite>/ at the end. Screen word = screen_e10.py CFG.
jq for JSON fields (python -c refused); `jq ... > file && uv run ...` in one call is refused: split.
