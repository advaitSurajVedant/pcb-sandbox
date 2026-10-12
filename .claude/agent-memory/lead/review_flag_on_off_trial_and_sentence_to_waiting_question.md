---
name: review-flag-on-off-trial-and-sentence-to-waiting-question
description: REVIEW of a builder ON/OFF routed trial of one router flag (word = summed gain against a margin, 2 boards) whose fixed consequence adds one sentence to a waiting [human] question, beside run 2 of 3; which checks paid, the apply.py shape, two traps
metadata:
  type: feedback
---

REVIEW c20261012-064746 (pcb-h5nb word MASK-KEEPS, G .013262 against .010 on 2 boards; pcb-jy5i step 2). Cost about $1.7 of $4, 13 calls.

**Rule 1: for an ON/OFF trial with 2 routes per side, collect EVERY stored sample of the OFF side on the same placed board and print the worst pairing (lowest OFF against highest ON).** Sources that existed for free: the stored routes a and b, the builder's pre-check route, the Referee's same-cycle runs of the version (the pin). They count as OFF samples only after the placed board's sha256 is shown equal across the builder's route folders and the Referee's `place/placed.kicad_pcb` (placement-v4 is byte-deterministic: equal in all). Six and seven OFF samples turned "2 routes per side" into a reading the human can trust (.011669 lowest pairing, still above the margin).
**Why:** the consequence was fixed at the PLAN, so the REVIEW cannot change the word; it can say what the word rests on (both boards needed, each drop far outside the sample spread, mechanism in the router's record: deleted items to 0).
**How to apply:** one check.py: row.json per route joined on table.tsv with asserts, router.log first line (`legalize.deleted`, `mask_clearance_floor_mm`), sha of every .kicad_pcb under the route's wd, the Referee's rows on the same boards (open = round(conn x (1 - tiers.T2_legal_completion))). Also read the router function that defines the trial's condition column (here 10 lines) instead of trusting the column: one edge board (margin equal to the DSN clearance) read "no" by the strict rule.

**Rule 2: when the fixed consequence is "one sentence to a waiting question", apply.py asserts the sha of the OTHER [human] lines only**, appends the sentence to the named line (assert its old ending), and appends a marked "## Lead note (REVIEW ...)" to the request. Say in the sentence whose number it is ("the builder's trial on two boards, not a Referee result") and end with "My pick stays yes" so the human sees the pick did not move.

**Rule 3: split what the word leaves by class for the PLAN** (worth = min(open a, open b) / connections / 35 from the stored stage table joined on the builder's type table): reached by the flag, same error type without reach, other types. A board with many open and few deleted items (16 open, 2 deleted) is flagged as "mostly not this" in the note.

**Traps:**
- Bash refuses `for r in r1 r2; do jq ... $r ...; done` ("Contains simple_expansion"): write look.py at once.
- My own "clean" count read 0 from a guessed field; clean is not a field of rows.jsonl: recount it as P0_ok and T0_integrity_ok and T1_shorts == 0 and T2_legal_completion == 1 and T3_drc_errors == 0 (16 and 15, equal to the reports).
- STATUS line 4 still said "no version has a Referee run on it yet" one cycle after run 1: when a Results line is added, rg the Now lines for the sentence it makes stale (apply.py `one(..., optional=True)`).

**Counts:** nothing counted (a [measure] with no line, a run of the line's best); one History line, both rows' next cells, a note under fr-keepout and under placement. Related: [[review-sum-word-from-stored-logs-and-run1-of-3]], [[review-threshold-word-trial-and-floor-publish]], [[plan-fixed-consequence-trial-already-stored]].
