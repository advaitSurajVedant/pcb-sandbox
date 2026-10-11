---
name: plan-after-gate-pass-no-cause
description: PLAN when a line is open for method steps but its failing boards have no known cause; stored-run jq reads first, a no-routing measure bead, the suite's A/A runs
metadata:
  type: feedback
---

Rule: when a line is open for method steps but its failing boards have no cause, order no method step. Read the stored run at the PLAN, then give the builder a no-routing [measure] bead and the Referee the suite's A/A runs.

**Why:** placement had passed gate 2 with 7 incomplete place-v1 boards (PLAN c20261010-191749); four jq calls showed the router ended with most of its budget unused on 5 of 7 and that Freerouting itself left RX5808's connection unrouted. That changed the draft spec from guessed classes ("routed then deleted") to columns that exist: router.log has delete counts, no per-net delete list.

**How to apply:**
- Reads: rows.jsonl (.tiers.T2_legal_completion, not .tiers.T2; .tiers.detail.unconnected_legal; .router.wall_s), routed_drc.json (.unconnected_items[].items[] with .description and .pos), one router.log (fr_final, legalize.deleted, fallback.batches[].nets, fallback.end_left_s).
- Cluster names rest on measured columns; REST is split by end kinds and gets no cause; one outlier board (motor: 14 of 23) = every count with and without it.
- Add the control the REVIEW had to make itself: the stored human-placement run's fields per board ([[review-open-connection-table]]).
- place-v1's champion is grid packing + the pin: A/A ids grid-place-v1-p1-aa1..3 with --source grid; repeats of the line's best as <run id>-aa2 / -aa3. A grid run takes 34 min (one board per wave runs to about 260 s), a placement-v4 run 19 min: size the Referee's steps from that, not from the candidate's run.
- The exploring line's in_progress bead: note + bd defer, so the role's claim takes the new bead; write which line owns the version in the note and the ledger.
- Bash: jq calls chained with ";" where one has two file arguments asked for approval at that PLAN; never cd (it moves the session's directory): absolute paths only.
- scripts/pad_check.py is the pcbnew pattern to name in a builder spec (placement_compare.py has no pcbnew): rg the named script before citing it.
- If the Write tool refuses the memory folder ("sensitive file"), leave a draft under runs/lead/ and say so in the handoff; the next session writes it.
