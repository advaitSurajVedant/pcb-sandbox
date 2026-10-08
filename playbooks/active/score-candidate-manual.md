---
name: score-candidate-manual
description: Manual fallback for score-candidate-release: score a candidate by hand in a release worktree when scoreboard/tools/score_release.py cannot run or resume (--skip-run).
roles: [referee]
created: 2026-10-08
verified_by: [pcb-yr5, pcb-7cf]
---
## When to use
- [score-candidate-manual-1] (+0/-0) Only when score_release.py (playbook score-candidate-release) fails in a way that
  --skip-run cannot resume, or one step must be redone by hand. Split from score-candidate-release by the lead
  (2026-10-08); bullet numbers match the old score-candidate-release-N ids.

## Steps
- [score-candidate-manual-2] (+1/-0) Worktree with the release eval/ and current router/ (M = /home/advait/pcb-sandbox,
  written out in every command): `git worktree add --detach runs/wt/e1 1e396ba` (under e2 use the commit that
  adds the e2 line to eval/RELEASES instead of 1e396ba; the path name runs/wt/e1 can stay), then
  `git -C runs/wt/e1 restore --source=master --worktree -- router`; `git -C runs/wt/e1 status --porcelain -- eval`
  must print nothing. Note the router commit: `git log -1 --format=%h -- router`.
- [score-candidate-manual-3] (+1/-0) Run and publish inside the worktree, in one Bash call:
  `cd M/runs/wt/e1 && tools/q uv run python -m eval.run_suite router/candidates/<id>.json smoke` (fr-keepout
  smoke: about 10 min, so start it in the background), then `uv run python -m eval.baselines.publish
  runs/eval/<id>/smoke/summary.json`.
- [score-candidate-manual-4] (+1/-0) Copy to the main tree with absolute paths (move an older
  M/runs/eval/<id>/smoke aside first): `cp -r M/runs/wt/e1/runs/eval/<id>/smoke M/runs/eval/<id>/` and
  `cp M/runs/wt/e1/scoreboard/baselines/<id>-smoke-v1.json M/scoreboard/baselines/`.
- [score-candidate-manual-5] (+1/-0) Report, run from M while the worktree still exists (it imports eval from
  there): `tools/q uv run python scoreboard/tools/report_candidate.py --spec router/candidates/<id>.json
  --suite smoke --eval-root runs/wt/e1 --router-commit <h>`. Read the .md table, write the analysis to
  runs/referee/<id>-notes.md (one note per paragraph), rerun with `--notes runs/referee/<id>-notes.md`.
  Output: scoreboard/reports/<finished date>-<suite_version>-<id>.{json,md}.
- [score-candidate-manual-6] (+1/-0) `echo <id> >> M/scoreboard/evaluated.txt`; champions.json changes only
  on decision "promote" (smoke never promotes). Then `git worktree remove --force runs/wt/e1 && git worktree prune`.

## Verify
- [score-candidate-manual-8] (+0/-0) Regression check of the script (worktree at 1e396ba present): spec
  fr-keepout, `--suite smoke --eval-root runs/wt/e1 --router-commit b0a0669 --notes R --out-dir
  runs/referee/repro --stem 2026-10-07-smoke-v1-fr-keepout --check R` with R =
  scoreboard/reports/2026-10-07-smoke-v1-fr-keepout.json gives "identical": true (pcb-7cf, byte-identical).

## Pitfalls
- [score-candidate-manual-9] (+1/-0) After a `cd` into the worktree persists, relative writes land in the
  worktree copy and are lost on remove (yr5: evaluated.txt). Write main-tree files with absolute paths; the
  report script writes relative to its own location, so its cwd does not matter.
- [score-candidate-manual-10] (+1/-0) Remove the worktree only after the report: --eval-root must exist,
  and the script stops if eval.__file__ resolves outside it.
- [score-candidate-manual-12] (+0/-0) To score an older router version (pcb-92q: v3 while master had v4), run
  `git -C runs/wt/e1 restore --source=<commit> --worktree -- router`. The files are then untracked in the
  worktree, so `git diff <commit> -- router` lists them as deletions. Check them with
  `python3 scoreboard/tools/check_router_pin.py runs/wt/e1 <commit>` instead (expect mismatch [] and extra
  []), and also look for a field that only that version writes in candidate_info. Move the earlier run to
  M/runs/eval/<id>/smoke-<old commit> and pass `--stem <date>-<suite_version>-<id>-<tag>` so the earlier
  report is kept. The generated .md still says "restored from master"; the --router-commit hash is the true
  source, so say so in a note.
- [score-candidate-manual-13] (+0/-0) Candidate ids have no version. If scoreboard/evaluated.txt already
  lists an id, the current router/ may still be unscored: compare the latest report's router_commit with
  `git log -1 --format=%h -- router`. pcb-92q appended the plain id again, as PROTOCOL §8 says.
  (Since ADR-0004, score_release.py writes `<id>@v<N> <h>`; this applies to old plain-id lines only.)
