task: pcb-yca1 bundle-core screens on dev-v2 under e11          status: partial (v1 done, v2 running)
did:
- Run 1 of e11-bc1-screen-20261023-044108 landed (56 rows); frozen kit check OK; stop_check.py said STOP by rule (a).
- Stopped the job (bare `tools/gpu-run --stop`, 08:05:39); read_core.py (mode stopped) + req_list.py wrote the read.
- Appended `bundle-core@v1 a43e6a0 no` to scoreboard/evaluated.txt. No champion change, no hidden-test call.
- Moved v1's write-once kit state to runs/referee/pcb-yca1/v1/, planned v2 (00ad2c8f), gate clean, launched v2.
results (Referee):
- bundle-core@v1 line_gain NO (rule (a), vs v40 e11 r1-r3): r1 clean 42 (25/10/7) vs 45 (26/11/8); lost 74Logic
  (large, 16 opens), dropbot-front-panel (large, 45), srambo_1 (medium, 1), Thermal-Printer (small, 1 + annular_width);
  gained Horticulture (large). No T0/T1 anywhere. Core share small+medium 512/853 = 0.600 (small .715, medium .504);
  all 39 boards req=list. M2: below v40's min on 2 of 17 large (Horticulture, pwm-2420-lus).
- Reports: scoreboard/reports/e11-screen-dev-v2-bundle-core-v1.{json,md}, -req.json.
files: scoreboard/evaluated.txt, scoreboard/reports/e11-screen-dev-v2-bundle-core-v1*, runs/referee/pcb-yca1/{v1/,
  cfg.json, plan.json, job.txt, specs/bundle-core-v2-*, frozen.sha256, v2_frozen.sha256, FIXES.md}
commands that worked (from the root):
  sha256sum -c runs/referee/pcb-yca1/frozen.sha256
  tools/q uv run python runs/referee/pcb-yca1/stop_check.py
  tools/gpu-run --stop <job>        (bare)
  tools/q uv run python runs/referee/pcb-yca1/read_core.py ; tools/q uv run python runs/referee/pcb-yca1/req_list.py
  uv run python runs/referee/pcb-yca1/make_plan.py plan 2 00ad2c8f | gate | job <job id>
dead ends: none (the kit's write-once files need a move to v<N>/ before reuse; no tool change).
next: poll e11-bc2-screen-20261023-080644 (one --status); when runs/eval/bundle-core@v2-e11-r1/dev-v2-rs2 exists
  (~11:30-12:00): frozen check, stop_check.py, stop on (a)/(b), read_core.py + req_list.py, evaluated.txt line.
