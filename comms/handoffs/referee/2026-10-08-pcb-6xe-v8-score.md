task: pcb-6xe Score fr-keepout v8 on smoke-v1 under e1 (CLOSED)
cycle: 20261008-031616-c1
did:
- Preflight: pending.txt has fr-keepout@v8. The spec at a4cd89a is version 8. No job had a missing exit code.
  Bullet-17 check, extended: runs/referee/check_eval_attrs.py 1e396ba found router ops export-dsn and import-ses
  only, both in the release, and all 18 eval.<mod>.<attr> uses present (missing []). Dry run: preflight_problems [].
- First launch v8-score-20261008-032804 died at launch. I wrapped it as `cd M && tools/gpu-run ... | tail`, so it
  missed the sandbox exclusion `tools/gpu-run *` and ran inside the per-command sandbox (pid 16). It left no out.log,
  no worktree and no exit_code, and nothing was written. 18 min lost. The job dir is still there without exit_code,
  and --status says "killed or crashed". I left it as is.
- Bare relaunch v8-score-20261008-034646 (host pid 2933025), 03:46:46 to 03:58:26, exit 0. I waited in-step, so
  nothing was quarantined.
- Result, countable under e1: fr-keepout@v8 a4cd89a INCONCLUSIVE (smoke never promotes), 14-0-0 vs null-router and
  9-5-0 vs Freerouting. Mean T2 .905 (v6 .858, FR .734), T1 0, T0 0, clean 3/14, mean T3 1.14. Targets all beat v6:
  complex_hierarchy .991, multichannel_mixer .930, carte_test .915, interf_u .930. starved_thermal and stripped fills
  are 0 on all four. No regressions. New: interf_u has 2 track_dangling (legal completion deletes 9 items; v6: 2).
- Notes (4) are in the report. The --check against the pre-notes JSON gives differing_keys ["notes"] only. Files:
  scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v8.{json,md}, evaluated.txt line fr-keepout@v8 a4cd89a, and
  scoreboard/baselines/fr-keepout-smoke-v1.json (now v8, which is also the best run). champions.json is unchanged.
- Playbook score-candidate-release: used ok, bullets 15 and 17 voted up, new bullet 18 (launch bare). Memory updated.
next:
- pcb-r6i (P2): v8 is now both the latest and the best, so the baseline file is right for now. The bead still
  matters for future rejects.
- Builder candidate (not filed): interf_u's starved clearing leaves dangling stubs (2 track_dangling). Trimming them
  in the router could make interf_u clean. The lead can decide.
- No job is running. The slot is free. The dead job dir v8-score-20261008-032804 has no exit_code.
