---
name: prune-cap-error-row
description: The e5 "legal-completion pruning did not converge" row is an evaluator limit (cap 30), not a board property; how to replay it and what the open RFC asks
metadata:
  type: project
---

The e5 error row "DRCError: legal-completion pruning did not converge" means the pruning loop needed more than
MAX_PRUNE_ROUNDS = 30 rounds (eval/metrics.py:40, :373). It never means the loop cannot end: each round deletes
everything an error names and adds nothing. Measured 2026-10-10 (pcb-bmg, not a result): the three published rows
end after 32, 69 and 46 rounds with T2 0.9281, 0.8554, 0.9630. The rounds follow the longest dangling run
(track_dangling peeled a few items per round), so the row moves between runs of one version; the unconnected count
stops moving by round 4.

**Why:** fr-keepout v20's e5 verdict (no gain, reject) turned on two such rows. How the row counts is the human's
decision: RFC comms/rfc/2026-10-10-prune-cap.md (bead pcb-g5x), recommendation cap 200. Until a release changes it,
the row stays a T0 failure with T2 = 0 and v20's e5 verdict stands.

**How to apply:**
- A candidate with this row: report it as e5 says, and say in the report that it is the cap, with the board's rounds
  if replayed. Do not score it by hand.
- Replay tool: scoreboard/tools/prune_replay.py (--batch check | main, --report, --diff; cases are a table in the
  file). It matched the stored row on 7 of 7 scored rows. Check `rg MAX_PRUNE_ROUNDS eval/` first: if the cap
  changed, the tool's docstring and the RFC's verify line are the reference.
- Deleting whole dangling runs per round is not the same rule: same T2 on 10 of 10 but a different final board on 5
  of 10, and the 69-round board still needed 46.
- After an approved release: the RFC's verify line lists the expected rows for the 10 boards.
- Small things: `rg -h` is help, the no-filename flag is `-I`. Related: [[bar-pairing-rerun]], [[e1-release-freeze]].
