task: pcb-ubg Score fr-keepout v10 on smoke-v1 under e1          status: done
cycle: 20261008-052529-c1
did:
- Preflight: pending.txt tops out at fr-keepout@v10. The spec at 78fe3ee is version 10, no job was running and there was no
  runs/wt/e1. Bullet-17 check (runs/referee/check_eval_attrs.py 1e396ba): ops export-dsn and import-ses, missing_ops [],
  missing_attrs []. Dry run clean.
- Bare launch v10-score-20261008-054122 (host pid 3107178), run 1305 s, exit 0. I waited in-step, so nothing was quarantined.
- The in-session --report-only --notes call failed at step "worktree": .git is read-only in this Bash sandbox. I ran the same
  args as a bare gpu-run job, v10-notes-20261008-060456 (exit 0, about 1 s): check differing_keys ["notes"] only. This is new
  playbook bullet score-candidate-release-20.
results (countable, e1):
- scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v10.{json,md}. Mean T2 .909 (v9 .908, FR .734), T1 0, T0 failures 0,
  clean pass 3/14 (same as v9), mean T3 .07 (v9 .71). Decision inconclusive. Vs null 14-0-0, vs FR 9-5-0 (same 5 losses).
- stickhub: solder_mask_bridge 10->0, deleted_copper 30->0, prune_rounds 8->0, unconnected 23->20 (T2 .898->.912). This
  matches the builder's informational numbers exactly. The builder's target of at most 18 was missed: the remaining 20 are
  Freerouting-bound (the first pass leaves 7 unrouted, and the reroute rounds report 62 to 67).
- No regressions: no board's T2 dropped, and 12/14 are the same as v9. interf_u 13->12 unconnected (+.005), but it gained 1
  track_dangling (T3 0->1, and the evaluator pruned 4 items). Its legalize/starved logs are identical to v9, so the change
  comes from a different time-bound reroute that the gate accepted at [0, 13, 1], not from the mask fix. Lead for the builder:
  the router's gate ships boards that its own DRC still scores with errors. I filed no bead; the lead can decide.
- Runtime: max board 277.4 s (video; 22.6 s of margin, v9 had 30.7 s), coldfire 266.5 s, stickhub 93.9->227.4 s (3 reroute
  rounds of 10 spots, 196 s). Small boards unchanged at 8 to 10 s, so pcb-3mq's no-op skip is still open.
files: scoreboard/{evaluated.txt,baselines/fr-keepout-smoke-v1.json,reports/*v10*}, runs/referee/{cmp_v10_v9.py,
  cmp_v10_v9.json,fr-keepout-v10-notes.md,v10-prenotes.json}, playbooks/active/score-candidate-release.md (bullet 20)
commands that worked: tools/gpu-run v10-score uv run python eval/jobs/score_release.py --spec router/candidates/fr-keepout.json
  --suite smoke --candidate-version 10 --router-commit 78fe3ee --stem 2026-10-08-smoke-v1-fr-keepout-v10   (bare); the same
  plus --report-only --notes runs/referee/fr-keepout-v10-notes.md --check runs/referee/v10-prenotes.json (bare, name v10-notes);
  python3 runs/referee/wait_job.py <job> 540;  python3 runs/referee/cmp_v10_v9.py
dead ends: the in-session score_release.py --report-only (.git read-only).
next: pcb-r6i (P2): versioned baseline copies, so a reject never replaces the unversioned file. Or score v11 if the builder ships one.
