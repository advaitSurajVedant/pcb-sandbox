---
name: plan-fix-version-after-verdict-walk-guard-suite-too
description: PLAN after a verdict whose promotion is blocked by a known short; the conditions walk must cover the guard suite and every version in the pipeline, which showed that the placement line has no promotable version and removed a branch of the hidden-run rule
metadata:
  type: feedback
---

Walk the promotion rule's conditions for EVERY version in the pipeline on BOTH suites (the one that decides and the
guard), not only for the version just scored on the deciding suite.

**Why:** PLAN c20261013-083201. My hidden-run rule had carried a branch "hold the run for placement-v6" for a day.
The Referee's place-v1 reading of 2026-10-11 (in Results the whole time) says placement-v4 rejects on the guard by
condition 4 (kitspace_aquarius, copper at the edge); placement-v6 = v4 + another switch, so it cannot pass the guard
either. Only the search had a clear path, so its fix version (joint-search-v3) was the long pole and placement-v6's
scoring went behind it. Found only because I printed the old guard line while sizing the Referee's order.

**How to apply:**
- Own count of conditions 1 and 4 on the deciding suite from the run reports' `rows` and the bar file's
  `clean_in_every_run` (runs/lead/plan-083201/cond.py, 20 lines): tells whether the known defect is the ONLY blocker
  before the builder's fix is ordered. Label it informational; give it to the Referee as a count to compare AFTER
  its reading.
- A fix version that removes a short reads line_gain NO by the Gain rules (none rewards a removed short). Fix a
  put-up rule for it before it exists (T0 true and T1 0 on every row, no new failure, mean T2 not more than the
  floor below the best's), and say that line_gain does not decide the promotion question.
- Builder bead for "best's command + one switch" on a search: a no-routing table of every STATE on both suites
  (CHANGED-BOARDS), routed control only on the changed boards, a four-word outcome, candidates file changes only
  with REGISTERED. Referee scoring bead created at the same PLAN, blocked by a dependency, item 0 = its ruling on
  standing rows (for a search: every state's placed board, not only the returned one).
- A hidden yes for version N and a fix version N+1: one [human] question with the strict default (own run).
- The lead's own `tools/holdout --status` prints 0 of 4 (the sandbox cannot read the tool's state folder): never a
  count; say so.
- Shell: a leading `cat > f <<EOF` is refused (again): Write first, then run. 13 calls, about 2.3 dollars.

Related: [[plan-send-verdict-and-walk-promotion-conditions]], [[plan-last-hidden-run-two-uses-rule-keyed-to-pending-verdict]],
[[plan-fix-version-on-frozen-line-beside-pending-series]]
