---
name: review-stored-rows-verdict-and-unmeasured-reach
description: REVIEW of a Referee line_gain built from stored rows (place-v1, 3 + 3 runs) beside a builder [measure] that closed NOT MEASURED; what the recount took, what my PLAN spec should have checked, and the cheap way to write STATUS and the ledger
metadata:
  type: feedback
---

REVIEW c20261011-061128 (pcb-66e: placement-v4 against the grid bar; pcb-x0cy: the fallback's endpoint set). About 20 calls.

- Recount of a stored-rows verdict in one call: one python file (Write tool) under runs/lead/review-<hhmmss>/check.py
  reads runs/eval/<run>/place-v1/rows.jsonl of both sides; T2 = 0 when .P0_ok is false, else
  .tiers.T2_legal_completion; clean on a side = .tiers.clean_pass in 3 of 3; newly clean = clean 3 of 3 on the
  candidate and in no run of the bar. It also read the builder's replay table by Counter and runs/state/load.tsv.
  All of the Referee's numbers agreed. A verdict on a version counted earlier moves gains, not the step count.
- A measurement that closes NOT MEASURED still holds facts: write them as "one board, one stage, no whole route",
  repeat the one claim a fix would rest on (I ran the builder's exception script and diffed its copy against the
  router's file), and write that the PLAN's condition is not met. Options go to the next PLAN as "not decided here".
  **Why:** a 20 of 20 against 8 of 20 on one board reads like a fix; its reach and its harm were not measured.
- My PLAN spec asked "do the stored runs hold the stage's input board" as item 3 of a builder step, and the answer
  (no) cut item 4, the table the step was for. **How to apply:** before ordering a reach table over stored boards,
  list one board's stored work dir against the replay dir at the PLAN (one ls, one sha) and order the rebuild as
  item 1 when the file is missing.
- Cost: Reading STATUS.md lines 10-60 was the dearest call of the session (about $0.25). Next time take anchors
  from the session-start print and from `rg -c "<anchor>"`, Read only the Next section, and let apply.py assert
  each anchor once before it writes anything (mine failed on a line number off by one: "## Now" is line 3, so the
  "Method lines" paragraph is line 6, PLAN 7, REVIEW 8; nothing was written, the asserts came first).
- Refused Bash forms this session: awk, a compound with `$(...)`. `ls -t <dir> | head -2` and
  `python3 <abs path> 2>&1 | cut -c1-900` pass. git status shows untracked .bash_profile, .bashrc and .claude/*
  entries at the repository root inside the sandbox: not mine, leave them.

Related: [[review-gate-run-and-search-table]], [[plan-gain-room-and-reopen-decision]], [[review-stage-differs-measurement]]
