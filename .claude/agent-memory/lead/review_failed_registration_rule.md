---
name: review-failed-registration-rule
description: REVIEW of a builder step that ended with no version because its registration rule failed, beside a Referee step that replaced one of its own stops; checks and command forms that passed on 2026-10-10
metadata:
  type: feedback
---

When a registration rule fails on named boards, read each losing board's router record against the row's
scorer-side deleted count before the ledger says why it lost.

**Why:** at REVIEW c20261010-203648 the handoff gave both losing boards as "below 1 on 3 of 3 routings". One
(PWRmeter) had a router record that was complete and legal by the pin's own check (fr_final 0 / 0, last DRC
0 / 0 / 0, 7.8 s) and a row with deleted 2: copper the scorer deletes and the pin passes. The other was a
Freerouting loss. "The placement made it harder to route" was shown for one of the two only.

**How to apply:**
- Builder routings keep `route-rN/info.json` (the router's one-line record) and a routes.jsonl row with
  `deleted` (scorer side) beside `legalize_deleted` (router side). No DRC file is kept: the kind of the deleted
  items needs a no-routing check on the stored out.kicad_pcb, so order it in the next PLAN and say "kind not stored".
- "Per board the better of old and new" from the changed-board table is the number a per-board choice
  (joint-search) could reach: one jq -R -s over the tsv; say how many routings stand behind each side.
- A step that ran both of a bead's steps in one builder run and produced no version counts as ONE step, at its end.
- A Referee stop it replaced itself and left "for the lead to overrule": three witnesses, each one command:
  the source lines that say where the code comes from (place_suite: git archive of --commit), `git ls-tree
  <commit> <dir>` against `git hash-object <tree>/<dir>/*.py`, and `.sha256.placed` per board equal to the earlier
  run's. Answer by bd note on the bead and name the checks to keep.
- Command forms: jq piped into a second jq is refused, and so is `cd` followed by jq on a relative path. Several
  runs in one call: `jq -n '[inputs | {run: (input_filename | split("/") | .[-3]), ...}] | group_by(.run) | ...'`
  with absolute paths.
- MEMORY.md index line without a Read: Write the line to runs/lead, then head -n 2 + cat + tail -n +3 + cp.

Related: [[review-two-measurement-steps]], [[review-wrapper-and-place-rows]], [[verdict-review-recipe]]
