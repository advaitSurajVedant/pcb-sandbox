---
name: score-candidate-release
description: Score a candidate spec on a suite under the release evaluator from a detached worktree, publish it and write the §8 report with scoreboard/tools/report_candidate.py.
roles: [referee]
created: 2026-10-07
verified_by: [pcb-yr5, pcb-7cf]
---
## When to use
- [score-candidate-release-1] (+0/-0) A pending candidate (registry/pending.txt) needs a countable score while
  HEAD eval/ differs from the release tree (e1: release 9b30057, worktree commit 1e396ba = release + RELEASES).
  If HEAD eval/ equals the release, skip the worktree and drop --eval-root. Suite run mechanics and
  baselines: playbook run-suite-baseline.

## Steps
- [score-candidate-release-15] (+7/-0) Steps 2-6 are one command since pcb-o7f (run from M with Bash
  run_in_background, since smoke takes about 16 min): `uv run python scoreboard/tools/score_release.py --spec
  router/candidates/<id>.json --suite smoke --candidate-version <N> --router-commit <h>`. Add `--dry-run` first
  (it prints the 14 steps and preflight_problems). The script appends `<id>@v<N> <h>` to evaluated.txt (ADR-0004)
  and removes the worktree. After you read the .md, add notes with the same args plus `--report-only --notes
  runs/referee/<id>-notes.md`, which uses a short-lived eval-only worktree. If a step fails after the run, the
  worktree is kept and `--skip-run` resumes from it. The manual steps below are the fallback.
- [score-candidate-release-2] (+1/-0) Worktree with the release eval/ and current router/ (M = /home/advait/pcb-sandbox,
  written out in every command): `git worktree add --detach runs/wt/e1 1e396ba`, then
  `git -C runs/wt/e1 restore --source=master --worktree -- router`; `git -C runs/wt/e1 status --porcelain -- eval`
  must print nothing. Note the router commit: `git log -1 --format=%h -- router`.
- [score-candidate-release-3] (+1/-0) Run and publish inside the worktree, in one Bash call:
  `cd M/runs/wt/e1 && tools/q uv run python -m eval.run_suite router/candidates/<id>.json smoke` (fr-keepout
  smoke: about 10 min, so start it in the background), then `uv run python -m eval.baselines.publish
  runs/eval/<id>/smoke/summary.json`.
- [score-candidate-release-4] (+1/-0) Copy to the main tree with absolute paths (move an older
  M/runs/eval/<id>/smoke aside first): `cp -r M/runs/wt/e1/runs/eval/<id>/smoke M/runs/eval/<id>/` and
  `cp M/runs/wt/e1/scoreboard/baselines/<id>-smoke-v1.json M/scoreboard/baselines/`.
- [score-candidate-release-5] (+1/-0) Report, run from M while the worktree still exists (it imports eval from
  there): `tools/q uv run python scoreboard/tools/report_candidate.py --spec router/candidates/<id>.json
  --suite smoke --eval-root runs/wt/e1 --router-commit <h>`. Read the .md table, write the analysis to
  runs/referee/<id>-notes.md (one note per paragraph), rerun with `--notes runs/referee/<id>-notes.md`.
  Output: scoreboard/reports/<finished date>-<suite_version>-<id>.{json,md}.
- [score-candidate-release-6] (+1/-0) `echo <id> >> M/scoreboard/evaluated.txt`; champions.json changes only
  on decision "promote" (smoke never promotes). Then `git worktree remove --force runs/wt/e1 && git worktree prune`.

## Verify
- [score-candidate-release-7] (+1/-0) Script summary line: "status" is the release name (e1), not
  "informational (...)"; "rows_equal" [true, true] (the champion and reference summaries in M/runs/eval match
  their published files); "warnings" empty apart from a spec that changed after the run.
- [score-candidate-release-8] (+0/-0) Regression check of the script (worktree at 1e396ba present): spec
  fr-keepout, `--suite smoke --eval-root runs/wt/e1 --router-commit b0a0669 --notes R --out-dir
  runs/referee/repro --stem 2026-10-07-smoke-v1-fr-keepout --check R` with R =
  scoreboard/reports/2026-10-07-smoke-v1-fr-keepout.json gives "identical": true (pcb-7cf, byte-identical).

## Pitfalls
- [score-candidate-release-9] (+1/-0) After a `cd` into the worktree persists, relative writes land in the
  worktree copy and are lost on remove (yr5: evaluated.txt). Write main-tree files with absolute paths; the
  report script writes relative to its own location, so its cwd does not matter.
- [score-candidate-release-10] (+1/-0) Remove the worktree only after the report: --eval-root must exist,
  and the script stops if eval.__file__ resolves outside it.
- [score-candidate-release-11] (+0/-0) A dev run takes hours (about 8 h per Freerouting seed): use tools/gpu-run
  instead of tools/q and poll it in a later turn. This has not been tried inside a worktree yet.
- [score-candidate-release-12] (+0/-0) To score an older router version (pcb-92q: v3 while master had v4), run
  `git -C runs/wt/e1 restore --source=<commit> --worktree -- router`. The files are then untracked in the
  worktree, so `git diff <commit> -- router` lists them as deletions. Check them with
  `python3 scoreboard/tools/check_router_pin.py runs/wt/e1 <commit>` instead (expect mismatch [] and extra
  []), and also look for a field that only that version writes in candidate_info. Move the earlier run to
  M/runs/eval/<id>/smoke-<old commit> and pass `--stem <date>-<suite_version>-<id>-<tag>` so the earlier
  report is kept. The generated .md still says "restored from master"; the --router-commit hash is the true
  source, so say so in a note.
- [score-candidate-release-13] (+0/-0) Candidate ids have no version. If scoreboard/evaluated.txt already
  lists an id, the current router/ may still be unscored: compare the latest report's router_commit with
  `git log -1 --format=%h -- router`. pcb-92q appended the plain id again, as PROTOCOL §8 says.
- [score-candidate-release-14] (+0/-0) fr-keepout v3 smoke took 946 s (coldfire and video take about 220 s
  each). Foreground sleep is blocked, so wait with a python time.sleep loop that polls for summary.json
  (at most 540 s per Bash call, timeout 600000). That costs 2 turns instead of many short polls.
- [score-candidate-release-16] (+0/-0) Quarantine recovery (pcb-330; needed until RFC pcb-kak is fixed): a detached
  score job that exits during another role's step gets its scoreboard/ writes reverted and its reports moved to
  runs/quarantine/<cycle>/. The run in runs/eval/<id>/<suite>/ survives. Back it up, recreate the worktree
  (step 2), restore router at the scored commit, cp the run in, then run score_release.py with the same args plus
  `--skip-run --notes <file> --check <quarantined json>`. Expect differing_keys ["notes"] only. Nothing reroutes.
- [score-candidate-release-17] (+4/-0) router/ calls to eval.kicad_py run against the release eval/ (pcb-e4s: v7 op
  "refill" was HEAD-only, so 4 boards exited 1 and v7 was rejected). Before launch, check `rg -n 'kicad_py.run' router/`
  ops in `git show 1e396ba:eval/kicad_py.py`; the dry run misses this. If an op is missing, still score, and note it.
- [score-candidate-release-18] (+3/-0) Launch bare (`tools/gpu-run ...` alone; a wrapped call dies in the sandbox, pid 16, pcb-6xe).
  Poll bare too: a chained `tools/gpu-run --status <id>` reports a live job as "killed" (pcb-aiy).
- [score-candidate-release-19] (+0/-0) If the dry run gives preflight_problems "runs/wt/e1 already exists" and no score job
  is running, the builder may have left its e1 verification worktree there (pcb-jp6: created 04:06; `git -C runs/wt/e1
  status --porcelain` showed only untracked router/ and scripts/, with nothing under eval). Keep its outputs and free
  the path with `git worktree move runs/wt/e1 runs/wt/e1-<owner>-<tag>`, then repeat the dry run. Use --skip-run only
  for your own unfinished run.
- [score-candidate-release-20] (+1/-0) If the in-session `--report-only --notes` call fails at step "worktree" with
  "could not create directory of '.git/worktrees/e1': Read-only file system" (pcb-ubg, 2026-10-08), the Bash sandbox
  has .git read-only. Run the same args as a bare `tools/gpu-run <name>-notes uv run python eval/jobs/score_release.py
  ... --report-only --notes <file> --check <pre-notes copy of the json>`. It takes about 1 s, so wait_job.py returns
  at once. Expect "check" differing_keys ["notes"] only.
- [score-candidate-release-21] (+0/-0) Baselines (pcb-r6i): score_release.py always writes
  scoreboard/baselines/<id>-v<N>-<sv>.json (preflight refuses an existing one) and copies it over the unversioned
  <id>-<sv>.json only when scoreboard/tools/baseline_rule.py says replace: no incumbent, or not a §6 reject against
  the incumbent AND better on the aggregate (T0 failures, T1, mean T2 by more than .01, clean pass, T3). A reject or a
  tie keeps the incumbent, so never restore by hand. Read the summary's "baseline" {action, reason} and put it in the
  report notes. report_candidate.py finds the versioned copy when the unversioned file holds another run.
