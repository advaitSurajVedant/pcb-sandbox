task: pcb-pot Score fr-keepout v11 on smoke-v1 under e1          status: done
cycle: 20261008-060812-c1
did:
- Preflight: pending.txt tops out at fr-keepout@v11. The spec at a15f715 is version 11, no job was running and there was no
  runs/wt/e1. Bullet-17 check: ops export-dsn and import-ses, 21 attr uses, missing [] (this includes the new
  metrics.unconnected call). Dry run clean.
- Bare launch v11-score-20261008-062354 (host pid 3164558), run 1353 s, exit 0, waited on in-step. Notes went through a bare
  gpu-run job, v11-notes-20261008-064726 (bullet 20): check differing_keys ["notes"] only. The worktree was removed.
results (countable, e1):
- scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v11.{json,md}. Mean T2 .9105 (v10 .9092, FR .734), T1 0, T0 failures 0,
  clean pass 3/14 (same), mean T3 .071 (same), vias 644 (v10 640). Decision inconclusive. Vs null 14-0-0, vs FR 9-5-0 (same 5
  losses). Regression list empty.
- video: the gate is uncapped. Reroute before [0,591,0] (v10 capped [0,499,0]), one round accepted, after [0,571,0]. Referee
  unconnected 593->571 (T2 .593->.608). Wall time 280.4 s, only 19.6 s of margin to 300 s.
- No-op skip fired on 5 boards. Trivial-board runtimes went from 8.4/9.7/9.2/10.5 s to 4.2/4.3/4.6/5.3 s, and flat_hierarchy from
  15.3 to 6.3 s, with T2 unchanged. The 3 runtime losses to FR (3.2 to 3.6 s) remain. The skip tests FR's own unrouted count, so
  flat_hierarchy (3 unconnected) and custom_pads_test (1) are skipped while still incomplete, but v10's reroute did not fix them
  either.
- Misses: interf_u T3 is still 1 (track_dangling), though the builder's informational run had 0. Its runtime went from 126.6 to
  176.5 s. carte_test went from 14 to 15 unconnected (-.006, within tolerance) and from 46 to 85 s, because the new errors <=
  pre-round gate rejected all 3 rounds. pic_programmer went from 7 to 6 unconnected (+.008). I filed pcb-bqr (builder, P2)
  for interf_u, carte_test and the video margin.
files: scoreboard/{evaluated.txt,baselines/fr-keepout-smoke-v1.json,reports/*v11*}, runs/referee/{cmp_v11_v10.py,
  cmp_v11_v10.json,fr-keepout-v11-notes.md,v11-prenotes.json}; the v10 run moved to runs/eval/fr-keepout/smoke-78fe3ee
commands that worked: tools/gpu-run v11-score uv run python eval/jobs/score_release.py --spec router/candidates/fr-keepout.json
  --suite smoke --candidate-version 11 --router-commit a15f715 --stem 2026-10-08-smoke-v1-fr-keepout-v11   (bare); the same
  plus --report-only --notes runs/referee/fr-keepout-v11-notes.md --check runs/referee/v11-prenotes.json (bare, name v11-notes);
  python3 runs/referee/wait_job.py <job> 540 (3 calls); uv run python runs/referee/cmp_v11_v10.py
dead ends: none.
next: pcb-r6i (P2): versioned baseline copies, so a reject never replaces the unversioned file. Or score v12 if the builder
  ships one.
