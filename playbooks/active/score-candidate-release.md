---
name: score-candidate-release
description: Score a candidate spec on a suite under the release evaluator from a detached worktree, publish it and write the §8 report with scoreboard/tools/report_candidate.py.
roles: [referee]
created: 2026-10-07
verified_by: [pcb-yr5, pcb-7cf]
---
## When to use
- [score-candidate-release-1] (+0/-0) A pending candidate (registry/pending.txt) needs a countable score while
  HEAD eval/ differs from the release tree (e2, in force: release 69e40e9, worktree commit = the one that adds the
  e2 line to eval/RELEASES; old e1: release 9b30057, worktree 1e396ba; never score under e1 now).
  If HEAD eval/ equals the release, skip the worktree and drop --eval-root. Suite run mechanics and
  baselines: playbook run-suite-baseline.

## Steps
- [score-candidate-release-15] (+11/-0) Steps 2-6 are one command since pcb-o7f (run from M with Bash
  run_in_background, since smoke takes about 16 min): `uv run python scoreboard/tools/score_release.py --spec
  router/candidates/<id>.json --suite smoke --candidate-version <N> --router-commit <h>`. Add `--dry-run` first
  (it prints the 14 steps and preflight_problems). The script appends `<id>@v<N> <h>` to evaluated.txt (ADR-0004)
  and removes the worktree. After you read the .md, add notes with the same args plus `--report-only --notes
  runs/referee/<id>-notes.md`, which uses a short-lived eval-only worktree. If a step fails after the run, the
  worktree is kept and `--skip-run` resumes from it. Manual fallback: playbook score-candidate-manual.
- [score-candidate-release-25] (+0/-0) Champion update per suite, no hand edit of champions.json (pcb-j7g): `uv run python
  scoreboard/tools/set_champion.py ... --dry-run`, then without (args: its docstring); "rows_equal" true, fix "review" keys.

## Verify
- [score-candidate-release-7] (+1/-0) Script summary line: "status" is the release name (e1), not
  "informational (...)"; "rows_equal" [true, true] (the champion and reference summaries in M/runs/eval match
  their published files); "warnings" empty apart from a spec that changed after the run.
- [score-candidate-release-23] (+1/-0) Until an evaluator checks track width (RFC evaluator-track-width-check):
  run the width scan of bullet 24 (`--width <run dir>`) on every candidate that draws copper outside Freerouting,
  and hold the promote if a T2 win rests on tracks under 0.1 mm (pcb-9dk: v17 pi-interface had 17 segments of
  0 mm). Quote W-T-L from the report's comparison fields: summary "wlt_champ" is [wins, losses, ties].
- [score-candidate-release-24] (+1/-0) Per-board compare after every score is one command (pcb-zwy; replaces the
  runs/referee/cmp_vN_vM.py and width_scan.py one-offs): `python3 scoreboard/tools/compare_reports.py --new
  scoreboard/reports/<new>.json --old scoreboard/reports/<champion or previous>.json --width runs/eval/<id>/<suite>`.
  It prints <= 20 lines (aggregates, W/T/L as wins/ties/losses, rule A, REGRESSED and NARROW boards first, then
  boards whose T0-T3/clean/status changed) and writes runs/referee/compare-<new>--<old>.json. Its width check counts
  only new copper (tracks not in runs/suites/<suite>/<board>/input.kicad_pcb). Write prenotes before launch and
  pass `--notes` on the first run (preflight refuses a missing file); a taken runs/eval/<id>/<suite>-<tag> name
  now gets a -prev-<UTC> suffix instead of failing step move_old.

## Pitfalls
- [score-candidate-release-11] (+0/-0) A dev run takes hours (about 8 h per Freerouting seed): use tools/gpu-run
  instead of tools/q and poll it in a later turn. This has not been tried inside a worktree yet.
- [score-candidate-release-14] (+0/-0) fr-keepout v3 smoke took 946 s (coldfire and video take about 220 s
  each). Foreground sleep is blocked, so wait with a python time.sleep loop that polls for summary.json
  (at most 540 s per Bash call, timeout 600000). That costs 2 turns instead of many short polls.
- [score-candidate-release-16] (+0/-0) Quarantine recovery (pcb-330; needed until RFC pcb-kak is fixed): a detached
  score job that exits during another role's step gets its scoreboard/ writes reverted and its reports moved to
  runs/quarantine/<cycle>/. The run in runs/eval/<id>/<suite>/ survives. Back it up, recreate the worktree
  (score-candidate-manual-2), restore router at the scored commit, cp the run in, then run score_release.py with the same args plus
  `--skip-run --notes <file> --check <quarantined json>`. Expect differing_keys ["notes"] only. Nothing reroutes.
- [score-candidate-release-17] (+7/-0) router/ calls to eval.kicad_py run against the release eval/ (pcb-e4s: v7 op
  "refill" was HEAD-only, so 4 boards exited 1 and v7 was rejected). Before launch, check `rg -n 'kicad_py.run' router/`
  ops in `git show 1e396ba:eval/kicad_py.py`; the dry run misses this. If an op is missing, still score, and note it.
- [score-candidate-release-18] (+5/-0) Launch bare (`tools/gpu-run ...` alone; a wrapped call dies in the sandbox, pid 16, pcb-6xe).
  Poll bare too: a chained `tools/gpu-run --status <id>` reports a live job as "killed" (pcb-aiy).
- [score-candidate-release-19] (+0/-0) If the dry run gives preflight_problems "runs/wt/e1 already exists" and no score job
  is running, the builder may have left its e1 verification worktree there (pcb-jp6: created 04:06; `git -C runs/wt/e1
  status --porcelain` showed only untracked router/ and scripts/, with nothing under eval). Keep its outputs and free
  the path with `git worktree move runs/wt/e1 runs/wt/e1-<owner>-<tag>`, then repeat the dry run. Use --skip-run only
  for your own unfinished run.
- [score-candidate-release-20] (+5/-0) If the in-session `--report-only --notes` call fails at step "worktree" with
  "could not create directory of '.git/worktrees/e1': Read-only file system" (pcb-ubg, 2026-10-08), the Bash sandbox
  has .git read-only. Run the same args as a bare `tools/gpu-run <name>-notes uv run python eval/jobs/score_release.py
  ... --report-only --notes <file> --check <pre-notes copy of the json>`. It takes about 1 s, so wait_job.py returns
  at once. Expect "check" differing_keys ["notes"] only.
- [score-candidate-release-21] (+2/-0) Baselines (pcb-r6i): score_release.py always writes
  scoreboard/baselines/<id>-v<N>-<sv>.json (preflight refuses an existing one) and copies it over the unversioned
  <id>-<sv>.json only when scoreboard/tools/baseline_rule.py says replace: no incumbent, or not a §6 reject against
  the incumbent AND better on the aggregate (T0 failures, T1, mean T2 by more than .01, clean pass, T3). A reject or a
  tie keeps the incumbent, so never restore by hand. Read the summary's "baseline" {action, reason} and put it in the
  report notes. report_candidate.py finds the versioned copy when the unversioned file holds another run.
- [score-candidate-release-22] (+1/-0) Router champions (pcb-urr, 2026-10-08): champions.json names a promoted router
  <id>@v<N> with champion_run (runs/eval/<id>@v<N>/<suite>/summary.json). report_candidate.py reads the champion
  rows from champion_run, rebuilds it from champion_results when missing, and exits with "champion rows were
  overwritten" when its sha256 differs: move that file aside and rerun --report-only. It refuses champion id ==
  candidate id. After a promote, add champion_run for every suite the router now holds. The report's
  champion.results.run says which file was read.
