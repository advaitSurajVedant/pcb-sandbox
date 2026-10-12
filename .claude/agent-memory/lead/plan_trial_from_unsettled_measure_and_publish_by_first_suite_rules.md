---
name: plan-trial-from-unsettled-measure-and-publish-by-first-suite-rules
description: PLAN that turns an UNSETTLED stored-file measure into a routed trial (the reference made legal by the pipeline's own placer, a two-word rule that always settles) and orders a second suite's publish step by the first suite's rules
metadata:
  type: feedback
---

When a stored-file measure reads UNSETTLED on "is the reference's advantage legal", the routed trial is the reference
made legal by the pipeline's own placer (violating parts placed again, every other part fixed), and its word rule is
the measure's rule with the class replaced by a measured kept worth: two words, so it always settles.

**Why:** PLAN c20261012-045431 (about $2.7). The consequence was fixed before the data ("a routed trial on the
LEGAL-ROOM and UNREAD boards") but not the trial; a third word would have cost one more cycle. My own Next line had
also named "champions.json" for the publish step from memory; the first suite's tool says it never wrote an entry.

**How to apply:**
- inputs.py before `bd create`: assert class and P0 per board from the measure's table, the 3 input files per
  board (runs/builder/pl/<board>/input.kicad_pcb, fixed.json, reference.kicad_pcb), and that my kept formula gives
  the stored left_worth back (max(0, search_left - mean human open) / conn / 35: 0 mismatches). Then say which boards
  the threshold rests on (K >= .010 needed two boards nearly whole: name the likelier arm in Next).
- Boards whose reference already passes P0 are carried unrouted; zero-worth boards are left out; the opposite class
  runs as a control outside the word; the load rule decides by load alone before a row is read.
- Publish step of a second suite: read the first suite's tool docstring (scoreboard/tools/noise_place_p1.py) and
  write "do what the first publish did and say which" for files I am not sure of. A champion that fails P0 on 10 of
  35 boards gives a floor with zero spread there: ask for the SE over the placed boards beside it, as information.
- Shares: list the last line-counted steps (joint-search 8 to 12 = 5 of 5) before repeating "the share is owed"
  from a handoff; give the latest step at which the next block is due.
- Refused or wasteful forms: `awk -F'|'` with a for loop over $i (write look.py: ledger cells by split("|"), a
  STATUS line cut by offset); `cut -c1-N` on a report limits columns, not lines (again: use head -c).

Related: [[plan-end-block-at-step1-and-yardstick-legality]], [[plan-publish-step-and-two-sided-pool-measure]],
[[plan-issue-fixed-trial-count-condition-on-pipeline-placement]].
