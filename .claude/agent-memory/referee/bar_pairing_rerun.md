---
name: bar-pairing-rerun
description: How a candidate is paired with a multi-run champion bar, how the one re-run of changed boards is prepared and how the verdict is computed (bar_pairing.py, aa_runs boards key, verdict_rerun.py), with the traps met on fr-keepout v20 under e5 (error rows that move between runs)
metadata:
  type: project
---

A candidate is compared with a 3-run champion bar by giving eval.compare.decide a champion summary that holds the
rows of all three A/A runs (it groups by board and averages). scoreboard/tools/bar_pairing.py does the steps:
`prereg` (copies the bead's PAIRING and RE-RUN RULE texts into the report draft), `merge` (champions.json
champion_runs, sha256-checked, cross-checked board by board against the bar file; also `--runs` for first run plus
re-run), `publish` (release eval.baselines.publish on a stored run), `changed` (re-run rule a/b/c against the bar
file). publish and changed refuse to run until the draft holds both rule texts. The verdict after the re-run is
scoreboard/tools/verdict_rerun.py (CFG block per candidate; `--check` prints no score; playbook draft
score-vs-multi-run-bar).

**Why:** program.md's Gain rules allow one re-run of changed boards only if it is decided before the new scores are
seen. A tool-enforced order is the evidence; a promise in a handoff is not (pcb-wfb, 2026-10-10).

**How to apply:**
- Order: bd show --json to a file (alone in its Bash call), prereg, merge, only then publish and changed. Compute
  no decide() and no line_gain on first-run rows when a board changed: the verdict is computed once, after the re-run.
  Write the Gain-rule definitions into the verdict tool's docstring before opening a re-run row; anything added
  afterwards (an extra "without boards" variant) is labelled "added after the numbers were seen".
- scoreboard/tools/score_release.py cannot publish a run made by eval/jobs/aa_runs.py (it reads the spec from git at
  the router commit and expects runs/eval/<spec id>/): use bar_pairing.py publish. See [[champion-run-lookup]].
- --eval-root must be a checkout of the release commit with a clean eval/. `git worktree add --detach runs/wt/<name>
  <release commit>` worked from the Bash sandbox on 2026-10-10 (earlier .git was read-only: then go through a
  gpu-run job, see [[gpu-run-detached-eval]]). Remove the worktree at the end of the step.
- compare_reports.py does `from eval import compare` from the main tree: import it after bar_pairing.release_eval.
- The re-run is a board-subset run: aa_runs.py plan runs take "boards" (run_suite --boards). Its summary has
  meta.subset, and publish.status alone calls it "informational (... board subset)"; never publish or pair it alone.
- Verify a spec's file:line claim before building on it (the bead's "--boards at line 166" was run_suite.py's).
  tools/gpu-run launches only committed eval/, so check the launch path one step early. A spec and plan under
  runs/ are untracked and need no commit: with eval/ and router/ untouched, prereg, spec, plan, dry-run and the
  bare launch fit in one step of about 19 calls (pcb-pfo, job e5-v21, 2026-10-10). Bare `tools/gpu-run --status`
  lists names only; ask for the newest job by id to see its state.
- An evaluator error row (flags ["error"], T0_integrity_ok true, null T1-T3, "legal-completion pruning did not
  converge" = more than MAX_PRUNE_ROUNDS 30, pcb-bmg) counts as T0 fail with T2 = 0 by the board rule, and it MOVES
  between boards from run to run: v20 had it on NRC2016_usb_sio in the first run (re-run: 0.8795 after 29 rounds)
  and on 4_digit_hex_display in the re-run (first run: 0.963 after 25 rounds). v16: 0 error rows in 459. Report
  prune rounds per version and the arithmetic without every error-row board. See [[noise-floor-files]].
- decide() takes a board with one error row as T2 = 0 (None in the mean); the Use rule takes the mean of the two
  rows. Report both; each verdict keeps its own answer.
- v20 result (e5, 2026-10-10): line_gain no and rule A reject, both decided by the two error rows; without those two
  boards (arithmetic only) all three Gain rules hold (+0.0171 on 54 boards) and dev-v2 says promote. No hidden-test
  run was made (0 of 4 used).
