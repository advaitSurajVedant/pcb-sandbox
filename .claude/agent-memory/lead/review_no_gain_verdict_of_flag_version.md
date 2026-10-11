---
name: review-no-gain-verdict-of-flag-version
description: REVIEW of a line_gain no for a version that is the best's command plus one flag (placement-v5, 2026-10-11) - the 12-call recount, what the flag did outside its target boards, and the reach lesson for the PLAN that registers such a version
metadata:
  type: feedback
---

A version that is "the best's command + one flag" changes more boards than the flag's target class: count the
non-target changed boards as risk at the PLAN that orders its scoring, not after the verdict.

**Why:** placement-v5 (v4 + --copper-edge) was aimed at 2 edge boards. The registration REVIEW already knew 8
placements changed; I wrote the reach from the 2 target boards only and my PLAN forecast "gains 2 on a yes". Result:
the flag fixed both edge boards (1 newly clean) and 2 of the 6 other moved placements lost one connection in both
routes (router ok after 27 to 45 s, not the budget): rule 2 failed on "none becomes unclean". An edge-only variant
reaches 1 newly clean board, so there was never a margin under rule 2.

**How to apply:**
- At the PLAN for a flag version: reach = newly clean boards among the target class whose ONLY flag is the type (see
  [[review-release-content-step-and-switch-version]]) AND every non-target board whose placement sha256 changes is a
  possible loss. If target reach is under the rule's count (2), say "no margin" before the Referee routes, and ask
  the builder to restrict the flag to the target class (byte-identical elsewhere) in the same step.
- The REVIEW itself, about $1.7 and 12 calls: check.py from the rows files (place-v1 `rows.jsonl`: `P0_ok`,
  `tiers.T2_legal_completion`, `tiers.clean_pass`, `tiers.detail.error_types` / `unconnected_legal`, `router.wall_s`);
  bar = mean of the best's 3 composed e7 runs, spread = stdev ddof 1; sha256 of the rows files against the report's
  `rows_sha256`; then a cross-tab of the candidate's clean set against the exploring line's stored rows (reach for
  its next version: here 0 new boards).
- Second witness without routing: one jq over the stored `routed_drc.json` / `p0_drc.json` of the lost and the target
  boards (`.unconnected_items | length`, `.violations[] | select(.type == ...)`). jq has no slice step (`.[2:5:2]` is
  a syntax error): use `[.[2], .[4]]`.
- "Rules before rows" I can witness only by file times (`ls -l --time-style=+%H:%M:%S runs/referee/<dir>/`): the hash
  file against the tool's first output; the rest is the Referee's word, say so.
- One apply.py for STATUS (replace by line index with a prefix assert, 60 lines kept by merging the two finished
  Next bullets), the ledger (row phrases with count == 1, History insert at index 25, note under "### placement") and
  the request's lead note; every assert before any write. See [[review-stored-rows-verdict-and-unmeasured-reach]].
- A no-gain under gates: steps +1, gains and best unchanged, no W; the early stop needs 3 scored versions and is read
  against the suite's champion (the grid), so it cannot fire near the ceiling: write that under Risks as the PLAN's
  judgement, not as a rule.
