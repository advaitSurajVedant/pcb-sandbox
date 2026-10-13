---
name: fix-version-v23-scoring
description: pcb-h8bb (fr-keepout-v23 on dev-v2 under e7 against the line's best v22) - state of the task, the job id, the frozen verdict tool, the rulings that fix the verdict's shape, and what a cut-off launch step taught
metadata:
  type: project
---

pcb-h8bb scores fr-keepout-v23 (router 4e90a05 = v22's command + --grid-rules) against the LINE'S BEST v22, not
against v21's bar. Step 1 (guards, rulings, trial, launch) is done: job fr-keepout-v23-e7-job1-20261012-193309
launched 2026-10-12 19:33:09 (no exit_code at 21:16; the lead expected its end near 22:15). The verdict tool is
BUILT AND FROZEN (2026-10-12 21:31): scoreboard/tools/verdict_v23_e7.py (sha256 fe3dea53...823e812) and
scoreboard/tests/test_verdict_v23_e7.py (ffd5c599...b56c1b; 33 tests, made-up rows only); its rules step ran
once (draft scoreboard/reports/2026-10-12-fr-keepout-v23-e7-draft.md, rules-hash.json). No v23 row was opened.
NEXT = the verdict step, no routing: handoff comms/handoffs/referee/2026-10-12-pcb-h8bb-tool.md (status call,
verdict --check, verdict, reading.json, report --check, report, close). First read the lead's REVIEW word on the
note's points a to p (runs/referee/fr-keepout-v23-e7/note-tool.md); a change to the tool is said on the bead
with its reason and new hashes BEFORE a row is opened. Folder runs/referee/fr-keepout-v23-e7/ (prep.py,
guard.json, note-item0.md, note-launch.md, note-tool.md, job1.json; job1-record.json stays unopened until the
tool reads it).

Rulings that shape the verdict (item 0 note on the bead, older than any v23 row):
- The re-run set is ALL 56 dev-v2 boards (pass 2, id fr-keepout@v23-e7-rr), in the same job as pass 1 and dev-v1.
- A v23 board's T2 = the mean of its two rows; v22's = the mean of its stored rows (one, two on its six boards).
- Rule 2 counts strictly (boards whose clean status flipped in v21's 3 runs do not count; the as-written reading
  is printed beside it); rule 3 needs BOTH rows; "rule 1 not settled" (rise within 2 SE of the margin) is a
  label only.
- The verdict says "v23 against v22", never "the switch's effect" (no byte-for-byte off check was run).

**Why:** "the boards that changed" is known only after pass 1 is read, which costs a second launch and a third
step; re-running every board fixes the set with no look at a score, for about 75 min of machine time.

**How to apply:**
- For the next fix version scored against a line's best with one stored run: copy prep.py, put both passes and the
  guard suite into one aa_runs.py job, and write the two-rows reading before the launch. Copy verdict_v23_e7.py
  (steps rules, verdict, report; --check; --cfg FILE runs a made-up tree through main, cannot name the real
  rows or write into scoreboard/). See [[fix-version-verdict]], [[fix-version-launch]].
- A verdict tool built while its job runs: the job's exit code is read inside the tool BEFORE the candidate's
  paths are used, and a test deletes the candidate's folders to prove it. Text written after the numbers goes
  into a side file (reading.json) that the report step reads, so the frozen hash holds at the verdict step.
- Board ids in constants are the full ids (pcbench__...); the lead's notes use short names. A test that compares
  the two must say which it means.
- An existing file needs a Read before Write or Edit: memory files and MEMORY.md cost 4 calls at a step's end.
  Count them inside the lead's call cap from the start (this step: about 43 against 40).
- A launch step cut off by the session limit costs a whole re-orientation (36 + 27 calls against a cap of 45).
  Put the launch conditions and the launch right after the trial, before any note polishing; the note can follow.
- To find the state after a cut-off, read a record file with jq and named keys, never `head -c`: the head of
  one-record.json holds the row's router record, and a ruling had said the trial row is not printed.
- `pgrep java` in a Bash call is blind (own process namespace). The witness for "nothing is routing" is the 5 and
  15 minute load plus the count of runs/jobs folders without exit_code. See [[sandbox-pid-namespaces]].
