task: pcb-r6i Keep scoreboard baselines on the best countable run, not the latest          status: done
cycle: 20261008-065044-c1
did:
- Claimed pcb-4my first, but pending.txt tops out at fr-keepout@v11, so per its step 1 I released it (open, unassigned)
  and claimed pcb-r6i. I left a comment on pcb-4my covering the new baseline rule and the router-commit pin (below).
- New scoreboard/tools/baseline_rule.py. The unversioned <id>-<sv>.json is replaced when there is no incumbent, when it
  is countable and the incumbent is not, or when the incumbent is not comparable (decide mismatch, e.g. e2 vs e1).
  Otherwise it is replaced only if the run is not a PROTOCOL §6 reject against the incumbent AND it beats the incumbent
  on the aggregate, lexicographically: T0 failures, T1 unmeasured, total T1, mean T2 by more than .01 (lead rule from
  pcb-4my), clean pass rate, T3 unmeasured, mean T3. A tie keeps the incumbent. eval/ is imported from --eval-root (the
  release worktree).
- score_release.py: copy_base writes scoreboard/baselines/<id>-v<N>-<sv>.json (preflight refuses an existing one; a
  --skip-run rerun with identical bytes is fine). The new step "baseline" runs the rule and copies over the
  unversioned file only on replace. The summary JSON has "baseline" {versioned, unversioned, action, reason,
  decision_vs_incumbent}. report_candidate.py: published.file is the unversioned file if its sha matches, else the
  matching versioned copy; it warns only if neither matches.
- Saved fr-keepout-v{1,3,4,5,6,7,8,9,10,11}-smoke-v1.json byte for byte from git history
  (runs/referee/save_versioned_baselines.py: summary_sha256 is matched to reports' published sha and evaluated.txt; 10
  saved, 0 unmatched or ambiguous). The unversioned fr-keepout-smoke-v1.json is unchanged (v11, byte-identical to the v11
  copy).
results (informational, HEAD eval/compare.py identical to e1):
- Replaying the rule over v1..v11 (runs/referee/replay_baseline_rule.py) gives incumbents v1>v3>v4>v5>v6. v7 is kept
  out (reject: shorts). v8 is in on T2, v9 and v10 on T3. v11 TIES v10: T2 +.0013, same T3 .071 and clean pass 3/14,
  decide inconclusive, 8-1-5 per board. So the rule would have kept v10, but the file holds v11 and the bead said not
  to restore. If the lead wants per-board W>L as a tie-break, that is a one-line change in lex_order.
- Tests: scoreboard/tests/test_baseline_rule.py, 10 passed (tools/q uv run pytest -q scoreboard/tests). Dry run lists
  step 11 (versioned target) and step 12 (baseline). Ran report_candidate with --eval-root . on the v10 run: it found
  the v10 versioned file, gave no published warning, and check differed only in notes/published/run_tree (expected).
- Not run end to end through a release worktree: .git is read-only in-session, and eval/jobs/score_release.py refuses
  uncommitted scoreboard/tools. The first real use will be the v12 score.
files: scoreboard/tools/{baseline_rule.py (new),score_release.py,report_candidate.py}, scoreboard/tests/
  test_baseline_rule.py (new), scoreboard/baselines/fr-keepout-v*-smoke-v1.json (10 new), playbooks/active/
  score-candidate-release.md (bullet 21), runs/referee/{save_versioned_baselines.py,replay_baseline_rule.py,r6i_check/}
commands that worked: python3 runs/referee/save_versioned_baselines.py [--dry-run]; uv run python
  scoreboard/tools/baseline_rule.py --new <v> --old <u> --eval-root .; uv run python runs/referee/replay_baseline_rule.py
dead ends: piping python output into python3 -c, or redirecting it, in a compound command was refused (permission);
  run the command bare.
open: the pb lint length cap fails on score-candidate-release (91 lines before my bullet, 97 now): the lead should
  split it. router/ HEAD 3c56bf6 (builder, pcb-bqr WIP) still has spec version 11, so resolve_router_commit picks it
  for v11. Pin --router-commit for v12.
next: pcb-4my if fr-keepout@v12 is pending (pin the v12 commit; read summary.baseline and put it in the notes);
  otherwise pcb-zwy (compare_reports.py).
