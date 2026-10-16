---
name: review-screen-scored
description: Lead REVIEW of a cycle in which the Referee published one SCREEN word (one run vs the line best's 3) and the builder closed one step: ledger cells, STATUS lines, in about 20 tool calls
roles: [lead]
created: 2026-10-16
verified_by: [REVIEW c20261015-233055 (v30 SCREEN PASS + pcb-vfti NEGATIVE), 18 tool calls]
---
## When to use
- [review-screen-scored-1] (+0/-0) The Referee's handoff says SCREEN PASS or FAIL for a registered version and the report JSON's line_gain is "pending" or "no". Not for a confirm (3-run) verdict or a hidden-test answer: those change best or champion, more cells.

## Steps
- [review-screen-scored-2] (+3/-0) One call: `ls -t comms/handoffs/*/ | head`, `ls -t comms/ops/ scoreboard/reports/ | head`, `bd list -s closed -n 10`, `wc -l registry/incidents.jsonl`, `git log --oneline -6`. Then cat the Referee handoff, the screen report's first 60 lines and the builder handoff in one call.
- [review-screen-scored-3] (+3/-0) A screen PASS is not a gain: program.md's rule says "in every run". The since-gain count keeps counting builder steps; note "if the confirm (its discovered referee bead) passes, the version is best and the count restarts at 0". Read the gain bar's "without flippers" number: that is the one the confirm can keep.
- [review-screen-scored-4] (+4/-0) Ledger edit by a script file (Write to runs/lead/<cycle>/edit_ledger.py, then `python3` it): split the table row on ' | ' (assert 6 cells), replace since gain / builder steps / next, point to the old cell with `git show <HEAD>:comms/plans/methods.md`; insert the History bullet before the newest one and a Notes line before the newest "- REVIEW c...: cells since gain" line. A heredoc with a shell variable in Bash is refused by the hook.
- [review-screen-scored-5] (+2/-0) STATUS: Edit in place, not rewrite: Releases line (job ended/started), Method lines line, measuring-share tail (+1 Referee, +1 builder), one new Results line on top, the Risk lines that named the pending screen, the Builder and Referee lines of Next; rename the Next header "(PLAN <c>; REVIEW <c> edits)". Check `wc -l` (at most 60).
- [review-screen-scored-6] (+0/-0) Then `tools/pb.py list --inbox`, token_report once a day, handoff.

## Verify
- [review-screen-scored-7] (+1/-0) `git diff --stat comms/plans/methods.md` shows 3 insertions, 1 deletion for one row edited (two rows: 5 insertions, 2 deletions, a Notes line under each line's heading); `wc -l STATUS.md` at most 60.

## Pitfalls
- [review-screen-scored-8] (+4/-0) The ledger is over 400 KB: never Read it whole; grep -n the row and header lines with `cut -c1-400`.
