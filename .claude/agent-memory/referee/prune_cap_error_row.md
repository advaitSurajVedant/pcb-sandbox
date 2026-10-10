---
name: prune-cap-error-row
description: The e5 "legal-completion pruning did not converge" row was the cap (30), fixed in e6 (cap 200); how to replay it and how to re-score stored boards with tiers() (tiers_rescore.py)
metadata:
  type: project
---

The e5 error row "DRCError: legal-completion pruning did not converge" means the pruning loop needed more than
MAX_PRUNE_ROUNDS = 30 rounds. It never means the loop cannot end: each round deletes everything an error names and
adds nothing. e6 (released 2026-10-10, RFC comms/rfc/2026-10-10-prune-cap.md option b) raises the cap to 200 and
changes nothing else in the scorer.

Checked with the released scorer itself (pcb-1w2, 2026-10-10, not a result): metrics.tiers() under e6 on the 10
stored boards gives the 7 scored rows identical to their e5 rows and the 3 error rows as 32 / 0.9281, 69 / 0.8554,
46 / 0.9630 (rounds / T2), equal to the replay on 10 of 10.

**Why:** fr-keepout v20's e5 verdict (no gain, reject) turned on two such rows. Under e5 the row stays a T0 failure
with T2 = 0 and that verdict stands; a stored row is only re-scored under e6 when the lead orders it.

**How to apply:**
- An e5 row with this error: report it as e5 says and name the cap. Do not score it by hand.
- Re-score stored boards under the current release: scoreboard/tools/tiers_rescore.py (--prune-cases, --run <run id>,
  --pairs). It calls tiers() as run_suite.py:118 does on a copy of the routed board and compares with the stored
  row. Only --prune-cases has run: try one board first with --run.
- The suite case's reference is NOT manifest["boards"][i]["reference"] (a flag): run_suite gets cases from
  build.materialize, which gives a path or None. dev-v2: None on all 56 boards, so no copy check there.
- Replay with a free cap: scoreboard/tools/prune_replay.py (cases are a table in the file). Check
  `rg MAX_PRUNE_ROUNDS eval/` first.
- Deleting whole dangling runs per round is not the same rule: same T2 on 10 of 10 but a different final board on 5
  of 10, and the 69-round board still needed 46.
- The rounds follow the longest dangling run, so the count moves between runs of one version.
- Small things: `rg -h` is help, the no-filename flag is `-I`. Related: [[bar-pairing-rerun]], [[e1-release-freeze]].
