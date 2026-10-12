---
name: plan-no-target-both-lines-router-record
description: PLAN where neither the active nor the exploring line has a named method step - find the board whose open count is the same under every placement and read the router's one-line record before writing a builder measure
metadata:
  type: feedback
---

When both lines lack a target, sort the stored per-board target table (runs/lead/plan-034952/target.tsv style: open counts under the placer's two routes and the human placement's) for boards whose open count is IDENTICAL in every route. That signature is a router-side cause, and one such board can be worth more than the placer's whole reach (LED_port-status on place-v2: 16 of 40 in all 4 routes, .0114 of mean T2).

**Why:** on 2026-10-12 (PLAN c20261012-095417) three cycles of placer-side measures had read NO-REACH while this board sat in the table with "16 16 16 16". Three cheap reads named a mechanism in 3 calls: (1) `p0_drc.json` violation types beside `routed_drc.json` (in the input or made by routing), with the item kinds of each violation (pad, text, track); (2) `router.log` is ONE JSON line: `fr_final`, `legalize.history`, `fallback.batches` (score = [shorts, open, errors]) and `fallback.cleanup.deleted` show which stage closed and which stage deleted; (3) `end_left_s` says whether time was the limit.

**How to apply:** do these three reads at the PLAN, put the numbers in the spec under "what the dry run saw (check it, do not trust it)", fix the class thresholds and the consequence per word before the data, and allow the 1 or 2 short routes of that one board that the missing stage file needs (pinned with taskset beside a job). A router-side fix goes to the parked fr-keepout line as "a fix the other lines need" (program.md, Method direction 1), not to the placer. Not opening the exploring line's block for lack of a target is a DEPARTURE line in STATUS Next with the event that opens it. Related: [[plan-active-line-without-next-step-stage-clusters]], [[plan-single-board-defect-reach]].
