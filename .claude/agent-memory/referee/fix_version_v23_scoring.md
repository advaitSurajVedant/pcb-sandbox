---
name: fix-version-v23-scoring
description: pcb-h8bb (fr-keepout-v23 on dev-v2 under e7 against the line's best v22) - state of the two-step task, the job id, the rulings that fix the verdict's shape, and what a cut-off launch step taught
metadata:
  type: project
---

pcb-h8bb scores fr-keepout-v23 (router 4e90a05 = v22's command + --grid-rules) against the LINE'S BEST v22, not
against v21's bar. Step 1 (guards, rulings, trial, launch) is done: job fr-keepout-v23-e7-job1-20261012-193309
launched 2026-10-12 19:33:09, estimate 154 min. Step 2 = the verdict, no routing. Steps and files: handoff
comms/handoffs/referee/2026-10-12-pcb-h8bb-launch.md; folder runs/referee/fr-keepout-v23-e7/ (prep.py plan / one,
guard.json, note-item0.md, note-launch.md, job1.json).

Rulings that shape the verdict (item 0 note on the bead, older than any v23 row):
- The re-run set is ALL 56 dev-v2 boards (pass 2, id fr-keepout@v23-e7-rr), in the same job as pass 1 and dev-v1.
- A v23 board's T2 = the mean of its two rows; v22's = the mean of its stored rows (one, two on its six boards).
- Rule 2 counts strictly (boards whose clean status flipped in v21's 3 runs do not count); rule 3 needs BOTH rows.
- The verdict says "v23 against v22", never "the switch's effect" (no byte-for-byte off check was run).

**Why:** "the boards that changed" is known only after pass 1 is read, which costs a second launch and a third
step; re-running every board fixes the set with no look at a score, for about 75 min of machine time.

**How to apply:**
- For the next fix version scored against a line's best with one stored run: copy prep.py, put both passes and the
  guard suite into one aa_runs.py job, and write the two-rows reading before the launch.
- verdict_v22_e7.py does not fit this shape (bar of 3 runs, a `falls` step): the v23 tool is a copy with the
  reference swapped and no falls step, tested on made-up rows before a real row is opened. See
  [[fix-version-verdict]], [[fix-version-launch]].
- A launch step cut off by the session limit costs a whole re-orientation (36 + 27 calls against a cap of 45).
  Put the launch conditions and the launch right after the trial, before any note polishing; the note can follow.
- To find the state after a cut-off, read a record file with jq and named keys, never `head -c`: the head of
  one-record.json holds the row's router record, and a ruling had said the trial row is not printed.
- `pgrep java` in a Bash call is blind (own process namespace). The witness for "nothing is routing" is the 5 and
  15 minute load plus the count of runs/jobs folders without exit_code. See [[sandbox-pid-namespaces]].
