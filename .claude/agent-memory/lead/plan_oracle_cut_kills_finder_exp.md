---
name: plan-oracle-cut-kills-finder-exp
description: When an oracle handed the exact blockers fails its gate, stop the experiment that would find those blockers itself, same PLAN (E417 -> E425)
metadata:
  type: feedback
---
An oracle that cut exactly the trunk runs blocking opens (E417) freed nothing: Aleste 35 opens vs v63 33-36, karabas 18 vs 12-14. The two-pass finder (E425) could not beat it, so it was stopped the same PLAN without waiting for the oracle's read step.

**Why:** a finder is bounded by its oracle; waiting a cycle only holds a slot over the cap.
**How to apply:** at PLAN, read the oracle's rows.jsonl directly (empty out.log is normal); if the gate fails, stop the dependent exp, force-close its bead (`bd close --force`, it is blocked by the oracle bead), and keep the oracle's read step for its lesson. Gate one-run results against the base's best run, not its mean, when the base spreads ([[plan-gate-on-end-result-not-tool-count]]).
