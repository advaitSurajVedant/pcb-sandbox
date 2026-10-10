---
name: bar-pairing-rerun
description: How a candidate is paired with a multi-run champion bar and how the one re-run of changed boards is prepared (bar_pairing.py, aa_runs boards key), with the traps met on fr-keepout v20 under e5
metadata:
  type: project
---

A candidate is compared with a 3-run champion bar by giving eval.compare.decide a champion summary that holds the
rows of all three A/A runs (it groups by board and averages). scoreboard/tools/bar_pairing.py does the steps:
`prereg` (copies the bead's PAIRING and RE-RUN RULE texts into the report draft), `merge` (champions.json
champion_runs, sha256-checked, cross-checked board by board against the bar file; also `--runs` for first run plus
re-run), `publish` (release eval.baselines.publish on a stored run), `changed` (re-run rule a/b/c against the bar
file). publish and changed refuse to run until the draft holds both rule texts.

**Why:** program.md's Gain rules allow one re-run of changed boards only if it is decided before the new scores are
seen. A tool-enforced order is the evidence; a promise in a handoff is not (pcb-wfb step 2, 2026-10-10).

**How to apply:**
- Order: bd show --json to a file (alone in its Bash call), prereg, merge, only then publish and changed. Compute
  no decide() and no line_gain on first-run rows when a board changed: the verdict is computed once, after the re-run.
- scoreboard/tools/score_release.py cannot publish a run made by eval/jobs/aa_runs.py (it reads the spec from git at
  the router commit and expects runs/eval/<spec id>/): use bar_pairing.py publish. See [[champion-run-lookup]].
- --eval-root must be a checkout of the release commit with a clean eval/. With .git read-only in the sandbox, a
  live job's release worktree (runs/wt/<job>) works read-only; it disappears when that job ends, so step-3 work
  needs its own worktree through a gpu-run job. See [[gpu-run-detached-eval]].
- The re-run is a board-subset run: aa_runs.py plan runs take "boards" since 2026-10-10 (run_suite --boards). Its
  summary has meta.subset, and publish.status alone calls it "informational (... board subset)"; PROTOCOL.md has no
  text on subsets. Say so in the report; the lead decides how it reads.
- Verify a spec's file:line claim before building on it: the bead said aa_runs.py had --boards at line 166, but that
  line is in eval/run_suite.py. tools/gpu-run launches only committed eval/, so a missing option found in the launch
  step costs a whole step: check the launch path one step early, while the slot is still busy.
- A T0 failure in a first run may be an evaluator error row (flags ["error"], T0_integrity_ok true, null T1-T3,
  "legal-completion pruning did not converge", pcb-bmg): read the row's detail.error before calling it an integrity
  failure. It still counts as T0 fail with T2 = 0 by the board rule. See [[noise-floor-files]].
- v20 first run: 13 of 153 boards changed (12 dev-v2, 1 dev-v1, 0 synthetic); worst case 3900 s.
