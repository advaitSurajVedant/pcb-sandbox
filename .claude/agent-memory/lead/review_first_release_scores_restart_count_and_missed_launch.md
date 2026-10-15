---
name: review-first-release-scores-restart-count-and-missed-launch
description: REVIEW when a release's first table arrives without the ordered verdicts or launch: judge the gain per board yourself, apply the Best rule (count restarts, plateau lifted), re-order the launch in bead notes after checking the job slot
metadata:
  type: feedback
---
At REVIEW c20261015-095502 the Referee published the e9 dev-v2 table (v21 32, v23 35, v25 37 of 56) but wrote no
line_gain verdicts and launched place run 1 instead of the v25 confirm my note ordered first. I judged the gain from
the rows (per-board clean diff + T0_integrity_ok/T1_shorts counts + mean T2: runs/lead/ scripts), and by the ledger's
Best rule (precedent at e4/e8: a line's first scored versions under a new release set its best and the since-gain
count restarts) set best = v25 and the router count to 0 of 6, lifting a plateau declared before any e9 score.
`tools/gpu-run --status` showed the place job had already ended, so the confirm can go first next step.

**Why:** the brief says judge from numbers when no verdict exists; the Best rule is in History, not program.md, so
rg "Best rule" in methods.md before deciding a plateau. A finished job frees the 1-per-role slot.
**How to apply:** check `tools/gpu-run --status` before writing Next; put the re-order in the bead (Referee follows
its own handoff's Next otherwise); check a builder's own recount against the scorer's required_joins fields.
Related: [[plan-screen-gain-confirm-without-champion-reruns]], [[review-plateau-before-first-score]].
