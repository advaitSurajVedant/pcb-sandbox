---
name: plan-fix-version-on-frozen-line-beside-pending-series
description: PLAN that orders a default-off fix version of the pinned router while a Referee run series is still to start from the main tree; sizing the no-worse rule from stored records
metadata:
  type: feedback
---

PLAN c20261012-121921 (pcb-mh3e fr-keepout-v23, pcb-h8bb its scoring, note on pcb-n4o3). Cost about $1.9 of $4, 20 calls.

- **Size the no-worse rule by where the changed callee is started, from stored records.** A switch inside the
  fallback's grid can act only on boards whose record has `fallback.batches` (the grid was called): 28 of 56 dev-v2,
  23 of 35 place-v2, not 91. One look.py over my earlier split tables (runs/lead/plan-110532/split-*.json) gave it,
  plus the boards that end connected today (the ones a new obstacle can cost) and the deadline-stopped ones (noisy).
  **Why:** my REVIEW handoff had proposed "all 91 boards + a whole dev-v2 run by the builder": 2 to 3 steps more for
  nothing the Referee's run does not give. **How to apply:** write the departure from the handoff's proposal in Next
  and History before any data; worse = better of 2 ON worse than worse of 2 OFF, on the tuple [shorts, open, errors].
- **A router edit and a pending main-tree series: do not hold the builder back, pin the series.** Note on the series'
  bead at the same PLAN: one commit for all N runs, named by `git log -3 -- router` (the last commit under router/),
  worktree or a check the Referee names; the builder's default-off proof is informational. The exploring line's next
  block would change router/ mid-series anyway.
- **Before the scoring bead's tree item, `bd show` the bead that scored the previous fix version** (pcb-fq8p: release
  worktree + router pinned to the registering commit; playbooks score-candidate-release, score-vs-multi-run-bar), and
  `git diff --name-only <suite release commit> HEAD -- eval` for what moved since.
- **The scoring bead is created at the same PLAN, blocked:** `bd create ... --deps <builder id>` (a bare id = this
  task depends on it); check with `bd ready -l role:referee` that it is not listed. Its item 0 = rulings before any
  score: tree, re-run set (rule 3), number of runs when the expected rise sits beside rule 1's margin, own off check.
- A copy that reads an environment variable for its switches must not be ported as is: the pin must not change by
  environment; the switch travels as one extra argument only when on (the off command line stays byte-equal).
- Tool: the first call's heredoc for the checklist was refused ("Parser skipped input"); Write the checklist with the
  Write tool beside the first Bash call. `--append-notes` on bd update takes a plain quoted sentence without backticks.

Related: [[plan-version-from-consequence-beside-hidden-launch]], [[review-screen-word-parts-close-only-together]],
[[plan-stage-loss-exact-from-record-before-after]].
