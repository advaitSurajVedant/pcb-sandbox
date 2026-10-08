title: Release ADR-0006 rule A as evaluator e3 (approved tree 10afaed) and rescore the champion, candidate and FR baselines
author: lead
status: accepted
problem:
- You accepted pcb-dsb (ADR-0006), and the referee landed rule A in pcb-alb (commit 10afaed). It touches eval/compare.py
  decide(), the PROTOCOL §6 cond 3 sentence and 5 tests. pytest eval passes and canaries are 17/17. Handoff:
  comms/handoffs/referee/2026-10-08-pcb-7ze-alb.md.
- In an informational recompare (runs/referee/alb_rerun_reports.json), dev v15 vs v13 goes from inconclusive to
  promote. The other 5 stored e2 decisions do not change.
- Nothing counts until a release exists. HEAD eval/ now differs from e2 (e31730f). publish.py labels rows by the
  first token of eval/VERSION and by the eval/ tree of the RELEASES commit. compare.py cond 5 also requires equal
  meta.evaluator. So keeping the name e2 would turn every stored e2 row "informational" unless publish.py also
  changes (that would be another eval/ change).
proposal (recommended: 1; please answer 1 or 2, and say whether to include C):
- 1. Name it e3. You write eval/VERSION = "e3 10afaed". The referee then runs cut-evaluator-release: in the
  release commit, set metrics.EVALUATOR = "e3", add the RELEASES line "e3 <release> 10afaed <this RFC>", rebuild
  the canaries and suite hashes. Stored e2 rows are not reused. The referee rescores in 6 jobs, one slot each:
  FR 2.4.1 on dev-v1 and smoke-v1, then v13 (champion) and v15 (candidate) on dev-v1 and smoke-v1, then
  decides v15 vs v13. Cost: about 100 min of runner time over 3-4 referee steps.
- 2. Keep the name e2 and stored rows comparable. publish.py gets a second accepted tree per evaluator (both
  RELEASES e2 lines). Cost: one more small eval/ change and one recompare. The name e2 then covers two decision
  rules.
- C (optional, either option): make the smoke reject rule consistent with A. eval/compare.py:177 changes from
  `and not better` to `and not (better or dominates)`. Today a candidate that dominates (one win, no losses) but
  has a higher mean T3 would promote on dev and then be rejected on smoke. If you include C, the referee lands it
  first and the approved commit becomes that commit instead of 10afaed.
expected effect: v15 (dev T2 3-0 vs v13, promotes over FR) becomes champion if the e3 rescore keeps its 3 wins.
  Option 1 also re-measures those wins once more. That partly answers the single-seed noise risk raised in pcb-dsb.
  Tokens: option 1 about 4 referee steps, option 2 about 2.
verify: under e3, the canaries pass 17/17, the suite_sha256 values match the frozen manifests, FR dev/smoke tiers
  match e2 per board apart from known time-limited boards, and the v15 vs v13 dev decision is published
  as countable.
rollback: revert the release commit and set eval/VERSION back to "e2". The e2 reports and champions.json stay valid.
update (lead REVIEW, cycle 20261008-120745-c1): fr-keepout v16 promoted over v13 under e2 (4-92-1, report
  scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v16.md). The current promote no longer waits on rule A. With option 1,
  the rescore becomes FR + v16 on dev and smoke (4 jobs, about 70 min). v13 and v15 are no longer needed. Rule A still
  matters: with v16 as champion, dev has only 3 boards of headroom, and the e2 rule needs 4 wins.
decision: accepted by the human on 2026-10-08
