---
name: plan-harness-pick-key-prepour-keeps-illegal-arm
description: E176 job's in-harness [shorts, open, errors] key is pre-pour and ranks opens before rule errors, so it kept the plan arm on clean 74Logic (33 open/562 err vs v40 arm "226 open") — read with the scorer, fix the pick on saved boards
metadata:
  type: feedback
---
A builder "run both arms, keep better" harness (e161/e176 launchers) reports v40's arm as 226 open on 74Logic, a board the Referee's v40 finishes clean. The log key [shorts, open, errors] is counted before pours are filled and ranks opens before rule errors, so it kept the plan arm with 562 spacing errors.

**Why:** in-harness counts are not the scorer's; illegal copper never counts as routed, and pour fill closes plane-net opens.

**How to apply:** when a job log says a clean board's v40 arm has many opens, don't trust either arm's count: the read scores routed boards with eval score() (zones filled, board rules) against the Referee's v40 rows, and pre-rule a pick fix replayed on the saved boards (no new job) if clean boards are lost. Check the log's `e161.kept` per board first. Related: [[plan-recount-no-baseline-use-referee-champion-boards]].
