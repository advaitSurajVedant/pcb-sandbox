---
name: plan-hidden-run-order-after-gate3
description: PLAN after a line passed gate 3, with 2 hidden-test runs left for 3 uses; who is the promotion candidate (section 6 condition 4 from stored rows), the spec@commit trap of a search version, and what this PLAN cost
metadata:
  type: feedback
---

The line that passed gate 3 is not automatically the promotion candidate: before ordering any promotion run, read
condition 4 of PROTOCOL section 6 from the stored rows (boards the champion has clean in every run that the candidate
has not clean in every run).

**Why:** PLAN c20261011-185357. placement-v4 had gate 3's yes, yet the grid has kitspace_aquarius clean in 3 of 3 runs
and placement-v4 in 0 of 3 (copper_edge_clearance on the placed board): a predicted REJECT on the suite, so no run for
it. joint-search-v2 loses no grid-clean board and is clean on 3 boards where v4 never is: its gate 3 run (better) is
also its promotion's question (not worse) in a stronger form. That settled the order of the 2 runs without a guess.

**How to apply:**
- One script answers it (runs/lead/plan-185357/look.py, 20 lines of output): rows at
  runs/eval/<run>/place-v1/rows.jsonl, fields `board`, `P0_ok`, `tiers.clean_pass`, `tiers.T2_legal_completion`,
  `tiers.detail.error_types`. A `-rr` run holds only the boards run again (8 rows): fall back to the first run's row.
  The report's `rule2_lost_detail` key already names the lost board; read it before scripting.
- A version's CODE commit is not the commit where its spec file carries that version: joint-search.json at 4caa5f9
  reads version 1, version 2's spec entered at e1d8e17 (router/ differs by that file only), and holdout_place.py's
  docstring example names 4caa5f9. Before naming a hidden-test side: `git show <commit>:router/candidates/<line>.json`
  through jq, and `git diff --stat <code commit> <spec commit> -- router/`.
- "Stronger question answered yes" is the human's rule to read: one [human] line, default = no (a second run).
- A live hidden-test job blocks routing and eval/ edits for every role: order the launch first and let the Referee's
  no-routing steps (stored-rows readings, scratch-copy release work) run beside it; the builder gets a no-routing
  [measure] with the reading fixed before the data.
- STATUS at 60 lines with a new [human] line: join two identical answer lines instead of dropping anything.
- Cost: about $3.2 of $4. The context passes 100k tokens after the handoffs, STATUS Next and program.md, and from
  there every call costs about $0.2: decide after about 20 calls, write all specs, texts and apply.py in ONE message,
  run apply.py once (asserts, bd create --body-file through subprocess, `bd note`, STATUS), then handoff + memory in
  one message. `for i in a b; do ... $i` is refused ("Contains simple_expansion"); `bd show <id> --json` piped to
  jq -r '.[0].close_reason' gives an old task's outcome in one line.
- See [[review-gate3-hidden-yes-beside-data-copy]], [[hidden-test-planning]],
  [[plan-gate3-hidden-test-beside-builder-routing]].
