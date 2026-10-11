---
name: plan-single-board-defect-reach
description: PLAN deciding whether a defect a report names on ONE board is a method target (2026-10-11, c063614, placer pad-to-edge); count its DRC type over every stored pre-routing DRC file and join with the boards where the version has room; two specs by bd create --body-file; cost
metadata:
  type: feedback
---

Rule: before deciding "is this one board's item a method target", count the item's KiCad type over every board's stored pre-routing DRC file of the version's runs, then join with the boards where the version has room (not clean under it, clean under another stored run). The report's one board is a lower bound, not the reach.

**Why:** PLAN c20261011-063614. The Referee's verdict named kitspace_aquarius only (the board that lost its clean status against the grid bar). One `rg --no-ignore -c '"type": ?"copper_edge_clearance"' <run>/place-v1 -g p0_drc.json` showed a second board (a123-battery-integration_BCM), and a 50-line python join (runs/lead/plan-063614/edge.py) showed that 2 of the 3 boards where placement-v4 has room carry the item in all 3 runs: exactly rule 2's count. Read as one board, the step would have looked unable to gain and I would have deferred the question a second time.

**How to apply:**
- The verdict's "lost" list covers only boards that were clean under the BAR; boards unclean on both sides for the same cause are not in it. Count over all boards.
- place-v1 rows are at runs/eval/<run>/place-v1/rows.jsonl (not at the run's root): board, P0_ok, tiers.T2_legal_completion, tiers.T3_drc_errors, tiers.clean_pass, source ("reference" = the human placement). The placed board's DRC before routing is <board>/p0_drc.json (violations[].type).
- "Room" from a ceiling (23 - 19 = 4) and room seen in stored runs (3) are two numbers: write both and where each comes from.
- Reach equal to a rule's count = "no margin" under Risks (expected, not measured), never a reading of a miss. Give rule 1's arithmetic beside it (the boards' missing T2 over the suite size).
- A switch on a placer that a registered search wraps: default off, with a test that the old command line gives the stored placements, and a test for the new side that fails with the switch off.
- A spec for a replay table: class rule per board fixed in the bead (sums over an equal number of replays per side), a check 0 with a bounded number of tries and a stop word, a witness per board against a stored record field, a deadline equal on both sides, a time at which no new wave starts, and "NOT RUN" as a listed class.
- Two specs = two Write calls (body files under runs/lead/plan-<cycle>/) + `bd create "<title>" -l role:builder -p N --body-file <file>`; no quoting trouble.
- A long jq with input_filename followed by `| head` is refused ("multiple operations"); rg -c with -g answered the same count.
- Cost: $2.3 of 4, 24 calls; reads before the decision frame $0.9 (program.md rules $0.05, ledger head $0.04, two handoffs $0.03: cheap; the dear ones were my own detours for the rows path, 3 calls). See [[plan-gain-room-and-reopen-decision]], [[wait-cycle-tasks]].
