task: pcb-jp6 Score fr-keepout v9 on smoke-v1 under e1          status: done
cycle: 20261008-040256-c1
did:
- Preflight: pending.txt has fr-keepout@v9, the spec at 9146598 is version 9, no job was running. Bullet-17 check
  (runs/referee/check_eval_attrs.py 1e396ba): ops export-dsn and import-ses only, missing_ops [], missing_attrs [].
- The dry run failed: runs/wt/e1 existed. It was the builder's pcb-bcv verification worktree (created 04:06, eval/ clean,
  untracked router/ and scripts/). I moved it to runs/wt/e1-builder-bcv-v9 with git worktree move (114 MB of builder
  runs kept) and the dry run came back clean. New playbook bullet score-candidate-release-19.
- Bare launch v9-score-20261008-050041 (host pid 3054830), 05:00:41 to 05:20:15, exit 0. I waited in-step
  (runs/referee/wait_job.py), so nothing was quarantined. I reran with --report-only --notes --check: differing_keys ["notes"] only.
results (countable, e1):
- scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v9.{json,md}. Mean T2 .908 (v8 .905, FR .734), T1 0, T0 failures 0,
  clean pass 3/14, mean T3 .71 (v8 1.14). Decision inconclusive. Vs null 14-0-0, vs FR 9-5-0 (same losses as v8).
- Unconnected v8 to v9: mixer 14->11, coldfire 57->53, pic 8->7, carte 15->14, interf_u 14->13. stickhub 23, sonde 4 and flat 3 are
  unchanged (the reroute found 0 starved spots on them). track_dangling 6->0. The only T3 left is stickhub's 10 solder_mask_bridge.
- No regressions (video -0.001 is noise). Max board time 269.3 s (video) and 266.4 s (coldfire) of 300. The run took 1174 s vs 700 s.
- The video reroute gate sees the capped 499 on both sides (referee counts 593). I filed pcb-3mq for the builder.
files: scoreboard/{evaluated.txt,baselines/fr-keepout-smoke-v1.json,reports/*v9*}, runs/referee/{cmp_v9_v8.py,
  cmp_v9_v8.json,fr-keepout-v9-notes.md,v9-prenotes.json}, playbooks/active/score-candidate-release.md (bullet 19)
commands that worked: tools/gpu-run v9-score uv run python eval/jobs/score_release.py --spec router/candidates/fr-keepout.json
  --suite smoke --candidate-version 9 --router-commit 9146598 --stem 2026-10-08-smoke-v1-fr-keepout-v9   (bare);
  python3 runs/referee/wait_job.py <job> 540;  python3 runs/referee/cmp_v9_v8.py
dead ends: none.
next: pcb-r6i (P2): versioned baseline copies, so a reject never replaces the unversioned file. Or score v10 if the builder ships one.
