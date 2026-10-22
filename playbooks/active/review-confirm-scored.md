---
name: review-confirm-scored
description: Lead REVIEW of a cycle in which the Referee published a confirm verdict (3 runs vs the line best's 3; line_gain yes or no): best, window restart, History, STATUS cells, in about 25 tool calls
roles: [lead]
created: 2026-10-16
verified_by: [REVIEW c20261016-083549 (v34 confirm line_gain YES + pcb-i5ps NEGATIVE), 27 tool calls]
---
## When to use
- [review-confirm-scored-1] (+0/-0) The Referee's handoff says a confirm job's verdict (e9_dev_gain.py, report e9-dev-<v>-confirm.md/.json) is written. For a one-run screen word use review-screen-scored; for a hidden-test answer more cells change (champion, pin).

## Steps
- [review-confirm-scored-2] (+1/-0) One call: last lead handoff, `ls -t comms/handoffs/*/ | head`, `git log --oneline -8`. Then the Referee handoff, the builder handoff, `bd list -s closed -n 10`, `wc -l registry/incidents.jsonl`, `ls -t comms/ops/ scoreboard/reports/`, and `bd show` of any task whose precondition was the builder's version.
- [review-confirm-scored-3] (+0/-0) Read the confirm report's first 80 lines: In short, the per-band table, gained/lost, "without flippers" and "without any one board" margins, the partial-clean list. Its JSON has line_gain.verdict; the table JSON's per-run rows are not inline (only 'dir'), so take the unclean boards from the band counts (e.g. every medium clean -> the rest are large).
- [review-confirm-scored-4] (+1/-0) YES: the version is the best and the window restarts at 0 of 6 at the verdict; builder steps done before the verdict in the same cycle count toward the old window and the total (precedent: v30 REVIEW c041406, v34 REVIEW c083549). Exception: if a PLAN ruled before the word that the count restarts at the version's build, keep that ruling and say so in the cell (placement js-v4, REVIEW c20261016-164638: 4 of 6). Placement-suite confirms (e9_place_gain.py, e9-place-<v>-confirm.md) work the same way; name the pinned inner router in the best cell. NO: best unchanged, the window keeps counting.
- [review-confirm-scored-5] (+1/-0) Ledger by a script file (runs/lead/<cycle>/edit_ledger.py): row split on ' | ' with assert 6 cells; swap since gain, builder steps, best, next (old cell = `git show <HEAD>:comms/plans/methods.md`); History bullet before the newest; a Notes line under each line's heading. Expect `git diff --stat` 5 insertions, 2 deletions for two rows.
- [review-confirm-scored-6] (+0/-0) A task whose precondition failed (e.g. the screen of a version never registered) may be blocked by an unrelated dep: `bd close <id> --force -r "not needed: ..."`.
- [review-confirm-scored-7] (+2/-0) STATUS edits in place: Releases (job published, next job started), Champions (best named), Clean boards (new best per band, what stays unclean), Method lines, measuring share window (git log builder/referee subjects, head 20), Results (replace the version's screen line by the confirm line + `git show <HEAD>:STATUS.md` pointer), Risks naming the pending confirm, Next, and the [human] line that names the line's best.

## Verify
- [review-confirm-scored-8] (+0/-0) `wc -l STATUS.md` at most 60; ledger diff stat as above; the History bullet says GAIN (or NO GAIN) with the 3-run numbers.

## Pitfalls
- [review-confirm-scored-9] (+0/-0) `python3 -c` with a multi-line program is refused by the Bash filter: Write a .py file under runs/lead/<cycle>/ and run it.
- [review-confirm-scored-10] (+0/-0) A builder's "fixed one target in 1 of 2 routes" can be route spread: rg the rows for the stage's attempts on the clean route before crediting the switch.
