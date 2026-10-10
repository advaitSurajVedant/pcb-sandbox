---
name: review-wrapper-and-place-rows
description: REVIEW of a wrapper line's builder table (joint-search over the frozen router) and of a place-suite reference run; file-time and field-name traps met on 2026-10-10
metadata:
  type: feedback
---

REVIEW checks for a wrapper line's table and a place-suite run, each from one mistake or near miss of REVIEW c20261010-100243.

- A 0-byte log's mtime is its run's START (made empty, never written again); a written log's mtime is its run's end. Two logs with the same stamp were run one after another, not together. Batch end = the last start + that board's wall seconds.
  **Why:** I wrote "the two ran together" into the ledger from equal stamps and had to take it back in three places.
  **How to apply:** before a sentence about what ran beside what, list size and time of each log (`find -printf '%T+ %P %s\n'`) and add the table's wall seconds.
- A control board that is incomplete at the wrapper's state 0 is not yet a loop defect: read the frozen router's stored first run AND its -rr run for that board (v21 gives 1.0 and .9706 on deskbot_breakout). Say "one of its two outcomes"; one run per board cannot tell a move's gain from that variation.
- A registration rule with "na" rows (no time for a move): the board holds the rule by returning state 0's file, not by counted values. Write that, and write the share of the budget state 0 took (wall_s / budget): it is the finding the next PLAN needs.
- Place-suite rows: runs/eval/<run id>/place-v1/rows.jsonl (not results.jsonl). Fields: .P0_ok, .router.status, .router.wall_s, .tiers.T0_integrity_ok, .tiers.T1_shorts, .tiers.T2_legal_completion, .tiers.T3_drc_errors, .tiers.clean_pass, .tiers.detail.unconnected_legal / required / deleted_copper, .inner_router.commit / eval_commit. `.tiers.T2` is null and makes `add / length` fail. Per board: <board>/router.log (one JSON line; .fallback.cleanup.emptied, .fallback.end_left_s show a router that returned early).
- STATUS whole-line swaps: substring Edits first, Write each new line to runs/lead/s<N>.md, then one Bash of `head -n A | tail -n B >>` pieces into runs/lead/STATUS.new, `wc -l`, `cp`. A `{ ...; } > file` group is refused ("Contains compound_statement"). Any further Edit goes before the assembly (then run the assembly again). See [[review-ledger-surgery]].
- `bd ready -n 10` with no label in the REVIEW: "no ready work" for every role goes on the [lead] Next line (an in-progress bead whose next step waits for a PLAN is resumed first by its role: the PLAN must steer it).
