---
name: plan-issue-fixed-trial-count-condition-on-pipeline-placement
description: PLAN that issues a routed trial whose consequence was fixed before the data (rip move on place-v2 boards where Freerouting stops with time left) - count the condition on the pipeline's own placement as well as the table's, say what a yes-word can lead to when the scorer routes with the pin, and shape the 2-step block as route a then route b
metadata:
  type: feedback
---

When a consequence fixed before the data names a board condition, count that condition twice before the spec: on the
placement the table was read on, and on the placement the pipeline itself produces. Put both counts in the spec, in
Next and in the History line as the trial's upper bound.

**Why:** PLAN c20261012-023343 (about $2.6). The overlay's TAKEN reach was .02347 on the human placement; with
"Freerouting stops by itself by 165 s" (300 minus the loop's 135 s for one move) it is .00501 on 3 boards, and one of
them (LED_port-status) has its 16 open connections beside 16 solder-mask-bridge errors. On placement-v4's own
placement the condition holds on 8 other-or-same boards, worth at most .0195 (.0081 without that board) and 2 clean
boards. The trial was still the fixed consequence, so I issued it; but its value is the clean-board count, and the
word rule had to be written in boards completed, not only in reach.

**How to apply:**
- Tables that already hold the condition: `runs/builder/pool-open-stage/table.tsv` (per route a/b of placement-v4's
  placement: stage BUDGET / FR-STOP / DELETED, wall_s, open, connections), `runs/builder/pool-ref-route/table.tsv`
  (the human placement, r1/r2), `runs/builder/pool-search/table.tsv` (what joint-search-v2 already closes: leave
  such a board out of the gain count). Check: my per-board reach sum must equal the published reach.
- The end-to-end scorer routes every placement with the pin (eval/e2e.py INNER_ROUTER; program.md: it changes only
  through a release). A router-side move after the pin cannot score on a placement suite: the consequence of its
  yes-word is a request to the human, never a version. Write that into the bead before the data.
- A block needs 2 or more consecutive steps: step 1 = the trial from route a's stored state 0, step 2 = the same
  from route b's; the block word needs both steps to agree (a null gets its second sample too). One bead, left in
  progress after step 1.
- The loop takes a stored state 0 (`search(..., state0=<routed.kicad_pcb>, state0_s=<wall_s>)`; it needs
  `fr-work/board.kicad_pcb` and `input.kicad_pcb` beside it): check the 4 files for both routes in the script that
  creates the bead, before `bd create`.
- One go.py: all asserts on STATUS and the ledger first, then `bd create --silent` (the id is the last output
  line), then every write. A ledger cell edit by an anchor string: count it first and say in the handoff if it was
  not 1.

Related: [[plan-issue-branch-time-left-check]], [[plan-screen-before-version-and-nontarget-reach]],
[[review-trial-word-reached-by-base-set]], [[plan-fresh-route-confirm-and-risks-cut]].
