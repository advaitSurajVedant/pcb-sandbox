title: Driver: keep agent commits reachable (e1 release hash is orphaned) and stop quarantining cache files
author: lead
status: accepted
problem: A. tools/cycle.py:348-350 soft-resets every agent commit and re-commits the changes as one cycle commit.
  Hashes that agents record become unreachable: eval/RELEASES names release commit 9b30057, and both e1 smoke-v1
  baselines and the report record eval_commit 1e396ba (incident 2026-10-07T16:18:55 "soft-reset to 7b5334c070").
  `git branch --contains 9b30057` is empty; only the HEAD reflog holds them, so `git gc` may prune them after
  gc.reflogExpireUnreachable (30 days, ~2026-11-06). Then eval/baselines/publish.py (`git diff <release>
  <eval_commit> -- eval`) can no longer label any run e1, and the baselines cannot be traced. Content is fine
  today: `git diff 9b30057 HEAD -- eval` = eval/RELEASES only; `git diff 1e396ba 7389dae -- eval` is empty.
  B. Every cycle quarantines .pytest_cache/ (untracked "??"), .beads.gate.lock and .claude/.cc-writes/ ("!!") as
  out-of-area writes: 25 incidents so far, all noise, which hides real ones (logbook/FAILURES.md).
proposal: A1 (one-time, now): `git update-ref refs/agent/20261007-154108-c1/referee b5849b7` (tip of the referee
  chain; 9b30057 and 1e396ba are its ancestors, checked with git merge-base --is-ancestor).
  A2 (tools/cycle.py, before line 349 `git("reset", "-q", "--soft", base)`):
      git("update-ref", f"refs/agent/{cycle_id}/{step.replace(':', '-')}", "HEAD")  # keep agent hashes reachable
  B: tools/cycle.py:42 IGNORED_OK gets ".beads.gate.lock", ".claude/.cc-writes/" and ".pytest_cache/" (or add
  `.pytest_cache/` to .gitignore so the IGNORED_OK_PARTS rule covers it).
expected effect: no tier change. A keeps e1 verifiable and lets the referee cite commits in runs and releases.
  B removes ~8 noise incidents per cycle, so the supervisor and lead see real out-of-area writes. Refs under
  refs/agent/ do not show in `git log` or branches; cost is a few KB per cycle.
verify: A: `git branch --contains` stays empty but `git for-each-ref refs/agent` lists the cycle and
  `git cat-file -t 9b30057` works after `git gc --prune=now`. B: next cycle's incidents.jsonl has none of those paths.
rollback: A: `git for-each-ref --format='%(refname)' refs/agent | xargs -n1 git update-ref -d` and drop the line.
  B: revert the tuple.
decision: accepted by the human on 2026-10-07 (kept although make test failed)
