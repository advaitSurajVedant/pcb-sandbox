---
name: plan-builder-double-step-log-inflates-budget
description: Builder logged one step twice (start note + done note, E209 10:28/10:38) so lab.py counted 2/6 after 1 real step; milestones tied to step numbers slip
metadata:
  type: feedback
---
A builder can log `lab.py exp step` at the start AND the end of one step; lab.py counts both (E209: 2/6 after step 1).
**Why:** budgets and milestones (P1 at step 2, P2 at step 4) are counted by these notes, so a double log eats budget and shifts milestones; a 2nd "correction" later counts as the one extension ([[plan-duplicate-budget-correction-counts-as-extension]]).
**How to apply:** count real steps from builder handoffs; write "log ONE step note at the end" in every builder spec; at budget, use the one extension with the double log as the reason, not a separate correction.
Repeat 10-29 c114147: E209 double-logged a 3rd time after the +2 extension (7/8 logged, 4 real). The "ONE note" line was only in some specs → put "no start note" in EVERY spec of that exp; after the one extension, plan the last step as decisive and a follow-on exp if it falls short (no 2nd extension).
Repeat 10-29 c132426: E214 s1 (ogek) logged "start:" 13:29 + done 13:51 again; zezl spec now says "count is by handoffs". 5th time → next spare PLAN: RFC so lab.py exp step ignores notes starting "start:" (tools/ is human-only).
Repeat 10-30: E229 s1 and E228 s4 (2 notes same cycle, neither "start:"); lab.py allowed a 2nd budget add (E228 +2 then +1, `exp budget E<n> --add N --why`). RFC filed: comms/rfc/2026-10-30-lab-step-count-per-cycle.md (count distinct cycle ids). Check its answer before the next correction.
Repeat 10-30 c092922: RFC accepted by owner 10-30, but E239 still showed 2/4 after 1 real step (2 notes, SAME cycle id) → fix not live in lab.py yet; keep "ONE note at the end, not at start" in every bead (pcrs has it) and count by handoffs.
