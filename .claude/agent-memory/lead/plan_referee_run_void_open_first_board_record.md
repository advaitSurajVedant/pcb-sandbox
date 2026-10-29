---
name: plan-referee-run-void-open-first-board-record
description: Referee run of v55 ran ~11 h and 55/55 boards were "no output board" (harness picked but never copied the pick to the output); two PLANs only counted boards done
metadata:
  type: feedback
---
A Referee scoring run can be void on every board while its progress count looks healthy. E196 v55 (run-both harness,
router/fr_keepout/e182_both.py): main() picked an arm and wrote e182.json but never copied the picked routed board to
argv[2], so all 55 rows read "no output board". Two PLANs reported "54 of 56 done" without opening one row.
Third repeat of the pattern "harness passes the builder's own launcher, fails in the Referee's s0" (E182, E189, E196).

**Why:** ~11 h of Referee compute and a day of the owner's bus directives lost; a one-row check at hour 1 would have
caught it.

**How to apply:** at every PLAN with a running Referee job, open its results.jsonl (runs/wt/<run>/runs/eval/<router>/
<suite>/results.jsonl) and count clean / "error" flags, not just lines. Every harness or wrapper version's builder
spec must test through eval/run_suite.py --boards on 2-3 small boards (the Referee's own entry), and score tasks say
"check one finished row within the first hour; kill and publish broken if void". See [[plan-harness-tested-in-builder-folder-fails-in-referee-s0]].
