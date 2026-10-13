---
name: plan-read-search-record-for-block-target-and-unused-budget-rule
description: PLAN that reads a search version's first run on a new suite to find the exploring block's target; the "no time" trials were an old null; an approved budget rule the scorer never used became a measure
metadata:
  type: feedback
---

When a block is to open "at the PLAN that reads run N's report", read the search's own record per board (the last JSON line of `<run>/<suite>/<board>/place/placer.log`: trials with status ok / "same placement as ..." / "no time"), tabulate it, and BEFORE ordering anything on the largest cluster, rg the ledger for the earlier block's word on that cluster (`rg -n -o '.{0,200}no time.{0,300}' comms/plans/methods.md`).

**Why:** at PLAN c20261012-174831 the largest cluster (33 of 110 trial entries "no time", on 17 of 20 not-clean boards) looked like a target; the ledger showed block 2 had already read exactly those settings (spread0, spread3) NO-SPREAD-ROOM on 7 of the boards. Ordering it again would have spent 2 counted steps on a known null. What was new came from a different read: the gap summed per board (1 - T2) and joined with router_s showed 6 budget-bound boards carrying 60% of the gap, and `rg -c interleav` over ledger, STATUS and docs showed that the approved 600 s split for a search (docs/PCB_END_TO_END.md line 63) had never been used or discussed.

**How to apply:**
- No target after that read = the block stays unopened as a written departure (STATUS Next + one History line); the builder gets a no-line [measure] with word, expectation and consequence fixed before the data.
- A rule in program.md or the approved docs that the scorer does not implement is a measure first (reach against the gain margin), a request to the human only on the positive word.
- Routed measure in the foreground: size each call by the route budget (540 s fits a 600000 ms call, 570 does not safely), two routes at a time, a zero-spread board as the 300 s control, builder before the Referee's launch in the same cycle with a pgrep java note on the Referee's bead.
- Shell: heredocs or awk with braces and quotes are refused by the command parser here; every script goes through Write, then `python3 file` (see [[env-facts-for-planning]]).
- Cost: this PLAN used about half its 4 dollars before the first spec; long thinking between calls is what costs. Decide after the ledger rg, not after more reads.
