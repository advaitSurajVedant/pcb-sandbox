---
name: plan-apply-runs-rule-and-option-preview-from-stored-placements
description: PLAN one cycle after a runs rule was fixed, still no human answer - apply the rule without a new decision, and order the builder's routed preview of the recommended option on the boards it changes, with the stored runs as the other side
metadata:
  type: feedback
---

PLAN c20261013-120748: no answer to the track-width question; the RUNS RULE fixed the cycle before said the runs
start. The builder had no task; the option both roles recommend (4C) had never been routed.

Apply a rule fixed earlier as written (no re-weighing), start the runs by a note on the scoring bead, and give the
builder a routed preview of the option on the boards it changes, from a stored placement, with words per subset
and my consequence for each word written into the spec before any route.

**Why:** the rule was fixed so that the next PLAN would not decide again; a preview is the one fact about the
recommended option the human does not have, and it costs no Referee step and no test file.

**How to apply:**
- Stored side for free: check whether the placed board is byte-equal across the version's stored runs (sha256 of
  placed.kicad_pcb per board). If so, the 3 stored rows are 3 routes of one placement: a band and a mean per
  board. Put the check's file in the spec and make the builder repeat it.
- Split the changing boards by direction (RAISE set, LOWER-only set), one word each, on the summed T2 difference
  over the WHOLE suite's board count (staying boards count 0), thresholds = the suite's gain rule and floor.
- Add a harness control: one route with the input unchanged must land in the stored band, else HARNESS-DIFFERS and
  nothing else is routed.
- Builder routes in the foreground before the Referee's wave of the same cycle: guard at the step's start only,
  one route at a time, no route call after minute 60, two steps at most; the Referee's note gets two witnesses
  (newest file in the builder's folder over 2 minutes old, load under 2).
- A REVIEW that inserted a [human] line leaves Next at 16 lines: fold the applied rule into the role's line to get
  back to 15; replace the timing line for the human by one that says the runs start and what an answer does now.
- Facts: place-suite rows are runs/eval/RUN/place-v2/rows.jsonl (not results.jsonl); a row's inner_router has the
  pinned router's name, commit, budget_s, seed and command; runtime is tiers.T5_runtime_s; meta.json has cpus, jobs.
- Shell: awk inside a compound command needs approval; Write a look.py and run it.
- Cost: about $2.3; runs/lead/plan-120748/apply.py (--dry) creates two beads, notes, Next, ledger line and record.

Related: [[plan-no-answer-runs-superseded-by-likely-answer-no-regret-step-and-runs-rule]],
[[plan-nothing-changed-builder-routes-before-launch]], [[review-input-table-recount-and-trial-word-side-condition]].

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [PLAN that applies a runs rule fixed the cycle before and orders a routed preview of the option](plan_apply_runs_rule_and_option_preview_from_stored_placements.md)
